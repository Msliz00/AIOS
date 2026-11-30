import "jsr:@supabase/functions-js/edge-runtime.d.ts";

// Lê as últimas mensagens recebidas pelo bot e extrai os emojis Premium (custom_emoji_id).
const TOKEN = Deno.env.get("TELEGRAM_BOT_TOKEN") ?? "";
const API = `https://api.telegram.org/bot${TOKEN}`;

Deno.serve(async () => {
  const up = await (await fetch(`${API}/getUpdates`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ allowed_updates: ["message", "channel_post"] }),
  })).json();
  const emojis: Record<string, { emoji: string; id: string; contexto: string }> = {};
  for (const u of up.result ?? []) {
    const m = u.message ?? u.channel_post;
    if (!m) continue;
    const txt: string = m.text ?? m.caption ?? "";
    const ents = m.entities ?? m.caption_entities ?? [];
    for (const e of ents) {
      if (e.type !== "custom_emoji") continue;
      const emoji = txt.slice(e.offset, e.offset + e.length);
      const linha = txt.slice(0, e.offset).split("\n").length;
      const contexto = (txt.split("\n")[linha - 1] ?? "").slice(0, 40);
      emojis[e.custom_emoji_id] = { emoji, id: e.custom_emoji_id, contexto };
    }
  }
  const me = await (await fetch(`${API}/getMe`)).json();
  return Response.json({ ok: true, bot: me.result?.username, updates: (up.result ?? []).length, emojis: Object.values(emojis) });
});
