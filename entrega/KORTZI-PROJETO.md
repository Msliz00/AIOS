# KORTZI · Documento do projeto

Atualizado em 05/12/2026. Documento de continuidade: ler antes de qualquer sessão nova.

---

## 1. A empresa

| Item | Valor |
|---|---|
| Nome | KORTZI |
| Site | https://kortzi.com.br |
| App | https://app.kortzi.com.br |
| Repositório do site/app | `ohuguera/kortzi` (GitHub, privado; pastas `app/`, `planos/`) |
| O que faz | Corta, edita e entrega vídeos verticais prontos pra postar, com IA, a partir de link (live, podcast, YouTube) ou arquivo |
| Objetivo | Automatizar criação, postagem e gestão de conteúdo, cobrando por tempo/unidade (centavos) |
| Meta de sucesso | Pipeline rodando sozinho, zero intervenção manual |

**Papéis**

| Pessoa | Papel |
|---|---|
| 00BABY | Co-founder · CFO · CMO |
| Sócio | Co-founder · dono do repositório e do deploy do site/app |
| Claude | Executa HTML, análises, calculadoras e documentos; não altera o site direto |

**Regras de trabalho**
- Claude nunca altera o site direto: sempre entrega HTML no chat.
- Toda entrega vem em duas versões: **computador** e **celular**. Prioridade: computador primeiro.
- Entregas em arquivo, com opção de baixar e enviar (Google Drive).
- Nenhuma decisão de escala ou arquitetura sem aprovação do 00BABY.

---

## 2. Produto (como está no site hoje)

**Ferramentas:** Cortes com IA, Editor com IA (edita por prompt), Reembalar, Gerador de capa, Treine sua IA, Postagem e agenda, KORTZI Ao Vivo (beta: Twitch; Kick marca momentos; Google Meet gravado).

**Entradas aceitas:** Twitch, YouTube, Kick, Google Drive, Google Meet, arquivo até 10 GB.

**Planos atuais** (1 crédito = 1 minuto de vídeo, qualquer ferramenta)

| Plano | Preço/mês | Minutos | R$/minuto | Sobra vale | Cortes guardados | Postagem | Fila | Ao Vivo |
|---|---|---|---|---|---|---|---|---|
| Grátis | R$ 0 | 60 | — | — | — | — | — | — |
| Pro | R$ 49 | 300 | R$ 0,16 | 60 dias | 30 dias | não | normal | não |
| Plus | R$ 99 | 1.200 | R$ 0,08 | 60 dias | 60 dias | sim | na frente | não |
| Ultra | R$ 199 | 3.000 | R$ 0,07 | 90 dias | 90 dias | sim | na frente de todos | sim |

- Minutos avulsos à venda no painel. Sem fidelidade. Pix ou cartão.
- Pré-venda: quem assina até 18/12 trava o preço por 12 meses.

**Indique e ganhe atual:** indicado ganha +60 min (além dos 60 grátis); quem indicou ganha 30% dos créditos do plano do indicado, todo mês, por 12 meses.

---

## 3. Decisões registradas

| # | Decisão | Data | Status |
|---|---|---|---|
| D1 | Topo da home: título → quiz "Qual vídeo é feito por IA?" → campo de link + "Editar com prompt" | 04/12 | Aprovada |
| D2 | Removidos do topo: subtítulo, "60 min grátis · sem cartão · Pix", selos de origem | 04/12 | Aprovada |
| D3 | Quiz: resposta certa é sempre **os dois são IA (KORTZI)** | 04/12 | Aprovada |
| D4 | Quiz com 4 respostas: A, B, "Os dois são IA", "Nenhum dos dois" | 04/12 | Aprovada |
| D5 | Resultado do quiz em pop-up com botão "Criar minha conta grátis" | 04/12 | Aprovada |
| D6 | Celular: quiz em carrossel de arrastar | 04/12 | Aguardando validação |
| D7 | **1 KORTZI COIN = 1 segundo de vídeo processado** | 04/12 | Aprovada |
| D8 | Cobrança por segundo, sem arredondar para o minuto | 04/12 | Aprovada |
| D9 | Ferramenta mais cara gasta mais coins por segundo (multiplicador = custo da ferramenta ÷ custo de Cortes) | 04/12 | Aprovada |
| D10 | Indique e ganhe paga em coins | 04/12 | Aprovada |

