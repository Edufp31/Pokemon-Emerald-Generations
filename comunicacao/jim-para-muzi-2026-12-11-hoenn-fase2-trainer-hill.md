# Fase 2 — secundário `trainer_hill` (Trainer Hill)

Redesenho de Hoenn 1.9.x — **primeiro dos facility temáticos**,
após os genéricos, o `facility`, os 8 ginásios e a leva
lojas/museus/casas especiais fechada (11/11, último o
`seashore_house`). Combina com o primário `building`
redesenhado **v2** (`fase2-building-primario-v2`, slots 0–5) —
confirmado na base, **não é misto** (nenhum layout com
`general`; só 3 células de metatile primário, na entrada).

**Primeira medição — não é irmã de folha já feita:** contra o
`generic_building`, só **15/384 tiles idênticos no mesmo
índice, todos vazios, 0 desenhado**, paletas iguais só
12/13/14 (pretas) e **1 metatile idêntico** (o vazio); contra
o `facility`, **5/384, todos vazios**, 0 metatiles idênticos.
É folha própria, desenhada por função/assembly na linguagem
de interior já criada, sem matcher. Prova refeita na
verificação a partir da base dos três, copiada para dentro do
pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base (pin `ff218fc`), drop-in. Nada sobe para o GitHub por
aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

384 tiles (128×192), **486 metatiles**, **6 layouts** (todos
renderizados): `TrainerHill_Entrance` 19×17 (piso xadrez
amarelo/menta, balcões verde-água, máquina de cura, terminal
do cronômetro, capacho laranja), `TrainerHill_1F`–`4F` 16×21
(piso menta pontilhado, painéis amarelos nas paredes,
plataforma lavanda com cruz vermelha, portas e placa "000") e
`TrainerHill_Roof` 25×16 (piso creme quadriculado, estrutura
verde-água em pirâmide, postes, fachada lavanda/verde-água
embaixo). 309 tiles referenciados (308 desenhados + tile 0
vazio), 43 vazios no total e **33 desenhados
não-referenciados** (provisórios, slot inferido por
índices/vizinhança na folha). 224 metatiles usados nos
layouts, 262 nunca usados. Das 3888 entradas de metatile,
2599 apontam para tile secundário e 1289 para tile primário.
Borda = metatile 8 nos 6 layouts.

**Recolor cruzado medido:** entradas próprias nos slots 0
(11, só o tile 0 vazio), **5 (36, cruzado no slot do
primário `building` — tiles 123/139/155/156, painéis amarelos
das paredes dos andares, remapeados no build para os papéis
do slot 5 v2: branco 1→8, pálido 2→3, ardósia 6→1 contorno,
amarelos 11→8 realce, 12→14, 13→13, 14→12 sombra)**, 6 (780),
7 (970), 8 (288), 9 (482) e 10 (32). Entradas primárias:
slots 0 (1037), 5 (24), 7 (226) e 9 (2) — tiles vazio 0
×1261, tile 16 sólido do primário ×24 no slot 5, tiles 5/6
do primário no slot 7 (meta 302) e 53/54 no slot 0 (meta
266). Nenhum tile em mais de um slot; 17 nas duas camadas.

## Contagem (384 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 308 |
| arte nova (não-referenciados, provisórios) | 33 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 43 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico — as
  peças já reusadas nos interiores anteriores — não têm
  correspondente aqui (sem planta/cama; máquina de cura,
  terminal do cronômetro, balcões verde-água, pads coloridos
  e estrutura do telhado são assembly próprio, não o PC do
  #20). Entram as cores dele (menta/amarelo do piso, lavanda
  das paredes/plataforma, salmão dos acentos).
