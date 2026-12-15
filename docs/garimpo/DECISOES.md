# Garimpo — Registro de Decisões e Continuidade

> Fonte de verdade da parte pensante. Atualizar ao fim de cada sessão.
> Código do painel: `Msliz00/sem-pino` (`docs/painel-central-experts.html`). Contexto de origem: `HANDOFF-garimpo.md`.

## Fase atual: 1 — Modelo de negócio (em andamento)

| Fase | Entrega | Status |
|---|---|---|
| 1. Modelo de negócio | Receita, grupos, dicionário de métricas, nome | 🟡 em andamento |
| 2. Arquitetura de dados | Supabase: tabelas + RLS | ⏳ bloqueada pela 1 |
| 3. Ingestão | Planilha (piloto) → bot + link com split | ⏳ |
| 4. Painel com dados reais + login | Trocar `painel-dados.js`, Supabase Auth | ⏳ |
| 5. Telegram + Criativos | Evolução das páginas | ⏳ |

## Decisões tomadas

| # | Data | Decisão | Implicação |
|---|---|---|---|
| D1 | 2026-10-13 | **Operação começa do zero** (nenhum grupo rodando). | Desenho parte de hipótese; piloto valida. Dados de exemplo seguem até o piloto. |
| D2 | 2026-10-13 | **Receita = comissão sobre venda + VIP futuro.** | Grupos **gratuitos** agora. VIP só quando houver volume (gatilho a definir). |
| D3 | 2026-10-13 | **Comissão capturada via link de pagamento com split** (Asaas/Mercado Pago) no destino final. | Comprador paga no link do Garimpo; split repassa ao vendedor; webhook registra a venda. Comissão real e autônoma. |
| D4 | 2026-10-13 | **Fonte de dados: planilha agora, bot depois.** | No piloto a comissão é **autodeclarada** (risco de subdeclaração, aceito). Migração para bot + split na Fase 3. |
| D5 | 2026-10-13 | **Projeto terá outro nome.** | "Garimpo" é provisório. Dono vai enviar linha de sugestões. Paleta atual segue até o nome sair. |
| D6 | 2026-11-27 | **Fonte de produtos: Mercado Livre** (por enquanto). | Agente coleta dados do ML a partir do link de afiliado. |
| D7 | 2026-11-27 | **Bot roda no Supabase** (Edge Function, 24/7). | Org está no plano **free** (2 projetos ativos já em uso) → precisa liberar vaga. |
| D8 | 2026-11-27 | **Pivô: operação passa a ser grupos de OFERTAS com link de afiliado** (ML). | **Substitui D2 e D3** (desapego/split). Receita = comissão de afiliado paga pela plataforma. |
| D9 | 2026-11-27 | **Supabase:** `experts-painel` e `fluxo-cortes` pausados; `sem-pino` reativado para o bot. | Projeto do bot = `sem-pino` (ref `mvgbcjstimlarzxvbctp`). |
| D10 | 2026-11-27 | **Execução etapa por etapa**, cada uma validada antes da próxima. | Ver roteiro abaixo. |
| D11 | 2026-11-30 | **Emojis Premium no template** via `<tg-emoji>` (8 IDs em `public.config.emojis_premium`), com fallback automático para emoji padrão. | **Teste 2026-11-30: falhou** — Telegram removeu os emojis Premium sem erro (bot sem username Fragment). |
| D12 | 2026-11-30 | **Opção A: comprar username no Fragment** para liberar emoji Premium. | 00BABY compra e vincula ao @Descontou_ai; Claude reenvia teste. |
| D13 | 2026-11-30 | **Coleta ML via API oficial com OAuth** (login único, refresh automático). | Teste: API sem token = 403 e página do ML bloqueia tráfego do Supabase ("suspicious-traffic") → scraping descartado (testado também com UA de Facebook/Telegram/WhatsApp: bloqueado). |
| D14 | 2026-11-30 | **Coleta ML via Apify** (actor `lergassy~mercado-livre-scraper`, modo product). App ML negado pelo DevCenter. | Token `APIFY_TOKEN` validado (conta bekas00). ~US$ 0,0025/produto; ~17–50 s por coleta. |
| D15 | 2026-11-30 | **Preço PIX/cartão vem do próprio ML**: 💰 = preço à vista; 💳 = total parcelado (ex.: 10x 189,90 = 1.899). | Pendência do preço PIX resolvida pelo dado, sem regra manual. |
| D16 | 2026-11-30 | **Aprovação pelas duas vias**: botões ✅/❌ no Telegram privado **e** fila no painel web. | Ordem: Telegram primeiro (E5a), painel depois (E5b). |
| D17 | 2026-11-30 | **Título resumido em 1 linha** (até 40 caracteres, corta na 1ª vírgula/traço e na palavra). Original guardado em `titulo_original`. | Ex.: "Kérastase Nutritive Masquintense Máscara". |
| D18 | 2026-12-14 | **Formato único para a página do grupo nas redes: carrossel "Achados do dia" + "Comenta GRUPO"** (capa-gancho, 1 produto por slide com preço PIX e % OFF, slide final de CTA; link do grupo enviado no direct). | Benchmark 2026-12-14: pedido de comentário multiplica engajamento; redes servem de funil para o grupo. |

