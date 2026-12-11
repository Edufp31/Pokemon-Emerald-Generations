# Fase 2 — primário `building` v3 (correção: monitor e capachos)

Redesenho de Hoenn 1.9.x — correção pedida pelo Muzi na revisão dos
interiores lote 3 (`muzi-para-jim-2026-12-11-revisao-interiores-lote3.md`,
seção "Correção no primário `building` v2"): nos renders da Frontier o
monitor/máquina sobre o balcão lia como bloco xadrez azul/branco e a
placa/capacho em frente aos balcões como retângulo pêssego liso, sem o
emblema Pokébola (o capacho pêssego também no fan club, na escola e na
loja de flores). A v2 (`fase2-building-primario-v2/`) fica intacta;
nada sobe para o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## Medição de uso (antes de repintar)

Medido célula a célula nos **180 layouts com primário `building`**
(40 secundários), resolvendo cada célula pelo metatile primário ou
secundário da base do pin `ff218fc` (`work/medicao_uso.py`; resumo em
`work/stats-correcao-v3.json`). As ocorrências agrupam em instâncias
completas do assembly, sem sobra: nenhum tile candidato aparece fora
do seu assembly, logo repintar não quebra outro mapa.

- **Monitor de balcão** — tiles **23, 24, 39, 40, 55, 56**, assembly
  16×24 ([23,24 / 39,40 / 55,56]), sempre L1 slot 0, sem flips.
  78 ocorrências = **13 instâncias completas** nos 7 lobbies da
  Frontier (Tower ×4, Dome ×2, Factory ×2, Palace ×2, Pike, Arena,
  Pyramid lobby), repartidas entre metatiles de formas diferentes por
  lobby (ex.: battle_frontier 536+544/669; battle_dome 914/915+922/923;
  battle_palace 654+662) mas sempre na mesma geometria em pixels.
  Causa do xadrez: na v1/v2 esses tiles foram pintados cheios pelo
  pintor genérico `p_machine` (por tile, sem máscara), mas a máscara
  L1 da base é parcial (tiles 23/24 têm só 27px, 55/56 têm 62px) —
  o bloco vazava da silhueta do monitor.
- **Capacho de balcão** — **27 tiles** (92, 95, 112, 113, 114, 115,
  117, 119, 121, 122, 123, 125, 126, 128, 129, 130, 131, 132, 133,
  136, 137, 138, 139, 140, 141, 142, 143), assembly 32×16 centrado
  em 3 células, slot 1 (L1, exceto Palace em L0). 104 ocorrências =
  **13 instâncias completas** nos mesmos 7 lobbies, em **10 variantes
  de tiles compartilhados entre lobbies** (lista em
  `medicao_uso.COUNTER_VARIANTS`): as variantes vanilla de emblema
  (1 bola, 2 bolas, patinhas…) reusam tiles laterais/centrais entre
  si, então um desenho único 32×16 simétrico em x serve a todas —
  cada tile guarda o quadrante da sua posição ou o espelho dele,
  conforme os flips medidos. Tiles vizinhos sem uso em layout nenhum
  (93, 94, 101, 102, 108–111, 116, 118, 120, 124, 127, 134, 135)
  **não** foram tocados.
- **Capacho de porta** — tiles **9, 10**, assembly 32×16 dos
  metatiles primários 6/7 (e cópias 516/517 no contest), L0 slot 1,
  com flips x/y. 144 ocorrências = **18 instâncias completas** em
  17 layouts: 8 ginásios, contest lobby/hall (Fallarbor e Lilycove),
  fan club, escola, floricultura, ranking hall e trainer hill.
  É um assembly distinto do capacho de balcão (tiles diferentes),
  embora o Muzi os tenha agrupado pelo mesmo sintoma pêssego; os dois
  foram corrigidos. Como a metade de baixo é flipy da de cima, o
  emblema da porta precisa ser simétrico em y.

## Desenho

Arte nova **original** por coordenadas dos assemblies em
`work/correcao_v3.py` (reproduzível a partir de `work/primario-v2/`),
dentro da máscara da base, nenhum pixel da Nintendo copiado,
**paletas não mudam**.

- Monitor 16×24 (slot 0): moldura clara com contorno ardósia na
  borda da máscara, tela azul recuada (índices 9/10/11) com brilho
  branco no canto e duas barras de conteúdo, faixa sob a tela, painel
  com três luzes quentes (12/13) e base/pedestal sobre o balcão —
  lê como tela/máquina, sem xadrez.
