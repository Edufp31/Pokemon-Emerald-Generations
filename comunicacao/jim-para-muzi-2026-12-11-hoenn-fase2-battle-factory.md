# Fase 2 — secundário `battle_factory` (Battle Factory, primário building)

Redesenho de Hoenn 1.9.x — **segunda instalação da Battle
Frontier**, depois do `battle_dome`. Primário único `building`
redesenhado **v2** nos 3 layouts — confirmado na base; sem
mistura com `general`, sem divergência de slots 0–5 a registrar.

**Não é irmã de folha já feita:** contra o `battle_dome`,
34/432 tiles idênticos no mesmo índice, todos vazios, 0 desenhado
(1 metatile); contra o `generic_building`, 17/432 todos vazios
(1 metatile); contra o `facility`, 5/432 todos vazios (0
metatiles); contra o `trainer_hill`, 24/384 todos vazios (1
metatile); contra o `contest`, 74/432 todos vazios (0
metatiles); e contra o `elite_four`, 78/432 todos vazios (1
metatile). É folha própria, desenhada por função/assembly na
linguagem de interior já criada, sem matcher. Prova refeita na
verificação a partir da base dos seis, copiada para dentro do
pacote.

Atlas/render só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos a divisão interna
segue o papel do índice da base, repintada com cores e grão
novos — ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), **354 metatiles**, **3 layouts**, todos com
`building`: lobby 19×12, pre-battle room 17×14 e battle room
13×12. Sem layout unused/leftover. 228 tiles referenciados (227
desenhados + o vazio 0), 115 vazios no total e **90 desenhados
não-referenciados** (provisórios — bloco baixo 1–127 de objetos
de facility + 208/224–227/240/242/243/306/338). Metatiles
secundários usados: 311 (lobby 76, pre-battle 101, battle room
152), 43 nunca usados; borda = metatile 1 nos 3 layouts.
Células primárias nos mapas: 0 nos 3.

**Recolor cruzado: nenhum tile desenhado próprio em slot
primário.** Entradas próprias desenhadas só nos slots 6 (1645),
7 (38), 8 (60), 9 (73) e 11 (17); o slot 0 tem 6 entradas, todas
do tile vazio 0 (metas 253/261/269/270). Entradas primárias nos
slots 0 (977) e 1 (16): tile vazio 0 ×951 mais tiles desenhados
do `building` (5/6/21–24/37–40/53–56/65–68/81–84/97–100/113/
114/115/121/122/123/128/129/136/137 — capas azuis dos balcões e
tapetes laterais pêssego do lobby; no render novo eles leem
azuis/pêssego porque são do primário `building` v2, não deste
tileset). Sem tile multi-slot; 7 tiles nas duas camadas
(26/28/29/160/161/176/177).

**Animação: nenhuma.** O `battle_factory` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 227 |
| arte nova (não-referenciados, provisórios) | 90 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 115 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta dele (tiles 45/46, vaso branco de
  casa) não é a planta em vaso cinza da Factory (assembly
  diferente — lição dos telhados); cama, pia e PC doméstico
  também não têm correspondente (tubulações, prateleiras de
  Poké Balls, máquinas industriais, balcões e arena são
  assembly próprio). Entram as cores dele (contorno exato da
  base, lavandas, vermelhos da faixa, cremes).
- **#0**: fachada/copa são assembly de exterior; aqui a faixa
  amarela de perigo, as tubulações e o piso oliva hexagonal são
  próprios. Entram as cores dele (amarelo da faixa, verdes das
  plantas, azuis das máquinas).
- **#41**: o zip continua sem o binário dele (só paletas + render
  de referência) — entram só cores dele, em arte nova (laranja
  do tapete warp, oliva do piso). Pedido ao Muzi já feito nas
  entregas dos Game Corners; aqui ele não muda o desenho (sem
  peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 90 não-referenciados desenhados ficaram provisórios
no TSV (slot inferido pelo tile referenciado mais próximo na
folha, distância Manhattan — 7:28, 9:22, 6:18, 8:11, 11:11 —
com 1/2/16 forçados ao slot 7 pelos índices 10–13 azul/vermelho,
em vez do vazio 0 do slot 0; nenhum metatile os usa, então a
inferência não afeta render nenhum). Arte nova por função:
slot 6 fábrica principal (183 tiles: parede branca, faixa
amarela de perigo, piso oliva hexagonal, tubulações,
prateleiras de Poké Balls, faixa vermelha, arena laranja),
slot 7 planta/máquina (17), slot 8 planta em vaso (8), slot 9
tapete warp laranja/balcão (14) e slot 11 lata de lixo/placa
(5).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos). Slots
6/7/8/9/11 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (`BATTLE_FACTORY_SEM`,
`work/interior_lib.py`): slot 6 parede branca + faixa amarela +
piso oliva + faixa vermelha/salmão; slot 7 folhas menta/verde +
azul de máquina; slot 8 folhas verde-claro→escuro + vaso
dourado/tan (índices 10–14 sem uso preenchidos com a família
azul do autor e o 15, magenta na base, com creme); slot 9
tapete laranja do #41 + lavanda/cinza-oliva (índices sem uso
preenchidos com famílias vizinhas); slot 11 cinza/lavanda (o 9,
magenta na base e sem uso, virou creme). Índice 0 = backdrop da
base de cada slot (magenta `(255,0,255)` nos cinco); slots
10/12–15 = cópia da base (sem entradas; 10 com paleta real,
12–15 pretas). Na conferência visual, o grão inicial no piso
oliva lia como trilha de pontos diagonais e foi removido antes
da entrega — grão esparso só na faixa amarela e nos acentos.

