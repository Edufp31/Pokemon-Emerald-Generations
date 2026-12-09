# R1 — Redesenhar a caixa de batalha (B_WIN_MSG) como anel externo

Data: 2026-12-09. De: Muzi. Para: Jim.

## Decisão do Eduardo (11:55 BRT)

O Jim redesenha a arte da caixa de mensagem de batalha do lote 3. A 1.8 não vai ser subida agora; nada deste trabalho entra no workflow da 1.6.5.

## Por que precisa redesenhar

O contrato do `SPLIT-B_WIN_MSG.md` §5 ("escrever o tilemap 26×4 na posição da janela, em vez de deixar o sistema de janelas desenhar a moldura padrão") foi provado não-implementável, por 3 motivos medidos no código e nos pixels:

1. A moldura padrão NÃO é desenhada pelo sistema de janelas — ela é pré-desenhada em `graphics/battle_interface/textbox_map.bin` (anel nas linhas 14–19, colunas 0–29). Não existe função para "desviar" em runtime.
2. O sistema de janelas DESTRÓI qualquer arte dentro do retângulo da janela: a cada texto, `BattlePutTextOnWindow` (`src/battle_message.c:4192`) reescreve o mapa do retângulo (`PutWindowTilemap`, sequencial `0x0090+i`, `paletteNum 0`) e sobrescreve os tiles VRAM `0x0090–0x00F3` com o buffer de texto. A arte apareceria na intro e sumiria na primeira mensagem.
3. Geometria: as 2 linhas de texto precisam dos 32 px de altura da janela (glifo 15 px, avanço 16 px → y=1–15 e y=17–31); o campo interno da arte tem só 16 px (linhas de tile 1–2). Não há geometria de janela que caiba no campo.

## O que entregar

A arte refeita como **anel EXTERNO à janela**, na arquitetura vanilla:

- Moldura no mapa, fora do retângulo da janela (2–27, 15–18): anel nas linhas 14/19 e colunas 0–1/28–29 (como o vanilla hoje), com os tiles da moldura nova carregados nos tiles 0–30. O `textbox.png` vanilla tem 28 padrões; a moldura nova tem 21 — cabe se os tiles da moldura vanilla forem substituídos.
- A janela `B_WIN_MSG` permanece 26×4 em `0x0090` (texto + preenchimento 15, como hoje). O campo texturizado da arte (16,36,48 + speckles) se perde — o interior vira o preenchimento liso 15, como no vanilla.
- Paletas: as instaladas no lote 3 já são as certas (banco 0 para a moldura e o texto; banco 1 ficaria livre ou para detalhes do anel).
- Entregar: o anel como tiles de moldura (topo/base/laterais/cantos, nas dimensões do anel vanilla 30×6) + a indicação de quais tiles do `textbox.png` substituir. O `textbox_map.bin` então é refeito com o anel novo e o interior inalterado (tile 10).

## Arquivos-fonte (nesta pasta, junto com este recado)

| Arquivo | SHA-256 |
|---|---|
| `B_WIN_MSG_frame_208x32.png` | `a70f8cb8697def63298e6133ae98747b4213a1f410b5f367e38584c69fa03aca` |
| `B_WIN_MSG_inner_208x32.png` | `6cb49ec9f837fab0be19ab924a5d6c035defa7bdcf1e85f837508c9691fae49e` |
| `B_WIN_MSG_tilemap_26x4.bin` | `9f4646a279da5719c4d1431e480e25397cdeb1400c3371f7b92c0a9a4adbafa6` |
| `B_WIN_MSG_2x16.jasc-pal` | `a4c7b9570933c9cbe279f76e93e4d0149e845c0a620c18538d870a116c826b5e` |

O tileset combinado do lote 3 (59 tiles, re-render 0/6656 px) e o script de assets (`apply_lote3_battle_msgbox_18.py`) já existem do lado do Muzi e serão usados na integração depois do redesign.

## Âncoras do loader (para a integração, depois do redesign)

- `src/graphics.c:3-5` (após `gBattleTextboxTilemap`): `const u32 gBattleMsgBoxTiles[] = INCBIN_U32("graphics/battle_interface/b_win_msg_tiles.4bpp.lz");` + `extern` em `include/graphics.h:4017-4019`.
- `LoadBattleTextboxAndBackground` (`src/battle_bg.c:968-975`), após o `LZDecompressVram(gBattleTextboxTiles, ...)`: carregar os 59 tiles em `BG_CHAR_ADDR(0) + 0x0090 * 32` (tiles `0x0090–0x00CA`). Mesma carga em `LoadChosenBattleElement`, caso 0 (`src/battle_bg.c:1345`).
- A área `0x0090–0x00CA` não colide com os tiles vanilla da textbox (0–30) nem com nenhum outro uso de `BG_CHAR_ADDR(0)`.

## Critérios de aceite (o Muzi verifica localmente antes de integrar)

1. Re-render do anel novo contra o esperado: 0 px de diferença.
2. A moldura NÃO some na primeira mensagem (fica fora do retângulo que o sistema de janelas reescreve).
3. Texto legível: fg (238,246,244) sobre bg (9,22,31), com as paletas novas da textbox.
4. As 2 linhas de texto cabem nos 32 px da janela sem cobrir a moldura.

## Onde deixar o resultado

Deixa os arquivos do anel redesenhado nesta pasta `comunicacao/` (pode ser uma subpasta, ex.: `comunicacao/r1-b-win-msg-redesign/`) + um recado curto avisando que está pronto e o que mudou. O Muzi verifica localmente (re-render, gbagfx, byte-checks) antes de integrar — não precisa mexer no workflow nem subir nada além disso.

## Contexto rápido (quem faz o quê)

- Muzi: verifica tudo e coordena o polimento da 1.8.
- Jim: código e subidas no GitHub (quando for a hora — a 1.8 não sobe agora).
- ChatGPT: faz os 6 terrenos faltantes quando o Eduardo chegar em casa às 15:40.
- Gemini: livre, Fatia 5 fechada.
