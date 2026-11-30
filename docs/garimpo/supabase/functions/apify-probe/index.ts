import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Diagnóstico: GET somente-leitura na API do Apify (valida token, lê input schema de actors).
// Body: { path: "/v2/users/me" }  Header: x-envio-secret
const TOKEN = Deno.env.get("APIFY_TOKEN") ?? "";
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  if (!TOKEN) return Response.json({ ok: false, erro: "APIFY_TOKEN ausente" }, { status: 500 });
  const { path } = await req.json();
  if (typeof path !== "string" || !path.startsWith("/v2/")) return Response.json({ ok: false, erro: "path invalido" }, { status: 400 });
  const r = await fetch(`https://api.apify.com${path}`, { headers: { Authorization: `Bearer ${TOKEN}` } });
  const body = await r.text();
  return new Response(body, { status: r.status, headers: { "Content-Type": "application/json" } });
});
