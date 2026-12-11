# Fase 2 — secundário `lavaridge_gym` (ginásio de fogo da Flannery)

Redesenho de Hoenn 1.9.x — **quarto ginásio**, após `rustboro_gym`,
`dewford_gym` e `mauville_gym`. Combina com o primário `building`
redesenhado (`fase2-building-primario`, slots 0/1/5) — confirmado na
base, **não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20) entrou (descartes abaixo) — arte nova original em tudo, só
com cores do autor #0/#20 e nos índices semânticos da linguagem de
interior (temas em `LAVARIDGE_GYM_SEM`, `work/interior_lib.py`).
Atlas dos zips só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos buraco de vapor+piso,
plataforma e paredes, a divisão interna segue o papel do índice da
base, repintada com cores/textura novas; o piso de tijolo é padrão
novo em coordenadas globais — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## O que é o tileset

64 tiles (128×32), **61 metatiles**, **2 layouts**
(`LavaridgeTown_Gym_1F` e `LavaridgeTown_Gym_B1F`, 17×19 cada).
45 tiles referenciados, 16 vazios (nenhum referenciado), 19
não-referenciados (3 desenhados: 23 buraco de vapor, 38/39 faixa
vermelha — provisórios). 43 metatiles usados nos layouts, 18 nunca
usados (0/3/5/7/13/15/17/23/42/44/45/46/47/50/52/53/54/55). Das 488
entradas de metatile, 333 apontam para tile secundário e 155 para
tile primário (127 o vazio 0; 12 desenhados — 1/2/17/18 nos metas
21/23 e 33/34/49/50 no meta 31, as **estátuas**; 16 o tile primário
16 vazio preto no slot 5). No 1F entram ainda 2 células de metatile
primário (6/7, tapete xadrez da entrada) e a borda dos dois layouts
é o metatile primário 1.

**Recolor cruzado medido:** entradas secundárias só nos slots 6
(291) e 7 (42, paredes do B1F nos metas 40–53). Entradas primárias
nos slots 0 (139) e 5 (16). 10 tiles de parede entre slots 6/7
(1/2/3/16/17/18/19/34/35/50 — índices 1/5 idênticos nos dois temas,
9–12 mudam de quente para rosa, como na base). 10 tiles nas duas
camadas (1/2/3/16/17/18/19/34/35/51). Slots 8–15 não usados.

## Contagem (64 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 48 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 16 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#20**: cama, pia, vaso de planta, capacho, cadeira, mesa e PC
  não aparecem num ginásio de fogo (o PC já está no primário
  `building`); nenhuma peça com a mesma função (buraco de vapor,
  plataforma, faixa decorativa não existem no #20).
- **Tijolo/pedra do #0**: assembly de exterior (parede/telhado de
  prédio), diferente do piso de tijolo visto de cima e das paredes
  creme com faixa vermelha — função parecida, peça errada (lição dos
  telhados). **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats);
os 3 não-referenciados desenhados (23/38/39) são provisórios por
função aparente (buraco de vapor e peças de faixa, silhueta da base
preservada).

Arte nova por função: piso de tijolo em fiadas desencontradas
(padrão novo, período 16×8 p/ seams) + variante clara junto às
paredes/plataforma, buracos de vapor com domo oliva e aro escuro
sobre o piso, paredes/pilares creme com faixa vermelha decorativa
(1F) que vira rosa no B1F pelo slot 7, plataforma da Flannery
laranja com centro creme e frente vermelha, emblema de chama no
piso e faixa de sombra/degrau junto às paredes.

Correções durante a conferência visual (renders + seams): piso
claro demais e bandagem forte entre os dois tijolos → fiada com
brilho só na linha do topo; plataforma listrada (juntas vermelhas)
→ topo laranja liso com centro creme, como o vanilla.

## Paletas