---

## 4. Missão 1 · Topo da home com quiz — CONCLUÍDA (aguardando subir)

**Mecânica**
- Dois vídeos verticais 9:16 (A e B), em loop, sem som, com botões de pausar e de som (ligar o som de um silencia o outro).
- Botão "Esse é IA" em cada vídeo + "Os dois são IA" e "Nenhum dos dois" abaixo.
- Qualquer resposta abre pop-up que revela que os dois são KORTZI:

| Resposta | Selo | Título |
|---|---|---|
| Os dois | Você acertou | Os dois foram feitos pela IA. |
| Nenhum | Te pegamos | Os dois foram feitos pela IA. |
| A | Quase | O B também é IA. Os dois são. |
| B | Quase | O A também é IA. Os dois são. |

- Pop-up: miniaturas dos dois vídeos marcadas "IA", botão "Criar minha conta grátis" → `app.kortzi.com.br/#cadastro`, "60 minutos grátis · sem cartão", fecha com X, Esc ou "Ver os vídeos de novo". Ao fechar, o campo de link pisca.
- Celular (até 640px): carrossel com um vídeo grande e o outro na borda; só o visível toca; mostra o B sozinho após 3s; após o pop-up, mostra o outro vídeo marcado como IA.
- Campo de link e "Editar com prompt" maiores; placeholder "Cole o link do seu vídeo".

**Métricas (Google Tag Manager, via `dataLayer`)**
- `quiz_ia` com `escolha`: `a`, `b`, `ambos`, `nenhum`
- `quiz_ia_cta`: clique em "Criar minha conta grátis"

**Entregas**

| O quê | Onde |
|---|---|
| Prévia navegável · computador | https://claude.ai/artifact/Y6BT1sfeR9knZy6gmN48KT (pública) |
| Prévia navegável · celular | https://claude.ai/artifact/BxUKvHcqaJ66EFqE2qxStG (privada) |
| Pacote pro sócio (index.html, diff, vídeos exemplo, LEIA-ME) | Drive: https://drive.google.com/file/d/1PLDyntQnB6cxehPhlPRvTKj1LGBD18un/view |
| Fonte | repo `msliz00/aios`, branch `claude/bold-knuth-4g9g8w`: `kortzi-index.html`, `entrega/kortzi-quiz/` |

**Vídeos reais do quiz:** 9:16, MP4 H.264, até ~15s, até ~3 MB cada, legenda queimada, os dois feitos pela KORTZI. Trocar também capa (`poster`) e miniaturas do pop-up (`.qMini`).

---

## 5. Missão 2 · Preços, dois planos e indique e ganhe — BLOQUEADA

**Tasks**
1. Ajustar minutos por plano para ter lucro, vendendo por minuto/segundo.
2. Enxugar para **dois planos**.
3. Desenhar o **indique e ganhe**.

**Bloqueio:** o arquivo de custo real (`claude.ai/artifact/DiWrPszmvbr2PKxAsxUgvv`) não abre para o Claude (criado em outra conta ou não compartilhado). O `planos.html` enviado é só a listagem da pasta `planos/` do GitHub; o conteúdo de `2026-12-02-kortzi-mais-didatica.md` não veio.

**Dados de custo necessários**
- Custo por minuto processado em cada ferramenta: Cortes, Editor, Reembalar, Ao Vivo
- Custos fixos mensais (servidor, ferramentas, outros)
- Taxa da Cakto (meio de pagamento) e imposto sobre a venda
- Nº de assinantes pagantes (atual e meta)
- % dos minutos do plano que o assinante realmente usa

**Modelo de cálculo (pronto)**
```
Receita líquida   = preço × (1 − taxa − imposto)
Sobra p/ processar = receita líquida × (1 − margem alvo) − (custos fixos ÷ assinantes)
Coins do plano    = sobra ÷ (custo por coin × % de uso)
Minutos do plano  = coins ÷ 60
Custo por coin    = custo/minuto de Cortes ÷ 60
```

