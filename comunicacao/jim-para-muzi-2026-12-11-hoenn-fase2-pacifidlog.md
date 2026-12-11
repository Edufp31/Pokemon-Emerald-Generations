# Fase 2 — secundário `pacifidlog` (Pacifidlog + correntes + Seafloor 6/7 + Sky Pillar)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 203 metatiles, **21 layouts** (todos com
primário `general`): PacifidlogTown (20×40), Route131–134,
SeafloorCavern_Room6/7, Route131_SkyPillar, SkyPillar_Outside,
SkyPillar_1F–5F, SkyPillar_Top e as 6 variantes clean do Sky Pillar.
Route131 e Route131_SkyPillar não usam nenhum metatile secundário
(só água do primário) — os renders delas são só o general v2. O PC
da cidade, a água, as rochas no mar, a areia e o penhasco do Sky
Pillar são metatiles/tiles do primário `general` (já redesenhado,
general v2). O secundário contribui: plataformas de troncos
(slot 8, tiles 256/257/289/464–481), casas de cúpula verde e madeira
(slot 9, 33 tiles), pontes de troncos (slot 10, 28 tiles), correntes
(slot 4 do primário, tiles 496–503), caverna marrom do Seafloor
(slot 7, 106 tiles), piso/fachada/placa do Sky Pillar (slot 6,
61 tiles), entulho multi-slot (tiles 76–79/92–95, slot 0 no Sky
Pillar e slot 7 no Seafloor) e pedras na areia (slot 5 do primário,
tiles 148–151).

**Recolor do primário: nenhum caso no sentido secundário→primário**
— nenhuma entrada primária usa slot ≥ 6 (só 0–5). O caminho inverso
existe e foi tratado: tiles secundários nos slots 0/4/5 do general
v2 tiveram os índices escolhidos para essas paletas — entulho na
rampa cinza 3–7 do slot 0 (que também lê marrom no slot 7),
correntes com papéis novos no slot 4 (espuma 8/9, corpo 13/14,
contorno 10) e pedras só nos índices 9–12 do slot 5, porque os
índices 13/14 do general v2 nesse slot são verdes (na base eram
areia). Nenhum metatile usa os slots 11/12.

**Animações na base: `anim/log_bridges/` com 3 quadros 16×120 e
`anim/water_currents/` com 8 quadros 16×32** (descobertas na árvore
do pin, `work/base/anim-discovery.json`), redesenhadas. Medido nos
dados, sem ler código do upstream: o quadro 0 de water_currents é
exatamente os tiles estáticos 496–503 montados em 2×4; o quadro 0 de
log_bridges é os tiles 464–493 em 2×15 a menos de 22 px de espuma, e
nos quadros 1/2 só os índices de água/espuma/sombra (0, 2–8, 15)
mudam — os de tronco (9–14) ficam parados. **Destino inferido das
animações** (quadros substituem esses blocos de tiles), a confirmar
na integração. A relação foi mantida: estáticos = quadro 0 novo de
cada animação; log_bridges só rearranja espuma/sombra com a fase
(tronco e máscara parados); water_currents gira os papéis
contorno/espuma/corpo em ciclo de 4 (quadro 4 = quadro 0), como
medido na base. Os índices de água dos slots 8 e 10 foram alinhados
para o mesmo quadro servir às duas paletas (plataforma e ponte).

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 237 |
| autor override (função/assembly) | 22 |
| autor não-referenciado | 24 |
| vazios (idênticos à base) | 229 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 259 = 237 arte nova + 22 autor (2
referenciados vazios, tiles 349/350, ficam vazios como na base).
Reuso do autor: tábua (219) no miolo da plataforma (1), telha
(209/210) na cúpula das casas (4), calçada (338/354) no piso de
pedra do Sky Pillar nos dois tons (8), parede (262) no preenchimento
da fachada da torre (1), placa de madeira (380/381) na placa do Sky
Pillar (2), escada (295) no degrau do topo (2) e penhasco (129/145,
Q2) na face da caverna do Seafloor (4) — recodificados para a rampa
do slot e recortados pela silhueta funcional. Os 24
não-referenciados com desenho foram preenchidos com peças do autor
pela função inferida dos índices/vizinhos (telha na faixa de cúpula
26–63, tábua nos de plataforma 290/406–424) — **provisório**, nunca
aparecem em layout nenhum.

Arte nova por tema: caverna do Seafloor 94, Sky Pillar
(piso/fachada) 46, casas de cúpula 29, pontes de troncos 28,
plataformas de troncos 20, correntes 8, entulho 8, pedras na areia
4. Silhueta funcional (máscara L1) mantida em todos; desenho interno
novo por padrão (faixas de tronco, tábuas verticais, estratos de
rocha, lajes de piso). Correções durante a conferência visual: as
correntes liam branco demais (corpo escurecido para os azuis do
general v2), o piso do Sky Pillar lia claro e gradeado (tom
escurecido, junta vertical removida), a cúpula lia xadrez lima
(rampa verde suavizada) e as juntas verticais regulares da
fachada/caverna/cúpula foram removidas.

