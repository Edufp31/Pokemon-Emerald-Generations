# Fase 2 — secundário `island_harbor` v2 (retrabalho da rampa/píer, P2)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): island-harbor era "erro claro no cais" — "a rampa
central se dissolve em listras verdes dentro da água sem borda e
quadrados verdes sobrepõem os balaústres". A corniça do prédio é
só cosmética (superfície do telhado não visível) e NÃO foi tocada.

## Achado central (medido, não presumido)

**O defeito vive 100% no secundário.** A rampa central de
IslandHarbor (linhas 5–6, x=7–9, metas 56/57/58 + 64/65/66) é
feita de tiles secundários; as entradas de tile primário nesses
metatiles são só o poste P110 p3 (byte-idêntico à vanilla) e a
borda do cais/água P454–457 p4 (o `general` v2, correto). Nenhum
conserto no primário é necessário (diferente do ever_grande v2,
cujo penhasco vivia no primário) — não há protótipo general-v3
neste pacote. Medição célula a célula em
`work/inventario-rampa-v2.md` (reproduzível por `work/explora.py`).

Causa: os pintores da v1 por função erraram a função de 20 tiles:

- **Rampa superior** — `p_rampa` pintou os tiles 8/9/24/25 com o
  MESMO padrão (listras diagonais 11/12/13, sem borda, sem
  junta): os 6 tiles da superfície eram idênticos. A vanilla tem
  estrutura por tile (borda 5 à esquerda em 8, no topo em 9,
  juntas 13).
- **Rampa baixa** — 40/41/56/57 foram pintados com a CERCA do
  autor (barras verticais recodificadas p/ 11/12/13); o tile 57
  era 100% verde. Na vanilla são superfície de rampa (bandas
  horizontais + borda 5 + canto escuro), não cerca: no layout
  eles SÓ aparecem como rampa baixa (metas 64/65/66); a cerca
  inferior (linha 12) usa balaustrada + laterais, nunca eles.
- **Balaustrada** — os tiles de topo 141/142/143/189/190/191 têm
  máscara da base com furos (linhas 4–7 só `..####..`); por eles
  aparece o piso menta 54/55 (slot 8, idx 6/7/8): **402 px** de
  piso menta dentro das células de balaustrada na v1, em
  quadrados de 2×4 px do tamanho dos balaústres.

## O que a v2 redesenha (20 tiles, só os assemblies defeituosos)

- **Rampa 48×32** (tiles 7/8/9/10/23/24/25/26 + 40/41/42/56/57/58):
  superfície 11 (menta claro) com juntas 13 (verde) em grade
  (verticais 2 px em x=3,4; horizontais 2 px em y=6,7 — lajes/
  degraus), contorno fechado 5 (cinza escuro) no topo, nas
  laterais e no fundo; laterais 7/23 (slot 6) como faixa fechada
  (borda 5, superfície 11, sombra 12, pé cinza em 23); parte
  submersa 57 em bandas horizontais 12/13 com borda 5 no fundo
  e cantos escuros 56/58 com a banda da linha d'água continuando
  na coluna da borda.
- **Balaustrada** (tiles 141/142/143/189/190/191): trilho 11/10/13
  e hastes 11 mantidos; os vãos passam de 12 (cinza) para 6
  (menta claro, (164,230,197)) — a MESMA cor do piso que aparece
  pelos furos da máscara — e a banda lê balaústres brancos sobre
  fundo menta, sem quadrados verdes.

Tiles compartilhados declarados: 10/26 só nas metas 11/434 e
42/58 só nas metas 19/442 (fora do layout — borda direita/canto
espelho da rampa, mesmo desenho p/ o repertório ficar coerente);
7/23 também na meta 451 (cerca inferior, extremidade direita) e
em metas fora do layout; 141/142/143/189/190/191 em variantes da
balaustrada fora do layout (o conserto vale para elas também).
A rampa e a balaustrada consertadas aparecem só no layout único
IslandHarbor — o tileset não tem outros layouts.

