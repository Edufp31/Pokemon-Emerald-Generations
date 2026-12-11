# Fase 2 — secundário rusturf_tunnel v2 (retrabalho de bordas de penhasco, P2)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): o rusturf era "erro claro" — molduras marrons ocas
flutuando sobre piso creme, arcos órfãos, costuras claras
horizontais, bloco elevado em forma de "a" sem topo. Esta v2 parte
da v1 (`work/v1/`, relatório em `work/RELATORIO-v1.md`) e redesenha
**só os 35 tiles dos assemblies defeituosos de borda de
penhasco/bloco elevado**, cada assembly como conjunto com volume,
medido célula a célula no layout real (`work/inventario-paredes-v2.md`).
Build: `work/build_rusturf_v2_paredes.py` + `work/arte_paredes.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Causa medida

33/49 são **topo do platô** (33 com lábio norte; metas 9/33), mas a
v1 os pintou como face marrom em estratos — daí as molduras ocas e
o bloco sem topo. 65 é a **face sul** (tile repetido nos 4
quadrantes e empilhado), mas a v1 o pintou de escamas bege com base
escura — daí as costuras claras a cada 8px. 50 lateral virou coluna
lisa, cantos 32/34/48/64/66 viraram canto marrom genérico e as
pedrinhas 7/8/23/24 ficaram só com o arco (interior transparente,
máscara ≠ base), mesmo defeito do cave. Irmão cave: mesma linguagem,
mas aqui a face repete o mesmo tile em todos os quadrantes, então a
pedra é período 8 (no cave há quadrantes próprios); nenhum tile
copiado do cave-v2.

## Assemblies corrigidos (7 assemblies, 35 tiles)

- **topo-labio (9)** — 33/14 topo com lábio norte recortado, 49 topo
  plano (mesmo tom do platô 30, fase deslocada), cantos NW/NE/SW
  32/34/48 com contorno fechado pela borda da máscara e faixa de
  face na base, cantos L0 13/15/29. O bloco elevado volta a ter
  topo legível.
- **face-sul (7)** — 65/46 cursos de pedra arredondada marrom
  período 8 (luz no topo de cada pedra, fresta recortada embaixo,
  sem faixa clara), 35 variante escura, cantos SW/SE 64/66 (máscara)
  e 45/47 (L0) com contorno.
- **laterais (4)** — 50/31 coluna de pedras com luz junto ao platô e
  contorno escuro junto ao piso (flipx faz o oeste), 54/67 contornos.
- **parede-escura (5)** — 36/37/38/51/70 pedra escura desvanecendo
  para o vazio (metatiles fora do layout, mesma família).
- **transicao (2)** — 41/42 parede lateral → piso.
- **ledge (4)** — 80–83 topo + lábio com sombra + faixa de face.
- **pedrinhas (4)** — 7/8/23/24 sólidas cinza dentro da máscara
  (grupo 16×16), luz alto-esquerda, contorno embaixo/direita.

Piso, platô e variante, pedras quebráveis/pequenas, formação, boca
de caverna, vazio, escadas/degraus e não-referenciados do autor
inalterados. Sem pasta `anim/` na base — nada a preservar.

## Diff honesto v1 × v2

35 tiles alterados, lista exata em `work/stats-rusturf-v2.json` e
`work/mapeamento-rusturf-v2.tsv` (tile/assembly/função/slots/
metatiles): topo-labio 9 · face-sul 7 · laterais 4 · parede-escura
5 · ledge 4 · pedrinhas 4 · transicao 2. Todos os outros 109 tiles
byte-idênticos à v1.

- `metatiles.bin` (`3b62a64d…`) e `metatile_attributes.bin`
  (`539e97cc…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1; sem animação na base.
- Máscara L0/L1 dos alterados = base, com 1 exceção declarada:
  tile 50 preenchido cheio (3px), porque ele também é L0 na
  meta 28 e a máscara da base deixaria buraco — mesmo tratamento
  da v1. Placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — vanilla só
  como referência de função/assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 3× de 6 assemblies
(bloco central + borda norte, face empilhada + laterais, blocos do
topo + pedrinhas, ledge, face em degraus, ledge sul + bloco),
NOVO × V1 × VANILLA. Renders 3× novo/v1/vanilla do layout
(`render-rusturf-*.png`). Conferido em visão: bloco elevado com
topo, lábio e face sul legíveis, contorno fechado, face sólida com
volume, nada flutua, sem arcos órfãos (pedrinhas sólidas) nem
costuras claras horizontais.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas, máscaras, seams/montagem/folha,
re-render conferido. Resultado no pacote e em cópia isolada em
/tmp registrado na entrega (N/N nos dois), com rebuild
reproduzível na cópia isolada.

## Ressalvas honestas

- O curso de pedra da face é regular (período 8, imposto pelo tile
  repetido) — legível e com volume, mas mais "arrumado" que o
  penhasco orgânico do autor; face mais orgânica seria desenho
  dedicado, mesma ressalva da v1/cave.
- Piso azul-acinzentado e platô bege claro são da v1 (não tocados):
  trocar é decisão Edu/Muzi, não deste retrabalho.
- Tiles de parede escura/transição (36/37/38/51/70/41/42 e cantos
  L0) só aparecem em metatiles fora do layout do Rusturf — conferidos
  pela semântica dos metatiles, sem render representativo.
- Sem teste em mGBA/build; renders offline.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `rusturf-tunnel` v2, retrabalho de bordas de penhasco, prioridade 2. 35 tiles alterados, verificação 37/37 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
