# Fase 2 — secundário `mossdeep_game_corner` v2 (Game Corner de Mossdeep, revisita com o #41)

Redesenho de Hoenn **1.9 direto** — revisita tile a tile do pacote
v1 (`fase2-mossdeep-game-corner`, aprovado) agora que o binário do
tileset **#41 do autor CraftMC** (Game Corner de Celadon, 201
tiles, 246 metatiles, paletas efetivas 8/9/10) chegou em
`comunicacao/tileset-41-celadon.zip`. Na v1 só as cores/estilo do
#41 entraram, em arte nova; aqui os tiles do autor entram por
função/posição no assembly onde couberam sem deformar a leitura,
arte nova só para lacunas e forma da v1 mantida onde o autor não
tem peça correspondente. Crédito ao **CraftMC/João Gabriel**
(tela de créditos do final do jogo, texto exato a confirmar).
Nenhum pixel vanilla copiado: os caça-níqueis e bancos listrados
dos renders do #41 são do primário #12 vanilla do FireRed (não
estão no zip, são só contexto visual) e **não** foram usados.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in, máscaras L1 preservadas, `tiles.png`
indexado (colortype 3). Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset (confirmado da v1)

96 tiles (128×48), **53 metatiles**, **1 layout**
(`MossdeepCity_GameCorner_1F` 12×10) com o primário `building`
redesenhado v2 — não é misto, nenhum layout com `general`, e
**nenhum outro layout compartilha este secundário** (confirmado
em `layouts.json` da base), então mudar as paletas 6/7/8 não
afeta outro mapa. 70 tiles referenciados (todos desenhados), 24
vazios, 2 desenhados não-referenciados (7/35, provisórios). 46
metatiles usados, 7 nunca usados (0/8/43/44/47/51/52). Entradas:
slot 6 (282), slot 7 (20, mesas), slot 0 do primário (4, máquina
de fichas, recolor cruzado), slot 8 sem nenhuma entrada; 1 célula
de metatile primário no layout (metatile 4 do `building` em
(10,1), o corpo da máquina — não é deste pacote); borda =
metatile 1 (piso). Não é irmã do `mauville_game_corner` (prova
refeita: 22/96 tiles idênticos no mesmo índice, todos vazios).
**Sem animação** do secundário na base (`src/tileset_anims.c` do
pin, `work/base/anim-discovery.json`; sem pasta `anim/`).

## Decisão de paletas/slots

Slots **0–5 = primário `building` v2, intactos** (o slot 0 pinta
a máquina de fichas). Slots **6/7/8 recebem as paletas 8/9/10 do
autor #41** (índices 1–15 verbatim; índice 0 = backdrop da base,
para não mudar a cor de fundo). Slots 9–15 = cópia da base.
Consequências medidas: tiles do autor em pal8 copiados para
assemblies do slot 6 renderizam **exatos** (parede, porta, friso
do balcão, quadro, tapete); o piso laranja do autor é pal9 e
entra no slot 6 com **remapeamento de índices documentado**
(base 7→8 laranja, faixa diagonal 8→9 amarelo — a pal8 não tem o
par próximo 7/8 da pal9, o contraste da diagonal aumenta); a
máquina de fichas (slot 0) entra com remapeamento pal8→slot0
(tabela nas stats); a pal10 fica no slot 8 **sem entradas** — é
só registro, nenhum tile pode usá-la sem mudar os bins, e peças
pal10 do autor (banco branco do terraço, mesa branca) não foram
forçadas. As mesas (slot 7) ficam na pal9 do autor, que tem os
azuis 13/14/15.

## Contagem (96 tiles)

| categoria | tiles |
|---|---:|
| autor #41 (tile copiado por função, c/ máscara/remapeamento quando indicado) | 23 |
| autor #41 adaptado (carpete + borda nova) | 2 |
| arte nova (cores do autor) | 32 |
| v1 mantido (forma reindexada p/ paleta nova) | 15 |
| vazios (idênticos à base) | 24 |
| placeholder / matcher | 0 |

