# Fase 2 — secundário `mossdeep_game_corner` (Game Corner de Mossdeep)

Redesenho de Hoenn 1.9.x — **décimo da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner`, `pokemon_day_care`,
`pretty_petal_flower_shop`, `pokemon_fan_club`,
`mystery_events_house` e `pokemon_school`. Combina com o
primário `building` redesenhado **v2**
(`fase2-building-primario-v2`, slots 0–5) — confirmado na
base, **não é misto** (nenhum layout com `general`).

**Primeira medição — não é irmã do `mauville_game_corner`:**
mauville tem 480 tiles/96 metatiles; no mesmo índice só
**22/96 tiles idênticos, todos vazios, 0 desenhado**; paletas
iguais só nos slots 10–14 (zerados); **1/53 metatiles
idêntico** (o 0, vazio). É folha própria e bem menor (96
tiles), desenhada por função/assembly na mesma linguagem de
cassino do mauville, sem matcher. Prova refeita na verificação
a partir da base dos dois, copiada para dentro do pacote.

**Sobre o #41 do autor (Game Corner de Celadon):** o zip
`tilesets-interiores-para-jim.zip` **não traz os tiles/metatiles
binários do #41** — só as paletas dele e o render de referência
`mapas/ts41-celadon.png` (confirmado de novo em 2026-12-11:
nenhum zip novo do #41 em `comunicacao/`). Sem o tileset
binário, **nenhum tile do #41 pôde ser reutilizado por
função**; o que entra dele são as **cores únicas dos slots
9/10 dele** (azuis das mesas, marrons/laranjas das madeiras e
bancos) e o estilo, em arte nova original sem copiar pixel —
mesmo caminho do `mauville_game_corner`. Se o Muzi extrair o
#41 binário depois, dá para revisitar o reuso tile a tile.
Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base (pin `ff218fc`), drop-in. Nada sobe para o GitHub por
aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

96 tiles (128×48), **53 metatiles**, **1 layout**
(`MossdeepCity_GameCorner_1F` 12×10: piso de madeira, parede
norte amarela com pilares e vão de porta no centro, quadro na
parede, balcão de madeira com portinhola amarela, máquina de
fichas cinza à direita, duas mesas azuis com bancos
menta/pêssego e tapete xadrez laranja/amarelo na entrada).
70 tiles referenciados (todos desenhados; nenhum vazio
referenciado), 24 vazios no total e 2 desenhados
não-referenciados (7/35). 46 metatiles usados no layout, 7
nunca usados (0/8/43/44/47/51/52 — 0/47 vazios, 8 variante de
piso, 43/44/51/52 variantes da portinhola). Das 424 entradas
de metatile, 306 apontam para tile secundário e 118 para tile
primário (todas o vazio 0). 1 célula de metatile primário no
layout (metatile 4 do `building`, célula (10,1), sob a máquina
— muda junto com o primário, não é deste pacote); borda =
metatile 1 (piso).

**Recolor cruzado medido: presente, pequeno.** 4 entradas
secundárias estão no **slot 0 do primário** (máquina de
fichas, tiles 46/47/54/55, índices 1–4: contorno/cinza/claro/
branco — os papéis alinham com o SEM 0 do `building` v2, então
a máquina lê cinza-azulada sem ajuste de índice). Demais
entradas próprias nos slots 6 (282) e 7 (20); slot 8 é definido
na base (dourado) mas **sem nenhuma entrada**; nenhum tile em
mais de um slot; tile 1 (piso) aparece nas duas camadas.

## Contagem (96 tiles)

| categoria | tiles |
|---|---:|
| arte nova (70 referenciados + 2 não-referenciados) | 72 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 24 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#41 (Game Corner)**: sem tiles binários no zip (só
  paletas + render de referência) — reuso tile a tile
  impossível nesta entrega; entram as cores únicas dele
  (slots 9/10) e o estilo, em arte nova. **Pedido ao Muzi**
  (repetido do mauville): se der para extrair o #41 binário
  (tiles/paletas/metatiles), revisitar mesas/balcão/máquina
  por função.
- **#20**: vaso de planta, cama, pia e PC — as peças já
  reusadas nos interiores anteriores — não têm correspondente
  aqui (sem planta/cama; a máquina de fichas não é o PC do
  #20, e as mesas azuis são assembly 32×32 próprio com bancos
  acoplados). Entram as cores dele (parede amarela, madeiras).
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior — sem peça correspondente. Entram as cores dele
  (menta dos bancos, contorno).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 2 não-referenciados desenhados (7 borda de balcão,
35 canto parede/piso) foram pintados pelo papel do slot 6 e
marcados provisórios no TSV. Arte nova por função: piso de
madeira com grão, parede amarela/pilares, balcão e portinhola,
quadro, bancos menta/pêssego, mesas azuis do #41, máquina de
fichas e tapete xadrez.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos; o
slot 0 pinta a máquina de fichas, recolor cruzado acima).
Slots 6/7 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (temas em
`MOSSDEEP_GAME_CORNER_SEM`, `work/interior_lib.py`): slot 6
piso/balcão de madeira (12–15, marrons do #41) + parede
amarela e portinhola (9/10) + pilares/quadro (11 marrom do
#41) + bancos menta/pêssego (5–8, laranja do #41 no 5) +
tapete xadrez (5/6/9/10); slot 7 mesas azuis (11–15, azuis do
slot 9 do #41) + base dos bancos — índices 5–10 do slot 7 não
são usados por nenhum tile (na base são azul placeholder) e
foram preenchidos com verdes/lilás do slot 10 do #41 por
consistência. Índice 0 = backdrop da base; slots 8–15 =
cópia da base (não usados; o 8 é definido mas sem entradas).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho `mossdeep_game_corner/anim/`).
A animação de interior é a do primário (`tv_turned_on`,
pacote do primário `building`). Sem pasta `anim/` neste
pacote.

## Renders

3x novo × vanilla do layout (`MossdeepCity_GameCorner_1F`,
576×480 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla lado
a lado) e seams em `work/`, conferidos visualmente. Layout
1:1 com o vanilla; parede/pilares, balcão com portinhola,
máquina, mesas azuis, bancos e tapete legíveis, sem xadrez de
placeholder. Piso um pouco mais saturado/oliva que o vanilla
(cores do autor) e tela da máquina cinza-ardósia (slot 0 do
primário v2) em vez do verde-acinzentado vanilla — registrado
nas ressalvas, sem ajuste necessário na conferência.

## Verificações

`work/verificacao.py`: **35/35 PASS** — tiles indexado
128×48 índices 0–15, vazios idênticos (24), nenhum L0
desenhado com índice 0, máscara L1 preservada, desenhados
não-referenciados = [7, 35] com máscara preservada, bins
byte-idênticos (metatiles `31dc51f397e2…`, atributos
`de1159e7bae9…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building` v2, slots 6/7 só cores do autor
#0/#20/#41, índice 0 = backdrop da base, slots 8–15 = cópia
da base, entradas por slot medidas (secundárias 0/6/7,
primárias só slot 0 com vazio 0 ×118), recolor cruzado
46/47/54/55 no slot 0, nenhum tile em mais de um slot, tile 1
nas duas camadas, contagem soma 96, placeholder/matcher/
fallback/autor override 0, mapeamento TSV presente (97
linhas, 7/35 provisórios), 1 layout 12×10 `building`, renders
3x nas dimensões certas, 53 metatiles/70 referenciados/0
vazios referenciados, 46 usados/7 nunca usados, sem animação
no secundário, paletas do #41 no pacote, não-irmandade com o
mauville refeita da base (22/96, todos vazios), folha
redesenhada do mauville no pacote, seams e montagem
presentes. **Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários, base (incl. `mauville_game_corner` da
prova de não-irmandade) e folha redesenhada do mauville
copiados para dentro de `work/`; build + verificação rodados
de uma cópia isolada do pacote em `/tmp`, 35/35 PASS, saída
idêntica. Build reproduzível:
`work/build_mossdeep_game_corner.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-mossdeep-game-corner.tsv`, stats em
`work/stats-mossdeep-game-corner-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- **O #41 não entrou tile a tile** porque o zip não traz o
  tileset binário dele — só paletas e render de referência.
  As cores únicas do #41 (slots 9/10) foram usadas, mas as
  formas (mesas, balcão, máquina) são arte nova no estilo
  dele, não reuso. Revisitar se o binário aparecer.
