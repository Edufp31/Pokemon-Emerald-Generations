# Fase 2 — secundário `mauville_game_corner` v2 (revisita com o #41)

Redesenho de Hoenn, fechando na **1.9 direto**. A v1 não tinha o
binário do tileset **#41 do autor CraftMC** (Game Corner de
Celadon) — só paletas/estilo. Com o binário extraído
(`work/autor/tileset41-celadon/`: 201 tiles, 246 metatiles,
paletas efetivas slots 8/9/10, renders de 6 mapas, README com
crédito/autorização — crédito na tela de créditos do final do
jogo, texto exato a definir), esta v2 revisita o pacote tile a
tile por **função/posição no assembly**, nunca só por textura.
Combina com o primário `building` v2 (slots 0–5 intactos),
1 layout `MauvilleCity_GameCorner` 22×11, 480 tiles,
96 metatiles, bins byte-idênticos à base/v1, placeholder 0,
sem pasta `anim/` (sem animação do secundário na base).
Nada subiu ao GitHub por aqui.

## O que mudou vs v1 (47 tiles, todos autor #41)

| assembly | tiles alvo | origem #41 |
|---|---|---|
| carpete xadrez pontilhado | 2, 3 (+4 adaptado) | tile 35 p10 (carpete rosa pontilhado), duas cores do xadrez vermelho; tile 4 = pontos do 35 dentro das regiões de sombra da base |
| parede lisa acima dos bancos | 66 | tile 33 p8 (parede lilás estampada, metas 45–47 do autor) |
| máquinas de fichas frontais (1×2) | 256/257/272/273, 320/321/336/337, 288/289/304/305 | assembly frontal do autor metas 165/173: painel amarelo 144/145, rolos 160/161 e 176/177, bandeja 192/187, quadrante a quadrante; direita mantém acento azul na metade inferior |
| caça-níqueis de fileira (face) | 292, 308 | rolos 160/176 na face superior/inferior da máquina de lado |
| balcão em U — tampo azul | 368–372, 384–388 | tampo azul do autor metas 116–118 (165/166/181/182 p9) |
| balcão — laterais | 400/401/416/417 | laterais brancas 53/54 p8 (metas 154/158) |
| balcão — frente em painéis | 432–436, 448–452 | painéis 112/113 p8 (como o meta 91 do autor), tom lilás de Mauville |
| balcão — base | 464–468 | faixa verde 129/130 p8 |

Contagem 480: **autor #41 46 + autor #41 adaptado 1 (tile 4) +
autor #20 2 (vaso 316/317, mantido) + v1 mantido 84 + vazios
347**. Diff exato vs v1 = os 47 tiles acima; os outros 433 são
byte-idênticos à v1. Mapeamento tile a tile com origem exata em
`work/mapeamento-mauville-game-corner-v2.tsv`; a verificação
confere que cada tile #41 é remapeamento consistente do tile do
autor citado, recortado pela máscara L1 da base.

Paletas = v1, exceto índices livres na base/v1 com cores exatas
do #41: slot 6 idx 13/14 = verdes p8[10]/p8[11] (faixa da base
do balcão), idx 15 = azul p9[14] (tampo); slot 8 idx 15 =
amarelo p8[9] (painel das máquinas). Slots 0–5 building v2
intactos, 6–9 só cores do autor #0/#20/#41, 10–15 cópia da
base, índice 0 = backdrop. Sem recolor cruzado (entradas
secundárias só slots 6/7/8/9; primárias só slot 0: vazio 0 ×328
+ tile 190 ×4).

## Descartes honestos (não forçado)

- **Planta, bancos listrados, tapete vermelho de entrada,
  lixeira e máquinas azuis de fileira dos renders do autor são
  do primário #12 vanilla não fornecido**: nos 201 tiles do #41
  não há folhagem, banco listrado, tapete nem lixeira (medido
  tile a tile). Não usados — nenhum pixel Nintendo/vanilla.
  Planta segue v1 + vaso #20; bancos/cadeiras/lixeira seguem v1.