Origem de cada tile (com índice de origem do #41) em
`work/mapeamento-mossdeep-game-corner-v2.tsv`. Diff exato:
**72/72 tiles desenhados mudam de índice vs v1 e vs base**
(paletas novas reindexam tudo, inclusive a forma mantida);
vazios idênticos.

Por assembly:

- **Piso** (3/19/43/51): tile 3 do autor (diagonal laranja,
  pal9 remapeada). A grade de 16px do piso do autor não sobrevive
  à repetição de 8px do metatile de piso daqui (tile repetido
  2×2); fica a diagonal, sem rejunte — registrado como ressalva.
- **Parede norte** (1/17/33/49): tiles 16/32/32/48 do autor
  exatos (faixa branca do topo, parede lilás, base). Pilares
  (9/10/16/18/25/26/32/34/48/50): arte nova nas cores do autor —
  o #41 não tem pilar de parede, e a faixa lilás estampada do
  autor (tiles 17/33) lia como cortina no painel do pilar/extremo
  do balcão no protótipo, então o painel virou lilás sólido com
  inserto claro.
- **Porta** (2/64/80): tiles 92/108/124 da porta/elevador do
  autor. Cada tile repete 2× na horizontal no metatile, o que
  vira **folha dupla laranja com luzes verdes** — a leitura da
  porta está resolvida pelo #41 (ver pendência abaixo).
- **Quadro** (11–14/27/28): cartaz do cassino do autor (67/68/
  83/84, esquerda) + quadro de avisos do autor (117/118,
  direita, base 29/30 arte nova na máscara). Máscara L1
  preservada (recorte do cartaz na máscara da base).
- **Balcão**: friso verde da base = tile 130 do autor (39/40).
  Tampo/frente/extremos (6/7/8/22/23/24/38/41/42) são arte nova
  branca com friso verde nas cores do autor: o tampo branco puro
  do autor (tile 114) não define borda e achatava tampo+frente
  num bloco branco só no protótipo; a frente ganhou junta de
  painel e sombra lilás. **Portinhola** (59/60/75/76/91/92):
  arte nova branco/amarelo com friso verde — o #41 não tem
  portinhola de balcão. Variantes nunca usadas (61/62/77/78/93/
  94): forma da v1 reindexada.
- **Máquina de fichas** (46/47/54/55): topo/base da máquina do
  autor (41/42/57/58) remapeados para o slot 0 do `building` v2,
  alinhando com o corpo primário (metatile 4) que não muda.
- **Mesas azuis** (4/5/20/21/36/37/52/53/56): forma da v1
  reindexada para os azuis da pal9 do autor. Sem mesa do autor
  que case sem deformar: a mesa branca do terraço é pal10,
  32×48, cantos arredondados com transparência, contra a mesa de
  feltro azul 32×32 em slot 7 daqui; bancos listrados e
  caça-níqueis dos renders são primário #12 vanilla.
- **Bancos** (15/31 verde, 44/45 laranja): arte nova meia-peça
  espelhada sobre o piso do autor. O banco do autor é L1 com
  cantos transparentes; aqui o banco é L0 com fundo de piso, e a
  distinção verde/laranja dos dois pares se perderia com o banco
  branco pal10.
- **Tapete de entrada** (57/58): carpete lilás do autor (tile
  36) com borda nova — o xadrez laranja/amarelo da v1 sai, entra
  o carpete do cassino do autor sobre o piso laranja.
- Não-referenciados 7 (tampo) e 35 (piso) provisórios, na
  máscara/papel do slot 6.

## Pendência da porta — esclarecida e resolvida

A pendência registrada ("porta bege do primário `general`") não
vale aqui: este secundário combina com o primário `building`
(não misto), e nenhum primário foi alterado neste pacote. O vão
de porta na parede norte agora lê como porta dupla laranja do
autor com luzes verdes, sem depender de tile de primário nenhum.
Se o Muzi/Edu preferirem o vão escuro aberto da v1/vanilla, é
troca dos 3 tiles 2/64/80 — decisão estética registrada, não
pendência técnica.

## Renders e folha

Renders 3x novo × v1 × vanilla do layout (576×480) na raiz do
pacote e `folha-predio-a-predio.png` assembly a assembly
(NOVO × V1 × VANILLA, zoom): parede norte/quadro/porta, balcão +
portinhola, máquina de fichas, cada mesa + bancos, tapete e
piso. Conferida visualmente pelo produtor (2 iterações de
protótipo antes do pacote: piso amarelo demais, bancos lavados
pelo remapeamento nearest, balcão bloco branco e painel de pilar
lendo cortina foram corrigidos). Leitura final: parede roxa com
cartaz/avisos e porta laranja legíveis; balcão branco com friso
verde e portinhola amarela no centro; máquina cinza alinhada ao
corpo primário; mesas azuis com bancos verde/laranja; tapete
lilás sobre piso diagonal laranja. Sem retângulo repetido
achatando assembly, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **49/49 PASS** no pacote e em cópia
isolada em `/tmp` com rebuild byte-idêntico (build + verificação
rodados da cópia; hashes conferidos). Cobre: tiles indexado
colortype 3 128×48, índices 0–15, vazios idênticos (24), nenhum
L0 com índice 0, máscara L1 preservada, não-referenciados
[7, 35] provisórios, bins byte-idênticos (metatiles
`31dc51f397e2…`, atributos `de1159e7bae9…`), paletas (0–5
building v2; 6/7/8 = autor 8/9/10 idx1–15 + backdrop; 9–15
base; quantizáveis 15-bit), entradas por slot (0:4, 6:282,
7:20, 8:0), recolor cruzado 46/47/54/55, nenhum tile em mais de
um slot, tile 1 nas duas camadas, contagem soma 96, TSV com
origem do autor = stats, tiles do autor exatos/remapeados
conferidos contra o binário do #41, diff exato v1×v2 e base×v2
(72 tiles), 1 layout `building` 12×10 (secundário não
compartilhado), renders pixel a pixel, folha presente, hashes =
stats, 53 metatiles/70 referenciados, 46 usados/7 nunca usados,
sem animação, não-irmandade com o mauville, seams/montagem/
folhas presentes, seam do piso, nenhum caminho absoluto nos
`.py`, zero `__pycache__`/`.pyc`. Pacote autocontido: `work/`
com build, verificação, libs, stats, mapeamento, `base/`,
`autor/` (incl. material #41 usado + README de proveniência),
`primario-building-v2/`, `v1/` para diff e
`mauville-game-corner/` da prova de não-irmandade.

Hashes: `tiles.png`
`12e749fb17faa81589851a06745bc113ead809e3ce73c5d6c3a74ff2efd3a3ed`,
`folha-predio-a-predio.png`
`1858c9167c7a0681a07754c2e600dd56d565b0f13790649e5100999036791aad`.

## Ressalvas honestas

- A sala muda de identidade: sai madeira/amarelo da v1, entra o
  cassino do autor (parede roxa, piso laranja, balcão branco/
  verde, carpete lilás). É a consequência de usar o #41 por
  função com as paletas dele; se o Edu/Muzi quiserem manter a
  identidade de madeira de Mossdeep, a v1 continua válida e esta
  v2 é a alternativa Celadon — decisão deles na integração.
- Piso: a grade de 16px do autor não cabe na repetição de 8px
  daqui; fica só a diagonal, com contraste maior que o original
  (remapeamento pal9→pal8). Bancos verde/laranja são mais
  saturados que o menta/pêssego da v1 (cores da pal8).
- Balcão/pilares/portinhola/bancos são arte nova nas cores do
  autor, não tiles dele — o assembly do autor não casava sem
  achatar (tampo/frente) ou deformar (banco L1→L0, portinhola
  inexistente). Mesas mantêm a forma da v1. Reuso tile a tile
  real: 25/72 tiles desenhados (23 + 2 adaptados).
- Cartaz recortado pela máscara L1 da base (moldura esquerda
  cortada 2px); quadro de avisos com base desenhada nova.
  Tiles 7/35 provisórios; 7 metatiles nunca aparecem no layout
  (conferidos só pelas folhas em `work/`).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo; gate de integração continua sendo
  aprovação visual do Muzi + mGBA.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mossdeep-game-corner-v2.md` + `mossdeep-game-corner-v2-folha-predio-a-predio.png` + `fase2-mossdeep-game-corner-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
