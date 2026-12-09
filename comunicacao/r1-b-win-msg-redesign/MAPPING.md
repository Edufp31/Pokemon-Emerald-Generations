# R1 — B_WIN_MSG como anel externo 30x6 — mapeamento

Fonte: `B_WIN_MSG_frame_208x32.png` (moldura 26x4 do lote 3). Anel 30x6 na arquitetura vanilla: topo/base nas linhas 14/19, laterais nas colunas 0/29, janela B_WIN_MSG 26x4 intacta em (2-27, 15-18) com preenchimento tile 10.

## Slots novos no textbox.png (21 padroes; o resto do tileset vanilla intacto)

| slot | padrao | origem no frame 26x4 |
|---:|---|---|
| 3 | TL | linha 0, col 0 |
| 4 | top-start | linha 0, col 1 |
| 5 | top-edge | linha 0, col 2 |
| 6 | top-end | linha 0, col 24 |
| 7 | TR | linha 0, col 25 |
| 8 | left-A | linha 1, col 0 |
| 12 | right-A | linha 1, col 25 |
| 13 | BL | linha 3, col 0 |
| 14 | bottom-start | linha 3, col 1 |
| 15 | bottom-plain | linha 3, col 2 |
| 16 | bottom-end | linha 3, col 24 |
| 17 | BR | linha 3, col 25 |
| 33 | left-B | linha 2, col 0 |
| 34 | right-B | linha 2, col 25 |
| 35 | bottom-speck1 | linha 3, col 3 |
| 36 | bottom-speck2 | linha 3, col 7 |
| 37 | bottom-speck3 | linha 3, col 10 |
| 38 | bottom-speck4 | linha 3, col 11 |
| 39 | bottom-speck5 | linha 3, col 14 |
| 40 | bottom-speck6 | linha 3, col 18 |
| 41 | bottom-speck7 | linha 3, col 21 |

Slots preservados: 0 (branco idx 0), 9/10/11 (preenchimento solido idx 15), 1, 2, 18-32 (moldura de paleta 1 + acentos diagonais + tile 30). Slots 33-41 eram branco solido idx 0 no vanilla — nada neles e quebrado.

## Tilemap do anel 30x6 (indices; FILL = tile 10)

```
 3  4  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  5  6  7
 8 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12
33 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 34
 8 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 12
33 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 34
13 14 15 35 15 15 15 36 15 15 37 38 15 15 15 15 15 15 39 15 15 15 40 15 15 41 15 15 16 17
```

## Base 30 de largura

Meio original de 22 tiles (frame, linha 3, cols 2-23) + 4x `bottom-plain` (slot 15) inseridos no centro (apos o 11o tile do meio). Specks nas posicoes 1, 5, 8, 9, 16, 20, 23 do meio de 26 — ordem e espacamento em relacao aos cantos preservados, exceto o trecho liso central, 4 tiles mais longo.

## Laterais 4 de altura

Lado esquerdo alterna `left-A` / `left-B` (linhas 15-18); direito alterna `right-A` / `right-B`. A e B sao o mesmo desenho com speckles em posicoes diferentes (como os specks da base) — a alternancia reproduz a variacao do original ao longo da vertical.

## Arquivos

- `B_WIN_MSG_ring_30x6.png` — anel renderizado 240x48 (paleta banco 0).
- `B_WIN_MSG_ring_preview_2x.png` — mesmo anel em 2x com as 2 linhas de texto marcadas (y=9-23 e 25-39).
- `textbox_new.png` — tileset 128x128 com os 21 padroes nos slots da tabela + paleta banco 0.
- `ring_tilemap_30x6.bin` — tilemap do anel (30x6, u16 LE, 360 bytes).
- `textbox_map_new.bin` — `textbox_map.bin` vanilla com as linhas 14-19 (cols 0-29) substituidas pelo anel; todo o resto byte-identico.