## Roteiro do bot (etapa por etapa)
| # | Etapa | Dono | Status |
|---|---|---|---|
| E1 | Coletar informações (token, grupos, ML) | 00BABY | ✅ bot @Descontou_ai; canais: VIP=principal (A) `-1004305058602`, POVO=A/B (B) `-1004290360551` |
| E2 | Banco: tabelas `grupos`, `ofertas`, `envios`, `cliques` + função `tg-sync` | Claude | ✅ 2026-11-30 |
| E3 | Bot envia 1 oferta de teste (A no VIP, B no POVO) | Claude | ✅ 2026-11-30 — aguardando validação visual do 00BABY |
| E4 | Agente coleta dados do ML a partir do link | Claude | ✅ 2026-11-30 — ponta a ponta com link de afiliado `meli.la/2etCNM5` (Kérastase) postado nos 2 canais |
| E5a | Aprovação por botões no Telegram privado → envio | Claude | ⏳ próximo |
| E5b | Fila de aprovação no painel web | Claude | ⏳ |
| E6 | A/B com botões + contagem de cliques | Claude | ⏳ |

## Diagnósticos registrados

- **Venda invisível:** em grupo Telegram/WhatsApp o operador não vê a transação → GMV/comissão só são confiáveis com split (D3).
- **Funil misturado:** o modelo herdado do iGaming junta oferta (vendedor/anúncio) e demanda (membro/venda). O dicionário de métricas deve separar os dois lados.
- **Fase de volume:** com grupos gratuitos e comissão autodeclarada, a métrica-norte do piloto é **volume** (membros, anúncios, vendas), não receita. O hero do painel deve refletir isso.