Slots 0–5 = pacote do primário `building` (intactos). Slots 6/7 só
com cores das paletas do autor #0/#20 (Q3), nos índices semânticos
comuns (temas em `LAVARIDGE_GYM_SEM`): 5 marrom escuro
(argamassa/sombra), 6/7/8 tijolo médio/claro/pálido, 9 faixa
vermelha (6) / rosa profundo (7), 10 laranja (6) / rosa (7),
11 creme (6) / creme rosado (7), 12 amarelo pálido (6) / creme (7),
13 sombra marrom, 14/15 oliva dos buracos de vapor. Índices 1/5 e
6–8/13–15 idênticos nos slots 6/7 (paredes compartilhadas leem
igual, só a faixa muda). Índice 0 = backdrop da base; slots 8–15 =
cópia da base (não usados).

## Animação

**Não há animação na base do secundário** — árvore recursiva do pin
conferida (`work/base/anim-discovery.json`): nenhum blob em
`data/tilesets/secondary/lavaridge_gym/anim/`. Pacote sem `anim/`.

## Renders

3x novo × vanilla dos 2 layouts (`LavaridgeTown_Gym_1F` e
`LavaridgeTown_Gym_B1F`). Folhas de metatiles/tiles novos e vanilla,
montagem e seams em `work/`, conferidos visualmente com as
correções acima. Layout 1:1 com o vanilla; piso/paredes/buracos de
vapor/plataforma legíveis nos dois andares, sem xadrez de
placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×32
índices 0–15, vazios idênticos (16), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 3 não-referenciados preservada,
bins byte-idênticos (metatiles `c0f01513c6cb…`, atributos
`94483f94e25e…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6/7 só cores do autor, índice 0 =
backdrop da base, slots 8–15 = cópia da base, entradas por slot
medidas (secundárias 6/7, primárias 0/5), estátuas + tile 16 preto
do primário medidos, 10 tiles entre slots 6/7 e 10 nas duas
camadas, contagem soma 64, placeholder/matcher/autor
override/fallback 0, 2 layouts `building`, renders 3x nas dimensões
certas (816×912), 61 metatiles/45 referenciados/nenhum vazio
referenciado, sem animação na base nem no pacote, seams e montagem
presentes. Build reproduzível: `work/build_lavaridge_gym.py` (base
em `work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-lavaridge-gym.tsv`, stats em
`work/stats-lavaridge-gym-final.json`).

## Ressalvas honestas

- **As estátuas do ginásio são tiles do primário `building`**
  (metas 21/23 → tiles primários 1/2/17/18; meta 31 → 33/34/49/50,
  slot 0), pintados no pacote do primário como objetos provisórios
  não-referenciados pelos metatiles dele — no render novo do 1F elas
  leem como painéis azuis/brancos, não como estátuas (mesmo caso do
  `rustboro_gym`/`dewford_gym`/`mauville_gym`). Corrigir é no
  primário (afeta todos os interiores), fora deste pacote;
  registrado para o Jim/Muzi decidirem.
- Nos tiles compostos (buraco de vapor + piso, plataforma, paredes
  e emblema de chama) a divisão interna segue o papel do índice da
  base — a silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da máscara L1,
  registrada aqui por honestidade. O piso de tijolo (52/53 e
  36/37/48/49) é padrão novo desenhado em coordenadas globais.
- A linguagem é simplificada em relação ao vanilla: o tijolo perdeu
  a variação fina de tom por tijolo, a faixa decorativa virou
  pontinhos regulares e o domo dos buracos de vapor é oliva liso com
  textura discreta.
- 3 tiles desenhados são não-referenciados (provisórios) e 18
  metatiles nunca aparecem nos layouts — conferidos só pelas folhas
  em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo (o lançamento pelos buracos de vapor é
  comportamento/atributo, preservado nos bins byte-idênticos).

## Próximo da fila

`lavaridge_gym` fechado: próximo ginásio na ordem do jogo é o
`petalburg_gym`, reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-lavaridge-gym-fase2.png` + `redesign-hoenn-fase2-lavaridge-gym.zip` (tileset completo, renders novo × vanilla dos 2 layouts e `work/verificacao.py`). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `petalburg_gym`, já iniciei; se preferir outra ordem, avisa.
