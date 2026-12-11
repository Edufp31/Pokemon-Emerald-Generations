# Fase 2 — secundário `rustboro_gym` (ginásio da Roxanne)

Redesenho de Hoenn 1.9.x — **primeiro ginásio**, após os genéricos de
interior e o `facility`. Combina com o primário `building`
redesenhado (`fase2-building-primario`, slots 0/1/5) — confirmado na
base, **não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20) entrou (descartes abaixo) — arte nova original em tudo, só
com cores do autor #0/#20 e nos índices semânticos da linguagem de
interior (temas em `RUSTBORO_GYM_SEM`, `work/interior_lib.py`).
Atlas dos zips só referência visual — nenhum pixel vanilla copiado.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## O que é o tileset

64 tiles (128×32), **56 metatiles**, **1 layout**
(`RustboroCity_Gym`, 11×20; confirma o inventário 64/49/56).
49 tiles referenciados (48 desenhados + tile 10 vazio intencional
em L1, meta 31), 14 vazios, 15 não-referenciados (2 desenhados,
56/57, provisórios). 53 metatiles usados no layout, 3 nunca usados
(0/54 vazios, 28 topo de plataforma). Das 448 entradas de metatile,
324 apontam para tile secundário e 124 para tile primário (116 o
vazio 0; 8 desenhados — 1/2/17/18 e 33/34/49/50, as **estátuas**
dos metas 30/38, que vêm do primário). No layout entram ainda 2
células de metatile primário (6/7, tapete xadrez da entrada) e a
borda é o metatile primário 1 (vazio preto).

**Recolor cruzado: nenhum secundário em slot primário.** Entradas
secundárias só nos slots 6 (316) e 7 (8), primárias só no slot 0.
O que há é **superfície compartilhada entre slots secundários**:
os tiles 50/51 são a base da parede no slot 6 (mauve) e a face sul
das plataformas elevadas no slot 7 (teal) — pintados nos índices
12/13, que mudam de cor com o slot; são também os únicos tiles nas
duas camadas. Slots 8–15 não usados.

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
  não aparecem num ginásio de pedra (o PC já está no primário
  `building`); nenhuma peça com a mesma função.
- **Penhasco/pedra do #0**: assembly de exterior (face de penhasco
  com topo de grama), diferente da face lisa das plataformas e da
  base da parede (tiles 50/51 compartilhados entre slots 6/7) —
  função parecida, peça errada (lição dos telhados). **#41** (Game
  Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats);
os 2 não-referenciados desenhados (56/57) são provisórios por
função aparente (aro da plataforma da Roxanne, silhueta da base
preservada).

Arte nova por função: piso de pedra creme com losango rosa (motivo
16×16 montado pelos tiles 32/33/48/49/58/59 e seus espelhamentos),
parede rosa-mauve do fundo com cornija e rodapé, faixa rosa sobre
base de pedra, emblema losango dourado/azul da parede (meta 39) com
gancho, plataforma oval da Roxanne (aro de pedra clara, interior
creme com brilhos, placa dourada central) e plataformas elevadas
de arenito (topo salpicado, trim da borda norte, lábio e face sul
teal).

Correções durante a conferência visual (render + seams): piso com
losango a cada 8px (cara de papel de parede) → motivo 16×16;
topo das plataformas em grade → arenito liso salpicado; face sul
verde saturada → teal do autor; parede rosa-avermelhada em tijolo
→ mauve sem junta vertical; placa com grade marrom forte → borda
arenito escura.

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–7 só com cores
das paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `RUSTBORO_GYM_SEM`): 5–7 arenito/dourado, 8 creme, 9–11
rosa-mauve/pêssego, 12–14 mauve-marrom no slot 6 e teal no slot 7
(tiles 50/51), 15 azul do emblema. Índice 0 = backdrop da base;
slots 8–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla do único layout (`RustboroCity_Gym`). Folhas de
metatiles/tiles novos e vanilla, montagem e seams em `work/`,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; piso/parede/plataformas legíveis, sem xadrez de
placeholder.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles indexado 128×32
índices 0–15, vazios idênticos (14), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 2 não-referenciados preservada,
bins byte-idênticos (metatiles `bec136dced2c…`, atributos
`4b151939cc3c…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6–7 só cores do autor, índice 0 =
backdrop da base, slots 8–15 = cópia da base, entradas por slot
medidas (secundárias 6/7, primárias só 0, sem recolor cruzado),
estátuas do primário medidas, 2 tiles entre slots e nas duas
camadas (50/51), contagem soma 64, placeholder/matcher/autor
override/fallback 0, 1 layout `building`, renders 3x nas dimensões
certas, 56 metatiles/49 referenciados/1 vazio L1, sem animação,
seams e montagem presentes. Build reproduzível:
`work/build_rustboro_gym.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-rustboro-gym.tsv`, stats em
`work/stats-rustboro-gym-final.json`).

## Ressalvas honestas

- **As estátuas do ginásio são tiles do primário `building`**
  (metas 30/38 → tiles primários 1/2/17/18/33/34/49/50, slot 0),
  pintados no pacote do primário como objetos provisórios
  não-referenciados pelos metatiles dele — no render novo elas leem
  como painéis azuis/brancos, não como estátuas de pedra. Corrigir
  é no primário (afeta todos os interiores), fora deste pacote;
  registrado para o Jim/Muzi decidirem.
- A linguagem é simplificada em relação ao vanilla: o piso perdeu a
  treliça dourada fina (ficou losango rosa sobre creme), a parede
  do fundo é mauve lisa sem o degradê rosa e a placa da Roxanne é
  dourada lisa sem inscrição.
- 2 tiles desenhados são não-referenciados (provisórios) e 3
  metatiles nunca aparecem no layout — conferidos só pelas folhas
  em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`rustboro_gym` fechado: próximo ginásio do inventário
(`fase2-petalburg/fase2-inventario.md` §3) é o `dewford_gym`,
reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-rustboro-gym-fase2.png` + `redesign-hoenn-fase2-rustboro-gym.zip` (tileset completo, renders novo × vanilla e, a seu pedido, `work/verificacao.py` dentro do zip — vale para os próximos também). Obrigado pela revisão dos exteriores; as duas perguntas de baixa prioridade (tiles apagados e contagem east←west) eu confiro e te respondo sem pressa. Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `dewford_gym`, já iniciei; se preferir outra ordem, avisa.
