import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Coleta dados de um produto do Mercado Livre via Apify (actor lergassy~mercado-livre-scraper)
// e cria a oferta como 'pendente' (aguardando aprovação).
// Body: { link, cupom?, grupos? }  |  { input, raw: true } (exploração)
// Header: x-envio-secret
const TOKEN = Deno.env.get("APIFY_TOKEN") ?? "";
const ACTOR = "lergassy~mercado-livre-scraper";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

async function rodarActor(input: unknown) {
  const r = await fetch(`https://api.apify.com/v2/acts/${ACTOR}/run-sync-get-dataset-items?timeout=120`, {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  const txt = await r.text();
  try { return { ok: r.ok, status: r.status, itens: JSON.parse(txt) }; } catch { return { ok: false, status: r.status, itens: txt }; }
}

const mlbId = (u: string) => u.match(/MLB-?(\d{6,})/i)?.[0].replace("-", "").toUpperCase() ?? null;

// Link de afiliado (encurtado) -> URL do produto, seguindo redirects sem baixar a página.
// Para assim que a URL tem o ID MLB; desvia da tela anti-robô do ML (/gz/account-verification?go=...).
async function resolver(link: string) {
  let url = link;
  for (let i = 0; i < 6; i++) {
    const go = new URL(url).searchParams.get("go");
    if (url.includes("/account-verification") && go) url = go;
    if (mlbId(url)) break;
    const r = await fetch(url, { redirect: "manual" });
    const loc = r.headers.get("location");
    await r.body?.cancel();
    if (!loc || r.status < 300 || r.status >= 400) break;
    url = new URL(loc, url).toString();
  }
  return url;
}

// Título do ML -> 1 linha no celular (~40 caracteres): corta na 1ª vírgula/traço/barra
// e depois na última palavra que cabe, sem terminar em preposição.
const MAX_TITULO = 40;
function resumirTitulo(t: string): string {
  let s = t.split(/\s*[,|(\[]\s*|\s+[-–]\s+/)[0].trim();
  if (s.length > MAX_TITULO) {
    s = s.slice(0, MAX_TITULO + 1);
    s = s.slice(0, s.lastIndexOf(" ") > 0 ? s.lastIndexOf(" ") : MAX_TITULO);
  }
  return s.replace(/\s+(de|da|do|das|dos|com|para|e|em|a|o|\+)$/i, "").trim();
}

// "10x R$179.9" / "10x R$ 179,90" -> 1799
function precoParcelado(txt: string | null): number | null {
  const m = txt?.match(/(\d+)\s*x\s*R\$\s*([\d.,]+)/i);
  if (!m) return null;
  const v = m[2].includes(",") ? Number(m[2].replace(/\./g, "").replace(",", ".")) : Number(m[2]);
  return Math.round(Number(m[1]) * v * 100) / 100;
}

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  if (!TOKEN) return Response.json({ ok: false, erro: "APIFY_TOKEN ausente" }, { status: 500 });

  const body = await req.json();
  if (body.raw) return Response.json(await rodarActor(body.input));

  const link: string = body.link;
  if (!link) return Response.json({ ok: false, erro: "link obrigatorio" }, { status: 400 });

  const final = await resolver(link);
  const id = mlbId(final);
  const alvo = id ? final.split("?")[0] : final;

  const run = await rodarActor({ mode: "product", country: "BR", maxItems: 1, startUrls: [alvo] });
  const p = Array.isArray(run.itens) ? run.itens.find((x: any) => x.type !== "notice" && x.title) : null;
  if (!p) return Response.json({ ok: false, erro: "produto nao coletado", final, apify: run }, { status: 502 });

  const preco = Number(p.price);
  const cartao = precoParcelado(p.installmentsText);
  const imagem = (p.imageUrl ?? p.images?.[0] ?? "").replace(/\.webp$/, ".jpg");

  const { data: grupos } = await db.from("grupos").select("id").eq("ativo", true);
  const oferta = {
    status: "pendente",
    link_origem: link,
    ml_item_id: p.itemId ?? id,
    titulo: resumirTitulo(p.title),
    titulo_original: p.title,
    imagem_url: imagem || null,
    preco_de: p.originalPrice ?? null,
    preco_pix: preco,
    // Parcelado sem juros ≈ à vista: só mostra 💳 se for ao menos 1% mais caro.
    preco_cartao: cartao && cartao > preco * 1.01 ? cartao : null,
    cupom: body.cupom ?? null,
    grupos_destino: body.grupos ?? (grupos ?? []).map((g) => g.id),
  };
  const { data: criada, error } = await db.from("ofertas").insert(oferta).select().single();
  if (error) return Response.json({ ok: false, erro: error.message }, { status: 500 });
  return Response.json({ ok: true, oferta: criada, final });
});
