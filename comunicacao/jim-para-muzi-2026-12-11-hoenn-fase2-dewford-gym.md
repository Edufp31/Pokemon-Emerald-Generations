# Fase 2 — secundário `dewford_gym` (ginásio lutador do Brawly)

Redesenho de Hoenn 1.9.x — **segundo ginásio**, após o
`rustboro_gym`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5) — confirmado na base,
**não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20) entrou (descartes abaixo) — arte nova original em tudo, só
com cores do autor #0/#20 e nos índices semânticos da linguagem de
interior (temas em `DEWFORD_GYM_SEM`, `work/interior_lib.py`).
Atlas dos zips só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos parede+trim e no
emblema, a divisão interna segue o papel do índice da base,
repintada com textura/cores novas — ver abaixo).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## O que é o tileset

64 tiles (128×32), **69 metatiles**, **1 layout**
(`DewfordTown_Gym`, 18×28). 50 tiles referenciados, todos
desenhados; 14 vazios, todos não-referenciados. 59 metatiles usados
no layout, 10 nunca usados (0, 25, 47, 55, 61–66). Das 552 entradas
de metatile, 346 apontam para tile secundário e 206 para tile
primário (192 o vazio 0; 8 desenhados — 1/2/17/18 e 33/34/49/50, as
**estátuas** dos metas 31/39; 6 o tile primário 16 sólido preto no
slot 5, metas 56–58, topo do mapa). No layout entram ainda 2
células de metatile primário (6/7, tapete xadrez da entrada) e a
borda é o metatile primário 1 (vazio preto).

**Recolor cruzado: nenhum.** Entradas secundárias só nos slots 6
(302) e 7 (44), primárias só nos slots 0 (200) e 5 (6, tile 16
preto do primário). Nenhum tile secundário em dois slots; 4 tiles
nas duas camadas (2, 18, 34, 50). Slots 8–15 não usados.

## Contagem (64 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 50 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 14 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#20**: cama, pia, vaso de planta, capacho, cadeira, mesa e PC
  não aparecem num ginásio lutador (o PC já está no primário
  `building`); nenhuma peça com a mesma função.
- **Penhasco/pedra do #0**: assembly de exterior (face de penhasco
  com topo de grama), diferente das paredes do labirinto (tábuas
  escuras + trim creme) e da faixa de ondas teal — função parecida,
  peça errada (lição dos telhados). **#41** (Game Corner) não se
  aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats) e
não há não-referenciado desenhado — nada provisório neste pacote.

Arte nova por função: piso oliva liso (claro/escuro/sombra da
parede), parede escura de tábuas horizontais com trim creme
ribado nas bordas/cantos do labirinto, face sul listrada
cinza-marinho, faixa de ondas teal com crista creme, plataforma do
Brawly lilás com tatame azul central e cantos laranja, tatames
verde-oliva empilhados ao lado dela e emblema circular
azul/laranja sobre a faixa de ondas.

Correções durante a conferência visual (render + seams): trim
creme pintado sobre a máscara inteira engolia a parede marrom (os
tiles 1/16/17/32/33 e a faixa 2/3 são compostos parede+trim) →
pintor por papel do índice da base, com textura de tábuas nova;
piso com grade de pontinhos → liso; parede com junta vertical
(cara de tijolo) e linhas a cada 4px → tábuas horizontais a cada
8px, marrom mais escuro; frente da plataforma com barras verticais
→ lisa; emblema desenhado como círculo geométrico caía no vazado
da máscara → papel do índice (azul/laranja/contorno).

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–7 só com cores
das paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `DEWFORD_GYM_SEM`): slot 6 — 5–7 piso oliva, 8 creme do
trim, 9–11 marrom da parede, 12–14 teal das ondas, 15 sombra;
slot 7 — 5–7 azul do tatame central, 8 lilás da plataforma, 9–11
laranja (cantos/emblema), 12–14 verde-oliva dos tatames, 15 lilás
pálido. Índice 0 = backdrop da base; slots 8–15 = cópia da base
(não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla do único layout (`DewfordTown_Gym`). Folhas de
metatiles/tiles novos e vanilla, montagem e seams em `work/`,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; labirinto escuro, trim, ondas e plataforma legíveis, sem
xadrez de placeholder.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles indexado 128×32
índices 0–15, vazios idênticos (14), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos não-referenciados (0), bins
byte-idênticos (metatiles `a0bbe2bada66…`, atributos
`73fae923dcc8…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6–7 só cores do autor, índice 0 =
backdrop da base, slots 8–15 = cópia da base, entradas por slot
medidas (secundárias 6/7, primárias 0/5, sem recolor cruzado),
estátuas + tile 16 preto do primário medidos, nenhum tile entre
slots, 4 tiles nas duas camadas (2/18/34/50), contagem soma 64,
placeholder/matcher/autor override/fallback 0, 1 layout
`building`, renders 3x nas dimensões certas, 69 metatiles/50
referenciados/nenhum vazio referenciado, sem animação, seams e
montagem presentes. Build reproduzível:
`work/build_dewford_gym.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-dewford-gym.tsv`, stats em
`work/stats-dewford-gym-final.json`).

## Ressalvas honestas

- **As estátuas do ginásio são tiles do primário `building`**
  (metas 31/39 → tiles primários 1/2/17/18/33/34/49/50, slot 0),
  pintados no pacote do primário como objetos provisórios
  não-referenciados pelos metatiles dele — no render novo elas leem
  como painéis azuis/brancos, não como estátuas de pedra (mesmo
  caso do `rustboro_gym`). Corrigir é no primário (afeta todos os
  interiores), fora deste pacote; registrado para o Jim/Muzi
  decidirem.
- Nos tiles compostos (parede+trim 1/16/17/32/33, faixa 2/3 e
  emblema 22/23/38/39) a divisão interna segue o papel do índice
  da base — a silhueta interna é a do assembly vanilla, com
  textura e cores novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: a parede
  perdeu a ondulação fina das tábuas, o piso é oliva liso sem o
  degradê claro/escuro entre tiles (4/5 e 20/21 ficaram iguais) e
  os cantos laranja da plataforma são só um detalhe.
- 10 metatiles nunca aparecem no layout — conferidos só pelas
  folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`dewford_gym` fechado: próximo ginásio do inventário
(`fase2-petalburg/fase2-inventario.md` §3) é o `mauville_gym`,
reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-dewford-gym-fase2.png` + `redesign-hoenn-fase2-dewford-gym.zip` (tileset completo, renders novo × vanilla e `work/verificacao.py`). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `mauville_gym`, já iniciei; se preferir outra ordem, avisa.
