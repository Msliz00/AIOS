import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Inicia (assíncrono) um actor do Apify da lista permitida. Resultado é lido depois via apify-probe:
//   GET /v2/actor-runs/<runId>  e  /v2/datasets/<datasetId>/items
// Body: { actor: "apify~instagram-scraper", input: {...}, maxUsd?: 0.5 }  Header: x-envio-secret
const TOKEN = Deno.env.get("APIFY_TOKEN") ?? "";
const PERMITIDOS = new Set([
  "apify~instagram-scraper",
  "apify~instagram-hashtag-scraper",
  "clockworks~tiktok-scraper",
  "lergassy~mercado-livre-scraper",
]);
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  if (!TOKEN) return Response.json({ ok: false, erro: "APIFY_TOKEN ausente" }, { status: 500 });
  const { actor, input, maxUsd } = await req.json();
  if (!PERMITIDOS.has(actor)) return Response.json({ ok: false, erro: "actor nao permitido" }, { status: 400 });
  const teto = Math.min(Number(maxUsd) || 0.5, 2);
  const r = await fetch(`https://api.apify.com/v2/acts/${actor}/runs?maxTotalChargeUsd=${teto}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify(input ?? {}),
  });
  const j = await r.json();
  const d = j?.data;
  return Response.json({ ok: r.ok, status: r.status, runId: d?.id, datasetId: d?.defaultDatasetId, erro: j?.error });
});