## O que NÃO foi tocado (está bom)

Cornija/parede/janelas/portal do prédio (268/300/284/316/338/339/
354/355/258–307/281/297), piso menta 38/39/54/55 (L0 de quase
tudo — decisão aprovada da v1), base da balaustrada 157/158/159/
205/206/207 (vãos escuros 13, máscara cheia), postes 173/175
(meta 24), água e borda do cais do primário `general` v2
(P110/P454–457), cerca inferior como função. Paletas idênticas
à v1; bins idênticos à base e à v1; máscara L0/L1 dos alterados
= base; sem animação na base; placeholder 0, matcher 0.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 6x NOVO × V1 × VANILLA
de 4 assemblies: rampa-central, balaustrada-esquerda,
cerca-inferior e fachada-controle. Conferido em visão: a rampa lê
retângulo menta com grade de juntas e contorno fechado descendo
para a água com a parte submersa em bandas e cantos escuros
(estrutura da vanilla em linguagem menta); a balaustrada lê
balaústres brancos sobre fundo menta, sem quadrados verdes; a
cerca inferior e a fachada estão idênticas à v1 (controle).
Renders 3x novo/v1/vanilla do layout único + montagem em `work/`.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff v1×v2 = 20 tiles declarados = desenho
(`arte_rampa_balaustrada.py`), não-alterados byte-idênticos à v1,
máscaras = base, vazios preservados, L0 sem índice 0 (exceto os
vazios intencionais da base), bins byte-idênticos à base e à v1,
16 paletas idênticas à v1 (Q3: slots 6/7/8/9/11 só cores do autor
#0), sem animação, mapeamento 1 linha por tile alterado,
renders/folha/seams/montagem presentes, renders recalculados ==
salvos (3x), e os checks do conserto (borda 5 no topo/laterais/
fundo da rampa, superfície com 4 padrões distintos, rampa baixa
com superfície 11 em 40/41 e borda 5 em 40/56/57, submersa em bandas 12/13 + borda 5, balaustrada sem
12, vão 6 == cor do piso). **51/51 PASS** no pacote e em cópia
isolada em /tmp com rebuild (51/51 nos dois), com hashes
conferidos (tiles/paletas/bins/renders/folha/seams/montagem/
mapeamento/stats idênticos). Build reproduzível:
`work/build_island_harbor_v2.py` (arte em
`work/arte_rampa_balaustrada.py`, medição em
`work/inventario-rampa-v2.md`, exploração em `work/explora.py`,
busca da base em `work/fetch_base.py`).

## Ressalvas honestas

- A cerca inferior (linha 12, metas 450/451) mantém quadrados
  azuis no topo da banda: é a ÁGUA do primário (P455/P454 p4)
  aparecendo pelos mesmos furos de máscara — igual na vanilla
  e na v1, e lê como água atrás do gradil, não como defeito.
  Não há o que pintar no secundário ali: a máscara é da base e
  o L0 é primário.
- Os cantos superiores da rampa têm um entalhe de 3 px sem
  borda (a máscara dos laterais 7/23 corta o canto — igual na
  vanilla); o contorno fecha no restante do perímetro.
- A rampa nova é grade regular de lajes (limite do tile: o
  padrão repete a cada 8 px); a vanilla tem losangos — a v2
  segue a linguagem plana de lajes da v1, não a da vanilla.
- A parte submersa ficou em bandas horizontais 12/13 (verde
  mais escuro que a superfície) com cantos cinza 5 — é o que
  "rampa entrando na água" pede na estrutura da vanilla, mas
  um mergulho mais suave exigiria desenho dedicado peça a peça.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.
- As ressalvas da v1 seguem valendo (piso em lajes grandes,
  fachada clara, abertura do portal como retângulo preto,
  440 metatiles secundários nunca usados no layout, sem teste
  em mGBA).
- Nada subiu ao GitHub; nada aplicado no jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `island-harbor` v2, retrabalho da rampa/píer, prioridade 2. 20 tiles alterados, verificação 51/51 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
