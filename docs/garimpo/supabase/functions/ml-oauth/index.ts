import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Conecta a conta do Mercado Livre (OAuth, uma vez só).
// 1) Abrir: /ml-oauth?start=<ml_oauth_state>  -> redireciona para o login do ML
// 2) ML volta em /ml-oauth?code=...&state=... -> troca o code por tokens e salva em public.config (ml_tokens)
// Secrets: ML_CLIENT_ID, ML_CLIENT_SECRET. Redirect URI cadastrada no app ML = URL desta função.

const CLIENT_ID = Deno.env.get("ML_CLIENT_ID") ?? "";
const CLIENT_SECRET = Deno.env.get("ML_CLIENT_SECRET") ?? "";
const REDIRECT = `${Deno.env.get("SUPABASE_URL")}/functions/v1/ml-oauth`;
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

const pagina = (titulo: string, msg: string, status = 200) =>
  new Response(
    `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
      `<body style="font-family:system-ui;background:#111;color:#eee;padding:32px;text-align:center">` +
      `<h1>${titulo}</h1><p>${msg}</p></body>`,
    { status, headers: { "Content-Type": "text/html; charset=utf-8" } },
  );

Deno.serve(async (req) => {
  if (!CLIENT_ID || !CLIENT_SECRET) return pagina("⚠️ Falta configurar", "ML_CLIENT_ID / ML_CLIENT_SECRET ausentes nos Secrets.", 500);

  const url = new URL(req.url);
  const { data: st } = await db.from("config").select("valor").eq("chave", "ml_oauth_state").single();
  const state = st?.valor;

  const start = url.searchParams.get("start");
  if (start) {
    if (start !== state) return pagina("⛔ Link inválido", "Peça um novo link.", 401);
    const auth = new URL("https://auth.mercadolivre.com.br/authorization");
    auth.searchParams.set("response_type", "code");
    auth.searchParams.set("client_id", CLIENT_ID);
    auth.searchParams.set("redirect_uri", REDIRECT);
    auth.searchParams.set("state", state);
    return Response.redirect(auth.toString(), 302);
  }

  const code = url.searchParams.get("code");
  if (!code || url.searchParams.get("state") !== state) return pagina("⛔ Requisição inválida", "", 400);

  const r = await fetch("https://api.mercadolibre.com/oauth/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", Accept: "application/json" },
    body: new URLSearchParams({
      grant_type: "authorization_code", client_id: CLIENT_ID, client_secret: CLIENT_SECRET,
      code, redirect_uri: REDIRECT,
    }),
  });
  const t = await r.json();
  if (!t.access_token) return pagina("❌ Falhou", `ML respondeu: ${t.message ?? t.error ?? r.status}`, 500);

  await db.from("config").upsert({
    chave: "ml_tokens",
    valor: JSON.stringify({
      access_token: t.access_token, refresh_token: t.refresh_token, user_id: t.user_id,
      expires_at: Date.now() + (t.expires_in ?? 21600) * 1000,
    }),
  });
  return pagina("✅ Mercado Livre conectado", "Pode fechar esta página e voltar para o chat.");
});
