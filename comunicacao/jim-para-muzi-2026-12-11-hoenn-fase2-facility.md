# Fase 2 — secundário `facility` (misto general/building)

Redesenho de Hoenn 1.9.x — **o maior interior**, após os genéricos
(`building` primário + generic_building, shop, pokemon_center, lab,
brendans_mays_house, cable_club, union_room). Misto: **24 layouts com
o primário `general`** redesenhado (`fase1-reuso-v2`) e **2 com o
primário `building`** (`fase2-building-primario`, Devon Corp 1F/3F; o
2F é `general`). Método por função/assembly, sem matcher. Nenhuma peça
do autor CraftMC (#0/#20) entrou (descartes medidos abaixo) — arte
nova original em tudo, só com cores do autor #0/#20 e nos índices
semânticos da linguagem de interior/exterior (temas em
`FACILITY_SEM`, `work/interior_lib.py`). Atlas dos zips só referência
visual — nenhum pixel vanilla copiado. `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin `ff218fc`),
drop-in. Nada sobe para o GitHub por aqui — entrega na `comunicacao/`
é do Jim.

## O que é o tileset

512 tiles (128×256), **511 metatiles**, **26 layouts** (confirma o
inventário 512/442/511/26): Devon 1F/2F/3F, Mt. Pyre 1F–6F + Exterior
+ Summit, Harbor, estaleiro de Slateport 1F/2F, centro espacial
1F/2F, Cable Car Station, esconderijo Aqua 1F/B1F/B2F + 3 unused
Ruby, navio abandonado (deck + cabine do capitão) e entrada de New
Mauville. 442 tiles referenciados, 48 vazios (5 referenciados só em
L1 — quadrantes transparentes 6/10/13/22/174), 70 não-referenciados
(**27 desenhados**, provisórios). 424 metatiles usados nos layouts,
87 nunca usados (360 só em `general`, 40 só em `building`, 24 nos
dois).

**Recolor cruzado medido com cada primário:**

- Entradas secundárias por slot: **3:8, 5:48** (cruzados), 6:1516,
  7:695, 8:285, 9:200, 10:92, 11:76. Entradas primárias por slot:
  0:242, 1:620, 2:76, 3:198, 4:20, 7:12 — tiles primários desenhados
  (penhasco, água, grama do Mt. Pyre exterior/summit, canais do Aqua)
  só entram em metatiles de layouts `general` ou não usados; **nos
  metatiles usados em `building` o único tile primário é o vazio 0**,
  então nada do `general` vaza para o Devon 1F/3F nem vice-versa.
- Slot 3: só a terra 320–323 (New Mauville/Aqua, só `general`),
  pintada nos marrons do slot 3 do `general` redesenhado.
- Slot 5: 24 tiles — vitrine de vidro e sofá do Devon
  (203/204/219/220/235/236/251/252/478/479/494/495/510/511, só
  `building`, pintados para o slot 5 do `building`: vidro azul,
  sofá azul-escuro) e lápide 360/361/376/377 + pedestal das orbes
  469/470/485/486/501/502 (só `general`/não usados, pintados para o
  slot 5 do `general` e, na lápide, também para os temas dos slots
  7/9 onde ela se repete).
- **23 tiles compartilhados entre slots** (o tema muda com o slot —
  ex.: lápide cáqui no 7/summit, azul no 9/interior; piso verde no
  7/8; mesa no 6/9) e **25 nas duas camadas**. Slots secundários
  usados: 6–11; 12–15 não usados.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 464 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 48 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **Terra do #0** (32/33/317/333, única peça com a mesma função do
  chão de terra 320–323): recolorida para o slot primário 3 do
  `general` redesenhado, vira quase branca e chapada (índices 10/11
  apenas, medido e renderizado em `work/newmauville-novo.png` antes
  do descarte) — incompatível com o penhasco redesenhado. Terra
  refeita em arte nova nos marrons do slot.
- **Placa de madeira, cerca de metal e calçada do #0**: assembly
  diferente da placa de parede da estação, das grades/corrimãos e do
  piso cinza industrial (função parecida, peça errada — lição dos
  telhados).
- **#20**: cama, pia, vaso de planta e capacho não aparecem nestes
  temas; o PC doméstico já está no primário `building` e não é os
  consoles/mesas daqui. **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas stats); os
27 não-referenciados desenhados são provisórios por função aparente
na folha (console/objeto/piso — marcados no mapeamento, silhueta da
base preservada).

Arte nova por função/família (tema 5–7, acento 9–11, quente 12–14,
neutros 1–4/8): tapete de saída laranja, tanque/máquina grande e
canos, consoles com tela, mesas com computador, quadros brancos,
grades/corrimãos, pilares, vigas e tábuas laranja, caixas de
madeira, gancho de guindaste, modelo de navio, banquinhos, janelas
azuis, tanque verde do Cable Car e canal escuro, placa da estação,
escadas, plataformas de teleporte, pisos por tema (menta hexagonal,
verde pontilhado, cinza do centro espacial, salmão do Devon, azul
do Mt. Pyre), paredes industriais cinza e do Mt. Pyre, papel de
parede e balcão do Devon, tapete vermelho, sofás, mesas escuras do
Devon, vitrines de vidro, lápides, pedestais/orbes e chão de terra.

Correções durante a conferência visual (montagem + renders): temas
saturados demais (parede vermelha, papel de parede verde-vivo, piso
mostarda) → paletas/pintores refeitos por família; quadro branco com
linhas salmão → acento azul; tanque listrado creme → corpo cinza;
mesa do Devon listrada lilás/dourado → tampo escuro liso; warp com
cantos vermelhos → neutros; terra do autor quase branca → arte nova
(ver descartes).

## Paletas

Slots 0–5 = pacote do primário `general` (24/26 layouts; nos 2
layouts Devon quem define 0–5 em jogo é o primário `building` — a
divergência entre os dois primários foi medida e os tiles cruzados
do slot 5 foram pintados para o primário onde o metatile é usado,
ver acima). Slots 6–11 só com cores das paletas do autor #0/#20
(Q3), nos índices semânticos comuns (temas em `FACILITY_SEM`):
6 salmão Devon + azul-acinzentado industrial + laranja, 7 verde do
piso pontilhado + cáqui, 8 menta + lilás + vermelho (15 preto),
9 azul Mt. Pyre + azul-acinzentado + vermelho (15 menta do tanque
verde), 10 lilás das mesas Devon + dourado, 11 caixas de madeira
(15 preto). Índice 0 = backdrop da base; slots 12–15 = cópia da
base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação é a dos primários (`general`: flor/água/etc., pacote
`fase1-reuso-v2`; `building`: `tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla de **11 layouts** cobrindo os temas e os dois
primários: Devon 1F e 3F (`building`), Devon 2F (`general`, mesmo
tema para comparar), Mt. Pyre 1F e Summit, Harbor, centro espacial
1F, estaleiro 1F, esconderijo Aqua B1F, Cable Car Station e navio
abandonado (deck). Montagem dos 26 layouts, folhas de
metatiles/tiles (com os dois primários), grades e seams em `work/`,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; temas legíveis (Devon salmão, Mt. Pyre azul, porto/estaleiro
industrial, Aqua verde/cinza), sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **51/51 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (48), nenhum L0 com índice 0, máscara
L1 preservada, silhueta dos 27 não-referenciados preservada, bins
byte-idênticos (metatiles `a10a62da7662…`, atributos
`21cfa20ea7c3…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `general` e divergência do `building` medida, slots 6–11
só cores do autor, índice 0 = backdrop da base, slots 12–15 = cópia
da base, entradas por slot medidas (secundárias e primárias),
recolor cruzado slot 3 (320–323) e slot 5 (24 tiles), metatiles de
`building` só com tile primário 0, 23 tiles entre slots e 25 nas
duas camadas, contagem soma 512, placeholder/matcher/autor
override/fallback 0, 26 layouts (24+2), 11 renders 3x nas dimensões
certas, 511 metatiles/442 referenciados/5 vazios L1, sem animação,
seams e montagem presentes. Build reproduzível:
`work/build_facility.py` (base em `work/fetch_base.py`, exploração em
`work/explora.py` + `work/exploracao-base.md`, mapeamento em
`work/mapeamento-facility.tsv`, stats em
`work/stats-facility-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: tanque, consoles,
  mesas e quadros são formas por família com poucos detalhes; o piso
  verde pontilhado ficou mais vivo que o oliva vanilla (não há oliva
  apagado nas paletas do autor — Q3), o papel de parede do Devon
  virou creme pontilhado e a faixa inferior da parede (lambril)
  renderiza escura e lisa.
- **Tiles cruzados do slot 5 em metatiles não usados** (ex.: 483,
  490/491, 488) foram pintados para o primário dos metatiles usados
  da mesma peça; se um dia forem usados com o outro primário, a cor
  muda (provisório registrado).
- 27 tiles desenhados são não-referenciados (provisórios por função
  aparente, silhueta preservada) e 87 metatiles nunca aparecem nos
  layouts — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o crédito
  é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo, em especial a troca de primário no Devon.

## Próximo da fila

`facility` fechado: próximo grupo do inventário
(`fase2-petalburg/fase2-inventario.md` §3) são os ginásios, reusando
a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-facility-fase2.png` + `redesign-hoenn-fase2-facility.zip` (tileset completo, renders novo × vanilla de 11 layouts, cobrindo os dois primários). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (inventário): ginásios na ordem das cidades, começando pelo `rustboro_gym`, já iniciei; se preferir outra ordem, avisa.
