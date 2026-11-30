import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2.45.4";

// Envia uma oferta aprovada para os canais de destino.
// Canal com papel 'ab_teste' recebe a variante B (botões); os demais, a variante A (link/cupom no texto).
// Body: { oferta_id, imagem_base64? }  Header: x-envio-secret (public.config.envio_secret)

const TOKEN = Deno.env.get("TELEGRAM_BOT_TOKEN") ?? "";
const API = `https://api.telegram.org/bot${TOKEN}`;
const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const brl = (v: number) =>
  Number.isInteger(Number(v)) ? String(Number(v)) : Number(v).toFixed(2).replace(".", ",");

function legenda(o: any, variante: "A" | "B") {
  const linhas = [
    "🔥 <b>OFERTA IMPERDÍVEL</b> 🔥",
    "",
    `🛒 ${esc(o.titulo)}`,
  ];
  if (o.preco_pix != null) linhas.push(`💰 <s>R$ ${brl(o.preco_de)}</s> <b>POR R$ ${brl(o.preco_pix)}</b>`);
  if (o.preco_cartao != null) linhas.push(`💳 <s>R$ ${brl(o.preco_de)}</s> <b>POR R$ ${brl(o.preco_cartao)}</b>`);
  if (o.desconto_pct != null) linhas.push(`💎 <b>${o.desconto_pct}% DE DESCONTO</b>`);
  linhas.push("", "🎁 <b>PRODUTO ABAIXO</b> 🎁");
  if (variante === "A") {
    linhas.push("", `🔗 <a href="${esc(o.link_origem)}"><b>COMPRE AQUI</b></a>`);
    if (o.cupom) linhas.push(`🎟️ <code>${esc(o.cupom)}</code>`);
  }
  return linhas.join("\n");
}

function teclado(o: any) {
  const rows: unknown[] = [[{ text: "PRODUTO AQUI📌", url: o.link_origem }]];
  if (o.cupom) rows.push([{ text: "CUPOM AQUI🎟️", copy_text: { text: o.cupom } }]);
  return { inline_keyboard: rows };
}

Deno.serve(async (req) => {
  const { data: cfg } = await db.from("config").select("valor").eq("chave", "envio_secret").single();
  if (!cfg || req.headers.get("x-envio-secret") !== cfg.valor) {
    return Response.json({ ok: false, erro: "nao autorizado" }, { status: 401 });
  }
  if (!TOKEN) return Response.json({ ok: false, erro: "TELEGRAM_BOT_TOKEN ausente" }, { status: 500 });

  const { oferta_id, imagem_base64 } = await req.json();
  const { data: o, error } = await db.from("ofertas").select("*").eq("id", oferta_id).single();
  if (error || !o) return Response.json({ ok: false, erro: "oferta nao encontrada" }, { status: 404 });
  if (!["aprovada", "erro"].includes(o.status)) {
    return Response.json({ ok: false, erro: `status ${o.status} nao permite envio` }, { status: 409 });
  }

  // Imagem enviada junto: sobe para o Storage e grava a URL pública
  if (imagem_base64) {
    const bytes = Uint8Array.from(atob(imagem_base64), (c) => c.charCodeAt(0));
    const path = `${o.id}.jpg`;
    const up = await db.storage.from("ofertas").upload(path, bytes, { contentType: "image/jpeg", upsert: true });
    if (up.error) return Response.json({ ok: false, erro: up.error.message }, { status: 500 });
    o.imagem_url = db.storage.from("ofertas").getPublicUrl(path).data.publicUrl;
    await db.from("ofertas").update({ imagem_url: o.imagem_url }).eq("id", o.id);
  }

  const { data: grupos } = await db.from("grupos").select("*").in("id", o.grupos_destino).eq("ativo", true);
  const resultados = [];
  for (const g of grupos ?? []) {
    const variante = g.papel === "ab_teste" ? "B" : "A";
    const body: Record<string, unknown> = {
      chat_id: g.id,
      caption: legenda(o, variante),
      parse_mode: "HTML",
    };
    if (variante === "B") body.reply_markup = teclado(o);
    const metodo = o.imagem_url ? "sendPhoto" : "sendMessage";
    if (o.imagem_url) body.photo = o.imagem_url;
    else { body.text = body.caption; delete body.caption; body.link_preview_options = { is_disabled: true }; }

    const r = await (await fetch(`${API}/${metodo}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    })).json();

    await db.from("envios").insert({
      oferta_id: o.id, grupo_id: g.id, variante,
      telegram_message_id: r.result?.message_id ?? null, ok: r.ok, erro: r.ok ? null : r.description,
    });
    resultados.push({ grupo: g.titulo, variante, ok: r.ok, erro: r.description ?? null, message_id: r.result?.message_id });
  }

  const tudoOk = resultados.length > 0 && resultados.every((x) => x.ok);
  await db.from("ofertas").update({ status: tudoOk ? "enviada" : "erro" }).eq("id", o.id);
  return Response.json({ ok: tudoOk, resultados });
});
