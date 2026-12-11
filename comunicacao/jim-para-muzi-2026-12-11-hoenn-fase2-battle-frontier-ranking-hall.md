# Fase 2 — secundário `battle_frontier_ranking_hall` (Ranking Hall)

Redesenho de Hoenn 1.9.x — **oitava instalação da Battle
Frontier entregue**, depois do `battle_palace` (o
`battle_pyramid` segue parado aguardando decisão do Edu e não
foi tocado). Primário único `building` redesenhado **v3** no
único layout — confirmado na base. Slots 0–5 do pacote =
`building` v3.

**Não é irmã das instalações da Frontier:** contra o
`battle_dome` (0/144), `battle_factory` (13/144),
`battle_frontier` (2/144), `battle_pike` (1/144), `facility`
(4/144), `contest` (30/144), `battle_tent` (7/144),
`battle_arena` (11/144) e `battle_palace` (14/144), **0
tiles desenhados idênticos** no mesmo índice — só vazios. É
folha própria (salão de ranking), desenhada por
função/assembly na linguagem de interior já criada, sem
matcher. Prova refeita na verificação a partir da base dos
nove, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

144 tiles (128×72), **94 metatiles**, **1 layout só**:
Ranking Hall 53×15 com `building`. Sem layout
unused/leftover. 107 tiles referenciados (todos desenhados),
36 vazios (nenhum referenciado) e **1 desenhado
não-referenciado** (30, provisório — parede salmão lisa).
Metatiles secundários usados: 60 no layout, 34 nunca usados;
borda = metatile primário 1 (bordas são metatile primário,
não deste tileset). Células primárias no mapa: 326 (metas
primários 1/6/7 — vazio e tapete warp do sul são do primário
`building` v3).

**Recolor cruzado medido: nenhum tile próprio em slot
primário.** Entradas próprias só nos slots 6 (398) e 7
(136). Entradas primárias nos slots 0 (182) e 5 (36): tile
vazio 0 ×182 mais o tile primário 16 ×36 (todo índice 15 =
preto do `building` v3, vazio atrás do topo das paredes).
Nos metatiles usados os tiles primários são só 0 e 16. Sem
tile multi-slot, nenhum nas duas camadas (32 só-L0, 75
só-L1). Nenhum tile desenhado de L0 com índice 0. Índices
usados: slot 6 = 0–5/7/9–12, slot 7 = 0–8/10–12.

**Animação: nenhuma.** O `battle_frontier_ranking_hall` não
aparece em `src/tileset_anims.c`
(`work/base/anim-discovery.json`: lista vazia, destinos
filtrados por `RankingHall` também vazios) e não tem pasta
`anim/` na base. Sem pasta `anim/` neste pacote.

## Contagem (144 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 107 |
| arte nova (não-referenciados, provisórios) | 1 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 36 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (piso de mármore, paredes/colunas
  salmão-terracota, cadeiras verdes e terminais de ranking
  são assembly próprio). Entram as cores dele (branco exato
  do mármore, veio sage, terracota da base das paredes).
- **#0**: fachada/copa são assembly de exterior; aqui o
  mármore, a parede salmão e as telas azuis são próprios.
  Entram as cores dele (quase-branco exato do mármore,
  salmões da parede, azuis das telas, ardósia dos
  terminais).
- **#41**: entram só cores dele (verdes `C[10]` das
  cadeiras, de `autor/tileset41/palettes.json`); o binário
  dele não foi extraído neste pacote — sem peça de cassino
  para revisitar num salão de ranking.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). O 1 não-referenciado desenhado ficou provisório no
TSV (slot 6 inferido por função/vizinhança na folha e
índice usado — 30 parede salmão lisa; nenhum metatile o
usa, então a inferência não afeta render nenhum). Arte nova
por função: slot 6 salão (71 tiles — piso de mármore,
parede/colunas salmão-terracota, placa) e slot 7 terminais
de ranking azuis e cadeiras verdes (36 tiles).

## Paletas

Slots 0–5 = pacote do primário `building` v3 (intactos).
Slots 6/7 só com cores das paletas do autor #0/#20/#41
(Q3), nos papéis de índice da base
(`BATTLE_FRONTIER_RANKING_HALL_SEM`, `work/interior_lib.py`):
slot 6 com veio sage e oliva-marrom, mármore
cinza-azulado/menta pálido/quase-branco/branco, tijolo e
parede em pêssego pálido/salmão/terracota e sombra
marrom-rosa (a placa branca com seta terracota usa os
índices 5/7/11); slot 7 com branco, carcaça azul-pálida,
pervinca e ardósias dos terminais, telas azul-céu/azul/
azul-aço e cadeiras verdes (destaque pálido do #0, verde e
sombra do #41). Índices sem uso na base (6: 6/8/13–15; 7:
9/13/14/15) preenchidos com famílias vizinhas/creme do
autor. Índice 0 = backdrop da base (slot 6 preto `(0,0,0)`,
slot 7 menta `(115,197,164)`); slots 8–15 = cópia da base
(pretos, sem entradas). Na conferência visual, o grão ficou
só no mármore claro (na parede, no tijolo, nas telas e no
verde lia como sujeira); as telas leem azul em vez do
ciano-esverdeado do vanilla e a pervinca lê azul em vez de
roxo (sem esses tons no autor — provisório Q3, consistente
com as instalações anteriores), e o veio do mármore lê
oliva-marrom em vez do sage acinzentado do vanilla.