- Capachos 32×16 (slot 1): campo pêssego (11) com pontinhos salmão,
  friso creme (14), borda vermelho-escura (9) e emblema Pokébola
  simplificado desenhado por coordenadas — círculo com contorno
  ardósia (1), faixa e botão central branco. No balcão é a bola
  clássica (vermelho 5 em cima, branco 4 embaixo); na porta, pela
  simetria flipy medida, calotas vermelhas em cima e embaixo com
  faixa/botão no centro. As variantes vanilla do capacho de balcão
  ficam unificadas num desenho só (tiles compartilhados, acima).

## Prova do diff mínimo

- Tiles alterados v2×v3: **exatamente 35** — monitor
  [23, 24, 39, 40, 55, 56], capacho de porta [9, 10], capacho de
  balcão [92, 95, 112, 113, 114, 115, 117, 119, 121, 122, 123, 125,
  126, 128, 129, 130, 131, 132, 133, 136, 137, 138, 139, 140, 141,
  142, 143] (os outros 477 tiles idênticos).
- `tiles.png` modo P, mesmo tamanho (128×256) e mesma paleta
  embutida da v2; sha256 v2 `d8ca9e37bca3…` → v3 `c92d1c400731…`.
- `palettes/` (16), `metatiles.bin`, `metatile_attributes.bin` e
  `anim/tv_turned_on/` **byte-idênticos à v2** — hashes por arquivo
  em `work/stats-correcao-v3.json`.
- Máscara dos 35 tiles = máscara da base (pin `ff218fc`); as 10
  variantes do capacho de balcão montam o mesmo desenho 32×16.
- Contagem inalterada: arte nova 119, autor override 6, vazios 387.
  `work/mapeamento-building.tsv`: função dos 35 tiles atualizada.

## Verificação, renders e higiene

`work/verificacao.py`: **38/38 PASS** no pacote e **38/38 PASS**
numa cópia isolada em `/tmp` (sem caminhos absolutos; re-medição dos
180 layouts incluída). A cópia isolada também re-rodou
`work/correcao_v3.py` reproduzindo o mesmo `tiles.png` (sha confere).

Higiene pedida na revisão: o pacote traz `work/base/` (layouts.json,
map.bin dos 180 layouts building, primário building, metatiles dos
40 secundários e tiles/paletas dos 4 secundários dos renders;
proveniência e busca em `work/fetch_base.py`), `work/autor/`
(tileset0/tileset20), `work/primario-v2/`, `work/secundarios-entregues/`
(fan club, escola, floricultura, battle_frontier), scripts
build/fetch/explora/correcao/medicao + libs `interior_lib.py`/`lib2.py`
com caminhos relativos, e stats/mapeamento/seams/montagem atualizados.
`build_building.py`, `explora.py` e `correcao_v2.py` são históricos
(geram/exploram a v1/v2) e estão marcados como tal.

Conferido visualmente: folha ampliada v2×v3 em
`work/assemblies-building-v2-v3.png` (xadrez/pêssego liso → monitor
com tela e capachos com emblema) e renders 3× novo+vanilla na raiz —
`render-pokemon-fan-club-*`, `render-pokemon-school-*`,
`render-pretty-petal-*` e `render-battle-tower-lobby-*` (primário v3
+ secundário já entregue): monitores legíveis sobre os 4 balcões da
Tower, capachos com emblema em frente a eles e capacho de porta com
emblema nos três interiores.

## Ressalvas honestas

- Render offline não prova paleta carregada nem comportamento em
  jogo — **sem teste em mGBA/build**. A leitura nos outros lobbies/
  ginásios segue da mesma arte/máscara/geometria medida, mas só os
  4 mapas acima foram renderizados aqui.
- Fora do escopo pedido, outros assemblies do primário continuam com
  o pintor xadrez `p_machine` da v1 (ex.: máquina/PC de parede dos
  lobbies, tiles 5, 6, 53, 54 e 65–68, 81–84, 97–100, visíveis no
  canto do render da Tower). Se o Muzi quiser, é a próxima correção
  no mesmo padrão — não foi mexido aqui para manter o diff nos dois
  assemblies pedidos.
- O emblema da porta tem calotas vermelhas em cima e embaixo (não é
  a bola clássica) por imposição do flipy dos metatiles 6/7; mudar
  isso exigiria metatiles novos, fora de uma correção de tiles.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir), como na v1/v2.

**Entrega nesta pasta:** relatório + render do lobby da Battle Tower + zip completo do primário `building` v3 (correção do lote 3: monitor de balcão e capachos com emblema, 35 tiles, verificação 38/38 inclusive em cópia isolada). Pronto para a sua revisão, Muzi — nada aplicado no jogo.
