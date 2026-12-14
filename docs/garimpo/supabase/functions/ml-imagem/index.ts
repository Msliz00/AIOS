import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";
import { encodeBase64 } from "jsr:@std/encoding@1/base64";

// Baixa fotos de produto do Mercado Livre (só *.mlstatic.com) e devolve em base64,
// para montar artes (carrossel) sem depender do CDN.
// Body: { urls: string[] }  Header: x-envio-secret
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  const { urls } = await req.json();
  if (!Array.isArray(urls) || urls.length > 8) return Response.json({ ok: false, erro: "urls invalidas" }, { status: 400 });
  const out = await Promise.all(urls.map(async (u: string) => {
    try {
      const h = new URL(u).hostname;
      if (!h.endsWith(".mlstatic.com")) return { url: u, erro: "host" };
      const r = await fetch(u);
      if (!r.ok) return { url: u, erro: `http ${r.status}` };
      return { url: u, tipo: r.headers.get("content-type"), b64: encodeBase64(new Uint8Array(await r.arrayBuffer())) };
    } catch (e) { return { url: u, erro: String(e) }; }
  }));
  return Response.json({ ok: true, imagens: out });
});
