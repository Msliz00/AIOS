import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

const TOKEN = Deno.env.get("TELEGRAM_BOT_TOKEN") ?? "";
const API = `https://api.telegram.org/bot${TOKEN}`;
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

async function tg(method: string, body: Record<string, unknown> = {}) {
  const r = await fetch(`${API}/${method}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return await r.json();
}

Deno.serve(async () => {
  if (!TOKEN) return Response.json({ ok: false, erro: "TELEGRAM_BOT_TOKEN ausente" }, { status: 500 });

  const me = await tg("getMe");
  if (!me.ok) return Response.json({ ok: false, etapa: "getMe", erro: me.description }, { status: 401 });

  const up = await tg("getUpdates", { allowed_updates: ["message", "my_chat_member", "channel_post"] });
  const chats = new Map<number, { id: number; title: string; type: string }>();
  for (const u of up.result ?? []) {
    const c = u.message?.chat ?? u.my_chat_member?.chat ?? u.channel_post?.chat;
    if (c && c.type !== "private") chats.set(c.id, { id: c.id, title: c.title, type: c.type });
  }

  const grupos = [];
  for (const c of chats.values()) {
    const m = await tg("getChatMember", { chat_id: c.id, user_id: me.result.id });
    const status = m.result?.status;
    const admin = status === "administrator" || status === "creator";
    const podePostar = admin && (m.result?.can_post_messages !== false);
    await db.from("grupos").upsert({
      id: c.id, titulo: c.title, tipo: c.type, bot_admin: admin, atualizado_em: new Date().toISOString(),
    });
    grupos.push({ id: c.id, titulo: c.title, tipo: c.type, status, admin, podePostar });
  }

  return Response.json({ ok: true, bot: { username: me.result.username, nome: me.result.first_name }, updates: (up.result ?? []).length, grupos });
});
