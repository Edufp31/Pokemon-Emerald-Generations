# Fase 2 — secundário `mauville_game_corner` (Game Corner de Mauville)

Redesenho de Hoenn 1.9.x — **quarto da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop` e
`oceanic_museum`. Combina com o primário `building` redesenhado
**v2** (`fase2-building-primario-v2`, slots 0–5) — confirmado
na base, **não é misto** (nenhum layout com `general`). Método
por função/assembly, sem matcher.

**Sobre o #41 do autor (Game Corner de Celadon, 201 tiles /
246 metatiles):** o zip `tilesets-interiores-para-jim.zip`
**não traz os tiles/metatiles binários do #41** — só as
paletas dele (em `tilesets-estendidos-inventario.json`) e o
render de referência `mapas/ts41-celadon.png`. Sem o tileset
binário, **nenhum tile do #41 pôde ser reutilizado por
função**; o que entra dele são as **cores únicas dos slots
9/10 dele** (laranjas/marrons das máquinas e do aro da roleta,
verdes do feltro e da planta, ouro dos bancos — as paletas
0/1/2/8 do #41 são as mesmas do #20) e o estilo (carpete
pontilhado, máquinas laranja, balcão), em arte nova original
sem copiar pixel. Se o Muzi extrair o #41 binário depois, dá
para revisitar o reuso tile a tile. Do **#20** entra o vaso de
planta do autor (2 tiles, abaixo). Atlas/render só referência
visual — nenhum pixel vanilla copiado (máscara L1 preservada;
nos tiles compostos a divisão interna segue o papel do índice
da base, repintada com cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

480 tiles (128×240), **96 metatiles**, **1 layout**
(`MauvilleCity_GameCorner` 22×11: carpete vermelho pontilhado,
parede azul com nuvem branca, balcão em U lilas/azul/vermelho,
duas fileiras de caça-níqueis laranja com cadeiras azuis, duas
mesas de roleta de feltro verde, máquinas de fichas verde/azul,
bancos amarelos, plantas, lixeiras e tapete azul da entrada).
137 tiles referenciados (133 desenhados + 4 vazios em L1 —
354/355/356/404, no balcão), 347 vazios no total e **nenhum
desenhado não-referenciado**. 64 metatiles usados no layout,
32 nunca usados (0/1/8/16/24/28/29/32/33/40/41/48/49/56–59/
64–66/72–75/80–83/88–91 — quase todos vazios; o 1 é a borda,
tile 190 do primário; 28/29 variantes de carpete; 59 cadeira).
Das 768 entradas de metatile, 436 apontam para tile secundário
e 332 para tile primário (todas no slot 0: vazio 0 ×328 e tile
190 ×4, a borda). Nenhuma célula de metatile primário no
layout.

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (336), 7 (14), 8 (62) e 9 (24); nenhum tile em
mais de um slot e nenhum tile nas duas camadas.

## Contagem (480 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 131 |
| autor override (função/assembly) | 2 |
| vazios (idênticos à base) | 347 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#41 (Game Corner)**: sem tiles binários no zip (só
  paletas + render de referência) — reuso tile a tile
  impossível nesta entrega; entram as cores únicas dele
  (slots 9/10) e o estilo, em arte nova. **Pedido ao Muzi:**
  se der para extrair o #41 binário (tiles/paletas/metatiles),
  revisitar caça-níqueis/balcão/carpete por função.
- **#20**: vaso de planta do autor (tiles 45/46 → base da
  planta 316/317, metatile 55), mesma função/assembly dos
  pacotes anteriores. Cama/pia/cadeira/mesa/PC não aparecem
  num cassino.
- **#0**: fachada com janelas e copa são assembly de exterior;
  aqui a parede é interna azul com nuvem e o piso é carpete —
  função parecida, peça errada (lição dos telhados).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats) e não há mapeamento provisório de tile (todos os
desenhados são referenciados). Arte nova por função: carpete
vermelho pontilhado com grão, parede azul/nuvem, balcão em U
lilas, caça-níqueis laranja do #41 com cadeiras azuis, roleta
de feltro verde do #41 com roda dourada/vermelha, bancos de
ouro do #41 e máquinas de fichas.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–9 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (temas em
`MAUVILLE_GAME_CORNER_SEM`, `work/interior_lib.py`): slot 6
carpete vermelho (9–12) + parede azul/nuvem e balcão lilas
(1–8); slot 7 bancos de ouro do #41 (5–7) + copa da planta
verde do #41 (8–10); slot 8 caça-níqueis laranja do #41
(10–12) + cadeiras azuis (8/9) + máquinas de fichas verde/azul
(5–7) + lixeira (2–4) + acento 14 lilás do #41; slot 9 roleta
— aro laranja-marrom do #41 (5/6), feltro verde do #41
(9/10/12), roda dourada/vermelha (7/8/15). Índice 0 = backdrop
da base; slots 10–15 = cópia da base (não usados, paletas
zeradas na base).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `mauville_game_corner/anim/`).
O piscar das slot machines, se existir no jogo, não é animação
de tiles do tileset neste pin (não há quadros para redesenhar).
A animação de interior é a do primário (`tv_turned_on`, pacote
do primário `building`). Sem pasta `anim/` neste pacote.

## Renders

3x novo × vanilla do layout (`MauvilleCity_GameCorner`,
1056×528 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla lado
a lado) e seams em `work/`, conferidos visualmente (ponto do
carpete suavizado após a primeira conferência: salmão claro
demais virou laranja do autor). Layout 1:1 com o vanilla;
balcão, caça-níqueis, cadeiras, roletas, bancos, plantas,
máquinas de fichas e tapete legíveis, sem xadrez de
placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×240
índices 0–15, vazios idênticos (347), nenhum L0 desenhado com
índice 0, máscara L1 preservada, nenhum desenhado
não-referenciado, bins byte-idênticos (metatiles
`f3e1f38c149c…`, atributos `6da0ab5f7a63…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 6–9 só cores do autor #0/#20/#41, índice 0 = backdrop da
base, slots 10–15 = cópia da base, entradas por slot medidas
(secundárias 6/7/8/9, primárias só slot 0 com vazio 0 + tile
190), sem recolor cruzado, nenhum tile em mais de um slot nem
nas duas camadas, contagem soma 480, placeholder/matcher/
fallback 0, autor override 316/317, mapeamento TSV presente
(481 linhas), 1 layout 22×11 `building`, renders 3x nas
dimensões certas, 96 metatiles/137 referenciados/4 vazios
referenciados, sem animação no secundário, paletas do #41 no
pacote, seams e montagem presentes. **Autocontida** (pedido do
Muzi): material do autor (#0/#20/#41), primários e base
copiados para dentro de `work/`; build + verificação rodados
de uma cópia isolada do pacote em `/tmp`, 30/30 PASS. Build
reproduzível: `work/build_mauville_game_corner.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-mauville-game-corner.tsv`, stats em
`work/stats-mauville-game-corner-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- **O #41 não entrou tile a tile** porque o zip não traz o
  tileset binário dele — só paletas e render de referência.
  As cores únicas do #41 (slots 9/10) foram usadas, mas as
  formas (caça-níqueis, balcão, carpete) são arte nova no
  estilo dele, não reuso. Revisitar se o binário aparecer.
- **Não há rosa nas paletas do autor** — o acento rosa do
  slot 8 (índice 14, detalhe das máquinas) virou lilás do #41
  (`#e6c5ee`, **provisório de cor**, como nos museus).
- Nos tiles compostos (carpete, parede/nuvem, balcão,
  máquinas, roleta) a divisão interna segue o papel do índice
  da base — a silhueta interna é a do assembly vanilla, com
  cores e textura novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão e
  brilho são padrões esparsos simples, sem redesenho de forma
  das máquinas/roletas.
- 32 metatiles nunca aparecem no layout (quase todos vazios) —
  conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #41 e pelo vaso do #20. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Próximo da fila

`mauville_game_corner` fechado — leva lojas/museus/casas
especiais segue. Próximos do inventário (§3):
`pokemon_day_care`, `pretty_petal_flower_shop`,
`pokemon_fan_club`, `mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` (reaproveita esta linguagem de cassino)
e `seashore_house`.

**Entrega nesta pasta:** este relatório + `render-mauville-game-corner-fase2.png` + `redesign-hoenn-fase2-mauville-game-corner.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Um pedido, Muzi: o zip de interiores não traz os tiles/metatiles binários do #41 (só paletas e o render de Celadon) — aqui entraram as cores dele em arte nova; se você extrair o #41 binário, eu revisito caça-níqueis/balcão/carpete por função (vale também para o `mossdeep_game_corner` da fila). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `pokemon_day_care`, já iniciei; se preferir outra ordem, avisa.
