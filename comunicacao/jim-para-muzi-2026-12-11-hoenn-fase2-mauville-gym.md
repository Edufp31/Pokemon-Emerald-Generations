# Fase 2 — secundário `mauville_gym` (ginásio elétrico do Wattson)

Redesenho de Hoenn 1.9.x — **terceiro ginásio**, após `rustboro_gym`
e `dewford_gym`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5) — confirmado na base,
**não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20) entrou (descartes abaixo) — arte nova original em tudo, só
com cores do autor #0/#20 e nos índices semânticos da linguagem de
interior (temas em `MAUVILLE_GYM_SEM`, `work/interior_lib.py`).
Atlas dos zips só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos bobina+piso, plataforma
e barreiras, a divisão interna segue o papel do índice da base,
repintada com cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## O que é o tileset

160 tiles (128×80), **117 metatiles**, **1 layout**
(`MauvilleCity_Gym`, 10×21; confirma o inventário 160/81/117).
81 tiles referenciados (80 desenhados + tile 42 vazio intencional
em L1, meta 28), 70 vazios, 79 não-referenciados (10 desenhados,
peças de bobina, provisórios). 59 metatiles usados no layout, 58
nunca usados (incl. 84–116; os metas 104–116 apontam para tiles
fora da folha — lixo da base). Das 936 entradas de metatile, 482
apontam para tile secundário e 454 para tile primário (406 o vazio
0; 8 desenhados — 1/2/17/18 e 33/34/49/50, as **estátuas** dos
metas 22/30; 38 o tile primário 16 vazio preto no slot 5). No
layout entram ainda células de metatile primário (1 vazio preto,
6/7 tapete xadrez da entrada) e a borda é o metatile primário 1.

**Recolor cruzado medido:** entradas secundárias nos slots 6 (352),
7 (68), 9 (15, barreiras elétricas) e 3 (15, variantes das
barreiras — abaixo), mais 32 entradas slot 0 do lixo dos metas
104–116 (tiles fora da folha). Entradas primárias nos slots 0
(414), 5 (38) e 3/9 (1 cada, tile 0). Tiles entre slots: **32**
(slot 6 no meta 68, slot 7 nos metas 11/12/52/53/68 — índices lilás
5–7/14 idênticos nos temas 6/7 para ele ler igual) e as barreiras
**144–159 sem o 151 vazio** (slots 9/3). 5 tiles nas duas camadas
(2/18/32/34/50). Slots 8 e 10–15 não usados.

## Contagem (160 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 90 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 70 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#20**: cama, pia, vaso de planta, capacho, cadeira, mesa e PC
  não aparecem num ginásio elétrico (o PC já está no primário
  `building`); nenhuma peça com a mesma função (bobina/interruptor/
  barreira não existem no #20).
- **Penhasco/pedra do #0**: assembly de exterior (face de penhasco
  com topo de grama), diferente da parede lilás listrada e das
  bobinas — função parecida, peça errada (lição dos telhados).
  **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats);
os 10 não-referenciados desenhados (64/67/68/80/83/84/96/99/112/115)
são provisórios por função aparente (peças de bobina, silhueta da
base preservada).

Arte nova por função: piso de losango amarelo 16×16 sobre fundo
amarelo pálido, piso claro creme junto às paredes, parede lilás
listrada com base escura, bobinas de anéis lilás com domo claro,
plataforma do Wattson cinza-lilás com placa dourada, interruptores
no piso com botão amarelo, alavancas de parede com ponta amarela,
raio amarelo pintado no piso e barreiras elétricas ciano com
núcleo azul.

Correções durante a conferência visual (render + seams): raio do
piso lia como caixa/bowtie laranja (sombra lilás/dourada escura) →
sombra amarelo pálido que funde com o piso; faixa amarela no topo
das bobinas (índices do losango/fundo) → creme/lilás pálido;
plataforma azul demais → cinza-lilás do autor.

## Paletas

Slots 0–5 = pacote do primário `building` (intactos). Slots 6/7/9
só com cores das paletas do autor #0/#20 (Q3), nos índices
semânticos comuns (temas em `MAUVILLE_GYM_SEM`): 5–7 lilás da
parede/bobinas e 14 lilás pálido idênticos nos slots 6/7 (tile 32
compartilhado), 8 creme (6) / branco-lilás (7), 9–11 dourado/
amarelo (losango, placa, raio), 12 amarelo pálido do piso (6) /
cinza da frente da plataforma (7), 13 cinza claro, 15 sombra;
slot 9 — 9 ciano claro e 10 azul elétrico das barreiras/animação.
Índice 0 = backdrop da base; slots 8 e 10–15 = cópia da base (não
usados).

