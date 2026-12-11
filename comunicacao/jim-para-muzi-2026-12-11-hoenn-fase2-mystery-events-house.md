# Fase 2 — secundário `mystery_events_house` (casa dos eventos de Sootopolis)

Redesenho de Hoenn 1.9.x — **oitavo da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner`, `pokemon_day_care`,
`pretty_petal_flower_shop` e `pokemon_fan_club`. Combina com o
primário `building` redesenhado **v2**
(`fase2-building-primario-v2`, slots 0–5) — confirmado na base,
**não é misto** (nenhum layout com `general`).

**Achado central (medido)**: a folha é a do `generic_building`
— 494/512 tiles idênticos à base dele e paletas 6–11 iguais
(slot 7 difere só no índice 3). Reusa-se a folha redesenhada
`generic_building` v2 (linguagem de interior + autor CraftMC
#20) por função/assembly, sem matcher, com três ajustes
medidos: 10 tiles vazios aqui zerados, 8 divergentes
repintados por papel do índice e 5 tiles de função divergente
repintados (parede/carpete azul — ver abaixo). Atlas/render só
referência visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles repintados a divisão interna segue o
papel do índice da base, repintada com cores novas — ver
ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para
o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **67 metatiles**, **3 layouts**
(`SootopolisCity_MysteryEventsHouse_1F` 11×8, `..._B1F` 12×9,
`..._1F_StairsUnblocked` 11×8: parede norte creme com janela
redonda e porta da escada, plantas em vaso branco,
geladeira/PC e armário a nordeste, piso cinza pontilhado, mesa
com 4 cadeiras laranja, capacho; B1F com carpete azul grande
e plantas nos cantos). 75 tiles referenciados (todos
desenhados, nenhum vazio referenciado), 97 vazios no total e
**340 desenhados não-referenciados** (a folha genérica de casa
quase inteira viaja junto, como na base). 53 metatiles usados
nos layouts, 14 nunca usados (0/1/18/25/38/44/46/51/52/59–63 —
em maioria vazios; 1 é a borda dos layouts). Das 536 entradas
de metatile, 314 apontam para tile secundário e 222 para tile
primário (vazio 0 ×214, 3, 4, 16 ×4, 51, 52). 1 célula de
metatile primário no 1F (metatile 2 do `building`).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (111), 7 (109), 8 (16), 9 (38) e 10 (40); entradas
primárias nos slots 0 (218) e 5 (4); nenhum tile em mais de
um slot e nenhum tile nas duas camadas.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova (73 referenciados + 314 não-referenciados) | 387 |
| autor override (função/assembly) | 28 |
| vazios (idênticos à base) | 97 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: os 28 overrides são os do `generic_building` v2
  (cama lilás/verde, pia e vaso de planta, recodificados por
  papel semântico com máscara L1 preservada). Aqui só o
  **vaso (253/254)** é referenciado (plantas dos cantos do
  B1F e da escada); cama/pia viajam não-referenciadas na
  folha genérica, como na base. Cadeira/capacho/mesa xadrez
  do #20 já foram descartados no `generic_building` por
  recodificarem mal — decisão mantida.
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior — sem peça correspondente. Entram as cores dele
  (temas SEM 6–11).
- **#41 (Game Corner)**: sem peça de casa de eventos (e o zip
  não traz o binário dele) — não usado.

Ajustes sobre o reuso (diff provado na verificação: 23 tiles
alterados vs `generic_building` v2, nenhum outro):

- **10 zerados** (158/159/174/175/185/190/191/201/217/219):
  desenhados no generic, vazios nesta base.
- **8 divergentes repintados** (186/187/188/202/203/204/218/
  220): friso/pilar da parede e janela, por papel do índice
  da base no slot 6; 187/203 não-referenciados, provisórios.
- **5 de função divergente** (mesma folha, outro assembly —
  lição dos telhados): tile 108 aqui é a faixa creme da
  parede (no generic é piso cinza) — repintado creme no slot
  7; 230/231/246/247 são a borda/interior do carpete azul do
  B1F — repintados com contorno/linha clara/azul por papel.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–11 = temas SEM do `generic_building` (só cores do
autor #0/#20, Q3; `MYSTERY_EVENTS_HOUSE_SEM` em
`work/interior_lib.py`), com uma divergência: slot 7 índice
14 igualado ao creme da parede (slot 6 índice 8), porque aqui
ele é a faixa da parede (tile 108) e nenhum referenciado do
generic o usa. Slot 11 só aparece em não-referenciados da
folha genérica. Índice 0 = backdrop da base; slots 12–15 =
cópia da base (não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `mystery_events_house/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla dos 3 layouts (1F 528×384, B1F 576×432,
1F escada 528×384), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; parede creme contínua, janela
redonda, escada, plantas, mesa/cadeiras, capacho e carpete
azul com borda legíveis, sem xadrez de placeholder. Ajustes
da conferência visual: faixa da parede (tile 108) repintada
creme — no primeiro render ela lia como piso cinza e a
parede ficava baixa — e borda do carpete azul recuperada
(antes lia como retângulo azul liso).

