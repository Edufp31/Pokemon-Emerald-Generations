# Fase 2 — secundário `mossdeep_gym` (ginásio psíquico da Tate & Liza)

Redesenho de Hoenn 1.9.x — **sétimo ginásio**, após
`rustboro_gym`, `dewford_gym`, `mauville_gym`, `lavaridge_gym`,
`petalburg_gym` e `fortree_gym`. Combina com o primário
`building` redesenhado (`fase2-building-primario`, slots 0/1/5)
— confirmado na base, **não é misto** (nenhum layout com
`general`). Método por função/assembly, sem matcher. Nenhuma
peça do autor CraftMC (#0/#20) entrou (descartes abaixo) — arte
nova original em tudo, só com cores do autor #0/#20 e nos
índices semânticos da linguagem de interior (temas em
`MOSSDEEP_GYM_SEM`, `work/interior_lib.py`). Atlas dos zips só
referência visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles compostos a divisão interna segue o papel
do índice da base, repintada com cores/textura novas — ver
ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

96 tiles (128×48), **117 metatiles**, **1 layout**
(`MossdeepCity_Gym`, 26×36 — salas ligadas por teleportes, setas
e quadrados coloridos do quebra-cabeça, plataforma da Tate &
Liza no canto superior direito com coração sobre ela, estátuas e
entrada embaixo). 65 tiles referenciados (todos desenhados), 31
vazios (0/1/46/66–79/82–95, nenhum referenciado), nenhum
não-referenciado desenhado. 65 metatiles usados no layout, 52
nunca usados (0/11/38/39/42–79/85–87/94/95/101–103/110/111 — a
maioria vazios). Das 936 entradas de metatile, 420 apontam para
tile secundário e 516 para tile primário (484 o vazio 0; 8
desenhados — 1/2/17/18 no meta 4 e 33/34/49/50 no meta 12, as
**estátuas**; 24 o tile primário 16 vazio preto no slot 5). No
layout entram ainda 2 células de metatile primário (6/7, capacho
da entrada) e a borda é o metatile secundário 8 (vazio preto).

**Recolor cruzado medido:** entradas secundárias nos slots 6
(296), 7 (44) e 8 (80) — nenhum tile próprio em slot do
primário. Entradas primárias nos slots 0 (492) e 5 (24).
**16 tiles em mais de um slot** (setas/quadrados 4–7/20–23/
36–39/52–55: a cor do quebra-cabeça muda pelo slot nos índices
6–8 e 13–15, então os índices 1–5 e 9–12 são idênticos nos três
temas); 2 tiles nas duas camadas (34/50); 57 só-L1. Slots 9–15
não usados.

## Contagem (96 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 65 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 31 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#0**: fachada com janelas e copa são assembly de exterior;
  aqui a parede é interna, com faixa de meandro e painel bege —
  função parecida, peça errada (lição dos telhados).
- **#20**: cama/pia/capacho/cadeira/mesa/PC/vaso não aparecem
  num ginásio de teleportes. **#41** (Game Corner) não se
  aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats) e não há tile desenhado não-referenciado — nenhum
mapeamento provisório neste pacote.

Arte nova por função: piso xadrez cinza-lilás com ponto central
novo, parede laranja/salmão com grão novo, faixa de meandro
vermelha/amarela, painel bege com grão claro, placa laranja,
teleportes azuis com brilho diagonal novo, plataforma azul com
centro rosa texturizado e frente com nervura, coração rosa,
setas e quadrados coloridos (amarelo/vermelho no slot 6,
verde/lilás no slot 7, azul no slot 8).

Correção durante a conferência visual: as setas do slot 7
saíram rosa/vermelhas na primeira passada, confundíveis com as
vermelhas do slot 6 → lilás/roxo do autor, distinto das demais
cores do quebra-cabeça.

## Paletas

