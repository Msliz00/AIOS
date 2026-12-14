import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Lista as fotos da galeria de anúncios do Mercado Livre (para vídeos "produto em uso").
// 1º tenta a API pública de itens; se falhar, lê a página do anúncio e extrai URLs *.mlstatic.com.
// Body: { ids: string[] } (MLB..., máx 6)  Header: x-envio-secret
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36";

async function fotos(id: string) {
  try {
    const r = await fetch(`https://api.mercadolibre.com/items/${id}`);
    if (r.ok) {
      const j = await r.json();
      const p = (j.pictures ?? []).map((x: any) => x.secure_url).filter(Boolean);
      if (p.length) return { id, via: "api", fotos: p };
    }
  } catch (_) { /* cai no fallback */ }
  try {
    const n = id.replace(/^MLB/, "");
    const r = await fetch(`https://produto.mercadolivre.com.br/MLB-${n}-_JM`, { headers: { "user-agent": UA, "accept-language": "pt-BR" } });
    const h = await r.text();
    const set = new Set<string>();
    for (const m of h.matchAll(/(\d{5,7}-ML[A-Z]\d{8,14}_\d{6})/g)) set.add(m[1]);
    const titulo = (h.match(/<title>([^<]{0,120})/) ?? [])[1] ?? "";
    return { id, via: `pagina ${r.status}`, titulo, tam: h.length, fotos: [...set].map((k) => `https://http2.mlstatic.com/D_NQ_NP_2X_${k}-F.webp`) };
  } catch (e) { return { id, erro: String(e) }; }
}

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  const { ids } = await req.json();
  if (!Array.isArray(ids) || ids.length > 6 || !ids.every((i) => /^MLB\d{6,14}$/.test(i))) return Response.json({ ok: false, erro: "ids invalidos" }, { status: 400 });
  return Response.json({ ok: true, itens: await Promise.all(ids.map(fotos)) });
});
