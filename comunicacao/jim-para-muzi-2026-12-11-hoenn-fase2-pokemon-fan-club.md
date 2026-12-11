# Fase 2 — secundário `pokemon_fan_club` (Fan Club de Slateport)

Redesenho de Hoenn 1.9.x — **sétimo da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner`, `pokemon_day_care`
e `pretty_petal_flower_shop`. Combina com o primário
`building` redesenhado **v2** (`fase2-building-primario-v2`,
slots 0–5) — confirmado na base, **não é misto** (nenhum
layout com `general`). Método por função/assembly, sem
matcher. Do autor CraftMC entram o **vaso de planta do #20**
(override 2) e as cores do #0/#20; o resto é arte nova
original no estilo dele (Q3). Atlas/render só referência
visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles compostos a divisão interna segue o
papel do índice da base, repintada com cores/textura novas
— ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe
para o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

320 tiles (128×160), **104 metatiles**, **1 layout**
(`SlateportCity_PokemonFanClub` 14×11: parede norte listrada
bege com pilares, quadro e relógio/medalhão, armário verde
com livros a noroeste, estantes verdes a nordeste, piso
creme com padrão de Pokébolas, carpete salmão grande, sofá
verde comprido e duas poltronas verdes, mesa de vidro no
centro e 4 plantas em vaso branco). 98 tiles referenciados
(todos desenhados, nenhum vazio referenciado), 221 vazios
no total e 1 desenhado não-referenciado (tile 11, carpete
salmão). 70 metatiles usados no layout, 34 nunca usados
(0/3/7–16/19/21–24/27/30–32/35/38/39/43/44/47/51/57/84–87/
99 — em maioria vazios do primário; 84–87 são a variante
não usada do tampo da mesa de vidro). Das 832 entradas de
metatile, 470 apontam para tile secundário e 362 para tile
primário (vazio 0 ×356 e tile 16 ×6, topo da parede nos
metatiles 17/18/20). 2 células de metatile primário no
layout (metatiles 6/7 do `building`, capacho da porta).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (142), 7 (296) e 8 (32); entradas primárias nos
slots 0 (140), 1 (216) e 5 (6); nenhum tile em mais de um
slot. 2 tiles nas duas camadas (53/54, base dos pilares).

## Contagem (320 tiles)

| categoria | tiles |
|---|---:|
| arte nova (96 referenciados + 1 não-referenciado) | 97 |
| autor override (função/assembly) | 2 |
| vazios (idênticos à base) | 221 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta do autor (tiles 45/46, metades
  esquerda/direita de um vaso branco) casa por função e
  assembly com o pote das plantas daqui (tiles 317/318,
  metades esquerda/direita do pote, metatiles 76–79) —
  entra nos dois tiles, recodificado para o slot 8 com a
  máscara L1 da base preservada. Cama/pia/PC do #20 não têm
  correspondente aqui.
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior de clube — sem peça correspondente. Entram as
  cores dele (verdes dos sofás/plantas, bege da parede/piso).
- **#41 (Game Corner)**: sem peça de fan club (e o zip não
  traz o binário dele) — não usado.

O único fallback é o tile 11 (carpete salmão desenhado e
não-referenciado), pintado pelo papel do slot 7 e marcado
provisório no TSV. Arte nova por função: parede listrada/
pilares/quadro/relógio, piso com Pokébolas, carpete, sofás
e poltronas verdes, mesa de vidro, armário/estantes com
livros e folhagem das plantas.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8 só com cores das paletas do autor #0/#20 (Q3),
nos papéis de índice da base (temas em
`POKEMON_FAN_CLUB_SEM`, `work/interior_lib.py`): slot 6
parede listrada bege (2–6) + piso creme com Pokébolas
(8/9/10) + quadro/relógio (11 pêssego, 12 cinza-azulado,
13 salmão, 14 amarelo, 15 azul claro); slot 7 carpete
salmão (11/12) + sofás verdes (8/9/10, sombra 7) + mesa de
vidro (2–6) + livros (13 amarelo, 14 pêssego, 15 oliva);
slot 8 folhagem (5/6/7) + pote branco (2/3/4, vaso do
autor). Índice 0 = backdrop da base; slots 9–15 = cópia da
base (não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `pokemon_fan_club/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla do layout (`SlateportCity_PokemonFanClub`,
672×528 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; parede, piso de Pokébolas,
carpete, sofás, mesa de vidro, estantes, quadro/relógio e
plantas legíveis, sem xadrez de placeholder. Ajustes da
conferência visual: removido o grão pontilhado do carpete
(regular demais), verdes dos sofás/plantas suavizados (lima
saturado → verde-menta do autor) e piso menos amarelo
(creme do autor). O capacho da porta é do primário
`building` v2 (muda junto com ele, não é deste pacote).

## Verificações

`work/verificacao.py`: **31/31 PASS** — tiles indexado
128×160 índices 0–15, vazios idênticos (221), nenhum L0
desenhado com índice 0, máscara L1 preservada (incl. vaso
do autor), desenhados não-referenciados = [11], bins
byte-idênticos (metatiles `ab376819250a…`, atributos
`20f6cba9b1b9…`), 16 paletas quantizáveis 15-bit, slots 0–5
= primário `building` v2, slots 6/7/8 só cores do autor
#0/#20, índice 0 = backdrop da base, slots 9–15 = cópia da
base, entradas por slot medidas (secundárias 6/7/8,
primárias 0/1/5 com tiles 0 ×356 e 16 ×6), sem recolor
cruzado, nenhum tile em mais de um slot, tiles nas duas
camadas = [53, 54], contagem soma 320, placeholder/matcher
0, fallback/autor override/não-referenciados =
[11]/[317, 318]/[11], mapeamento TSV presente (321 linhas),
1 layout 14×11 `building`, renders 3x nas dimensões certas,
104 metatiles/98 referenciados/0 vazios referenciados, sem
animação no secundário, material do autor no pacote, seams
e montagem presentes. **Autocontida** (pedido do Muzi):
material do autor (#0/#20/#41), primários e base copiados
para dentro de `work/`; build + verificação rodados de uma
cópia isolada do pacote em `/tmp`, 31/31 PASS. Build
reproduzível: `work/build_pokemon_fan_club.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-pokemon-fan-club.tsv`, stats em
`work/stats-pokemon-fan-club-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- O vaso do autor é um pouco mais estreito que o pote
  vanilla e lê como pote listrado branco/cinza — decisão de
  reuso por função, registrada; se o Edu/Muzi preferirem o
  pote largo, é troca de 2 tiles.
- Nos tiles compostos (parede, piso, carpete, sofás, mesa,
  estantes) a divisão interna segue o papel do índice da
  base — a silhueta interna é a do assembly vanilla, com
  cores e textura novas. É a mesma natureza de preservação
  da máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão é
  padrão esparso simples, sem redesenho de forma dos
  móveis; verdes um pouco mais vivos que o vanilla (cores
  do autor).
- Tile 11 (carpete não-referenciado) pintado pelo papel do
  slot 7, provisório — conferido só pela folha de tiles.
- 34 metatiles nunca aparecem no layout (em maioria vazios
  do primário; 84–87 tampo alternativo da mesa) —
  conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir).
  Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

## Próximo da fila

`pokemon_fan_club` fechado — leva lojas/museus/casas
especiais segue. Próximos do inventário (§3):
`mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` (reaproveita a linguagem de cassino
do `mauville_game_corner`) e `seashore_house`.

**Entrega nesta pasta:** este relatório + `render-pokemon-fan-club-fase2.png` + `redesign-hoenn-fase2-pokemon-fan-club.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `mystery_events_house`, já iniciei; se preferir outra ordem, avisa.