## Pesquisas
- `pesquisa/raio-x-canais.html` + `pesquisa/canais-ofertas-2026-12-14.json` — benchmark de 10 canais de ofertas no Telegram (2026-12-14). Achado: os 4 de maior alcance por post (3,5–5% da base) postam ≤3/h; o de 30 posts/h fica em 0,4%. Só 1 canal usa botões; nenhum tem botão de copiar cupom. Página: https://claude.ai/artifact/AM89jNC7UaMHny2dJFtfLP (privada).
- `pesquisa/redes-sociais-2026-12-14.json` — top posts Instagram (#achadinhosshopee, #promocao, perfis Pechinchou/Bench) e TikTok (#achadinhos etc.) via Apify (função `apify-run`, ~US$ 0,40). Achado: nas redes o engajamento vem de "Comenta PALAVRA" → link no direct/bio, sem preço no feed; redes são funil para grupo (Pechinchou: "o ouro é no WhatsApp"; Bench: "Comenta GRUPO"). TikTok: contas pequenas viralizam com vídeo curto de produto.
- Infra: `t.me` liberado na rede do ambiente da sessão para leitura das páginas públicas t.me/s/<canal>. Supabase `sem-pino` pausou de novo por inatividade (plano free, 7 dias) e travou em COMING_UP > 40 min na reativação.

- `carrossel/a` (formato A, "Achados do dia") e `carrossel/b` (formato B, "Encarte do dia": https://claude.ai/artifact/HH7nh6qw6RcnnSuqrQVHZS) — exemplos do formato D18 com 4 ofertas reais do ML (14/12): `carrossel-template.html` (6 slides 1080×1350, fotos entram em base64) + PNGs. Página: https://claude.ai/artifact/LKDt6iXXAFA15YYqym454p. Infra: `http2.mlstatic.com` liberado na rede do ambiente; funções `ml-imagem` e `apify-run` (mode deals).

- `video/` v4 + versão B (14/12): `reels-achados-do-dia-v4.mp4` (64,6 s, produtos atuais) e `reels-versao-b-produtos-em-uso.mp4` (67,3 s: ring light −62%, mini projetor −50%, air fryer Elgin −33%, escova Britânia −26%, todos com animação "em uso"). Ambos com roteiro informal e nova cena "É assim que chega no grupo" (mockup do Telegram no formato real do `tg-enviar-oferta`). Template único `template-v4.html` + `scripts/` (build/voz/audio4/render). Nova função `ml-fotos` (galeria de anúncios): a API e a página do ML responderam bloqueio anti-bot, então a versão B usa a foto principal + efeitos. Voz: Kokoro pf_dora (offline), ainda robótica; chave do ElevenLabs recusada nesta sessão.
- `ugc/` (14/12): versão B no formato UGC (referência: Reel @nosenossoape504, 1,19 mi views, usado só como referência de formato, sem reaproveitar o vídeo por direito autoral). `ROTEIRO-versao-b.md`: falas e planos dos 4 produtos (ring light, projetor, air fryer, escova). Template de edição automático: `montar.py gravacao.mp4 edicao/<produto>.json saida.mp4` (legendas alinhadas pelas pausas da fala, gancho, preço, enquete VALE/NÃO VALE, Comenta GRUPO, trilha original com ducking, encerramento "É assim que chega no grupo"). `demo-ring-light-SIMULACAO.mp4` mostra o resultado com filmagem simulada. Encerramento UGC sem menção ao sorteio (pedido do 00BABY): a frase do R$ 1.000 só aparece quando o vídeo tem a cena do sorteio.
- `video/reels-versao-b-tecnica.mp4` (14/12, 60,3 s): 00BABY reprovou a demo UGC ("tudo") e pediu a versão B **técnica, na linha da versão A**. Produtos no pódio recortados por IA (rembg isnet, modelo via GitHub), selo ★ nota + vendidos, 3 cards de ficha técnica, contagem de preço, cena do grupo, **sem sorteio**. Ring light 26 cm/2,1 m (−62%), **Projetor HY320** 390 ANSI/Wi-Fi 6/até 200" (−40%, troca do mini projetor: foto era montagem, recorte inviável), Air fryer Elgin 4,2 L/1400 W (−33%), Escova Britânia 1300 W/4 em 1/bivolt (−26%). Dados em `video/versao-b-tecnica/`; render: `build.py ... '["hook","intro","p","gp","cta"]'`.
- `video/reels-versao-b-tecnica-v2.mp4` (15/12): feedback em áudio do 00BABY ("deixa um pouquinho mais ilustrado: o projetor como fica na parede, o ring light a intensidade da luz, a escova alguém escovando o cabelo"). Cada cena de produto ganhou ilustração de funcionamento (`ilu` em `prods.json`): ring light em estúdio escuro com medidor de intensidade 25→60→100% e tons quente/neutra/fria; projetor projetando paisagem na parede com a tela crescendo até 200"; air fryer com vapor e timer; escova passando num cabelo ilustrado (armado → liso, selo ANTES/DEPOIS). Transcrição dos áudios: Whisper small via sherpa-onnx (modelo pelo GitHub).
- `video/reels-versao-b-dark-tech.mp4` (15/12, 60,9 s) — **template-v5.html**: 00BABY pediu novo hook e novo design. Escolhas dele: hook **notificação de celular** (lock screen 21:46, 4 notificações do DESCONTOU, AÍ? chegando com vibração e som, "Chegou no grupo" / "e você nem sabia 😱") e design **dark tech** (fundo grafite com grade, neon lima #d4ff00, Barlow Condensed + JetBrains Mono, pódio com anel neon, selo de desconto em losango, preço em caixa neon, cards técnicos com borda lima). Mantidas as ilustrações de funcionamento e a cena do grupo; sem sorteio. Dados em `video/v5-dark-tech/`, áudio `scripts/audio5.py`.
- `video/reels-versao-b-editorial.mp4` (15/12, 67,3 s) — **template-v6-editorial.html**: 00BABY pediu troca completa de design (fontes, posições, cenas) e escolheu **editorial revista**. Playfair Display + Inter, papel off-white #f3efe6, preto e vermelho #c8102e. Cenas novas: capa de revista (masthead, chamadas, selo "e você nem sabia", código de barras) → índice "Nesta edição" → 4 páginas numeradas 01–04 (foto sangrando na metade de cima com ilustração de funcionamento, texto alinhado à esquerda embaixo, ficha técnica em tabela, selo redondo de desconto) com virada de página → "A conta" (tabela De/Por + economia total) → recorte do post do grupo com fita adesiva + passos 1–3 → contracapa preta "Comenta GRUPO.". Sem sorteio. Dados em `video/v6-editorial/`, áudio `scripts/audio6.py` (lo-fi + som de virada de página).
- `video/reels-versao-b-pop.mp4` (15/12, 62,2 s) — **template-v7-pop.html**. Ajustes de 00BABY: (1) design novo de novo, agora **pop neo-brutalista** (Archivo Black + Space Grotesk, amarelo #ffe600 / rosa #ff4fa3 / azul #3d5afe, bordas pretas grossas e sombras duras); (2) **5 blocos**: B1 gancho "Produtos baratos que ninguém te contou… mas a gente vai" → B2 vitrine com 3 produtos + card "?" surpresa → B3 projetor, air fryer e escova (1/3 a 3/3) → B4 começa a revelar o 4º, **"PERA!"** interrompe (para a música) e entra o CTA: link da bio → grupo → **concurso cultural** → B5 revelação da surpresa (ring light −62%) e CTA das redes do grupo (Telegram, Instagram, TikTok, link na bio); (3) **fotos realistas dos produtos em uso** no lugar das animações. O Gamma estava sem créditos (plano free, 0 restantes), então as fotos foram geradas localmente com **RealVisXL V5 Lightning** (licença openrail++, uso comercial ok), 6 passos, CFG 1, cerca de 2,3 min/foto em CPU (`scripts/gen.py`, prompts em `video/v7-pop/prompts-*.json`). Projetor 2 e escova 1 são recortes ampliados das fotos boas: as versões geradas saíram ruins ou inadequadas. A colagem do recorte do produto real dentro da cena foi testada e **descartada** (cara de recorte); no lugar dela, o card mostra uma miniatura "PRODUTO DO ANÚNCIO" com a foto real. Sorteio trocado por **concurso cultural** (decisão de 00BABY: sorteio exige autorização SPA/MF). Rede liberada no ambiente: huggingface.co, us.aws.cdn.hf.co, cas-bridge.xethub.hf.co (download com `HF_HUB_DISABLE_XET=1`).
  - **Revisão 15/12 (63,1 s)**, a pedido de 00BABY: (1) fotos refeitas por má qualidade — 8 passos e cenas mais simples (`v7-pop/prompts-lote3.json`); trocadas air fryer, escova, ring light e a 2ª do projetor; (2) gancho ganhou "+1 produto surpresa, fica até o final" (texto e narração); (3) CTA do bloco 4 sem "concurso cultural": agora "Entra no link da bio ou comenta GRUPO → entra no grupo → veja a recompensa na mensagem fixada".
  - **Revisão 2 (15/12)**: 00BABY apontou duas fotos com defeito. Trocadas a 1ª da air fryer (tinha dois cestos; agora um cesto só) e a 1ª da ring light (era um disco branco cortado; agora o anel aparece inteiro em volta da pessoa). Prompts em `v7-pop/prompts-lote5.json`.
- `video/reels-versao-b-comercial.mp4` (15/12, 63,1 s) — **template-v8-comercial.html**. Pedido de 00BABY sobre o v7: mais comercial, menos emoji animado e mais motion/3D, mais preto e amarelo, pop-ups em posição mais estratégica. Feito: paleta só **preto + amarelo #ffd400** (saíram rosa e azul), faixas de promoção; **zero emojis** (ícones das redes em SVG, cubo 3D com "?" para a surpresa); **3D**: troca de cena em painel girando, texto do gancho extrudado, vitrine em coverflow, cards entrando em perspectiva, miniatura do produto girando, selo de desconto girando, fotos com leve inclinação 3D; **pop-ups**: tudo agrupado no card do produto (aba "Achado 01/03", miniatura do anúncio, selo de desconto ao lado do preço), deixando a foto limpa, e todo o conteúdo dentro da zona segura do Reels (nada sob a legenda nem sob os botões da direita). Mesmos blocos, narração, fotos e dados do v7 (`video/v7-pop/`).

## Specs
- `SPEC-bot-ofertas.md` — bot de envio de ofertas (rascunho)

## Pendências

| Pendência | Dono | Próximo passo |
|---|---|---|
| Nome do projeto | 00BABY | Enviar linha de sugestões de nome |
| Gatilho do VIP (qual volume libera a cobrança) | Parte pensante → 00BABY valida | Propor após dicionário de métricas |
| % de comissão | Parte pensante → 00BABY valida | Propor faixa com benchmark |
| Grupos/categorias do piloto | 00BABY | Definir 1º grupo piloto |
| Dicionário de métricas (oferta × demanda) | Parte pensante | Rascunhar após nome |
| Origem dos cupons (por oferta, cupom padrão fixo, ou ambos) | 00BABY | Decidir |
| Comprar username no Fragment e vincular ao bot (confirmado 2026-11-30: Fragment é o caminho dos emojis) | 00BABY | Executando: carteira TON → fragment.com → vincular ao @Descontou_ai |
| Aplicar lições do benchmark ao template (rodapé WhatsApp/urgência, ~1 post/h com curadoria) | Parte pensante → 00BABY valida | Propor template v2 após Fragment |
| Escolher visual do carrossel: A (achados), B (encarte) ou C (claro + sorteio, https://claude.ai/artifact/3RW4wUwakE1K8rjQWAm6Di) ou C-3D (pasta `carrossel/c-3d`, https://claude.ai/artifact/QUCKZdVq2XxYpnoNTNTdDR — recomendado) | 00BABY | Escolher |
| Sorteio R$ 1.000 (estar no grupo + convidar 1 amigo): exige autorização SPA/MF (Lei 5.768/71) ou formato alternativo | 00BABY | Decidir caminho legal antes de publicar o slide 6 |
| Rastreio de convites (link de convite pessoal por membro via bot do Telegram) | Parte pensante | Especificar após decisão do sorteio |
| Automação "Comenta GRUPO" → direct com link do grupo (D18) | Parte pensante → 00BABY valida | Propor ferramenta (ex.: ManyChat) e custo |
| Voz natural na narração dos Reels (TTS offline segue robótico) | 00BABY | Escolher: gravar a própria voz (recomendado: mais engajamento, R$ 0) ou ElevenLabs Starter (US$ 5/mês; o grátis não permite uso comercial) |
| Aprovar o v8 comercial preto e amarelo (`video/reels-versao-b-comercial.mp4`) como modelo oficial | 00BABY | Assistir e aprovar ou pedir ajustes |
| Recompensa na mensagem fixada do grupo: o vídeo promete, então a mensagem precisa existir antes de postar (se for sorteio, segue valendo a exigência de autorização SPA/MF) | 00BABY | Definir a recompensa; Claude redige a mensagem fixada |
| Redes do grupo citadas no CTA final (Telegram, Instagram, TikTok): confirmar quais existem e os @ | 00BABY | Passar os @ para entrar no card final |
| Formato UGC (`ugc/`): reprovado na demo, fica arquivado | 00BABY | Reabrir só se quiser testar com gravação real |
| Fotos/vídeos reais "em uso" dos produtos | Parte pensante | ML bloqueia scraping de galeria: avaliar vídeos dos clipes do ML/TikTok ou gravação própria (UGC) |
| Supabase pausando por inatividade (free) | 00BABY | Decidir: manter ping diário (cron) ou upgrade Pro quando o bot rodar 24/7 |
| Adicionar repo `sem-pino` à sessão | Parte pensante | Na hora do build (Fase 2+) |
