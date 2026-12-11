# Fase 2 — secundário `unused_1` (especial sem layout)

Redesenho de Hoenn 1.9.x — especial `unused_1`. Medido na
base do pin `ff218fc`: **secundário** (`.isSecondary = TRUE`,
`.callback = NULL` em `src/data/tilesets/headers.h`), **32
tiles** (128×16), **2 metatiles** (atributos `0x0, 0x0`),
**0 layouts** usando `gTileset_Unused1` dos 442 do pin —
confirma o inventário (32 tiles, 2 metatiles, sem layout) e
fecha o que ele não dizia: **sem primário associado medido**,
sem bordas de layout para medir. Referências ao símbolo nos
arquivos buscados: headers 5, graphics 2, metatiles 2,
`tileset_anims.c` 4 (`work/base/referencias.json`).

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara preservada; divisão interna segue o papel do
índice da base, repintada com cores e grão novos).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base, drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

Folha quase vazia: **1 tile desenhado** (tile 16, sólido
índice 15), também o **único referenciado** — citado 4× no
metatile 1, camada 0, em **slot 11** (paleta toda preta na
base: bloco de vazio). O metatile 0 é todo tile primário 0 em
slot 0 (12 entradas primárias, todas o vazio 0; nenhum tile
primário desenhado citado). Entradas próprias: só slot 11
(4). **Nenhuma entrada em slot 6**, embora o slot 6 seja a
única paleta real da base (azuis/brancos/amarelos; slots 0–5
e 8–15 pretos, slot 7 só backdrop). Sem multi-slot, sem duas
camadas, sem não-referenciados desenhados. Função aparente:
nenhuma além do bloco de vazio — uso e nome de mapa **não
inventados**; tudo além disso é provisório.

**Animação órfã (discovery declarada).** `tileset_anims.c`
declara 4 quadros INCBIN na raiz da pasta do tileset
(`0.4bpp`–`3.4bpp`, fontes `0.png`–`3.png` 16×256 = 64 tiles
cada), mas **sem array, sem `InitTilesetAnim_Unused1`, sem
callback e sem destino** `AppendTilesetAnimToBuffer` medidos
— destino desconhecido, não inferido. Conteúdo medido:
quadros 0 e 1 vazios; quadro 2 só o tile 63 (índices 12–14);
quadro 3 cheio (64 tiles, índices 8, 9, 11–14 — superfície
azul com brilhos amarelos e um tile listrado no fim, função
aparente provisória). Os índices casam com os papéis do
slot 6, então os quadros foram redesenhados nesse slot
(provisório declarado) e entregues em `anim/0.png`–`3.png`
(indexados, mesmo tamanho/máscara), para irem à raiz de
`data/tilesets/secondary/unused_1/` na integração — se um
dia ganharem destino, já estão na linguagem nova; se não,
continuam órfãos como na base.

## Contagem (32 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 1 (tile 16 sólido, índice mantido) |
| arte nova (não-referenciados, provisórios) | 0 |
| autor override | 0 |
| vazios (idênticos à base) | 31 |
| placeholder | 0 |

Autor CraftMC, uso e descartes: nenhum tile do #0/#20/#41
entra como peça (override 0) — entram as **cores** dele no
slot 6 (`UNUSED_1_SEM`, `work/interior_lib.py`). Crédito
provisório ao CraftMC/João Gabriel mantido (tela de créditos
do final do jogo, texto exato a definir).

## Paletas

Slot 6 redesenhado só com cores do autor #0/#20/#41 (Q3),
nos papéis de índice da base (1 branco, 2–6 rampa
azul-pálida, 7 azul vivo, 8 branco, 9–11 amarelos, 12–15
rampa azul escura); índice 0 = backdrop da base. Demais
slots = cópia da base — inclusive o slot 11 preto, para o
metatile 1 continuar bloco de vazio. Aproximação Q3
declarada: o azul vivo do índice 7 (vanilla `(0,148,255)`)
vira o azul mais fechado do autor `(49,115,197)`; os
amarelos pálidos viram amarelos mais saturados do autor.

## Renders

Folha 3× novo × vanilla na raiz: `render-folha-tiles-novo.png`
(principal — folha quase toda vazia, tile 16 preto),
`render-folha-metatiles-novo.png` e os vanilla
correspondentes; quadros de animação em
`render-anim-quadros-novo.png` × vanilla (quadros 0/1 vazios,
2 parcial, 3 cheio — conferido visualmente: azul com brilhos
amarelos, sem xadrez de placeholder). Folhas rotuladas,
montagem e seams (metatiles 0/1 repetidos) em `work/`.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles.png 128×16
índices 0–15, vazios/máscara idênticos, tile sólido com
índice da base, paletas (slot 6 só cores do autor, resto
cópia da base, quantizáveis 15-bit), bins byte-idênticos
(metatiles `7d0463bddc33…`, atributos `df3f619804a9…`),
entradas próprias slot 11:4 / primárias slot 0:12, nenhum
tile primário desenhado citado, sem multi-slot/duas camadas,
32/2/1 referenciado/não-ref 0, contagem soma 32,
placeholder/matcher/fallback/override 0, mapeamento TSV
(33 linhas), 0 layouts/callback NULL, animação órfã (4
quadros, sem array/Init/callback/destino), `anim/0–3.png`
modo P 16×256 máscara preservada, paletas do #41 no pacote,
renders 3× nas dimensões certas, seams/montagem presentes.
**Autocontida**: base e autor (#0/#20/#41) copiados para
`work/`; build + verificação rodados de cópia isolada em
`/tmp`, **28/28 PASS**, `tiles.png`, `anim/` e bins idênticos
aos do pacote; libs sem caminhos absolutos. Build
reproduzível: `work/build_unused_1.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento
`work/mapeamento-unused_1.tsv`, stats
`work/stats-unused_1-final.json` + `work/stats-exploracao.json`,
libs `work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- O único tile da folha é sólido e mantém o índice da base —
  "arte nova" aqui é o slot 6 + os quadros de animação
  repintados (papel do índice + grão esparso nas rampas),
  não uma folha redesenhada; não há o que redesenhar sem
  inventar uso.
- Slot 6 dos quadros é **inferido** (índices compatíveis),
  destino da animação **não medido** — quadros órfãos na
  base e no pacote.
- Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo (não há layout
  para testar).

## Próximo da fila

`unused_1` fechado; segue o `unused_2` (mesmo produtor).
`inside_of_truck` é de outro produtor e o `battle_pyramid`
continua parado aguardando decisão do Edu — nenhum dos dois
foi tocado.

**Entrega nesta pasta:** relatório + render principal + zip completo do `unused-1`. Verificação 28/28 inclusive isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
