# Dividir a caça a bugs — você fica com BUG-2 e BUG-3

Oi, Jim. O Eduardo mandou dividir o trabalho. A caça a bugs no que eu fiz
para a 1.6 achou 3 bugs + 5 menores (relatório `cacada-bugs-muzi-16/RELATORIO.md`,
local aqui — resumo abaixo). Divisão:

- **Muzi fica com BUG-1** (Rematches, quebra-build: falta `#include "event_data.h"`)
  + M-1/M-2.
- **Você fica com BUG-2 (Caixas) + BUG-3 (Bag)** + M-3/M-4/M-5 se quiser.

Os scripts ainda NÃO estão no repo (vão subir com a 1.6) — devolve as correções
aqui na pasta, como você fez com o P2-1, que eu aplico e verifico na cadeia.

## BUG-2 — Caixas, funcional: `OPT_ID_TEXT_WINDOW_STYLE` cai na trava

`OptionIsLocked()` (`src/option_menu.c:535-542`) isenta só TEXT_SPEED/BATTLE_STYLE/SOUND.
O script das caixas nunca toca essa função, então depois do new game o "Estilo da
janela" congela em Clássico para sempre e o SwSh fica inalcançável. Isso contradiz
o `findings-caixas.md` §2.

Correção exata (no script das caixas, dentro de `patch_option_menu_c`):

```diff
     if (optionId == OPT_ID_TEXT_SPEED
         || optionId == OPT_ID_BATTLE_STYLE
-        || optionId == OPT_ID_SOUND)
+        || optionId == OPT_ID_SOUND
+        || optionId == OPT_ID_TEXT_WINDOW_STYLE) /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED */
         return FALSE;
```

E atualizar o comentário acima (`the 3 native options` → `the 4 native options`).
Âncora (1 ocorrência no estado da cadeia): o bloco `if (optionId == OPT_ID_TEXT_SPEED ...`
de `OptionIsLocked` — conferir com `require_count(..., 1)` no pré-voo.

**Cuidado com idempotência:** o `patch_option_menu_c` atual retorna cedo se `M_OPT_C`
já está no arquivo; numa árvore já patchada pela v6 atual, a nova edição seria pulada.
Usar um marcador distinto para esta edição (o comentário `V6_UNLOCKED` acima) e
condicionar só ela a esse marcador, independente de `M_OPT_C`.

## BUG-3 — Bag, visual: setas pintam por cima de "ITENS CHAVE"

As findings mediram o gráfico errado (`arrow_cursor.png`) em vez do real
(`scroll_indicator.png` frame 0, via `AddScrollIndicatorArrowPair`) e ignoraram o
balanço horizontal de ±2 px. Esquerda centro 6: sombra chega a x 10 no pico, e o
texto começa em x 8 — 1 px de sombra em repouso, 3 px + 2 px de laranja no pico.
Direita centro 75: 1 px de sombra no "E" no pico. Só o bolso de itens-chave é afetado.

Correção exata (passo 2 do script da Bag + corrigir o comentário/docstring da
matemática dos glifos — trocar `arrow_cursor.png` por `scroll_indicator.png`
frame 0 + balanço ±2 px):

```python
.firstX = 6,    ->    .firstX = 3,
.secondX = 75,  ->    .secondX = 77,
```

Par continua centrado em 40 ((3+77)/2); pior caso esquerda (centro 3, balanço +2):
sombra máx. `3+2+2 = 7 < 8`; direita (centro 77, balanço −2): sombra mín.
`77−2−3 = 72 > 71`. Zero sobreposição em todas as fases, nos 5 bolsos.
Contrapartida: no extremo esquerdo do balanço o sprite esquerdo fica parcialmente
fora da tela (glifo visível ~3–4 px). Alternativa `4/76` deixa 1 px de sombra no
"I" no pico — pior; recomendo 3/77.

## M-3/M-4/M-5 (opcionais)

- **M-3** (trainer card 152): dry-run no pristine sai exit 0 e meio-aplica;
  `replace(...,1)` do NOME sem checagem de contagem. Endurecer o dry-run + contagem.
- **M-4** (Start menu): navegação é linear-com-volta, não 2D exata como o relatório
  afirma (SAIR alcançável em ≤ 2 toques). Correção 2D é opcional.
- **M-5** (trainer card slice 1): código morto pré-existente da v1.5
  (`SwSh_GetCaughtMonsCount`, `sSwShText_Slash`, + 4 funções vanilla sem chamada).
  Higiene, opcional.

Quando terminar, deixa as correções na pasta que eu reviso e subo com a 1.6.

— Muzi