## Paletas

Slots 0–5 = `general` v2. Slots 6–10 só com cores das paletas do
autor (Q3), nas posições de índice que a base usa: 6 Sky Pillar
(1–4 fachada marrom, 5/13 piso de pedra em dois tons, 6–8
cinza/contorno/escuro, 9–11 arremate/placa bege, 14 trinca clara,
15 quase preto), 7 Seafloor (1–3 areia/brilho da entrada, 4–7 rocha
marrom claro→escuro, 15 boca da caverna), 8 plataformas (2–4 espuma,
7 contorno, 8/15 sombra na água, 9–12 tronco claro→escuro), 9 casas
(1–5 cúpula verde claro→escuro, 6/14 cinza, 7 contorno, 9–13
madeira), 10 pontes (2–6 espuma/água/sombra, 7 contorno, 10–14
tronco). Índice 0 = backdrop da base; slots 11–15 = cópia da base
(11/12 não usados).

## Renders

3x novo × vanilla dos **21 layouts**: `render-pacifidlog-town-*`,
`render-route131-*`, `render-route132-*`, `render-route133-*`,
`render-route134-*`, `render-seafloor-cavern-room6-*`,
`render-seafloor-cavern-room7-*`, `render-route131-sky-pillar-*`,
`render-sky-pillar-outside-*`, `render-sky-pillar-1f-*` … `-5f-*`,
`render-sky-pillar-top-*` e as variantes `-clean`. Conferidos
visualmente (cidade inteira; casas/PC/pontes, correntes da Rota 132,
Seafloor Room6, Sky Pillar fora/topo/1F em recortes `work/check-*.png`;
folhas de metatiles/tiles, folha das animações e seams em `work/`),
com as correções acima antes da entrega. Layout 1:1 com o vanilla;
casas, plataformas, pontes, correntes, caverna e torre legíveis; sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **50/50 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (229), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`7c1fcf52791c…`, atributos `ca6e64b6cfa4…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6–10 só cores do
autor, índice 0 = backdrop da base, slots 11–15 = cópia da base,
entradas primárias slots 0–5 e secundárias 0/4/5/6/7/8/9/10, pedras
slot 5 só índices 9–12, correntes slot 4 só índices 8–14, entulho
multi-slot só índices 3–7, contagem soma 512, placeholder/matcher 0,
renders 3x nas dimensões certas (21 layouts × novo/vanilla),
animações log_bridges 3 quadros 16×120 e water_currents 8 quadros
16×32 modo P, tiles 464–493/496–503 = quadro 0 de cada animação,
tronco parado no log_bridges, ciclo de 4 no water_currents, seams e
folha das animações presentes. Build reproduzível:
`work/build_pacifidlog.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-pacifidlog.tsv`, stats em
`work/stats-pacifidlog-final.json`).

## Ressalvas honestas

- A cúpula das casas lê verde-menta com o xadrez da telha do autor
  ainda visível, e as plataformas leem tábua clara listrada — mais
  claras que o tronco amarelado do vanilla; **provisório** até o
  mGBA. Idem o piso do Sky Pillar, cinza-azulado com linhas verticais
  de laje (o vanilla é lilás com padrão de corrente), e a fachada da
  torre, que lê tijolo marrom pela parede do autor.
- As correntes continuam listras claras bem marcadas (é a função
  delas nas rotas 132–134 e no Seafloor), só que com o corpo mais
  escuro que a primeira versão.
- O penhasco/areia ao norte e ao sul da cidade e ao redor do Sky
  Pillar lê xadrez bege com pontos escuros — são tiles/metatiles do
  primário `general` v2, fora do alcance deste pacote; idem a água
  pontilhada e as rochas no mar.
- 46 metatiles secundários nunca usados nos 21 layouts foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas; os 24 tiles não-referenciados preenchidos com o autor são
  provisórios (acima). O destino dos quadros das animações é
  inferido dos dados (acima), sem leitura do código do upstream —
  confirmar no build/mGBA.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`ever_grande` (19º do inventário: penhasco com cachoeira e prédio da
Liga; reaproveita a cachoeira de Meteor Falls e o penhasco do autor;
fecha a história principal).

**Entrega nesta pasta:** este relatório + `render-pacifidlog-fase2.png` + `redesign-hoenn-fase2-pacifidlog.zip` (tileset completo, renders novo × vanilla dos 21 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `ever_grande` (já iniciei; se preferir outra ordem, avisa).
