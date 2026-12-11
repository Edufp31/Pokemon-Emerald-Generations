# Fase 2 — secundário `navel_rock` (ilha do evento Lugia/Ho-Oh)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), 451 metatiles, **7 layouts** (primário
`general`): NavelRock_Entrance (21×32), NavelRock_Top (25×28),
NavelRock_Bottom (22×22), NavelRock_LadderRoom1/2 (9×8),
NavelRock_B1F (23×11) e NavelRock_Fork (27×86). Só 74 dos 451
metatiles aparecem nesses layouts; o resto é o repertório completo
de caverna herdado. Medido no pin: **398 dos 432 tiles são
idênticos aos do `cave`** — é a mesma base de pedra, então a
linguagem de caverna já estabelecida (rusturf/cave/mirage_tower)
foi reusada: índices semânticos (rampa 1 claro → 7 escuro, 8
branco, 9–11 acento azul, 12–14 acento vermelho, 15 vazio escuro),
platô de escamas, piso salpicado, faces em estratos, boca de
caverna e pedrinhas do autor. Os 34 tiles que diferem do `cave`
são os próprios do Navel Rock (28 desenhados: escada do topo
326–329/342–345, piso sob a escada 346/347/362/363, escada
vertical 348/349/364/365 e 380/381/396/397, face do fundo/topo
358–361/374–377; 6 vazios a mais), pintados por função com a
silhueta (máscara L1) da base.

**Recolor do primário: só o tile 0 (vazio)** aparece em slots
secundários (9/10) — nenhum tile primário desenhado é recolorido
por este pacote. O inverso existe e foi tratado: 9 tiles
secundários de areia (262–269, 271) usam o slot 5 do `general`
v2, pintados só com os índices 9–11 (areia/sombra) desse slot.
Céu do topo (tile primário 286, slot 1) e água do fundo (tiles
primários 448–461, slot 4) são do primário já redesenhado.

Slots secundários usados: 6 marrom (platô/buraco, 12 tiles),
7 rosado (variante de caverna dos metatiles não usados nos
layouts), 9 areia clara (interior principal), 10 oliva médio e
11 oliva escuro (exterior do topo e paredes do fundo). Slot 8
não é usado por nenhum metatile.

**Animação na base: nenhuma** (descoberta na árvore do pin,
`work/base/anim-discovery.json`: 0 blobs em `anim/`), portanto
sem pasta `anim/` no pacote.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 288 |
| autor override (função/assembly) | 12 |
| autor não-referenciado | 65 |
| vazios (idênticos à base) | 67 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 300 = 288 arte nova + 12 autor (2
referenciados vazios, tiles 57/58, ficam vazios como na base).
Reuso do autor: boca de caverna principal 105/106/121/122
(assembly exato do metatile 169 dele) e pedrinhas
7/8/23/24/128/129/144/145 (assembly do metatile 416), recodificados
para a rampa semântica para funcionarem em todos os slots de tema;
nas pedrinhas o contorno do autor foi mantido e o miolo preenchido
dentro da máscara da base (sem isso só os arcos apareciam sobre o
piso claro). Não-referenciados desenhados (65) são peças de
rocha/penhasco do autor em ciclo, para não sobrar pixel vanilla
na folha — incluindo os tiles de lava/monte de areia do `cave`
(184, 220–223, 236–239, 416–419), que aqui nenhum metatile usa.

Arte nova por tema: rocha/parede 92, rocha de sobreposição 84,
bocas secundárias 20, piso 8 + piso sob a escada 4, escada do
topo 8, escada vertical 8, face de rocha fundo/topo 8, escada de
corda 8, cristal azul 8, cristal vermelho 8, platô/topo 6,
escada de pedra 4, escada escura 4, escada de madeira 4, orbe
azul 4, areia (slot 5) 9, vazio escuro 1. Silhueta funcional
(máscara L1) mantida em todos; desenho interno novo por padrão.
Correções durante a conferência visual: pedrinhas só com arcos
(miolo sólido), piso amarelo demais (creme), verde vivo demais no
exterior/fundo (oliva escuro do autor), faixa rosa do platô
(amarelo pálido) e contorno azul nas pedrinhas.

## Paletas

Slots 0–5 = `general` v2. Slots 6/7/9/10/11 só com cores das
paletas do autor (Q3), na mesma semântica de índices: 6 marrom,
7 rosado, 9 areia clara (1 branco, 2 platô amarelo pálido, 3 piso
creme, 4–6 areia→oliva, 7 contorno marrom), 10 oliva médio
(areia até o índice 4, oliva escuro no 5) e 11 oliva escuro
(areia nos claros, oliva/marrom-escuro nos escuros); acentos
8–15 iguais nos cinco slots (branco, azul, vermelho, vazio
escuro). Índice 0 = backdrop da base; slots 8/12–15 = cópia da
base (não usados).

## Renders

3x novo × vanilla dos **7 layouts**: `render-navel-rock-entrance-*`
(1008×1536), `-top-*` (1200×1344), `-bottom-*` (1056×1056),
`-ladder-room1/2-*` (432×384), `-b1f-*` (1104×528) e `-fork-*`
(1296×4128). Conferidos visualmente (os 7 mapas novos; folhas de
metatiles/tiles e seams em `work/`), com as correções acima antes
da entrega. Layout 1:1 com o vanilla; interior de areia, paredes
em estratos, escadas, pedrinhas, topo em terraços e fundo escuro
com água legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (67), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`21c8e9c80cd2…`, atributos `36fe8bd572cd…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6/7/9/10/11 só
cores do autor, índice 0 = backdrop da base, slots 8/12–15 =
cópia da base, entradas primárias slots 0/1/3/4/5/9/10 e
secundárias 5/6/7/9/10/11, recolor do primário só no tile 0,
areia slot 5 só índices 0/9–11, contagem soma 432,
placeholder/matcher 0, 7 renders 3x nas dimensões certas, sem
animação na base e seams presentes. Build reproduzível:
`work/build_navel_rock.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-navel_rock.tsv`, stats em
`work/stats-navel_rock-final.json`).

## Ressalvas honestas

- O autor não tem oliva nas paletas dele: exterior/fundo leem
  areia com faixas oliva-escuras (terraços "musgosos" no topo,
  paredes bem escuras no fundo) em vez do oliva uniforme do
  vanilla — reconciliação Q3 mais próxima, **provisório** até o
  mGBA. Idem o interior, mais creme/areia que o bege-oliva da base.
- Faces em estratos regulares por padrão — pedra em camadas
  legível, mas mais "arrumada"/tijolinho que o penhasco
  arredondado do autor (mesma ressalva do rusturf/cave). O buraco
  com escada escura lê como grelha listrada.
- O céu do topo lê pontilhado e a água do fundo lê listras
  diagonais — são tiles do primário `general` v2, fora do alcance
  deste pacote.
- 377 metatiles secundários nunca usados nos 7 layouts (incluindo
  a variante rosada do slot 7, cristais e bocas secundárias) foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas em `work/`. Tiles não-referenciados idem.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`island_harbor` (21º do inventário: evento/pós-jogo, pequeno —
56 referenciados).

**Entrega nesta pasta:** este relatório + `render-navel-rock-fase2.png` + `redesign-hoenn-fase2-navel-rock.zip` (tileset completo, renders novo × vanilla dos 7 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `island_harbor` (já iniciei; se preferir outra ordem, avisa).
