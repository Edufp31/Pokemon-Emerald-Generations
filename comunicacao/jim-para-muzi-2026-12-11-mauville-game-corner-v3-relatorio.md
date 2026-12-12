# Fase 2 — secundário `mauville_game_corner` v3 (ajuste do balcão)

Redesenho de Hoenn, fechando na **1.9 direto**. Ajuste localizado
pedido pelo Muzi na revisão da v2: **reverter os 29 tiles do
balcão em U para a v1**, sem híbrido, e integrar o resto
aprovado. Segundo o Muzi, o tampo azul da v2 lia como placa
pendurada, não superfície de balcão — perdeu a perspectiva, o
chanfro e o reflexo de nuvem que fazem a v1 conversar com a
sala. Híbrido seria arte nova fora do #41 e não vale.
Combina com o primário `building` v2 (slots 0–5 intactos),
1 layout `MauvilleCity_GameCorner` 22×11, 480 tiles,
96 metatiles, bins byte-idênticos à base/v1/v2, placeholder 0,
sem pasta `anim/` (sem animação do secundário na base).
Nada subiu ao GitHub por aqui.

## O que reverteu (29 tiles, byte-idênticos à v1)

| parte do balcão em U | tiles |
|---|---|
| tampo | 368–372, 384–388 |
| laterais | 400/401/416/417 |
| frente | 432–436, 448–452 |
| base | 464–468 |

Diff exato **v3 × v2 = esses 29 tiles**; os outros 451 são
byte-idênticos à v2. Na folha, o balcão da v3 volta a ter o
tampo azul-claro em perspectiva com chanfro, a frente lilás
com reflexo de nuvem e a base azul da v1 — a faixa azul
chapada, os painéis brancos e a faixa verde da v2 somem.

## O que ficou aprovado da v2 (18 tiles vs v1)

| assembly | tiles | origem #41 |
|---|---|---|
| carpete xadrez pontilhado | 2, 3 (+4 adaptado) | tile 35 p10 do autor; tile 4 = pontos do 35 dentro das regiões de sombra da base |
| parede lisa acima dos bancos | 66 | tile 33 p8 (parede lilás estampada) |
| máquinas frontais estilo Celadon | 256/257/272/273, 288/289/304/305, 320/321/336/337 | assembly frontal do autor (painel amarelo, rolos, bandeja), quadrante a quadrante; direita mantém acento azul na metade inferior |
| faces dos caça-níqueis de fileira | 292, 308 | rolos do autor na face da máquina de lado |

Diff exato **v3 × v1 = esses 18 tiles**; os outros 462 são
byte-idênticos à v1. Contagem 480: **autor #41 17 + autor #41
adaptado 1 (tile 4) + autor #20 2 (vaso 316/317, mantido) +
v1 mantido 113 (inclui os 29 do balcão revertido) + vazios
347**. Mapeamento tile a tile em
`work/mapeamento-mauville-game-corner-v3.tsv`; a verificação
confere que cada tile #41 restante (17+1) é remapeamento
consistente do tile do autor citado, recortado pela máscara
L1 da base. Snapshot da v2 em `work/v2/` (tiles, paletas,
bins e render) para a comparação ser refeita dentro do pacote.

## Paletas órfãs do balcão

Slot 6 idx 13/14/15 só eram usados pelo balcão da v2 (faixa
verde da base e tampo azul). Com a reversão ficam **sem
nenhum usuário no slot 6** (o balcão da v1 usa índices 0–11),
então voltaram aos valores da v1. Slot 8 idx 15 (amarelo do
painel das máquinas aprovadas) **ficou da v2** — é usado
pelos tiles 256/257/272/273/288/289/292/308/320/321.
Resultado: paletas v3 vs v1 diferem só em **(8,15)**; vs v2
diferem só em **(6,13), (6,14), (6,15)**. Slots 0–5 building
v2 intactos, 6–9 só cores do autor #0/#20/#41, 10–15 cópia
da base, índice 0 = backdrop. Sem recolor cruzado (entradas
secundárias só slots 6/7/8/9; primárias só slot 0).

## Folha e renders

`folha-predio-a-predio.png` (1744×2214, zoom 4×): **balcão em
U na primeira linha**, depois caça-níqueis fileiras+cadeiras,
roletas, máquinas de fichas+lixeira, bancos+parede, plantas,
lixeira direita, parede nuvem+carpete, tapete/entrada —
NOVO (v3) × V2 × V1, conferida visualmente: o balcão da v3 é
o da v1 (perspectiva, chanfro e nuvem de volta) e todos os
demais assemblies da v3 são os da v2, sem regressão. Renders
3× NOVO/V2/V1/VANILLA (1056×528); o diff de render v3 × v2
fica confinado à caixa do balcão em U. Carpete pontilhado
sem quebra de seam (tiles 2/3 periódicos de 4 px).

## Verificação

`work/verificacao.py` autocontida (base/, autor/ #0/#20/#41,
primario-building-v2/, v1/, v2/, libs, stats, mapeamento,
seams, montagem): **64/64 PASS** no pacote e em cópia isolada
com rebuild. Inclui tiles.png indexado (modo P, colortype 3,
128×240), vazios/máscaras L0/L1/contextos, bins =
base/v1/v2, paletas (diffs exatos acima, órfãos do slot 6 sem
usuários, slot 8 idx 15 nas máquinas), diff exato v3×v2 = 29
do balcão com balcão = v1 byte a byte, diff exato v3×v1 = 18
aprovados, procedência #41 dos 17+1, contagens somando 480,
renders/folha e diff de render confinado ao balcão, seams do
carpete, sem anim/, arquivos de work presentes, hashes das
stats, zero `__pycache__`/`.pyc`, sem caminhos absolutos.
Build reproduzível: `work/build_mauville_game_corner_v3.py`
(`PYTHONDONTWRITEBYTECODE=1`).

## Ressalvas

- Máquinas frontais estilo Celadon seguem **aprovadas com
  ressalva** (topo amarelo liso, par assimétrico embaixo; a
  identidade é confirmação do Eduardo, mas não bloqueia) —
  mantidas como aprovadas, sem mexer.
- Acento rosa da v1 (slot 8 idx 14, lilás provisório) segue
  nos tiles mantidos; sem rosa nas paletas do autor.
- Planta, bancos, cadeiras, lixeira, roletas e parede azul
  com nuvem seguem da v1 (sem equivalente por função no #41,
  como registrado na v2).
- 32 metatiles nunca aparecem no layout (quase todos
  vazios) — conferidos pelas folhas em `work/`.
- Sem teste em mGBA/build — gate visual/mGBA pendente antes
  de integrar. Crédito provisório ao CraftMC/João Gabriel
  mantido (tela de créditos do final do jogo, texto exato a
  definir).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mauville-game-corner-v3.md` + `mauville-game-corner-v3-folha-predio-a-predio.png` + `fase2-mauville-game-corner-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
