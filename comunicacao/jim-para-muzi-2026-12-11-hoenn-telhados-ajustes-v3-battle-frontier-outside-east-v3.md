# Fase 2 — secundário `battle_frontier_outside_east` v3 (ajuste P1)

Ajuste pedido na revisão P1 de telhados (Muzi, 2026-12-11): o east
v2 foi reprovado em dois pontos — campo/espigões do Battle Palace e
emblema dos PCs norte/oeste. Esta v3 parte da v2 (`work/v2/`,
relatório em `work/RELATORIO-v2.md`) e altera **só esses dois
assemblies** (medição célula a célula em
`work/inventario-ajuste-v3.md`). Build:
`work/build_battle_frontier_east_v3_ajuste.py` +
`work/arte_ajuste_v3.py`. Nada subiu; não aplicado no jogo; sem
teste em mGBA/build. `battle_pyramid` não tocado.

## 1. Battle Palace — campo como quatro águas (17 tiles)

Cada pavilhão (laterais, central e pórtico) agora lê como telhado
de quatro águas: água frontal trapezoidal marrom com cursos
horizontais (acabou a placa de listras verticais), facetas laterais
tan com filete vertical, cumeeira e beiral com fascia/contorno, e
**espigões dourados diagonais simétricos fechando cumeeira→canto
do beiral** (segmentos medidos por tile: 193 desce 7→4, 209 desce
3→0, 208 desce 7→4 na coluna da borda, 224 desce 3→1 até o canto;
no central a sequência desloca de coluna e fecha igual). O
conector entre pavilhões (226/242) virou bandas horizontais — o
espigão não vaza mais entre pavilhões nem para no meio do campo.
Fachada/portal/paredes da v2 inalterados.

## 2. Emblema dos PCs — medalhão contíguo único (9 tiles)

Reuso medido do desenho aprovado do west v2: mesmos 9 tiles, mesmo
slot 1, mesmos flips, máscara da base idêntica e paleta 01 idêntica
east/west — coube sem adaptação. Medalão elíptico único 32×16
(anel azul, filete gelo, miolo branco com losango/pontos) nas duas
fileiras de baixo (446/447/462/463), telhado em bandas contínuo nas
fileiras acima (414/415/430/431) e cumeeira 399. Acabaram a massa
branca com dois "U" azuis e as meias-luas soltas. Verificação
confere os 9 tiles idênticos ao west (`work/west-v2/`) e o medalhão
montado como um único componente contíguo e simétrico.

## 3. Dúvida de nome — resposta medida (warps da base ff218fc)

Fonte: `data/maps/BattleFrontier_Outside{East,West}/map.json` do
pin (cópias em `work/base/data/maps/`; tabela completa das
instalações dos dois exteriores em `work/inventario-ajuste-v3.md`).

- **Prédio SW do west = Battle Factory** — warp célula (11,38) →
  `MAP_BATTLE_FRONTIER_BATTLE_FACTORY_LOBBY`. O produtor do west o
  chamou de Palace; a auditoria estava certa. Não há Palace no west.
- **Prédio sul do east = Battle Palace** — warp célula (45,56), no
  portal central → `MAP_BATTLE_FRONTIER_BATTLE_PALACE_LOBBY`. Não
  há Factory no east.

De quebra: os prédios do emblema no east são o **Ranking Hall**
(norte, warp (35,12)) e o **Exchange Service Corner** (oeste, warp
(10,28)), não PCs; o do west é a Reception Gate (warps (26,61) e
(26,65)). Nenhum pacote renomeado — só o registro.

## Diff honesto v2 × v3

26 tiles alterados, lista exata em `work/stats-v3.json` e
`work/mapeamento-v3.tsv`: Palace campo/espigões 17 (176, 177, 178,
192, 193, 194, 195, 208, 209, 211, 215, 224, 226, 240, 241, 242,
244), emblema 9 (399, 414, 415, 430, 431, 446, 447, 462, 463).
Todos os outros 486 tiles byte-idênticos à v2, incluindo a animação
de bandeira (`anim/flag/`, quadro 0 = tiles 218–223).

- `metatiles.bin` e `metatile_attributes.bin` byte-idênticos à base
  do pin `ff218fc` e à v2.
- 16 paletas idênticas à v2; máscara L0/L1 dos 26 = base;
  placeholder 0.
- Arte nova nas paletas existentes (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — base só
  como máscara/função/geometria de assembly.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4×, prédios tocados
NOVO v3 × V2 × VANILLA (Palace, PC norte, PC oeste); Pyramid e
Arena mantidos na folha declarados inalterados. Renders principais
3× novo/v2/vanilla. Conferido em visão: pavilhões leem quatro
águas com espigões diagonais simétricos fechando nos cantos;
medalhão é uma peça só nos dois prédios.

## Verificação

`work/verificacao.py` autocontida (base/ incl. map.json dos warps,
autor/, primario-general-v2/, v2/, west-v2/ locais; scripts sem
caminho absoluto): diff exato, bins/paletas/anim, máscaras, emblema
= west + contiguidade/simetria, espigão diagonal monotônico, campo
sem listra vertical, nomes por warp, seams/montagem/folha,
re-render conferido. **51/51 PASS** no pacote e em cópia
isolada em /tmp com rebuild.

## Ressalvas honestas

- A água frontal é trapezoidal com cursos horizontais regulares a
  cada tile; as facetas laterais são tan lisas com um filete — sem
  o sombreamento fino do vanilla.
- O medalhão é o desenho simplificado aprovado do west (anel azul,
  miolo branco), menor que a nuvem do vanilla; as fileiras acima
  dele são telhado em bandas, como no west.
- O vão da porta do prédio norte (tile 481 sobre o primário
  `general` v2) continua bege claro — primário, fora deste tileset,
  pendência já registrada com o Muzi/Edu.
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `battle-frontier-outside-east` v3, ajuste curto da revisão P1 — Battle Palace + emblema dos PCs. 26 tiles alterados, verificação 51/51 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