- **#0**: fachada/copa são assembly de exterior; o telhado
  aqui é estrutura própria verde-água/lavanda, sem peça
  correspondente. Entram as cores dele (verde-água da
  estrutura e dos balcões, azuis do friso, contorno).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só os laranjas do slot 9
  dele nos pads coloridos, em arte nova. Pedido ao Muzi já
  feito nas entregas dos Game Corners; aqui ele não muda o
  desenho (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 33 não-referenciados desenhados ficaram
provisórios no TSV (slot inferido: 11 no slot 7, 20 no
slot 6, 2 no slot 9) — nenhum metatile os usa, então a
inferência não afeta render nenhum. Arte nova por função:
piso xadrez e piso menta pontilhado, balcões verde-água,
máquinas, painéis amarelos, plataforma lavanda, piso creme e
estrutura do telhado, pads coloridos e capacho laranja
(contraste do xadrez do capacho reforçado na conferência
visual).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–10 só com cores das paletas do autor #0/#20/#41
(Q3), nos papéis de índice da base (temas em
`TRAINER_HILL_SEM`, `work/interior_lib.py`): slot 6 piso
xadrez (amarelos 13–15, mentas 10–12) + friso azul (6–9) +
parapeito do telhado; slot 7 tema principal (piso menta,
balcões verde-água 13/14, cinzas 2/3/15, lavanda 5–7, salmão
11, menta clara 12); slot 8 piso creme do telhado (6–8) +
lavanda (9–12 — o roxo saturado da base não existe no autor,
vira lavanda acinzentada, provisório Q3) + laranja do
capacho (13–15); slot 9 estrutura verde-água do
telhado/fachada (9–13) + lavanda (5–7) + rosa 14/15 →
pêssego/salmão do autor (sem rosa nele, provisório Q3);
slot 10 pads coloridos e placa (laranjas 6–8 do #41, cremes
9–12, vermelho 15 → salmão-vermelho do autor; índices 5/13
não usados, preenchidos com cores do autor por
consistência). Índice 0 = backdrop da base; slots 11–15 =
cópia da base (sem entradas).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `trainer_hill/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla dos **6 layouts** (entrada 912×816, 1F–4F
768×1008 cada, telhado 1200×768), com o primário `building`
v2. Folhas de metatiles/tiles novos e vanilla, montagem (novo
× vanilla lado a lado: entrada, 1F e telhado) e seams em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
piso xadrez, balcões, máquinas, painéis amarelos, plataforma
lavanda, pirâmide do telhado e fachada legíveis, sem xadrez
de placeholder. Ajuste na conferência: contraste do capacho
laranja reforçado (índices 14/15 do slot 8 mais escuros).
Estrutura do telhado um pouco mais verde e postes mais
marrons que o vanilla (cores do autor) — registrado nas
ressalvas, sem ajuste necessário.

## Verificações

`work/verificacao.py`: **47/47 PASS** — tiles indexado
128×192 índices 0–15, vazios idênticos (43), nenhum L0
desenhado com índice 0, máscara L1 preservada (só-L1 e
não-referenciados), 33 desenhados não-referenciados
provisórios, bins byte-idênticos (metatiles `d3be304c20ff…`,
atributos `0af1a4c75028…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slots 6–10 só cores do
autor #0/#20/#41, índice 0 = backdrop da base, slots 11–15 =
cópia da base, entradas por slot medidas (secundárias
0/5/6/7/8/9/10, primárias 0/5/7/9 com vazio 0 ×1261, tile 16
×24, 5/6/53/54 ×1), recolor cruzado só no slot 5
(123/139/155/156 remapeados) + tile 0 vazio no slot 0,
nenhum tile em mais de um slot, 17 nas duas camadas,
contagem soma 384, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (385 linhas, 33
provisórios), 6 layouts todos `building`, renders 3x nas
dimensões certas, 486 metatiles/309 referenciados/vazios
referenciados = [0], 224 usados/262 nunca usados, células
primárias só na entrada (3) e borda = meta 8, sem animação
no secundário, paletas do #41 no pacote, não-irmandade com
generic_building (15/384) e facility (5/384) refeita da
base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários e base (incl. `generic_building` e
`facility` da prova de não-irmandade) copiados para dentro
de `work/`; build + verificação rodados de uma cópia isolada
do pacote em `/tmp`, 47/47 PASS, saída idêntica. Build
reproduzível: `work/build_trainer_hill.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-trainer-hill.tsv`, stats em
`work/stats-trainer-hill-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Nenhuma peça do autor entra como tile (override 0) — só as
  cores dele. Se o Edu/Muzi quiserem alguma peça do #20 aqui
  (ex.: PC no lugar do terminal), é troca de função/assembly,
  não de cor; a decisão aqui é não forçar peça de outra
  função (lição dos telhados).
- Nos tiles compostos (pisos, balcões, máquinas, estrutura
  do telhado) a divisão interna segue o papel do índice da
  base — a silhueta interna é a do assembly vanilla, com
  cores e textura novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade. Exceção: o
  tile 191 (duas camadas) tem 4 zeros no canto que em L0
  (meta 71) viram o cinza vizinho (índice 2) — nas entradas
  L1 esse canto deixa de ser transparente.
- A linguagem é simplificada em relação ao vanilla: grão e
  brilho são padrões esparsos simples, sem redesenho de forma
  dos móveis/estrutura; telhado mais verde, postes mais
  marrons, roxo do slot 8 e rosa do slot 9 substituídos por
  lavanda acinzentada e pêssego/salmão (sem roxo saturado nem
  rosa no autor — provisórios Q3).
- 262 metatiles nunca aparecem nos layouts e 33 tiles
  desenhados não são referenciados por nenhum metatile —
  conferidos só pelas folhas em `work/`; o slot dos 33 é
  inferido (provisório no TSV).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

`trainer_hill` fechado — primeiro facility temático. Segue o
inventário (§3): `elite_four` → `elite_four_steven` →
`trick_house_puzzle` → `contest` → Battle Frontier →
especiais.

**Entrega nesta pasta:** este relatório + `render-trainer-hill-fase2.png` + `redesign-hoenn-fase2-trainer-hill.zip` (tileset completo, renders dos 6 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (facility temáticos): `elite_four`, já iniciei; se preferir outra ordem, avisa.