## Verificações

`work/verificacao.py`: **38/38 PASS** — tiles indexado
128×256 índices 0–15, vazios idênticos (97), nenhum L0
desenhado com índice 0, máscara L1 preservada (incl. vaso do
autor), desenhados não-referenciados = 340, bins
byte-idênticos (metatiles `186b63cb48f5…`, atributos
`f03fce467014…`), 16 paletas quantizáveis 15-bit, slots 0–5
= primário `building` v2, slots 6–11 só cores do autor
#0/#20, índice 0 = backdrop da base, slots 12–15 = cópia da
base, slots 6/8–11 = `generic_building` v2 e slot 7 difere
só no índice 14, entradas por slot medidas (secundárias
6/7/8/9/10, primárias 0/5), sem recolor cruzado, nenhum tile
em mais de um slot nem nas duas camadas, 494/512 idênticos à
base do generic, diff vs generic v2 = exatamente os 23 tiles
declarados, contagem soma 512, placeholder/matcher/fallback
0, autor override 28, mapeamento TSV presente (513 linhas),
3 layouts `building`, renders 3x nas dimensões certas, 67
metatiles/75 referenciados/0 vazios referenciados, sem
animação no secundário, material do autor no pacote, seams
e montagem presentes. **Autocontida** (pedido do Muzi):
material do autor (#0/#20/#41), primários, folha do
`generic_building` v2 e base copiados para dentro de `work/`;
build + verificação rodados de uma cópia isolada do pacote
em `/tmp`, 38/38 PASS. Build reproduzível:
`work/build_mystery_events_house.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-mystery-events-house.tsv`, stats em
`work/stats-mystery-events-house-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- 340 tiles desenhados são não-referenciados (folha genérica
  de casa, como na base) — pintados pela linguagem do
  `generic_building` v2 e conferidos só pelas folhas em
  `work/`; 187/203 (divergentes) são provisórios.
- A mobília do nordeste lê na linguagem genérica: o armário
  de vidro vira estante de livros laranja e a geladeira/PC
  vira cômoda de gavetas — mesma função de móvel encostado na
  parede, forma simplificada em relação ao vanilla.
- Nos tiles repintados (friso da parede, carpete azul) a
  divisão interna segue o papel do índice da base — a
  silhueta interna é a do assembly vanilla, com cores novas.
  É a mesma natureza de preservação da máscara L1, registrada
  aqui por honestidade.
- A planta em vaso lê com duas copas empilhadas (assembly de
  2 metatiles) — é a leitura já aprovada no
  `generic_building`, mantida por consistência.
- 14 metatiles nunca aparecem nos layouts (em maioria
  vazios) — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir).
  Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

## Próximo da fila

`mystery_events_house` fechado — leva lojas/museus/casas
especiais segue. Próximos do inventário (§3):
`pokemon_school`, `mossdeep_game_corner` (reaproveita a
linguagem de cassino do `mauville_game_corner`) e
`seashore_house`.

**Entrega nesta pasta:** este relatório + `render-mystery-events-house-fase2.png` + `redesign-hoenn-fase2-mystery-events-house.zip` (tileset completo, renders dos 3 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `pokemon_school`, já iniciei; se preferir outra ordem, avisa.
