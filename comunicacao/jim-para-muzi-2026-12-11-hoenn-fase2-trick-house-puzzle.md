# Fase 2 — secundário `trick_house_puzzle` (Trick House)

Redesenho de Hoenn 1.9.x — **facility temáticos**, depois do
`elite_four_steven`. Combina com o primário `building`
redesenhado **v2** (`fase2-building-primario-v2`, slots 0–5) —
confirmado na base, **não é misto** (nenhum layout com
`general`; 0 células de metatile primário nos 8 mapas).

**Não é irmã de folha já feita:** contra o `generic_building`,
só **10/304 tiles idênticos no mesmo índice, todos vazios, 0
desenhado** (1 metatile idêntico); contra o `facility`, 10/304
todos vazios (0 metatiles); contra o `trainer_hill`, 4/304 todos
vazios (1 metatile); contra o `elite_four`, 33/304 todos vazios
(1 metatile); e contra o `contest` (próxima da fila), 55/304
todos vazios (0 metatiles). É folha própria, desenhada por
função/assembly na linguagem de interior já criada, sem matcher.
Prova refeita na verificação a partir da base dos cinco, copiada
para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com cores e
textura novas — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin `ff218fc`),
drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

304 tiles (128×152), **189 metatiles**, **8 layouts** (todos
renderizados): `Route110_TrickHousePuzzle1`–`8`, todos 15×22 —
tatame verde, plataforma creme (Puzzle1), caminho de tábuas
diagonais (2/4/6/7/8), shoji e portas azuis (3), vazio
azul-marinho (5), setas/pads coloridos e gongos (7) e urnas
cinzas sobre tábuas (8). 204 tiles referenciados (202 desenhados
+ 2 vazios 116/281), 73 vazios no total e **29 desenhados
não-referenciados** (provisórios, slot inferido). Metatiles
secundários usados por layout: 30/33/43/30/14/27/48/17; borda =
metatile 1 nos 8. Das 1512 entradas de metatile, 887 apontam
para tile secundário e 625 para tile primário.

**Recolor cruzado medido: nenhum.** Entradas próprias só nos
slots 6 (29), 7 (62), 8 (274), 9 (158), 10 (324) e 11 (40).
Entradas primárias: só o tile 0 vazio ×625 no slot 0. 12 tiles
de seta/pad (256–259/272/273/275/276/288/289/291/292) entram nos
slots 9+11 (troca de paleta); 5 tiles nas duas camadas
(21/124/125/140/141).