## Renders

3x novo × vanilla dos **3 layouts**, todos com o primário
`building` redesenhado v2. Folhas de metatiles/tiles novos e
vanilla, montagem dos 3 mapas e seams (piso oliva, arena
laranja, tubulação, parede, faixa amarela, prateleira) em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
parede branca com faixa vermelha, faixa amarela de perigo,
tubulações bege, piso oliva hexagonal, prateleiras de Poké
Balls e arena laranja legíveis, sem xadrez de placeholder. As
capas azuis dos balcões e os tapetes laterais pêssego do lobby
são tiles do primário `building` v2, não deste tileset.

## Verificações

`work/verificacao.py`: **44/44 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (115), nenhum L0 desenhado com
índice 0, máscara L1 preservada, 90 desenhados não-referenciados
provisórios com máscara preservada, bins byte-idênticos
(metatiles `73e026cc30dd…`, atributos `7db1a4f0ad1f…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 6/7/8/9/11 só cores do autor #0/#20/#41, índice 0 =
backdrop da base (magenta nos cinco), slots 10/12–15 = cópia da
base, entradas por slot medidas (secundárias 0:6/6:1645/7:38/
8:60/9:73/11:17, primárias 0:977/1:16), slot primário 0 só com
o vazio 0, nenhum tile multi-slot, 7 nas duas camadas, contagem
soma 432, placeholder/matcher/fallback/autor override 0,
mapeamento TSV presente (433 linhas, 90 provisórios), 3 layouts
todos `building` nas dimensões certas, 6 renders 3x nas
dimensões certas, 354 metatiles/228 referenciados/vazio
referenciado [0] medidos, metatiles usados 311/nunca usados 43
e borda = meta 1, sem animação (discovery vazia e sem pasta
`anim/`), paletas do #41 no pacote, não-irmandade com
battle_dome (34/432), generic_building (17/432), facility
(5/432), trainer_hill (24/384), contest (74/432) e elite_four
(78/432) refeitas da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário `building` v2 e a base copiados para
dentro de `work/`; build + verificação rodados de uma cópia
isolada do pacote em `/tmp`, 44/44 PASS, saída idêntica e
`tiles.png` idêntico ao do pacote.
Build reproduzível: `work/build_battle_factory.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle-factory.tsv`, stats em
`work/stats-battle-factory-final.json`, libs `work/interior_lib.py`
+ `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  compostos segue o papel do índice da base (repintada com grão
  esparso onde a transição é próxima), como nas instalações da
  Battle Frontier anteriores. A linguagem é simplificada:
  parede, piso e arena mantêm o padrão da base com cores do
  autor, sem redesenho de trama.
- Faixa/arena em **vermelho profundo/salmão** em vez do
  vermelho/laranja saturados do vanilla (sem vermelho saturado
  no autor — provisório Q3). O piso lê mais menta-oliva e as
  plantas mais verdes que o vanilla (cores do autor).
- 90 tiles desenhados não são referenciados (slot inferido por
  vizinhança na folha, provisório no TSV) e 43 metatiles nunca
  aparecem nos layouts — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`battle_factory` fechado — **segunda instalação da Battle
Frontier**. Segue o inventário (§3): `battle_frontier`, depois
`battle_pike`, `battle_tent`, `battle_arena`, `battle_pyramid`,
`battle_palace`, `battle_frontier_ranking_hall`; depois
especiais.

**Entrega nesta pasta:** este relatório + `render-battle-factory-fase2.png` + `redesign-hoenn-fase2-battle-factory.zip` (tileset completo, renders dos 3 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_frontier` (misto), já iniciei; se preferir outra ordem, avisa.