**Proposta preliminar de dois planos** (preço e recursos; minutos dependem do custo real)

| Plano | Preço | Recursos |
|---|---|---|
| Start (entrada) | R$ 49 | Cortes, Editor, Reembalar · legendas e câmera no rosto · coins valem 60 dias |
| Pro (completo) | R$ 149 | Tudo do Start · postagem e agenda · fila na frente · KORTZI Ao Vivo · coins valem 90 dias |

Motivo: o plano do meio de hoje (Plus) dá 4x os minutos pelo dobro do preço; o R$/minuto cai pela metade do Pro para o Plus.

**Achado (independe do custo real):** o que mais aperta o plano de entrada é o custo fixo por assinante. No exemplo, R$ 3.000 ÷ 200 pagantes = R$ 15 por cabeça num plano de R$ 43,61 líquidos. Com 1.000 pagantes, vira R$ 3 e o Start dá quase 6x mais minutos com a mesma margem.

**Indique e ganhe:** teto recomendado = a indicação leva no máximo 30% do lucro do indicado no período. Calcular % e meses finais com o custo real.

**Entregas (com custos de EXEMPLO, não usar para decidir)**

| O quê | Onde |
|---|---|
| Calculadora de preços (campos editáveis) | Drive: https://drive.google.com/file/d/1f9VTh2uKpK2M1I5cw7NhhQ1DeM4MC26q/view · repo `entrega/kortzi-precos-missao2.html` |
| Apresentação (11 slides) | https://claude.ai/artifact/RRh4g44ppGfUmtybLKJBiJ |

---

## 6. Pendências

| # | O quê | Dono | Próximo passo |
|---|---|---|---|
| P1 | Custo real da operação | 00BABY | Copiar tudo do link de custos e colar no chat, ou print, ou compartilhar o link com o seu e-mail |
| P2 | Vídeos reais do quiz (2, 9:16) | 00BABY | Gravar/selecionar 2 cortes KORTZI e enviar ao sócio |
| P3 | Subir o quiz no site | Sócio | Aplicar o pacote `kortzi-quiz.zip` + vídeos reais; seguir checklist do LEIA-ME |
| P4 | Google Tag Manager no site | Sócio | Confirmar se está instalado; sem ele os eventos do quiz não são medidos |
| P5 | Validar mecânica do quiz no celular | 00BABY | Testar o link da prévia celular |
| P6 | Fechar os 2 planos (preço, minutos, recursos) | Claude → 00BABY | Calcular assim que P1 chegar; 00BABY aprova |
| P7 | Regras finais do indique e ganhe | Claude → 00BABY | Calcular com P1; 00BABY aprova |
| P8 | KORTZI COIN no app (saldo, débito por segundo, multiplicadores) | Sócio | Depois de P6 e P7 |
| P9 | Seção de planos e indique e ganhe no site | Claude | HTML (computador + celular) depois de P6 e P7 |
| P10 | Conferir o site no ar após o deploy do quiz | Claude | Quando o sócio avisar que subiu |

**Ordem:** P1 → P6 → P7 → P8 + P9. Em paralelo: P2 → P3 → P4 → P10.

---

## 7. Arquivos e links

| Item | Local |
|---|---|
| Este documento | repo `msliz00/aios` · `entrega/KORTZI-PROJETO.md` |
| Home com quiz (fonte) | `kortzi-index.html` |
| Pacote do quiz | `entrega/kortzi-quiz/` e `entrega/kortzi-quiz.zip` |
| Calculadora de preços | `entrega/kortzi-precos-missao2.html` |
| Prévia computador | https://claude.ai/artifact/Y6BT1sfeR9knZy6gmN48KT |
| Prévia celular | https://claude.ai/artifact/BxUKvHcqaJ66EFqE2qxStG |
| Apresentação Missão 2 | https://claude.ai/artifact/RRh4g44ppGfUmtybLKJBiJ |
| Custo real (inacessível ao Claude) | https://claude.ai/artifact/DiWrPszmvbr2PKxAsxUgvv |

Branch de trabalho: `claude/bold-knuth-4g9g8w`.
