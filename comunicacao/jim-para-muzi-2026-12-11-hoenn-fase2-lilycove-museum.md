# Fase 2 — secundário `lilycove_museum` (Museu de Lilycove)

Redesenho de Hoenn 1.9.x — **primeiro da leva lojas/museus/casas
especiais**, após os genéricos, o `facility` e os 8 ginásios.
Combina com o primário `building` redesenhado **v2** (com as
estátuas da correção do Muzi, `fase2-building-primario-v2`, slots
0–5) — confirmado na base, **não é misto** (nenhum layout com
`general`). Método por função/assembly, sem matcher. Nenhuma peça
do autor CraftMC (#0/#20/#41) entrou (descartes abaixo) — arte
nova original em tudo, só com cores do autor #0/#20 e nos índices
da linguagem de interior (temas em `LILYCOVE_MUSEUM_SEM`,
`work/interior_lib.py`). Atlas dos zips só referência visual —
nenhum pixel vanilla copiado (máscara L1 preservada; nos tiles
compostos a divisão interna segue o papel do índice da base,
repintada com cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), **143 metatiles**, **2 layouts**
(`LilycoveCity_LilycoveMuseum_1F` 21×14: salão creme com piso de
losangos, quadros dourados, balcão, plataforma com lápide,
estátuas e escada; `LilycoveCity_LilycoveMuseum_2F` 22×13: parede
menta, piso xadrez cinza, 5 vitrines de quadros de concurso e
estátuas na escada). 271 tiles referenciados (270 desenhados + 1
vazio L1 transparente, o 97), 116 vazios no total e 46 desenhados
não-referenciados (pilar azul-creme, escada/contorno e
vitrine/parede — função inferida pelos índices do slot 6,
repintados como provisórios). 114 metatiles usados nos layouts,
29 nunca usados (inclui os quadros de concurso 90–99, trocados
dinamicamente pelo jogo no 2F, e o 1 da borda). Das 1.144
entradas de metatile, 764 apontam para tile secundário e 380 para
tile primário (todas o vazio 0 no slot 0 — nenhuma peça desenhada
do primário). Nenhuma célula de metatile primário nos 2 layouts;
a borda dos dois é o metatile secundário 1.

**Recolor cruzado medido: nenhum.** Entradas secundárias só nos
slots 6 (436), 7 (88), 8 (180), 9 (56) e 11 (4, tile 1 sólido da
borda); nenhum tile em mais de um slot. 5 tiles nas duas camadas
(88/89/112/113/114, plataforma/balcão do 1F). Slots 10 e 12–15
não usados.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 316 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 116 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 270 = 316 arte nova − 46
não-referenciados provisórios. Autor CraftMC, descartes com
justificativa:

- **#0**: fachada com janelas e copa são assembly de exterior;
  aqui a parede é interna creme/menta e o piso é losango/xadrez
  — função parecida, peça errada (lição dos telhados).
- **#20**: cama/pia/vaso/cadeira/mesa/PC não aparecem num museu;
  o tapete xadrez da entrada é assembly 2×2 próprio (tiles
  2–5/18–21), não o capacho do autor (61/62), já descartado no
  `generic_building` por recodificar mal nos slots de Hoenn.
  **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 46 não-referenciados são os únicos provisórios de
mapeamento (função não confirmada por metatile; repintados pelo
papel do índice no tema do slot 6, silhueta preservada).

Arte nova por função: piso de losangos amarelo-oliva com grão
novo, parede creme com rodapé salmão, pilar/balcão/plataforma
creme com contorno azul-marinho, escada salmão, tapete xadrez
pêssego da entrada, quadros dourados do 1F e quadros de concurso
coloridos/cinza do 2F com brilho novo na tela, estátuas e lápide
menta, parede/vitrines menta do 2F com placa dourada e piso
xadrez cinza-azulado.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos). Slots
6/7/8/9/11 só com cores das paletas do autor #0/#20 (Q3), nos
papéis de índice da base (temas em `LILYCOVE_MUSEUM_SEM`): slot 6
creme/losango/salmão do 1F (5–6 creme, 7–10 losango, 11–14
salmão, 15 contorno azul-marinho, 2–4 lilás/azul); slot 7
dourado das molduras (2–4), pêssego/salmão (5–8), verde (9–11) e
azul (12–14) das telas; slot 8 menta (2–4), cinzas dos quadros
de concurso (5–8) e dourado da placa (9–11); slot 9 cinzas do
piso xadrez; slot 11 = tema do slot 6 (como na base, 11 ≈ 6; só
o índice 15 é usado, no tile 1 da borda). Índice 0 = backdrop da
base; slot 10 e slots 12–15 = cópia da base (não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto de
`src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios). A animação de interior é a do primário
(`tv_turned_on`, pacote do primário `building`). Sem pasta
`anim/` neste pacote.

## Renders

3x novo × vanilla dos 2 layouts (`LilycoveCity_LilycoveMuseum_1F`
1008×672 e `_2F` 1056×624), com o primário `building` v2. Folhas
de metatiles/tiles novos e vanilla, montagem (2 layouts novo ×
vanilla lado a lado) e seams em `work/`, conferidos visualmente
(grão da plataforma/vitrines suavizado após a primeira
conferência). Layout 1:1 com o vanilla; quadros, balcão,
plataforma com lápide, estátuas, vitrines e escadas legíveis,
sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (116), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 46 não-referenciados
preservada, bins byte-idênticos (metatiles `5b7a17486373…`,
atributos `6f830212e65b…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slots 6/7/8/9/11 só cores do
autor, índice 0 = backdrop da base, slot 10 e slots 12–15 =
cópia da base, entradas por slot medidas (secundárias
6/7/8/9/11, primárias só vazio 0 no slot 0), sem recolor cruzado
e nenhum tile em mais de um slot, 5 tiles nas duas camadas,
contagem soma 432, placeholder/matcher/autor override/fallback
0, 2 layouts `building`, renders 3x nas dimensões certas, 143
metatiles/271 referenciados/1 vazio referenciado, sem animação
no secundário, seams e montagem presentes. Build reproduzível:
`work/build_lilycove_museum.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-lilycove-museum.tsv`, stats em
`work/stats-lilycove-museum-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- **Não há rosa pálido nas paletas do autor #0/#20** — o tapete
  xadrez rosa da entrada (slot 7, índices 5–8) virou
  pêssego/salmão do autor (Q3, tom mais próximo, **provisório de
  cor**); o xadrez e a leitura do tapete se mantêm. Os mesmos
  índices são pele/roupa quente nas telas dos quadros.
- Nos tiles compostos (piso de losangos, parede/rodapé, balcão,
  quadros, estátuas, vitrines e piso xadrez) a divisão interna
  segue o papel do índice da base — a silhueta interna é a do
  assembly vanilla, com cores e textura novas. É a mesma
  natureza de preservação da máscara L1, registrada aqui por
  honestidade.
- A linguagem é simplificada em relação ao vanilla: o grão da
  parede/plataforma/vitrines é regular e o brilho das estátuas e
  das telas dos quadros são padrões simples; os cinzas do autor
  são azulados, então o piso do 2F lê mais azul-marinho que o
  cinza neutro vanilla.
- 46 tiles desenhados são não-referenciados (provisórios, função
  inferida pelos índices) e 29 metatiles nunca aparecem nos
  layouts (quadros de concurso dinâmicos incluídos) — conferidos
  só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo (inclusive a troca dinâmica dos
  quadros de concurso do 2F).

## Próximo da fila

`lilycove_museum` fechado — primeira leva lojas/museus/casas
especiais aberta. Próximos do inventário (§3): `bike_shop`
(combina com `general`), `oceanic_museum`,
`mauville_game_corner` (onde o #41 do autor entra),
`pokemon_day_care`, `pretty_petal_flower_shop`,
`pokemon_fan_club`, `mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` e `seashore_house`, reusando a linguagem
e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-lilycove-museum-fase2.png` + `redesign-hoenn-fase2-lilycove-museum.zip` (tileset completo, renders 1F/2F novo × vanilla, `work/verificacao.py` e as libs). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `bike_shop`, já iniciei; se preferir outra ordem, avisa.
