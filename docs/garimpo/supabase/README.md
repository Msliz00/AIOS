# Supabase — projeto `sem-pino` (ref mvgbcjstimlarzxvbctp)
- `migrations/` — schema do bot de ofertas (grupos, ofertas, envios, cliques). RLS on, sem policies (só service_role).
- `functions/tg-sync` — valida o token (getMe) e cadastra os grupos onde o bot está (getUpdates → getChatMember → upsert `grupos`).
- Secret obrigatório: `TELEGRAM_BOT_TOKEN` (Edge Functions → Secrets). Nunca no repo.