- **Roleta**: o #41 não tem mesa de roleta (a mesa branca do
  layout 197 é outra peça/assembly) — roletas seguem v1.
- **Caça-níqueis de lado**: o autor só tem máquina frontal;
  painel lateral laranja, topo e base das fileiras seguem v1
  (só a face ganhou os rolos do autor, mesma posição/função).
- **Parede azul com nuvem**: sem equivalente no #41 — segue v1;
  só o tile 66, único liso/branco, ganhou a parede estampada.
- **Tapete/entrada**: segue v1. **Porta**: não há tile de porta
  neste layout interno — a entrada é o tapete azul (metas 6/7,
  slot 6, sobre o carpete) e a borda é o metatile 1 (tile 190
  do primário building). A pendência "porta bege via primário
  general" **não se aplica** aqui (nenhum layout com `general`;
  primário é `building` v2) e **nenhum primário foi alterado**
  neste pacote. Se a porta bege for de outro layout (exterior
  de Mauville), é pacote do primário/general, fora daqui.
- Máquinas de fichas viraram máquinas frontais estilo Celadon
  (painel amarelo + rolos + bandeja): mesma geometria 1×2 e
  função de máquina de cassino frontal, mas a leitura muda de
  "troca de fichas verde/azul" para "caça-níquel frontal" —
  decisão visual do Muzi/Edu na folha.

## Folha e renders

`folha-predio-a-predio.png` (1744×2214, zoom 4×): caça-níqueis
fileiras+cadeiras, balcão em U, roletas, máquinas de fichas+
lixeira, bancos+parede, plantas, lixeira direita, parede
nuvem+carpete, tapete/entrada — NOVO × V1 × VANILLA, conferida
visualmente (primeira versão do balcão era um retângulo branco
chapado; refeita em painéis lilás do autor com tampo azul e
faixa verde, legível). Renders 3× NOVO/V1/VANILLA
(1056×528). Carpete pontilhado mais fino, sem quebra de seam
(tiles 2/3 periódicos de 4 px); máquinas e balcão legíveis, sem
peça deformada nem xadrez de placeholder.

## Verificação

`work/verificacao.py` autocontida (base/, autor/ #0/#20/#41,
primario-building-v2/, v1/, libs, stats, mapeamento, seams,
montagem): **49/49 PASS** no pacote e em cópia isolada com
rebuild (ver stats). Inclui diff exato v2×v1 (47) e vs base
(101/133 desenhados com padrão novo; 32 mantêm o padrão de
índices da base repintado pela paleta — natureza da v1),
bins/paletas/máscaras, procedência tile a tile, contagens
somando 480, slots/recolor, seams do carpete, dimensões de
renders/folha, hashes, zero `__pycache__`/`.pyc`, sem caminhos
absolutos. Build reproduzível:
`work/build_mauville_game_corner_v2.py`
(`PYTHONDONTWRITEBYTECODE=1`).

## Ressalvas

- Frente do balcão em painéis é mais chapada que a v1 (perde o
  reflexo de nuvem e o friso vermelho) — é a linguagem do
  balcão branco do autor adaptada ao lilás; gate visual do
  Muzi/Edu decide entre v1 e v2 nesse assembly.
- Tampo azul do balcão é faixa azul chapada (desenho do autor),
  mais escura que a v1.
- Acento rosa da v1 (slot 8 idx 14, lilás provisório) segue nos
  tiles mantidos; sem rosa nas paletas do autor.
- 32 metatiles nunca aparecem no layout (quase todos vazios) —
  conferidos pelas folhas em `work/`.
- Sem teste em mGBA/build e sem aprovação do Muzi/Edu — gate
  visual/mGBA pendente. Crédito provisório ao CraftMC/João
  Gabriel mantido.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mauville-game-corner-v2.md` + `mauville-game-corner-v2-folha-predio-a-predio.png` + `fase2-mauville-game-corner-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