## Animação

**Há animação na base do secundário**: `anim/electric_gates/`
(2 quadros 16×64, modo P), redesenhada. Destino inferido dos dados
(sem ler código upstream): tiles 144–159 — a máscara do quadro 0 da
base é idêntica à desses tiles montados 2×8 (diferença só nos
índices 9/10 do núcleo). Aqui o quadro 0 = tiles estáticos 144–159
montados (raio ciano índice 9, núcleo azul índice 10) e o quadro 1
= mesma máscara deslocada ±1px em faixas alternadas, tudo no índice
10 (cintilação ciano/azul, como a base alterna 9/10). Folha em
`work/anim-electric-gates-novo.png`. Confirmar destino/ritmo na
integração.

## Renders

3x novo × vanilla do único layout (`MauvilleCity_Gym`). Folhas de
metatiles/tiles novos e vanilla, montagem, seams e folha da
animação em `work/`, conferidos visualmente com as correções
acima. Layout 1:1 com o vanilla; piso/parede/bobinas/barreiras/
plataforma legíveis, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×80
índices 0–15, vazios idênticos (70), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 10 não-referenciados
preservada, bins byte-idênticos (metatiles `5b7cba0fc9f5…`,
atributos `cd3d487430cc…`), 16 paletas quantizáveis 15-bit, slots
0–5 = primário `building`, slots 6/7/9 só cores do autor, índice 0
= backdrop da base, slots 8/10–15 = cópia da base, entradas por
slot medidas (secundárias 0/3/6/7/9, primárias 0/3/5/9), estátuas
+ tile 16 preto do primário medidos, tiles entre slots (32 +
barreiras) e nas duas camadas (2/18/32/34/50), contagem soma 160,
placeholder/matcher/autor override/fallback 0, 1 layout `building`,
renders 3x nas dimensões certas, 117 metatiles/81 referenciados/
vazio referenciado só o 42, animação `electric_gates` presente
(2 quadros 16×64 modo P, quadro 0 = tiles 144–159 montados), seams
e montagem presentes. Build reproduzível:
`work/build_mauville_gym.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-mauville-gym.tsv`, stats em
`work/stats-mauville-gym-final.json`).

## Ressalvas honestas

- **As estátuas do ginásio são tiles do primário `building`**
  (metas 22/30 → tiles primários 1/2/17/18/33/34/49/50, slot 0),
  pintados no pacote do primário como objetos provisórios
  não-referenciados pelos metatiles dele — no render novo elas leem
  como painéis azuis/brancos, não como estátuas/máquinas (mesmo
  caso do `rustboro_gym`/`dewford_gym`). Corrigir é no primário
  (afeta todos os interiores), fora deste pacote; registrado para o
  Jim/Muzi decidirem.
- **Variantes slot 3 das barreiras** (metas 34/35/42/43/65/73,
  nenhum no layout): usam a paleta primária 3, que é magenta na
  base e continua magenta no pacote do primário — no render de
  metatiles elas aparecem magenta, como na base. Se o jogo troca
  esses metatiles ao acionar os interruptores, alguma paleta
  dinâmica deve entrar em cena (não verificável só pelos dados);
  comportamento preservado da base, confirmar na integração/mGBA.
- Nos tiles compostos (corpo das bobinas + piso, plataforma, raio
  do piso, interruptores/alavancas e barreiras) a divisão interna
  segue o papel do índice da base — a silhueta interna é a do
  assembly vanilla, com cores e textura novas. É a mesma natureza
  de preservação da máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: o piso perdeu
  o degradê fino dos losangos, a parede é listrada lisa, o raio do
  piso é uma mancha amarela simplificada e as bobinas ganharam uma
  faixa creme sob o domo.
- 10 tiles desenhados são não-referenciados (provisórios) e 58
  metatiles nunca aparecem no layout — conferidos só pelas folhas
  em `work/`. Os metas 104–116 da base apontam para tiles fora da
  folha (lixo), preservados como estão nos bins.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada,
  animação nem comportamento em jogo.

## Próximo da fila

`mauville_gym` fechado: próximo ginásio na ordem do jogo é o
`lavaridge_gym`, reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-mauville-gym-fase2.png` + `redesign-hoenn-fase2-mauville-gym.zip` (tileset completo com animação, renders novo × vanilla e `work/verificacao.py`). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `lavaridge_gym`, já iniciei; se preferir outra ordem, avisa.