**Animação: nenhuma.** O `trick_house_puzzle` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (304 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 202 |
| arte nova (não-referenciados, provisórios) | 29 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 73 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico — as peças
  já reusadas nos interiores anteriores — não têm correspondente
  aqui (urna cinza de obstáculo não é o vaso de planta; shoji,
  tatame, plataforma creme, caminho de tábuas, setas/pads
  coloridos, gongo e pergaminho são assembly próprio). Entram as
  cores dele (tatame, creme da plataforma, parede bege, salmão
  do shoji).
- **#0**: fachada/copa são assembly de exterior; aqui a parede
  da entrada e as janelas redondas são próprias. Entram as cores
  dele (verde-água das janelas, azuis das portas/setas, verdes
  do tatame, contorno).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entra só o laranja do slot 9 dele no
  gongo, em arte nova. Pedido ao Muzi já feito nas entregas dos
  Game Corners; aqui ele não muda o desenho (sem peça de cassino
  para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 29 não-referenciados desenhados ficaram provisórios
no TSV (slot inferido por índices/vizinhança: 19 no slot 8, 8 no
slot 9, 2 no slot 10) — nenhum metatile os usa, então a
inferência não afeta render nenhum; os 120–123/136–139 (diagonal
tricolor) e 251/252 são os mais incertos. Arte nova por função:
porta cinza e janelas redondas (slot 6), shoji/porta azul (7),
plataforma creme/madeira/tábuas/urnas/gongo (8), setas/pads
vermelho/azul/verde e portas coloridas (9), tatame/parede
bege/pergaminho (10) e setas/pads amarelo/lavanda (9+11).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–11 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (`TRICK_HOUSE_SEM`,
`work/interior_lib.py`): slot 6 porta cinza + janelas
verde-água (índices 4/6/9/13/15 não usados, preenchidos com cor
do autor); slot 7 shoji branco/pêssego, moldura vermelha e
porta azul; slot 8 plataforma creme, madeira/tábuas, urnas
cinzas (14/15) e gongo dourado (5/6/7 saturados da base viram
ouro/verde/laranja do autor; 8/9 magenta não usados viram
lavanda por consistência); slot 9 setas/pads
vermelho/azul/verde com fundo pálido; slot 10 tatame verde
(11–13), parede bege da entrada (5–8) e pergaminho (15 magenta
não usado vira verde do autor); slot 11 setas/pads amarelo
(5–7) e **rosa (8–10) reconciliado para lavanda/mauve do autor**
— o rosa saturado da base não existe no autor, provisório Q3
(como o rosa do Steven; índices 1/3/4/11/12/13 não usados
preenchidos com cor do autor). Índice 0 = backdrop da base
`(123,180,189)` nos slots 6–11; slots 12–15 = cópia da base
(pretas, sem entradas). Na conferência visual, o amarelo forte
inicial das tábuas (slot 8, índices 2/3) foi suavizado para o
creme/ouro pálido do autor.

## Renders

3x novo × vanilla dos **8 layouts** (720×1056 cada), com o
primário `building` v2. Folhas de metatiles/tiles novos e
vanilla, montagem dos 8 puzzles novos e seams (tatame,
plataforma, tábuas, parede, shoji, seta, urna, gongo) em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
tatame, plataforma creme, shoji, setas/pads e urnas legíveis,
sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **52/52 PASS** — tiles indexado 128×152
índices 0–15, vazios idênticos (73), nenhum L0 desenhado com
índice 0, máscara L1 preservada, 29 desenhados
não-referenciados provisórios com máscara preservada, bins
byte-idênticos (metatiles `d81e6be2310f…`, atributos
`9edd71aaee96…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building` v2, slots 6–11 só cores do autor
#0/#20/#41, índice 0 = backdrop da base, slots 12–15 = cópia da
base, entradas por slot medidas (secundárias 6:29/7:62/8:274/
9:158/10:324/11:40, primárias só tile 0 vazio ×625 no slot 0),
sem recolor cruzado, 12 tiles nos slots 9+11, 5 nas duas
camadas, contagem soma 304, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (305 linhas, 29
provisórios), 8 layouts `building` 15×22, 16 renders 3x na
dimensão certa, 189 metatiles/204 referenciados/vazios
referenciados = [116, 281], metatiles usados por layout
30/33/43/30/14/27/48/17 com 0 células primárias e borda =
meta 1, sem animação (discovery vazia e sem pasta `anim/`),
paletas do #41 no pacote, não-irmandade com generic_building
(10/304), facility (10/304), trainer_hill (4/304), elite_four
(33/304) e contest (55/304) refeitas da base, seams e montagem
presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários e base copiados para dentro de `work/`;
build + verificação rodados de uma cópia isolada do pacote em
`/tmp`, 52/52 PASS, saída idêntica.
Build reproduzível: `work/build_trick_house_puzzle.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-trick-house-puzzle.tsv`, stats em
`work/stats-trick-house-puzzle-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  compostos segue o papel do índice da base (repintada com grão
  esparso), como nos facility temáticos anteriores. A linguagem
  é simplificada: tatame e tábuas mantêm o padrão da base com
  cores do autor, sem redesenho de trama.
- Setas/pads rosa do slot 11 em **lavanda/mauve** em vez do rosa
  saturado do vanilla (sem rosa no autor — provisório Q3). Se o
  Edu/Muzi quiserem o rosa de volta, é cor fora do autor —
  decisão deles. O tatame lê um pouco mais claro/menta que o
  vanilla (verdes do autor).
- 29 tiles desenhados não são referenciados — slot inferido
  (provisório no TSV); os diagonais tricolores 120–123/136–139 e
  251/252 são os mais incertos (nenhum metatile os usa).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`trick_house_puzzle` fechado. Segue o inventário (§3):
`contest` → Battle Frontier → especiais.

**Entrega nesta pasta:** este relatório + `render-trick-house-puzzle-fase2.png` + `redesign-hoenn-fase2-trick-house-puzzle.zip` (tileset completo, renders dos 8 puzzles novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (facility temáticos): `contest` (fecha a leva), já iniciei; se preferir outra ordem, avisa.
