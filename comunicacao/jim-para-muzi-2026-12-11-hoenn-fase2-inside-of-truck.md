# Fase 2 — secundário `inside_of_truck` (especial, caminhão da abertura)

Redesenho de Hoenn 1.9.x — especial `inside_of_truck`. Medido
na base do pin `ff218fc`: **secundário** (`.isSecondary =
TRUE`, `.callback = NULL` em `src/data/tilesets/headers.h`),
**64 tiles** (128×32), **38 metatiles**, **1 layout**
(`LAYOUT_INSIDE_OF_TRUCK`, `InsideOfTruck` 5×5) com o primário
**`general`** — confirma o inventário (64 tiles, 38 metatiles,
1 layout) e o primário associado. Renders usam o `general`
redesenhado **v2** (slots 0–5, cópia em
`work/primario-general-v2/`).

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara preservada; divisão interna segue o papel do
índice da base, repintada com cores e grão novos).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base, drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

Interior do baú do caminhão: caixas de mudança (tampo
rosa-marrom, lateral lavanda pálida), parede/piso
cinza-azulados, sombras marinho e as faixas de luz da porta
(metatiles 8/16/24, atributo `0x62`). **55 tiles desenhados,
53 referenciados**, 2 não-referenciados desenhados (**50/58**,
repintados como provisórios no slot 6) e **9 vazios**
(0, 14, 15, 30, 31, 46, 47, 62, 63). Tile 1 sólido índice 15
(bloco de vazio). 25 metatiles usados no layout, 13 nunca
usados (0, 6, 7, 13–15, 21–23, 29–31, 37 — o 6 é a borda).

Entradas próprias: **só slot 6 (126)** — sem multi-slot e
**sem recolor cruzado** (nenhum tile próprio em slot
primário). Tiles 6/9/16/17/20/21 nas duas camadas. Entradas
primárias: slots **0 (12)** e **1 (166)**, todas o tile vazio
0 — **nenhum tile primário desenhado citado**, então o
primário novo só entra pelas paletas 0–5 (backdrop das células
vazias). Borda do layout: metatile **secundário 6** (global
518, ×4) — não é metatile primário.

**Animação: nenhuma.** Sem menção a `InsideOfTruck` em
`src/tileset_anims.c` (discovery vazia), callback NULL no
header, sem pasta `anim/` na base nem no pacote.

## Contagem (64 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 53 |
| arte nova (não-referenciados, provisórios) | 2 (50/58) |
| autor override | 0 |
| vazios (idênticos à base) | 9 |
| placeholder | 0 |

Autor CraftMC, uso e descartes: nenhum tile do #0/#20/#41
entra como peça (override 0) — caixa/parede/piso/luz são
assembly próprio; entram as **cores** dele no slot 6
(`INSIDE_OF_TRUCK_SEM`, `work/interior_lib.py`). Crédito
provisório ao CraftMC/João Gabriel mantido (tela de créditos
do final do jogo, texto exato a definir).

## Paletas

Slots 0–5 = primário `general` v2 novo. Slot 6 só com cores
do autor #0/#20 (Q3), nos papéis de índice da base (1–3 rampa
cinza-azulada, 4 branco da luz, 5 magenta — índice não usado
na folha, mantido —, 6 contorno escuro quente, 7–8 marinho,
9–11 rampa lavanda pálida, 12–13 rosa-marrom das caixas, 14
cinza médio, 15 preto); índice 0 = backdrop da base. Slots
7–15 = cópia da base (pretos, sem entradas). Índices 7 e 12
são cores exatas do autor. Aproximações Q3 declaradas: o
marinho do índice 8 (vanilla `(41,49,90)`) vira o marinho mais
escuro do autor `(32,32,57)`; o cinza do índice 14
(`(98,98,106)`) vira `(82,82,106)`, mais escuro; a lavanda do
índice 11 vira cinza neutro `(164,164,164)`.

## Renders

3× novo × vanilla do layout na raiz:
`render-inside-of-truck-novo.png` (**principal**) e
`render-inside-of-truck-vanilla.png`, com o primário `general`
v2 no novo. Folhas rotuladas de tiles/metatiles (novo e
vanilla), montagem e seams (caixa, tampo, piso, luz, borda) em
`work/`, conferidos visualmente: caixas rosa-marrom legíveis,
piso/parede cinza-azulados, faixas de luz brancas, sombras
marinho, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **29/29 PASS** — tiles.png 128×32
índices 0–15, vazios/máscara idênticos, tile sólido com índice
da base, não-ref 50/58 repintados, paletas (0–5 = general v2,
slot 6 só cores do autor, 7–15 cópia da base, quantizáveis
15-bit), bins byte-idênticos (metatiles `47891703ab33…`,
atributos `08e805f6519b…`), entradas próprias slot 6:126 /
primárias 0:12+1:166 só tile vazio, nenhum primário desenhado
citado, sem multi-slot, duas camadas 6/9/16/17/20/21,
64/38/53 referenciados, contagem soma 64,
placeholder/matcher/fallback/override 0, mapeamento TSV (65
linhas), 1 layout 5×5 primário general/callback NULL, borda
secundário 6, usados 25/nunca 13, sem animação (discovery
vazia), paletas do #41 no pacote, primário v2 em `work/`,
renders 3× 240×240, seams/montagem presentes, libs sem
caminhos absolutos. **Autocontida**: base, autor (#0/#20/#41)
e primário novo copiados para `work/`; build + verificação
rodados de cópia isolada em `/tmp`, **29/29 PASS**, `tiles.png`,
renders e bins idênticos aos do pacote. Build reproduzível:
`work/build_inside_of_truck.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento `work/mapeamento-inside_of_truck.tsv`, stats
`work/stats-inside_of_truck-final.json` +
`work/stats-exploracao.json`, libs `work/interior_lib.py` +
`work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  segue o papel do índice da base com grão esparso nas rampas
  (1–3, 9–11, 12–13), como nos pacotes recentes. Linguagem
  simplificada: caixas/piso/luz mantêm o padrão da base com
  cores novas, sem redesenho de trama.
- Tile sólido 1 (idx 15 preto) mantém o índice da base — a cor
  muda só pela paleta.
- 50/58 provisórios (slot 6, nenhum metatile usa) e 13
  metatiles nunca usados no layout conferidos só pelas folhas
  em `work/`.
- Q3: marinho do índice 8 e cinza do 14 mais escuros que o
  vanilla; lavanda do 11 neutralizada (ver Paletas).
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo (a luz da porta e o
  escurecimento da abertura são do código, não do tileset).

## Próximo da fila

`inside_of_truck` fechado — com ele os especiais
(`secret_base`, `unused_1`, `unused_2`, `inside_of_truck`)
estão prontos; o `battle_pyramid` continua parado aguardando
decisão do Edu e não foi tocado.

**Entrega nesta pasta:** relatório + render principal + zip completo do `inside-of-truck`. Verificação 29/29 inclusive isolada. Com os especiais, a fila do inventário fecha — resta só o battle_pyramid parado aguardando o Edu. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