## Renders

3x novo × vanilla do **único layout**, com o primário
redesenhado `building` v3. Folhas de metatiles/tiles novos
e vanilla, montagem do mapa e seams (piso de mármore,
parede, coluna de tijolo, base da parede, placa, cadeira,
terminal, tela grande) em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; mármore claro com veios, paredes
salmão com base terracota, colunas de tijolo, terminais
azuis e cadeiras verdes legíveis, placas com seta legíveis,
sem xadrez de placeholder. O tapete warp do sul (com
emblema Pokébola) e o vazio preto são células do primário
`building` v3 — não deste tileset.

## Verificações

`work/verificacao.py`: **44/44 PASS** — tiles indexado
128×72 índices 0–15, vazios idênticos (36), nenhum L0
desenhado com índice 0, máscara L1 preservada, 1 desenhado
não-referenciado provisório com máscara preservada, bins
byte-idênticos (metatiles `6c316d368743…`, atributos
`617164b884c5…`), 16 paletas quantizáveis 15-bit, slots 0–5
= primário `building` v3, slots 6/7 só cores do autor
#0/#20/#41, índice 0 = backdrop da base (6 preto, 7 menta),
slots 8–15 = cópia da base, entradas por slot medidas
(secundárias 6:398/7:136, primárias 0:182/5:36, vazio
primário 0 ×182 e tile 16 ×36), nenhum tile próprio em slot
primário (cross vazio), tiles primários nos metatiles
usados = [0, 16], índices usados por slot medidos, nenhum
tile multi-slot, nenhum nas duas camadas (32 só-L0/75
só-L1), contagem soma 144, placeholder/matcher/fallback/
autor override 0, mapeamento TSV presente (145 linhas, 1
provisório), 1 layout `building` 53×15 (nenhum unused), 2
renders 3x nas dimensões certas, 94 metatiles/107
referenciados/nenhum vazio referenciado medidos, metatiles
usados/borda/células primárias medidos, sem animação
(discovery e destinos vazios, sem pasta `anim/`), material
do autor (#0/#20/#41) no pacote, não-irmandade com
battle_dome (0/144), battle_factory (13/144),
battle_frontier (2/144), battle_pike (1/144), facility
(4/144), contest (30/144), battle_tent (7/144),
battle_arena (11/144) e battle_palace (14/144) refeitas da
base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário (`primario-building-v3/`) e a base
copiados para dentro de `work/`; build + exploração +
verificação rodados de uma cópia isolada do pacote em
`/tmp`, 44/44 PASS, `tiles.png`, renders e bins idênticos
aos do pacote; libs sem caminhos absolutos.
Build reproduzível:
`work/build_battle_frontier_ranking_hall.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_frontier_ranking_hall.tsv`, stats em
`work/stats-battle_frontier_ranking_hall-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima — mármore),
  como nas instalações da Battle Frontier anteriores. A
  linguagem é simplificada: mármore, parede, tijolo,
  terminais e cadeiras mantêm o padrão da base com cores do
  autor, sem redesenho de trama.
- Telas em **azul do autor** em vez do ciano-esverdeado do
  vanilla, pervinca em **azul** em vez de roxo e veio do
  mármore em **oliva-marrom** em vez de sage acinzentado
  (sem esses tons exatos no autor — provisório Q3). As
  cadeiras leem verde saturado do #41, próximo do verde do
  vanilla, e a parede lê salmão/terracota, próxima do
  vanilla.
- 1 tile desenhado não é referenciado (slot 6 inferido por
  função/vizinhança, provisório no TSV) e 34 metatiles nunca
  aparecem no layout — conferidos só pelas folhas em
  `work/`. Os slots 8–15 só existem como paleta preta da
  base (sem entradas), copiados como estão.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Próximo da fila

`battle_frontier_ranking_hall` fechado — **oitava instalação
da Battle Frontier entregue**, última da fila das
instalações. Segue o inventário: especiais. O
`battle_pyramid` continua parado aguardando decisão do Edu.

**Entrega nesta pasta:** relatório + render + zip completo do `battle_frontier_ranking_hall` (verificação 44/44 inclusive em cópia isolada). Com ele fecha a fila das instalações da Battle Frontier, restando o `battle_pyramid` parado aguardando o Edu. Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximos da fila: os especiais (`secret_base` secundário, `unused_1`, `unused_2`, `inside_of_truck`), já iniciei; se preferir outra ordem, avisa.
