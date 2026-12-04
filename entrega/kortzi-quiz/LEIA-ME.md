# KORTZI · Quiz "Qual vídeo é feito por IA?" no topo da home

Entrega para subir no site (repo `ohuguera/kortzi`, home em kortzi.com.br).

## O que tem neste pacote

| Arquivo | O que é |
|---|---|
| `index.html` | Home completa já com a alteração. Feita a partir do kortzi.com.br no ar em 04/12/2026 (conferido: idêntico ao que está publicado). |
| `vid/quiz-a.mp4` / `vid/quiz-b.mp4` | Vídeos do quiz. **São de exemplo** (imagem animada). Trocar pelos cortes reais antes de subir. |
| `alteracoes.diff` | Só o que mudou, linha a linha. Use se o `index.html` do repo tiver mudado depois de 04/12. |

## Como subir

1. Conferir se o `index.html` da home no repo ainda é o mesmo que está no ar.
   - **Igual:** substituir pelo `index.html` deste pacote.
   - **Mudou:** aplicar o `alteracoes.diff` (`git apply alteracoes.diff` ou na mão, são 4 blocos).
2. Criar a pasta `vid/` ao lado do `index.html` e colocar `quiz-a.mp4` e `quiz-b.mp4` (os reais).
3. Publicar e testar no computador e no celular (checklist abaixo).

## O que mudou na home (só o topo, seção `#topo`)

**Ordem nova do bloco 1:** título → quiz → campo de link + "Editar com prompt" → carrossel de demonstração (sem mudança).

**Removido do topo:**
- Subtítulo "Cole o link da live, do podcast…"
- Linha "60 minutos grátis · Sem cartão · Pix ou cartão"
- Selos Twitch / YouTube / Kick / Google Drive / Google Meet / Arquivo até 10 GB

**Adicionado:**
- Título "Qual vídeo é feito por IA?" e dois vídeos verticais (A e B), em loop, sem som, com botão de pausar e de som em cada um.
- Respostas: "Esse é IA" em cada vídeo + botões "Os dois são IA" e "Nenhum dos dois".
- Pop-up de resultado depois da resposta, sempre revelando que **os dois são da KORTZI**, com botão "Criar minha conta grátis" → `https://app.kortzi.com.br/#cadastro`.
- Campo de link e "Editar com prompt" maiores. Placeholder virou "Cole o link do seu vídeo".

**Celular (até 640px):** os vídeos viram carrossel de arrastar (um grande no centro, o outro aparecendo na borda). Só o vídeo visível toca. Depois de 3s o carrossel mostra o B sozinho uma vez. Ao fechar o pop-up, mostra o outro vídeo marcado como IA.

Tudo é HTML/CSS/JS puro dentro do `index.html`, sem biblioteca nova. Classes novas começam com `q` (`.quiz`, `.qOp`, `.qMod`…) para não colidir com o resto.

## Textos do pop-up (por resposta)

| Resposta | Selo | Título |
|---|---|---|
| Os dois são IA | Você acertou | Os dois foram feitos pela IA. |
| Nenhum dos dois | Te pegamos | Os dois foram feitos pela IA. |
| A | Quase | O B também é IA. Os dois são. |
| B | Quase | O A também é IA. Os dois são. |

Para editar: objeto `TX` no script "quiz do topo", no fim do `index.html`.

## Métricas (Google Tag Manager)

O quiz envia para o `dataLayer`:

- `quiz_ia` com `escolha`: `a`, `b`, `ambos` ou `nenhum` (cada resposta)
- `quiz_ia_cta` (clique em "Criar minha conta grátis" no pop-up)

Se o GTM ainda não está no site, nada quebra: os eventos ficam parados até ele ser instalado. Com ele, dá pra medir taxa de resposta, resposta mais comum e conversão do pop-up para cadastro.

## Vídeos reais: especificação

- Vertical 9:16 (ideal 1080×1920 ou 720×1280), MP4 H.264, até ~15 s, com legenda queimada.
- Peso: até ~3 MB cada (rodam no topo da página; pesado atrasa o carregamento no celular).
- Os dois **precisam ser cortes feitos pela KORTZI** (a resposta certa do quiz é "os dois").
- A imagem de capa (`poster`) hoje usa `img/corte-ela-1.jpg` e `img/corte-live.jpg`. Se trocar os vídeos, trocar também a capa e as miniaturas do pop-up (`.qMini` no `index.html`) para frames dos vídeos novos.

## Checklist de teste

Computador:
- [ ] Os dois vídeos tocam sozinhos, em loop, sem som
- [ ] Pausar e som funcionam (ligar o som de um silencia o outro)
- [ ] As 4 respostas abrem o pop-up com o texto certo
- [ ] "Criar minha conta grátis" abre o cadastro
- [ ] X, Esc e "Ver os vídeos de novo" fecham o pop-up e o campo de link pisca

Celular:
- [ ] Carrossel arrasta e só o vídeo da frente toca
- [ ] Carrossel mostra o B sozinho uma vez após ~3 s
- [ ] Pop-up cabe na tela e o botão funciona
- [ ] Ao fechar, o carrossel mostra o outro vídeo marcado como IA

## Prévia navegável

- Computador: https://claude.ai/artifact/Y6BT1sfeR9knZy6gmN48KT
- Celular: https://claude.ai/artifact/BxUKvHcqaJ66EFqE2qxStG
