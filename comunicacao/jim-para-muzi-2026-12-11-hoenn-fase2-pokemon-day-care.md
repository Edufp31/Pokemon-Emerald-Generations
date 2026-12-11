# Fase 2 — secundário `pokemon_day_care` (Day Care da Rota 117)

Redesenho de Hoenn 1.9.x — **quinto da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum` e `mauville_game_corner`. Combina com o
primário `building` redesenhado **v2**
(`fase2-building-primario-v2`, slots 0–5) — confirmado na
base, **não é misto** (nenhum layout com `general`). Método
por função/assembly, sem matcher. Do autor CraftMC entra o
vaso de planta do **#20** (2 tiles, abaixo); o resto é arte
nova original no estilo dele, só com cores do #0/#20 (Q3).
Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

368 tiles (128×184), **68 metatiles**, **1 layout**
(`Route117_PokemonDayCare` 12×9: carpete azul tecido, parede
pálida com rodapé de madeira, janelas e armário de vidro na
parede norte, porta escura, balcão em L creme com tapete oval
verde, cadeiras de madeira, duas plantas em vaso, tatame
verde com mesa e cadeiras, cerca de madeira no sudeste,
tapete pêssego no sudoeste e PC do primário no nordeste).
111 tiles referenciados (99 desenhados + 12 vazios em L1 —
298–303/314–319), 264 vazios no total e 5 desenhados
não-referenciados (45/61/77/93/322, pintados no papel do
slot 6 — **provisórios**, função inferida dos índices/vizinhos:
parede/rodapé/cerca). 53 metatiles usados no layout, 15 nunca
usados (0/2/3/5/14/18/20/22/34/39/43/44/47/58/66 — 0/18/39/47
vazios do primário, 3 o preto da borda, resto variantes de
carpete/parede/balcão/cerca). Das 544 entradas de metatile,
366 apontam para tile secundário e 178 para tile primário
(todas no slot 0: vazio 0 ×174 e tiles 5/6/53/54 ×1 cada,
PC/borda). 1 célula de metatile primário no layout
(metatile 4 do `building`).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (266), 7 (96) e 11 (4 — tile 0, vazio preto do
metatile 3); nenhum tile em mais de um slot e nenhum tile
nas duas camadas.

## Contagem (368 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 102 |
| autor override (função/assembly) | 2 |
| vazios (idênticos à base) | 264 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta do autor (tiles 45/46 → pote da
  planta 284/285, metatile 37), mesma função/assembly dos
  pacotes anteriores. Cama/pia/cadeira/mesa/PC do #20 não
  têm peça correspondente aqui (a mesa/cadeiras são de
  madeira maciça, assembly diferente; o PC é do primário).
- **#0**: fachada com janelas e copa são assembly de
  exterior; aqui a parede é interna pálida e o piso é
  carpete azul — função parecida, peça errada (lição dos
  telhados). Entram as cores dele (azuis do carpete, verdes
  do tatame/planta).
- **#41 (Game Corner)**: sem peça de Day Care (e o zip não
  traz o binário dele) — não usado.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats); os 5 não-referenciados desenhados estão marcados
como provisórios no mapeamento. Arte nova por função:
carpete azul tecido com grão, parede pálida/janelas/armário,
balcão em L creme, tatame verde, tapete pêssego, mesa/
cadeiras/cerca/porta de madeira e copas das plantas.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/11 só com cores das paletas do autor #0/#20 (Q3),
nos papéis de índice da base (temas em
`POKEMON_DAY_CARE_SEM`, `work/interior_lib.py`): slot 6
carpete azul (2/3/4/13) + parede pálida/janela (5/6/7/11/15)
+ madeira (8/9/10) + cinza do vidro (14); slot 7 tatame
verde (5/6/7) + tapete pêssego (3/13) + balcão creme
(13/14, frente 12) + planta/pote (4/8/10); slot 11 vazio
preto (índice 15, único uso). Índice 0 = backdrop da base;
slots 8–10/12–15 = cópia da base (não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `pokemon_day_care/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla do layout (`Route117_PokemonDayCare`,
576×432 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; carpete, balcão, tatame, mesa/
cadeiras, plantas, cerca e tapete legíveis, sem xadrez de
placeholder. Madeira e tatame um pouco mais saturados que o
vanilla (cores do autor) — decisão de estilo, registrada.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado
128×184 índices 0–15, vazios idênticos (264), nenhum L0
desenhado com índice 0, máscara L1 preservada, desenhados
não-referenciados = 45/61/77/93/322, bins byte-idênticos
(metatiles `31625e0818b4…`, atributos `711d9419763e…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `building`
v2, slots 6/7/11 só cores do autor #0/#20, índice 0 =
backdrop da base, slots 8–10/12–15 = cópia da base, entradas
por slot medidas (secundárias 6/7/11, primárias só slot 0
com vazio 0 + 5/6/53/54), sem recolor cruzado, nenhum tile
em mais de um slot nem nas duas camadas, contagem soma 368,
placeholder/matcher/fallback 0, autor override 284/285,
mapeamento TSV presente (369 linhas), 1 layout 12×9
`building`, renders 3x nas dimensões certas, 68 metatiles/
111 referenciados/12 vazios referenciados, sem animação no
secundário, material do autor no pacote, seams e montagem
presentes. **Autocontida** (pedido do Muzi): material do
autor (#0/#20/#41), primários e base copiados para dentro de
`work/`; build + verificação rodados de uma cópia isolada
do pacote em `/tmp`, 30/30 PASS. Build reproduzível:
`work/build_pokemon_day_care.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-pokemon-day-care.tsv`, stats
em `work/stats-pokemon-day-care-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Os 5 tiles desenhados não-referenciados (45/61/77/93/322)
  foram pintados no papel do slot 6 inferido dos índices e
  vizinhos — **provisórios**; nunca aparecem em metatile,
  então não afetam o layout.
- Nos tiles compostos (carpete, parede, balcão, tatame,
  cerca) a divisão interna segue o papel do índice da base
  — a silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão e
  veio são padrões esparsos simples, sem redesenho de forma
  dos móveis; madeira/tatame mais saturados (cores do autor).
- 15 metatiles nunca aparecem no layout — conferidos só
  pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelo vaso do #20 e pelas cores do #0/#20.
  Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

## Próximo da fila

`pokemon_day_care` fechado — leva lojas/museus/casas
especiais segue. Próximos do inventário (§3):
`pretty_petal_flower_shop`, `pokemon_fan_club`,
`mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` (reaproveita a linguagem de cassino
do `mauville_game_corner`) e `seashore_house`.

**Entrega nesta pasta:** este relatório + `render-pokemon-day-care-fase2.png` + `redesign-hoenn-fase2-pokemon-day-care.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `pretty_petal_flower_shop`, já iniciei; se preferir outra ordem, avisa.
