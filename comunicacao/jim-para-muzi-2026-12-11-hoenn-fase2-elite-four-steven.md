# Fase 2 — secundário `elite_four_steven` (sala do Campeão Steven)

Redesenho de Hoenn 1.9.x — **facility temáticos**, depois do
`elite_four`. Combina com o primário `building` redesenhado
**v2** (`fase2-building-primario-v2`, slots 0–5) — confirmado na
base, **não é misto**.

**Folha gêmea do `elite_four` reusada integralmente:** na base,
**512/512 tiles idênticos no mesmo índice** (224 desenhados) e
metatiles **0–330 idênticos** — a divergência é só contagem: o
`elite_four` tem um metatile extra, o **331** (L0 = tile 61 ×4,
L1 = tiles 480–483, slot 6 — a luz de piso animada), que não
existe aqui (331 metatiles; atributos idênticos nos 331). A folha
redesenhada do pacote irmão (`work/irmao-elite-four/`, cópia
local) entra por função/assembly com **diff provado de 0 tiles**
(índices; o `tiles.png` difere só na paleta embutida do slot 6,
índice 0 preto). Contra folhas já feitas não é irmã:
`generic_building` 53/512 idênticos, todos vazios;
`facility` 29/512, todos vazios; `trainer_hill` 28/384, todos
vazios. Prova refeita na verificação a partir da base dos
quatro, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (herdado do irmão: máscara L1 preservada; divisão
interna por papel do índice, repintada).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base do steven (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **331 metatiles**, **1 layout só**
(renderizado): `LAYOUT_EVER_GRANDE_CITY_CHAMPIONS_ROOM_STEVEN`
13×13, sala octogonal do Steven, mesmo `map.bin`/`border.bin`
da sala do Campeão do `elite_four` — o que muda é a paleta
(slot 11 rosa/magenta contra o verde-água/menta). 83 metatiles
secundários usados no layout, 4 células de metatile primário
(meta 1), borda = metatile 1. 221 tiles referenciados (217
desenhados + 4 vazios 288/308/341/484), 288 vazios no total e
**7 desenhados não-referenciados** (provisórios, slot inferido
— os mesmos do irmão). Das 2648 entradas de metatile, 2070
apontam para tile secundário e 578 para tile primário.

**Recolor cruzado medido: nenhum.** Entradas próprias só nos
slots 6 (274), 7 (319), 8 (337), 9 (324), 10 (317) e 11 (499) —
o slot 6 tem 8 entradas a menos que o irmão, as do metatile
331 ausente. Entradas primárias: só o tile 0 vazio ×578
(slots 0:440, 8:52, 9:43, 10:43). 49 tiles entram nos quatro
slots temáticos 7–10 e 57 tiles nas duas camadas. Tiles 39/54
e 44 têm zeros na base em L0 — preservados.

**Animação: nenhuma.** O steven não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base — não tem animação
própria nem compartilha a do `elite_four`
(`floor_light`→480–483, `wall_lights`→504). Sem pasta `anim/`
neste pacote; os tiles 480–483/504 ficam estáticos, como na base.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova via `elite_four` (referenciados) | 217 |
| arte nova via `elite_four` (não-referenciados, provisórios) | 7 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 288 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC: nenhuma peça entra como tile (override 0, como
no irmão — vaso/cama/pia/PC do #20 e fachada/copa do #0 não têm
correspondente nesta assembly; o #41 segue sem binário no zip,
só paletas). Entram as cores dele (Q3). Nenhum tile em fallback
genérico. Os 7 não-referenciados seguem provisórios no TSV.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–11 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (`ELITE_FOUR_STEVEN_SEM`,
`work/interior_lib.py`): slots 6–10 idênticos aos do irmão
(na base já eram idênticos, exceto o índice 0); slot 11 mantém
os índices 1–5/12/14/15 do irmão e troca os **6–11** pela
identidade do Steven reconciliada ao autor: 6 lavanda pálida
`B[1][14]`, 7 lavanda-rosa `B[8][13]` (piso), 8 mauve
`B[8][12]`, 9 rosa profundo `A[0][11]` (faixa saturada dos
painéis), 10/11 = 7/8 (parede baixa mauve, mesmo matiz muted
da base). O magenta saturado da base não existe no autor —
vira lavanda/rosa, **provisório Q3**, como o roxo da Phoebe.
Índice 0 = base do steven (preto nos slots 6–11, contra o
backdrop do irmão); slots 12–15 = cópia da base (sem entradas).

## Renders

3x novo × vanilla do **único layout** (624×624), com o primário
`building` v2. Folhas de metatiles/tiles novos e vanilla,
montagem (steven novo × steven vanilla × elite_four novo, para
conferir a identidade rosa contra a menta do irmão) e seams em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla; sala
octogonal legível, piso lavanda-rosa e painéis mauve com faixa
rosa profundo, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **40/40 PASS** — tiles indexado
128×256 índices 0–15, vazios idênticos (288), nenhum L0
desenhado com índice 0 (exceto 39/54/44), máscara L1
preservada, 7 desenhados não-referenciados provisórios, bins
byte-idênticos (metatiles `450ff9b6e91c…`, atributos
`2b5ec8d35b17…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building` v2, slots 6–11 só cores do autor
#0/#20/#41, índice 0 = base (preto), slots 12–15 = cópia da
base, entradas por slot medidas (secundárias 6:274/7:319/
8:337/9:324/10:317/11:499, primárias só tile 0 vazio ×578),
sem recolor cruzado, 49 tiles nos slots 7–10, 57 nas duas
camadas, contagem soma 512, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (513 linhas, 7
provisórios), 1 layout `building` com o mesmo map.bin da sala
do Campeão, render 3x na dimensão certa, 331 metatiles/221
referenciados/vazios referenciados = [288, 308, 341, 484],
83 metatiles usados no layout/4 células primárias/borda =
meta 1, sem animação (discovery vazia e sem pasta `anim/`),
paletas do #41 no pacote, folha gêmea do `elite_four`
(512/512, metatiles 0–330 idênticos, extra 331 só lá),
paletas base × irmão (6–10 só índice 0, 11 índices 0/6–11),
**diff da folha redesenhada vs irmão = 0 tiles**, paletas
finais × irmão (0–5 iguais, 6–10 só índice 0, 11 índices
0/6–11, 12–15 iguais), não-irmandade com generic_building
(53/512), facility (29/512) e trainer_hill (28/384) refeitas
da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários, folha do irmão e base copiados para
dentro de `work/`; build + verificação rodados de uma cópia
isolada do pacote em `/tmp`, 40/40 PASS, saída idêntica.
Build reproduzível: `work/build_elite_four_steven.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-elite-four-steven.tsv`, stats em
`work/stats-elite-four-steven-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Reuso integral da folha do irmão: valem as ressalvas dele
  (override 0 — só cores do autor; divisão interna dos tiles
  compostos segue o papel do índice da base; linguagem
  simplificada, grão esparso).
- Steven em **lavanda/rosa** em vez do rosa/magenta saturado do
  vanilla (sem magenta no autor — provisório Q3); a faixa dos
  painéis (índice 9) lê como rosa profundo/vermelho fechado.
  Se o Edu/Muzi quiserem o magenta de volta, é cor fora do
  autor — decisão deles.
- Só 83 dos 331 metatiles aparecem no layout único; o resto
  (salas temáticas, halls) é folha compartilhada conferida
  pelas folhas em `work/` e pelos renders do irmão. 7 tiles
  desenhados não são referenciados — slot inferido
  (provisório no TSV).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

`elite_four_steven` fechado. Segue o inventário (§3):
`trick_house_puzzle` → `contest` → Battle Frontier → especiais.

**Entrega nesta pasta:** este relatório + `render-elite-four-steven-fase2.png` + `redesign-hoenn-fase2-elite-four-steven.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (facility temáticos): `trick_house_puzzle`, já iniciei; se preferir outra ordem, avisa.