- Nenhuma peça do autor entra como tile (override 0) — só as
  cores dele. Se o Edu/Muzi quiserem o PC do #20 no lugar da
  máquina de fichas, é troca de função/assembly, não de cor;
  a decisão aqui é não forçar peça de outra função (lição dos
  telhados).
- Nos tiles compostos (piso, parede, balcão, mesas, bancos) a
  divisão interna segue o papel do índice da base — a
  silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da máscara
  L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão e
  brilho são padrões esparsos simples, sem redesenho de forma
  dos móveis; piso mais saturado e tela da máquina
  cinza-ardósia (cores do autor/primário v2).
- Tiles 7/35 (não-referenciados) pintados pelo papel do slot
  6, provisórios — conferidos só pela folha de tiles. 7
  metatiles nunca aparecem no layout (43/44/51/52 são
  variantes da portinhola) — conferidos só pelas folhas em
  `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #41 e pelas cores do
  #0/#20. Sem teste em mGBA/build — renders offline não
  provam paleta carregada nem comportamento em jogo.

## Próximo da fila

`mossdeep_game_corner` fechado — leva lojas/museus/casas
especiais segue para o último do inventário (§3):
`seashore_house`.

**Entrega nesta pasta:** este relatório + `render-mossdeep-game-corner-fase2.png` + `redesign-hoenn-fase2-mossdeep-game-corner.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `seashore_house` (fecha a leva), já iniciei; se preferir outra ordem, avisa. O pedido do #41 binário segue de pé — vale para este e para o `mauville_game_corner`.
