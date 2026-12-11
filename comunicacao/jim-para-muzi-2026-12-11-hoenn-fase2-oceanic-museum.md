# Fase 2 — secundário `oceanic_museum` (Museu Oceânico de Slateport)

Redesenho de Hoenn 1.9.x — **terceiro da leva lojas/museus/casas
especiais**, após o `lilycove_museum` e o `bike_shop`. Combina
com o primário `building` redesenhado **v2**
(`fase2-building-primario-v2`, slots 0–5) — confirmado na base,
**não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20/#41) entrou (descartes abaixo) — arte nova original em
tudo, só com cores do autor #0/#20 e nos papéis de índice da
base (temas em `OCEANIC_MUSEUM_SEM`, `work/interior_lib.py`).
Atlas dos zips só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

320 tiles (128×160), **122 metatiles**, **2 layouts**
(`SlateportCity_OceanicMuseum_1F` 20×9: parede creme com faixa
azul, vitrines de vidro e placas, tanques cilíndricos, balcões
creme em U, tapete da entrada e piso de losangos
verde-azulado; `SlateportCity_OceanicMuseum_2F` 20×9: vitrines
na parede, mesas com modelos de navio e chapéu, máquinas cinza
e tanques). 212 tiles referenciados (211 desenhados + 1 vazio
em L0 sob os balcões, o 0 — metatiles 37/45/53, com o L1
cobrindo), 85 vazios no total e 24 desenhados
não-referenciados (176–178/213/214/229/230/242–246 creme/vidro
e 259–262/275–278/291–294 contorno/azul — função inferida
pelos índices do slot 6, repintados como provisórios). 88
metatiles usados nos layouts, 34 nunca usados (0/43/58–61/63/
65/66/74/76/80/88/101–121 — inclui o 61, tile 1 sólido preto
do slot 11, e os 104–121, máquinas com peças do primário).
Das 976 entradas de metatile, 612 apontam para tile
secundário e 364 para tile primário (todas no slot 0: vazio 0
×348 e tiles 5/6/21/22/37/38/53/54 ×2 cada, peças de máquina
do primário `building` nos metatiles 104–121). Nenhuma célula
de metatile primário nos 2 layouts; a borda dos dois é o
metatile secundário 1 (losango claro do piso, slot 8).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (338), 7 (40), 8 (230) e 11 (4, tile 1 sólido
preto); nenhum tile em mais de um slot. 5 tiles nas duas
camadas (29/30/45/46/129). Slots 9/10/12–15 não usados.

## Contagem (320 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 235 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 85 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 211 = 235 arte nova − 24
não-referenciados provisórios. Autor CraftMC, descartes com
justificativa:

- **#0**: fachada com janelas e copa são assembly de exterior;
  aqui a parede é interna creme com faixa azul e o piso é de
  losangos — função parecida, peça errada (lição dos telhados).
- **#20**: cama/pia/vaso/cadeira/mesa/PC não aparecem num museu
  oceânico; vitrines, tanques cilíndricos, balcões em U,
  modelos de navio e o tapete xadrez da entrada (assembly 2×2
  próprio, tiles 2–5/18–21) não têm peça correspondente — e o
  capacho do autor (61/62) já foi descartado no
  `generic_building` por recodificar mal nos slots de Hoenn. O
  PC do autor já está no primário `building`. **#41** (Game
  Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 24 não-referenciados são os únicos provisórios de
mapeamento (função não confirmada por metatile; repintados
pelo papel do índice no tema do slot 6, silhueta preservada).

Arte nova por função: piso de losangos menta→azul profundo com
brilho novo esparso, parede creme com faixa azul, vitrines e
tanques de vidro azul-lilás com bases areia, balcões/mesas
creme, modelos de navio e chapéu, tapete xadrez pêssego da
entrada e máquinas/escada cinza.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8/11 só com cores das paletas do autor #0/#20 (Q3),
nos papéis de índice da base (temas em `OCEANIC_MUSEUM_SEM`):
slot 6 vitrines/balcões/modelos (1 branco, 2–4 lilás/azul do
vidro, 5–8 creme/areia da parede, balcão e bases, 9–13 azuis
da água/vidro, 14 menta não usado, 15 contorno azul-marinho);
slot 7 tapete da entrada (5–8 pêssego/salmão) e máquinas/
escada (9–13 cinzas, 14 areia, 15 contorno; 1–4 não usados na
base, preenchidos com cores do autor); slot 8 piso de
losangos (9–14 degradê menta→azul profundo; 1–8/15 não usados
na base, preenchidos com cores do autor); slot 11 = tema do
slot 6 com índice 15 preto do autor (só o tile 1 é usado,
sólido preto). Índice 0 = backdrop da base; slots 9/10/12–15
= cópia da base (não usados, paletas zeradas na base).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios). A animação de interior é a do primário
(`tv_turned_on`, pacote do primário `building`). Sem pasta
`anim/` neste pacote.

