# Fase 2 — secundário `pokemon_school` (escola de Rustboro)

Redesenho de Hoenn 1.9.x — **nono da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner`, `pokemon_day_care`,
`pretty_petal_flower_shop`, `pokemon_fan_club` e
`mystery_events_house`. Combina com o primário `building`
redesenhado **v2** (`fase2-building-primario-v2`, slots 0–5)
— confirmado na base, **não é misto** (nenhum layout com
`general`). **Não é derivado do `generic_building`** (medido:
38/288 tiles idênticos no mesmo índice, todos vazios; nenhum
desenhado idêntico; paletas 6/7 diferentes) — folha própria
de escola, desenhada por função/assembly, sem matcher. Do
autor CraftMC entram as cores do #0/#20 (Q3); nenhuma peça
dele casa por função aqui (ver abaixo). Atlas/render só
referência visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles compostos a divisão interna segue o
papel do índice da base, repintada com cores/textura novas
— ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe
para o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

288 tiles (128×144), **58 metatiles**, **1 layout**
(`RustboroCity_PokemonSchool` 12×11: parede norte creme com
dois janelões azul-claros e relógio, quadro verde grande com
giz e painel de madeira embaixo, palco salmão, mesa do
professor, piso branco quadriculado, 12 carteiras
laranja/amarelas com cadeiras — uma com livro aberto, uma
com mochila — e capacho). 72 tiles referenciados (65
desenhados + 7 vazios referenciados: 64–67 L0 dos metatiles
34/35 não usados e 279–281 L1 vazios), 220 vazios no total e
3 desenhados não-referenciados (36/47/62). 33 metatiles
usados no layout, 25 nunca usados (0/3/4/5/6/7/10/15/19/23/
27/30/31/34/35/38/39/44–47/52–55 — em maioria vazios; 3/4
piso, 10 quadro pequeno, 19/27 parede, 7 é a borda). Das 464
entradas de metatile, 200 apontam para tile secundário e 264
para tile primário (todas o vazio 0). 2 células de metatile
primário no layout (metatiles 6/7 do `building`, capacho da
porta).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (124), 7 (62), 8 (6, só tiles L1 vazios) e 11 (8,
vazio preto acima da parede); entradas primárias só no slot
1 (264); nenhum tile em mais de um slot e nenhum tile nas
duas camadas.

## Contagem (288 tiles)

| categoria | tiles |
|---|---:|
| arte nova (65 referenciados + 3 não-referenciados) | 68 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 220 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: cama, pia, vaso de planta e PC — as peças já
  reusadas nos interiores anteriores — não têm correspondente
  numa sala de aula (sem planta, sem PC). A cadeira/mesa do
  #20 já foram descartadas no `generic_building` por
  recodificarem mal, e a carteira escolar daqui é assembly
  próprio (tampo + cadeira acoplada em L1). Entram as cores
  dele (parede amarela pálida, palco laranja, tampos dourados).
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior de escola — sem peça correspondente. Entram as
  cores dele (quadro verde, vidro dos janelões, contorno).
- **#41 (Game Corner)**: sem peça de escola (e o zip não
  traz o binário dele) — não usado.

Os 3 não-referenciados desenhados (36/62 piso/palco, 47
painel de madeira) foram pintados pelo papel do slot vizinho
(6/6/7) e marcados provisórios no TSV. Arte nova por função:
parede/janelões/relógio, quadro verde com giz, painel de
madeira, palco, piso quadriculado, mesa do professor e
carteiras/cadeiras.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8/11 só com cores das paletas do autor #0/#20
(Q3), nos papéis de índice da base (temas em
`POKEMON_SCHOOL_SEM`, `work/interior_lib.py`): slot 6 parede
creme/amarela (9/10/14/15) + janelões (11 menta, 12/13 vidro
azul) + piso quadriculado (3/4/5) + palco salmão/laranja
(2/6/7) + friso verde (8); slot 7 quadro verde (4 oliva
escuro, 5 verde médio, giz 3) + painel de madeira e tampos
das carteiras (6/7/8) + mesa do professor/livro (9/10/11) +
metal das cadeiras (14/15); slot 8 só tem tiles L1 vazios
(paleta nunca visível — tema do autor por consistência);
slot 11 é o vazio preto acima da parede (tile 1, índice 15
preto do autor; na base a paleta 11 é toda preta). Índice 0
= backdrop da base; slots 9/10/12–15 = cópia da base (não
usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `pokemon_school/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla do layout (`RustboroCity_PokemonSchool`,
576×528 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; parede, janelões, quadro com giz,
palco, piso quadriculado, mesa do professor e carteiras
legíveis, sem xadrez de placeholder. Ajuste da conferência
visual: quadro aprofundado (verde-lima saturado → oliva
escuro/verde médio do autor, giz legível). O capacho da
porta é do primário `building` v2 (lê como retângulo pêssego
liso, sem o xadrez vanilla — muda junto com ele, não é deste
pacote).

## Verificações

`work/verificacao.py`: **32/32 PASS** — tiles indexado
128×144 índices 0–15, vazios idênticos (220), nenhum L0
desenhado com índice 0 (64–67 são vazios da base), máscara
L1 preservada, desenhados não-referenciados = [36, 47, 62],
bins byte-idênticos (metatiles `87bc0c3a703e…`, atributos
`fd0ae306318c…`), 16 paletas quantizáveis 15-bit, slots 0–5
= primário `building` v2, slots 6/7/8/11 só cores do autor
#0/#20, índice 0 = backdrop da base, slots 9/10/12–15 =
cópia da base, entradas por slot medidas (secundárias
6/7/8/11, primárias só slot 1 com tile vazio 0 ×264), sem
recolor cruzado, nenhum tile em mais de um slot nem nas duas
camadas, contagem soma 288, placeholder/matcher/autor
override 0, fallback/não-referenciados = [36, 47, 62],
mapeamento TSV presente (289 linhas), 1 layout 12×11
`building`, renders 3x nas dimensões certas, 58
metatiles/72 referenciados/7 vazios referenciados, sem
animação no secundário, material do autor no pacote, não
derivado do `generic_building` (38/288 idênticos, todos
vazios), seams e montagem presentes. **Autocontida** (pedido
do Muzi): material do autor (#0/#20/#41), primários e base
(incl. `generic_building` da prova de não-derivação)
copiados para dentro de `work/`; build + verificação rodados
de uma cópia isolada do pacote em `/tmp`, 32/32 PASS. Build
reproduzível: `work/build_pokemon_school.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-pokemon-school.tsv`, stats em
`work/stats-pokemon-school-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Nenhuma peça do autor entra como tile (override 0) — só as
  cores dele. Se o Edu/Muzi quiserem a cadeira/mesa do #20
  nas carteiras, é troca de assembly, não de cor; a decisão
  aqui segue o descarte já registrado no `generic_building`.
- Nos tiles compostos (parede, piso, palco, quadro,
  carteiras) a divisão interna segue o papel do índice da
  base — a silhueta interna é a do assembly vanilla, com
  cores e textura novas. É a mesma natureza de preservação
  da máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão é
  padrão esparso simples, sem redesenho de forma dos móveis;
  palco e tampos um pouco mais saturados (cores do autor).
- Tiles 36/47/62 (não-referenciados) pintados pelo papel do
  slot vizinho, provisórios — conferidos só pela folha de
  tiles. 7 tiles vazios são referenciados (64–67, 279–281),
  como na base.
- 25 metatiles nunca aparecem no layout (em maioria vazios;
  10 é um quadro pequeno alternativo) — conferidos só pelas
  folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir).
  Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

## Próximo da fila

`pokemon_school` fechado — leva lojas/museus/casas especiais
segue. Próximos do inventário (§3): `mossdeep_game_corner`
(reaproveita a linguagem de cassino do `mauville_game_corner`)
e `seashore_house` (último da leva).

**Entrega nesta pasta:** este relatório + `render-pokemon-school-fase2.png` + `redesign-hoenn-fase2-pokemon-school.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `mossdeep_game_corner`, já iniciei; se preferir outra ordem, avisa. Lembrete: o binário do #41 (Game Corner do autor) continua fazendo falta para este e para rever o `mauville_game_corner` — se conseguir extrair, ajuda.
