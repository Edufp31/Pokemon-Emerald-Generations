# Fase 2 — secundário `battle_arena` (Battle Arena)

Redesenho de Hoenn 1.9.x — **sexta instalação da Battle
Frontier**, depois do `battle_tent`. Primário único
`building` redesenhado **v2** nos 3 layouts (lobby, corredor,
sala de batalha) — confirmado na base. Slots 0–5 do pacote =
`building` v2.

**Não é irmã das instalações da Frontier:** contra o
`battle_dome` (11/272), `battle_factory` (19/272),
`battle_frontier` (18/272), `battle_pike` (6/272),
`battle_tent` (11/256), `facility` (6/272), `contest`
(45/272) e `battle_pyramid`, a próxima da fila (15/272), só
1 tile desenhado idêntico no mesmo índice (62, contra
factory/frontier/pike/pyramid); o resto são vazios. É folha
própria (dojo japonês), desenhada por função/assembly na
linguagem de interior já criada, sem matcher. Prova refeita
na verificação a partir da base dos oito, copiada para
dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

272 tiles (128×136), **177 metatiles**, **3 layouts**, todos
com `building`: lobby 16×13, corredor 18×14 e sala de
batalha 16×11. Sem layout unused/leftover. 168 tiles
referenciados (todos desenhados), 53 vazios (nenhum
referenciado) e **51 desenhados não-referenciados**
(provisórios — molduras de tatame, arena, máquina, tapetes
warp verdes e laranja e xadrez verde). Metatiles
secundários usados: 141 no total (lobby 72, corredor 26,
sala de batalha 59), 36 nunca usados; borda = metatile
primário 1 nos três. Células primárias nos mapas: lobby 1,
corredor 66 (o vazio preto), sala de batalha 0.

**Recolor cruzado medido: nenhum tile próprio em slot
primário.** Entradas próprias só no slot 7 (784). Entradas
primárias nos slots 0 (624) e 1 (8): tile vazio 0 ×598 mais
desenhados do primário. Nos metatiles usados os tiles
primários são 0 + 26 desenhados (5/6/23/24/39/40/53–56/
65–68/81–84/97–100/114/115/128/129 — máquinas/PC e a frente
dos balcões do lobby são do primário `building` v2, não
deste tileset). Sem tile multi-slot; 29 tiles nas duas
camadas. Nenhum tile desenhado de L0 com índice 0. Índices
usados no slot 7: 0–14 (15 sem uso na base).

