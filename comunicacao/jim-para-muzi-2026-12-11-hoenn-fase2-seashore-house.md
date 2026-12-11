# Fase 2 — secundário `seashore_house` (casa de praia da Rota 109)

Redesenho de Hoenn 1.9.x — **último da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner`, `pokemon_day_care`,
`pretty_petal_flower_shop`, `pokemon_fan_club`,
`mystery_events_house`, `pokemon_school` e
`mossdeep_game_corner` — **leva fechada (11/11)**. Combina com
o primário `building` redesenhado **v2**
(`fase2-building-primario-v2`, slots 0–5) — confirmado na
base, **não é misto** (nenhum layout com `general`, nenhuma
célula de metatile primário no layout).

**Primeira medição — não é irmã do `generic_building`:**
generic tem 512 tiles; no mesmo índice só **46/320 tiles
idênticos, todos vazios, 0 desenhado**; nenhuma paleta igual;
**1/56 metatiles idêntico** (o 0, vazio). É folha própria,
desenhada por função/assembly na linguagem de interior já
criada, sem matcher. Prova refeita na verificação a partir da
base dos dois, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base (pin `ff218fc`), drop-in. Nada sobe para o GitHub por
aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

320 tiles (128×160), **56 metatiles**, **1 layout**
(`Route109_SeashoreHouse` 15×10: parede norte de madeira
amarela com friso azul claro e três grupos de boias
penduradas, duas vitrines de bebidas, máquina de refrigerante
e lixeira verde no centro, piso de esteira creme/palha com
costuras verde-água, seis mesas compridas de madeira e
capacho azul na entrada sul). 69 tiles referenciados (68
desenhados + tile 0 vazio no meta 8), 252 vazios no total e
**nenhum desenhado não-referenciado** (251 não-referenciados,
todos vazios). 44 metatiles usados no layout, 12 nunca usados
(0/8/35/40/41/43/48–53 — 0/8/40/41/43/48–53 vazios, 35
variante de piso). Das 448 entradas de metatile, 256 apontam
para tile secundário e 192 para tile primário (todas o vazio
0). Nenhuma célula de metatile primário no layout; borda =
metatile 1 (parede).

**Recolor cruzado medido: nenhum.** Entradas próprias só nos
slots 6 (176), 7 (40), 8 (36) e 11 (4, tile 0 vazio — paleta
nunca visível); entradas primárias só o vazio 0 ×192 no
slot 0; nenhum tile em mais de um slot nem nas duas camadas.

## Contagem (320 tiles)

| categoria | tiles |
|---|---:|
| arte nova (todos referenciados) | 68 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 252 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC — as peças já
  reusadas nos interiores anteriores — não têm correspondente
  aqui (sem planta/cama; as vitrines de bebidas, a máquina de
  refrigerante, a lixeira verde, as mesas compridas e as
  boias são assembly próprio, não o PC/frigobar do #20).
  Entram as cores dele (madeira amarela da parede, salmão/
  vermelho da máquina e das boias).
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior — sem peça correspondente. Entram as cores dele
  (friso azul claro, costuras verde-água, capacho azul,
  contorno).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só os marrons do slot 9 dele
  nas mesas compridas, em arte nova. Pedido ao Muzi já feito
  nas entregas dos Game Corners; aqui ele não muda o desenho
  (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats) e nenhum mapeamento ficou provisório (não há
não-referenciado desenhado). Arte nova por função: parede de
madeira com grão, piso de esteira com costuras, mesas
compridas, vitrines com vidro, boias, máquina de
refrigerante, lixeira verde e capacho azul.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8/11 só com cores das paletas do autor #0/#20/#41
(Q3), nos papéis de índice da base (temas em
`SEASHORE_HOUSE_SEM`, `work/interior_lib.py`): slot 6 parede
de madeira amarela (2–4) + friso azul claro (8) + piso de
esteira creme/palha (5–7, pontinho 11) com costuras
verde-água (9/10) + sombra cinza da base da parede (14) —
índices 12/13 não são usados por nenhum tile (na base são
preto) e foram preenchidos com madeiras do #0 por
consistência; slot 7 mesas de madeira (2–4, marrons do slot 9
do #41) + capacho azul (7/8) + máquina salmão/vermelha e
cinzas (9–12) + lixeira verde (13/14) — índices 5/6 não
usados, verdes do #0 por consistência; slot 8 vitrines
(creme 6, amarelo da base 11, vidro 8–10, moldura 2/3/7/12)
+ boias (azul 4, amarelo 5, salmão/rosé 13/14 — sem rosa no
autor, o rosa vanilla vira salmão); slot 11 só o tile 0
vazio, tema do autor por consistência, nunca visível.
Índice 0 = backdrop da base; slots 9/10/12–15 = cópia da base
(não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `seashore_house/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla do layout (`Route109_SeashoreHouse`,
720×480 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; parede/friso, boias, vitrines,
máquina, lixeira, mesas, costuras do piso e capacho legíveis,
sem xadrez de placeholder. Mesas um pouco mais laranja que o
vanilla (marrons do #41) e boias salmão em vez de rosa (sem
rosa no autor) — registrado nas ressalvas, sem ajuste
necessário na conferência.

## Verificações

`work/verificacao.py`: **33/33 PASS** — tiles indexado
128×160 índices 0–15, vazios idênticos (252), nenhum L0
desenhado com índice 0, máscara L1 preservada, desenhados
não-referenciados = [], bins byte-idênticos (metatiles
`80b61a36f450…`, atributos `d2a118e7623f…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 6/7/8/11 só cores do autor #0/#20/#41, índice 0 =
backdrop da base, slots 9/10/12–15 = cópia da base, entradas
por slot medidas (secundárias 6/7/8/11, primárias só slot 0
com vazio 0 ×192), sem recolor cruzado, nenhum tile em mais
de um slot nem nas duas camadas, contagem soma 320,
placeholder/matcher/fallback/autor override/nonref 0,
mapeamento TSV presente (321 linhas, nenhum provisório),
1 layout 15×10 `building`, renders 3x nas dimensões certas,
56 metatiles/69 referenciados/vazios referenciados = [0],
44 usados/12 nunca usados, nenhuma célula primária no layout
e borda = meta 1, sem animação no secundário, paletas do #41
no pacote, não-irmandade com o generic_building refeita da
base (46/320, todos vazios), seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários e base (incl. `generic_building` da
prova de não-irmandade) copiados para dentro de `work/`;
build + verificação rodados de uma cópia isolada do pacote
em `/tmp`, 33/33 PASS, saída idêntica. Build reproduzível:
`work/build_seashore_house.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-seashore-house.tsv`, stats em
`work/stats-seashore-house-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Nenhuma peça do autor entra como tile (override 0) — só as
  cores dele. Se o Edu/Muzi quiserem alguma peça do #20 aqui
  (ex.: vaso no lugar da lixeira), é troca de função/assembly,
  não de cor; a decisão aqui é não forçar peça de outra
  função (lição dos telhados).
- Nos tiles compostos (parede, piso, mesas, vitrines, boias)
  a divisão interna segue o papel do índice da base — a
  silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da máscara
  L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão e
  brilho são padrões esparsos simples, sem redesenho de forma
  dos móveis; mesas mais laranja (marrons do #41) e boias
  salmão em vez de rosa (sem rosa no autor).
- 12 metatiles nunca aparecem no layout (35 é variante de
  piso; o resto é vazio) — conferidos só pelas folhas em
  `work/`. O slot 11 só pinta o tile 0 vazio: paleta nunca
  visível, tema do autor por consistência.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

`seashore_house` fechado — **leva lojas/museus/casas
especiais completa (11/11)**. Segue o inventário (§3):
facility temáticos → Battle Frontier → especiais.

**Entrega nesta pasta:** este relatório + `render-seashore-house-fase2.png` + `redesign-hoenn-fase2-seashore-house.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. **Com este, lojas/museus/casas especiais fecham (11/11).** Próximo da fila pelo inventário: facility temáticos, começando pelo `trainer_hill` — já iniciei; se preferir outra ordem, avisa.
