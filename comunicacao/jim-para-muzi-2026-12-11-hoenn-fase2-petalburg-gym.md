# Fase 2 — secundário `petalburg_gym` (ginásio normal do Norman)

Redesenho de Hoenn 1.9.x — **quinto ginásio**, após `rustboro_gym`,
`dewford_gym`, `mauville_gym` e `lavaridge_gym`. Combina com o
primário `building` redesenhado (`fase2-building-primario`, slots
0/1/5) — confirmado na base, **não é misto** (nenhum layout com
`general`). Método por função/assembly, sem matcher. Nenhuma peça
do autor CraftMC (#0/#20) entrou (descartes abaixo) — arte nova
original em tudo, só com cores do autor #0/#20 e nos índices
semânticos da linguagem de interior (temas em `PETALBURG_GYM_SEM`,
`work/interior_lib.py`). Atlas dos zips só referência visual —
nenhum pixel vanilla copiado (máscara L1 preservada; nos tiles
compostos a divisão interna segue o papel do índice da base,
repintada com cores/textura novas; piso de madeira, face do tatame
e piso da entrada são padrões novos em coordenadas globais — ver
ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

160 tiles (128×80), **224 metatiles**, **1 layout**
(`PetalburgCity_Gym`, 9×112 — as salas temáticas empilhadas num
mapa só: sala do Norman no topo, salas de tatame com borda
vermelha/azul/verde e placa roxa, entrada embaixo). 117 tiles
referenciados, 40 vazios (nenhum referenciado), 43
não-referenciados (3 desenhados: 30 peça de porta, 54/91 peças de
tatame — provisórios). 135 metatiles usados no layout, 89 nunca
usados. Das 1792 entradas de metatile, 665 apontam para tile
secundário e 1127 para tile primário (1109 o vazio 0; 8 desenhados
— 1/2/17/18 no meta 64 e 33/34/49/50 no meta 72, as **estátuas**;
10 o tile primário 16 vazio preto no slot 5). No layout entram
ainda 2 células de metatile primário (6/7, tapete xadrez da
entrada) e a borda é o metatile secundário 8 (vazio preto).

**Recolor cruzado medido:** entradas secundárias nos slots 6 (323),
7 (246) e 8 (96). Entradas primárias nos slots 0 (1117) e 5 (10).
8 tiles de tatame entre slots 7/8 (13/14/15/37/38/39/53/55 —
índices 5/6 idênticos nos dois temas, 7/8 mudam de verde para
azul, como na base; a sala vermelha usa tiles próprios 74–76/90/
92/106–108 no slot 7, borda nos índices 11/12). Nenhum tile nas
duas camadas; 37 só-L1. Slots 9–15 não usados.

## Contagem (160 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 120 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 40 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#20**: o vaso de planta é peça única de chão de casa; aqui o
  arranjo floral é L1 sobre o balcão (114/115, 130/131, 146/147),
  assembly e máscara diferentes. Cama/pia/capacho/cadeira/mesa/PC
  não aparecem num ginásio de tatame.
- **Madeira/painel do #0**: assembly de exterior (parede/telhado),
  diferente do piso de tábuas e do painel de parede interno —
  função parecida, peça errada (lição dos telhados). **#41** (Game
  Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats);
os 3 não-referenciados desenhados (30/54/91) são provisórios por
função aparente (peça de porta e peças de tatame, silhueta da base
preservada).

Arte nova por função: piso de tábuas de madeira com veio discreto
(padrão novo, período 16×8 p/ seams) + coluna de sombra, parede de
painel de madeira com trama, pilares creme, portas cinza-lilás e
cortinas, janela de persiana, salas de tatame com face em xadrez
fino novo e bordas vermelha/verde/azul, placa roxa das salas,
plataforma do Norman (tatame com tapete azul, frente listrada),
halteres na parede, piso amarelo de ladrilho da entrada com ponto
central, estátua/balcão secundário e arranjo floral.

Correções durante a conferência visual (renders + seams): a sala
de tatame vermelho saiu apagada na primeira passada (a borda
11/12 do slot 7 foi tratada como face) → face só nos índices 5/6
nos slots 7/8; piso de madeira lia como tijolo (juntas verticais
fortes) → só linhas de tábua com veio discreto.

## Paletas

Slots 0–5 = pacote do primário `building` (intactos). Slots 6/7/8
só com cores das paletas do autor #0/#20 (Q3), nos índices
semânticos comuns (temas em `PETALBURG_GYM_SEM`): slot 6 madeira
escura/média/tábuas claras/creme, laranja de detalhe, tatame
pálido, cinza-lilás de porta/estátua, azul do tapete/janela;
slot 7 tatame (5/6), verde da borda/flor (7/8), roxo da placa
(9/10), vermelho da borda/vaso (11/12), piso dourado da entrada
(13–15); slot 8 tatame idêntico (5/6) com borda azul (7/8).
Índice 0 = backdrop da base; slots 9–15 = cópia da base (não
usados).

## Animação

**Não há animação na base do secundário** — árvore recursiva do pin
conferida (`work/base/anim-discovery.json`): nenhum blob em
`data/tilesets/secondary/petalburg_gym/anim/`. Pacote sem `anim/`.

## Renders

3x novo × vanilla do layout único (`PetalburgCity_Gym`, 432×5376).
Folhas de metatiles/tiles novos e vanilla, montagem (layout em 4
faixas lado a lado) e seams em `work/`, conferidos visualmente com
as correções acima. Layout 1:1 com o vanilla; salas de tatame
vermelha/azul/verde, placa, portas, plataforma do Norman e entrada
legíveis, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles indexado 128×80
índices 0–15, vazios idênticos (40), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 3 não-referenciados preservada,
bins byte-idênticos (metatiles `82dd758064a1…`, atributos
`5428bdf015d8…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6/7/8 só cores do autor, índice 0 =
backdrop da base, slots 9–15 = cópia da base, entradas por slot
medidas (secundárias 6/7/8, primárias 0/5), estátuas + tile 16
preto do primário medidos, 8 tiles entre slots 7/8 e nenhum nas
duas camadas, contagem soma 160, placeholder/matcher/autor
override/fallback 0, 1 layout `building`, renders 3x nas dimensões
certas (432×5376), 224 metatiles/117 referenciados/nenhum vazio
referenciado, sem animação na base nem no pacote, seams e montagem
presentes. Build reproduzível: `work/build_petalburg_gym.py` (base
em `work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-petalburg-gym.tsv`, stats em
`work/stats-petalburg-gym-final.json`).

## Ressalvas honestas

- **As estátuas da entrada são tiles do primário `building`**
  (meta 64 → tiles primários 1/2/17/18; meta 72 → 33/34/49/50,
  slot 0), pintados no pacote do primário como objetos provisórios
  não-referenciados pelos metatiles dele — no render novo elas leem
  como painéis azuis/brancos, não como estátuas (mesmo caso dos
  ginásios anteriores). Corrigir é no primário (afeta todos os
  interiores), fora deste pacote; registrado para o Jim/Muzi
  decidirem. A estátua/balcão secundário (112/113/128/129/144/145)
  foi repintada normalmente.
- Nos tiles compostos (parede, portas/cortinas, placa, plataforma,
  halteres, arranjo floral) a divisão interna segue o papel do
  índice da base — a silhueta interna é a do assembly vanilla, com
  cores e textura novas; inclusive os glifos da placa das salas
  mantêm o desenho por papel (só a cor mudou). É a mesma natureza
  de preservação da máscara L1, registrada aqui por honestidade. O
  piso de madeira (16/17), a face do tatame e o piso da entrada
  são padrões novos em coordenadas globais.
- A linguagem é simplificada em relação ao vanilla: a trama do
  painel de parede é regular, o veio da madeira é discreto e a face
  do tatame é xadrez fino uniforme.
- 3 tiles desenhados são não-referenciados (provisórios) e 89
  metatiles nunca aparecem no layout — conferidos só pelas folhas
  em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`petalburg_gym` fechado: próximo ginásio na ordem do jogo é o
`fortree_gym`, reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-petalburg-gym-fase2.png` (render inteiro, 9×112 — bem alto) + `redesign-hoenn-fase2-petalburg-gym.zip` (tileset completo, renders novo × vanilla e `work/verificacao.py`). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `fortree_gym`, já iniciei; se preferir outra ordem, avisa.