**Animação: nenhuma.** O `battle_arena` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/`
neste pacote.

## Contagem (272 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 168 |
| arte nova (não-referenciados, provisórios) | 51 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 53 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (shoji, treliças, tatame, arena verde e
  bonsais em vaso retangular são assembly próprio — o vaso
  do #20 quebraria o assembly dos planters). Entram as cores
  dele (contorno exato da base, lavanda do piso de pedra,
  verdes da arena, terracota das molduras).
- **#0**: fachada/copa são assembly de exterior; aqui a
  madeira/treliça, o tatame creme e o piso de pedra são
  próprios. Entram as cores dele (pêssego das molduras,
  cremes/dourados do tatame, verde escuro da arena).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só cores dele, em arte nova
  (madeira e tatame escuros). Pedido ao Muzi já feito nas
  entregas dos Game Corners; aqui ele não muda o desenho
  (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 51 não-referenciados desenhados ficaram
provisórios no TSV (slot 7 inferido por função/vizinhança na
folha e índices usados — nos slots 8–11, que têm paleta real
na base mas nenhuma entrada, eles leem azul/magenta; só o
slot 7 lê certo. Nenhum metatile os usa, então a inferência
não afeta render nenhum). Arte nova por função: slot 7 dojo
completo — tatame creme, piso de pedra lavanda, shoji
branco, madeira/treliça pêssego-terracota, arena e tapetes
warp verdes e bonsais (168 tiles).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slot 7 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (`BATTLE_ARENA_SEM`,
`work/interior_lib.py`): contorno exato da base, cinza da
argamassa/vasos, lavanda do piso de pedra e dos painéis,
branco do shoji, verdes da arena/tapetes warp/plantas,
pêssego/madeira/terracota das molduras, treliças e linhas
da arena e tatame creme do piso, com o índice sem uso (15)
preenchido com creme do autor. Índice 0 = backdrop da base
(magenta `(255,0,255)`); slots 6/8/9/10/11/12–15 = cópia da
base (sem entradas; 8–11 com paleta real herdada da folha
compartilhada, os demais pretos). Na conferência visual, o
grão ficou só no tatame claro e na pedra lavanda (no verde
da arena/warp e no shoji branco lia como sujeira); a arena
lê verde mais saturado que o amarelo-verde do vanilla (é o
verde do autor — provisório Q3, consistente com as
instalações anteriores).

## Renders

3x novo × vanilla dos **3 layouts**, todos com o primário
redesenhado `building` v2. Folhas de metatiles/tiles novos e
vanilla, montagem dos 3 mapas e seams (tatame, pedra,
arena, linha/círculo da arena, treliça, shoji, tapete warp,
bonsai) em `work/`, conferidos visualmente. Layout 1:1 com
o vanilla; tatame creme, shoji branco, treliças de madeira,
arena verde com linhas terracota e tapetes warp legíveis,
sem xadrez de placeholder. As máquinas/PC e a frente dos
balcões do lobby são tiles do primário `building` v2 — não
deste tileset. O vazio preto do corredor é célula do
primário (meta 1), igual ao vanilla.

## Verificações

`work/verificacao.py`: **47/47 PASS** — tiles indexado
128×136 índices 0–15, vazios idênticos (53), nenhum L0
desenhado com índice 0, máscara L1 preservada, 51
desenhados não-referenciados provisórios com máscara
preservada, bins byte-idênticos (metatiles `1e7fe334bfc1…`,
atributos `cf0d872d4c36…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slot 7 só cores do
autor #0/#20/#41, índice 0 = backdrop da base (magenta),
slots 6/8/9/10/11/12–15 = cópia da base, entradas por slot
medidas (secundárias 7:784, primárias 0:624/1:8, vazio
primário 0 ×598), nenhum tile próprio em slot primário,
tiles primários nos metatiles usados = 0 + 26 desenhados,
cross vazio, nenhum tile multi-slot, 29 nas duas camadas,
contagem soma 272, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (273 linhas, 51
provisórios), 3 layouts (todos `building`, nenhum unused),
6 renders 3x nas dimensões certas, 177 metatiles/168
referenciados/nenhum vazio referenciado medidos, metatiles
usados/bordas/células primárias medidos, sem animação
(discovery vazia e sem pasta `anim/`), paletas do #41 no
pacote, não-irmandade com battle_dome (11/272),
battle_factory (19/272, 1 desenhado), battle_frontier
(18/272, 1), battle_pike (6/272, 1), battle_tent (11/256),
facility (6/272), contest (45/272) e battle_pyramid
(15/272, 1) refeitas da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário e a base copiados para dentro de
`work/`; build + verificação rodados de uma cópia isolada
do pacote em `/tmp`, 47/47 PASS, saída idêntica,
`tiles.png` e renders novos idênticos aos do pacote.
Build reproduzível: `work/build_battle_arena.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_arena.tsv`, stats em
`work/stats-battle_arena-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima — tatame e
  pedra), como nas instalações da Battle Frontier
  anteriores. A linguagem é simplificada: tatame, pedra,
  shoji e arena mantêm o padrão da base com cores do autor,
  sem redesenho de trama.
- Arena e tapetes warp em **verde saturado do autor** em
  vez do amarelo-verde do vanilla, e piso de pedra em
  **lavanda** (sem esses tons exatos no autor — provisório
  Q3). A madeira lê pêssego/terracota, próxima do
  laranja-marrom do vanilla.
- 51 tiles desenhados não são referenciados (slot 7
  inferido por função/vizinhança, provisório no TSV) e 36
  metatiles nunca aparecem nos layouts — conferidos só pelas
  folhas em `work/`. Os slots 8–11 só existem como paleta
  real da base (sem entradas), copiados como estão.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Próximo da fila

`battle_arena` fechado — **sexta instalação da Battle
Frontier**. Segue o inventário (§3): `battle_pyramid`,
depois `battle_palace`, `battle_frontier_ranking_hall`;
depois especiais.

**Entrega nesta pasta:** este relatório + `render-battle-arena-fase2.png` + `redesign-hoenn-fase2-battle-arena.zip` (tileset completo, renders dos 3 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_pyramid`, já iniciei; se preferir outra ordem, avisa.