Slots 0–5 = pacote do primário `building` (intactos). Slots
6/7/8 só com cores das paletas do autor #0/#20 (Q3), nos
índices semânticos comuns (temas em `MOSSDEEP_GYM_SEM`):
índices 1–5 e 9–12 idênticos nos três (contorno, cinza, bege,
branco, ardósia, cinza-lilás do piso); slot 6 vermelho/salmão
(6–8) e amarelo (13–15), slot 7 verde (6–8) e lilás (13–15),
slot 8 rosa/azul-claro (6–8) e azul (13–15). Índice 0 =
backdrop da base; slots 9–15 = cópia da base (não usados).

## Animação

**Não há animação na base do secundário** — árvore recursiva do
pin conferida (`work/base/anim-discovery.json`): nenhum blob em
`data/tilesets/secondary/mossdeep_gym/anim/`. Pacote sem
`anim/`. (Os teleportes são comportamento de mapa, não animação
de tileset.)

## Renders

3x novo × vanilla do layout único (`MossdeepCity_Gym`,
1248×1728). Folhas de metatiles/tiles novos e vanilla, montagem
(novo × vanilla lado a lado) e seams em `work/`, conferidos
visualmente com a correção acima. Layout 1:1 com o vanilla;
parede com meandro, teleportes, plataforma com coração, setas
e quadrados coloridos legíveis, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **29/29 PASS** — tiles indexado 128×48
índices 0–15, vazios idênticos (31), nenhum L0 com índice 0,
máscara L1 preservada, nenhum não-referenciado desenhado, bins
byte-idênticos (metatiles `3f9700c924a1…`, atributos
`9915cb0586b1…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6/7/8 só cores do autor, índice 0 =
backdrop da base, slots 9–15 = cópia da base, entradas por
slot medidas (secundárias 6/7/8, primárias 0/5), estátuas +
tile 16 preto do primário medidos, nenhum tile próprio em slot
do primário, 16 tiles em mais de um slot e 2 nas duas camadas,
contagem soma 96, placeholder/matcher/autor override/fallback
0, 1 layout `building`, renders 3x nas dimensões certas
(1248×1728), 117 metatiles/65 referenciados/nenhum vazio
referenciado, sem animação na base nem no pacote, seams e
montagem presentes. Build reproduzível:
`work/build_mossdeep_gym.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-mossdeep-gym.tsv`, stats em
`work/stats-mossdeep-gym-final.json`).

## Ressalvas honestas

- **As estátuas da entrada são tiles do primário `building`**
  (meta 4 → tiles primários 1/2/17/18; meta 12 → 33/34/49/50,
  slot 0), pintados no pacote do primário como objetos
  provisórios não-referenciados pelos metatiles dele — no
  render novo elas leem como painéis azuis/brancos, não como
  estátuas (mesmo caso dos ginásios anteriores). Corrigir é no
  primário (afeta todos os interiores), fora deste pacote;
  registrado para o Jim/Muzi decidirem.
- **Não há magenta nas paletas do autor #0/#20** — as setas e
  quadrados magenta vanilla (slot 7, índices 13–15) viraram
  lilás/roxo do autor (Q3), mantendo a distinção das outras
  cores do quebra-cabeça. O centro rosa da plataforma ficou
  salmão mais saturado que o rosa pálido vanilla, pelo mesmo
  motivo.
- Nos tiles compostos (parede/meandro, teleportes, plataforma,
  coração, setas, quadrados) a divisão interna segue o papel do
  índice da base — a silhueta interna é a do assembly vanilla,
  com cores e textura novas; inclusive o desenho do meandro e
  do coração mantém a forma por papel. É a mesma natureza de
  preservação da máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: o piso é
  xadrez lilás com ponto central, o grão da parede/painel é
  regular e o brilho do teleporte é diagonal.
- 52 metatiles nunca aparecem no layout (a maioria vazios) —
  conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

`mossdeep_gym` fechado: próximo ginásio na ordem do jogo é o
`sootopolis_gym`, reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-mossdeep-gym-fase2.png` + `redesign-hoenn-fase2-mossdeep-gym.zip` (tileset completo, renders novo × vanilla, `work/verificacao.py` e as libs, como você pediu). Recebi a revisão dos interiores — obrigado; antes do `sootopolis_gym` faço as 3 correções cirúrgicas (escada do generic_building, plataforma da Roxanne e estátuas no primário building) e te entrego as v2. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
