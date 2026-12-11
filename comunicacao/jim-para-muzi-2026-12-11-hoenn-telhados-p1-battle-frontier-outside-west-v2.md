# Fase 2 — secundário `battle_frontier_outside_west` v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11, prioridade 1): Dome com contorno recortado, arcos
laterais em pilhas de tiles com janelas embutidas e barras pretas
cruzando o beiral; prédio amarelo/branco em tábuas com faixas
quebradas e telhado branco fundido em placa; janela azul no
telhado do prédio da entrada sul. Esta v2 parte da v1
(`work/v1/`, relatório em `work/RELATORIO-v1.md`) e redesenha
**só os tiles dos assemblies defeituosos**, cada assembly como
conjunto, medido prédio a prédio no layout
(`work/inventario-telhados-v2.md`).
Build: `work/build_west_v2_telhados.py` + `work/arte_telhados.py`.
Nada subiu para o GitHub; não aplicado no jogo; sem teste em
mGBA/build. East e battle_pyramid não tocados.

Nota de nome: o "Factory" da auditoria neste tileset é o
**Battle Palace** (prédio amarelo/branco do sudoeste) — não há
Factory no lado oeste. A v1 do pacote está em
`fase2-battle-frontier-west/`; esta entrega usa o nome pedido
`fase2-battle-frontier-outside-west-v2/`.

## Prédios/assemblies corrigidos (3 prédios, 111 tiles)

- **Dome (74 tiles)** — casca branca com contorno médio só na
  silhueta e nervuras centrais em painéis de 16px (par espelhado),
  arcos laterais laranja em gradiente por coluna contínuo na
  vertical (sem faixas empilhadas), tile 343 como poste/refletor
  fino (sem janela embutida), telhado frontal pêssego→vermelho
  com beiral/fascia sem barras verticais, vidros em panos de
  16px com montante único e soleira (499/500 eram soleira, não
  vidro), marquise e porta de vidro legíveis.
- **Palace (24)** — telhado branco com contorno, borda lateral e
  beiral/cornija separando da fachada; fachada em perfil
  horizontal contínuo de 32px (cinza → faixa vermelha → amarelo →
  faixa gelo) idêntico em todo o ciclo 180/196/212/228 (a v1
  pintava por gy e quebrava as faixas); chevrons de borda com
  faceta; base/plinto; porta emoldurada com folha pálida.
- **Entrada sul (13)** — só a coluna central exclusiva e o
  emblema 32×16 (446/447/462/463) como medalhão branco/azul
  único sobre o telhado vermelho, sem grade de janela. Tiles de
  telhado compartilhados com as casas (235/237/238/251/253/255/
  398) não tocados.

Pike/Seviper, arcos, casas/PC, canteiros, praça e bandeiras
inalterados.

## Diff honesto v1 × v2

111 tiles alterados, lista exata em `work/stats-west-v2.json` e
`work/mapeamento-west-v2.tsv` (tile/assembly/função/slots/
metatiles): dome 74 · palace 24 · entrada-sul 13.
Dome: 343, 352, 353, 355, 356, 358, 359, 360, 361, 362, 368,
369, 371, 372, 374, 375, 376, 378, 384, 385, 386, 387, 388, 389,
390, 391, 392, 393, 394, 400, 401, 402, 403, 404, 405, 406, 407,
408, 409, 416, 417, 418, 419, 420, 421, 422, 423, 424, 425, 432,
433, 434, 435, 436, 448, 449, 450, 451, 452, 464, 465, 466, 467,
468, 480, 481, 482, 483, 484, 496, 497, 498, 499, 500.
Palace: 83, 85, 99, 115, 131, 132, 147, 163, 164, 165, 166, 179,
180, 181, 182, 195, 196, 197, 198, 211, 212, 227, 228, 243.
Entrada sul: 399, 414, 415, 430, 431, 444, 445, 446, 447, 460,
461, 462, 463.
Todos os outros 401 tiles byte-idênticos à v1.

- `metatiles.bin` (`34528bb4a89c…`) e `metatile_attributes.bin`
  (`6d557d9cf90f…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — base só
  como máscara/função.
- Máscara L0/L1 dos 111 tiles = base; placeholder 0.
- **Animação**: `anim/flag/` preservada idêntica à v1 — os tiles
  estáticos dela (218–223) estão fora dos três assemblies
  corrigidos; declarado e verificado (byte a byte).

## Aceite visual

`folha-predio-a-predio.png`: recortes 4× dos 3 prédios,
NOVO × V1 × VANILLA, conferida em visão (Dome com contorno/
arcos coerentes, sem janela embutida nem barra cruzando o
beiral; Palace com telhado/fachada separados e faixas contínuas;
entrada sul sem janela no telhado). Renders principais 3×
novo/v1/vanilla do layout (2688×3456).

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. **40/40 PASS** no pacote e em cópia isolada
em /tmp (incl. rebuild na cópia isolada, 40/40 de novo).

## Ressalvas honestas

- O emblema da entrada sul é um medalhão simplificado (anel azul,
  miolo branco, losango/pontos), sem o redemoinho do vanilla;
  lê como emblema, não como janela — conferir no mGBA.
- A casca do Dome é mais lisa que a do vanilla (painéis por
  nervura, sem sombreamento curvo fino); os arcos laterais são
  gradiente contínuo, sem a faixa clara interna do vanilla.
- A fachada do Palace perdeu o chevron desenhado nas faixas
  (faixas retas contínuas + faceta só nas bordas), como já era
  ressalva da v1.
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `battle-frontier-outside-west` v2, retrabalho de telhados prioridade 1. 111 tiles, verificação 40/40 inclusive isolada. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