## Renders

3x novo × vanilla dos 2 layouts
(`SlateportCity_OceanicMuseum_1F` e `_2F`, 960×432 cada), com o
primário `building` v2. Folhas de metatiles/tiles novos e
vanilla, montagem (2 layouts novo × vanilla lado a lado) e
seams em `work/`, conferidos visualmente (piso suavizado após
a primeira conferência: o losango escuro em ardósia quase
preta virou azul profundo e o lilás das bases virou
azul-lilás). Layout 1:1 com o vanilla; vitrines, tanques,
balcões, modelos, máquinas, tapete e escada legíveis, sem
xadrez de placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×160
índices 0–15, vazios idênticos (85), nenhum L0 desenhado com
índice 0 (exceto o vazio 0), máscara L1 preservada, silhueta
dos 24 não-referenciados preservada, bins byte-idênticos
(metatiles `9b0ff25f0ce2…`, atributos `8667947c743c…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `building`
v2, slots 6/7/8/11 só cores do autor, índice 0 = backdrop da
base, slots 9/10/12–15 = cópia da base, entradas por slot
medidas (secundárias 6/7/8/11, primárias só slot 0 com vazio 0
+ 5/6/21/22/37/38/53/54), sem recolor cruzado e nenhum tile
em mais de um slot, 5 tiles nas duas camadas, contagem soma
320, placeholder/matcher/autor override/fallback 0, 2 layouts
`building`, renders 3x nas dimensões certas, 122
metatiles/212 referenciados/1 vazio referenciado, sem
animação no secundário, seams e montagem presentes. Build
reproduzível: `work/build_oceanic_museum.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-oceanic-museum.tsv`, stats em
`work/stats-oceanic-museum-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- **Não há rosa pálido nas paletas do autor #0/#20** — o
  tapete xadrez rosa da entrada (slot 7, índices 5–8) virou
  pêssego/salmão do autor (Q3, tom mais próximo, **provisório
  de cor**, como no `lilycove_museum`); o xadrez e a leitura
  do tapete se mantêm.
- **Não há teal escuro no autor** — o preenchimento do
  losango escuro do piso (slot 8, índice 14, teal profundo no
  vanilla) virou azul profundo do autor e o degradê do piso
  lê mais menta/azul que o verde-azulado vanilla (**provisório
  de cor**); o padrão de losangos e o contraste claro/escuro
  se mantêm.
- Nos tiles compostos (piso de losangos, parede/faixa,
  vitrines, tanques, balcões e modelos) a divisão interna
  segue o papel do índice da base — a silhueta interna é a do
  assembly vanilla, com cores e textura novas. É a mesma
  natureza de preservação da máscara L1, registrada aqui por
  honestidade.
- A linguagem é simplificada em relação ao vanilla: o grão do
  creme/areia e o brilho do vidro/água são padrões esparsos
  simples, e os modelos de navio mantêm a silhueta do papel do
  índice, sem redesenho de forma.
- 24 tiles desenhados são não-referenciados (provisórios,
  função inferida pelos índices) e 34 metatiles nunca aparecem
  nos layouts (máquinas 104–121 incluídas) — conferidos só
  pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Próximo da fila

`oceanic_museum` fechado — leva lojas/museus/casas especiais
segue. Próximos do inventário (§3): `mauville_game_corner`
(onde o #41 do autor entra), `pokemon_day_care`,
`pretty_petal_flower_shop`, `pokemon_fan_club`,
`mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` e `seashore_house`, reusando a
linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-oceanic-museum-fase2.png` + `redesign-hoenn-fase2-oceanic-museum.zip` (tileset completo, renders 1F/2F novo × vanilla, `work/verificacao.py` + libs e, como você pediu, stats/mapeamento/seams/montagem dentro do zip). Obrigado pelas revisões das v2 e do lote 2 — ginásios 8/8, anotado. Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `mauville_game_corner` (onde o #41 do autor entra), já iniciei; se preferir outra ordem, avisa.
