# Fase 2 — secundário `mauville` v3 (Verdanturf, revisão P1)

Continuação pedida pelo Muzi na revisão P1 de telhados
(2026-12-11): a v2 de Mauville foi aprovada na folha, mas a
integração ficou segurada porque Verdanturf — coberta pelo mesmo
tileset — seguia com a doença grave. Esta v3 parte da v2
(`work/v2/`, relatório em `work/RELATORIO-v2.md`) e redesenha
**só os assemblies de Verdanturf**, medidos célula a célula em
todos os layouts do tileset (`work/inventario-verdanturf-v3.md`).
Build: `work/build_mauville_v3_verdanturf.py` +
`work/arte_verdanturf.py`. Nada subiu; não aplicado no jogo; sem
teste em mGBA/build.

## Prédios/assemblies corrigidos (2 assemblies, 4 prédios)

- **E-contest-verdanturf (47 tiles)** — Contest Hall (x1–5, y3–7):
  canvas 80×80 desenhado como conjunto e fatiado nos tiles.
  Cúpula com calota, nervuras de coral convergentes para o topo,
  painéis de vidro por setor, anel/beiral curvo e contorno
  fechado; saia branca com pilastras e 4 janelas em arco;
  medalhão em losango sobre entrada saliente com pilares e porta
  dupla de vidro legível. Sem cúpula listrada nem entrada tampada.
- **F-casas-verdes (27 tiles)** — casas oeste/centro/leste:
  telhado verde com cumeeira, quadris laterais, água de costuras
  verticais e beiral com fascia creme e sombra; fachada creme com
  pilares, porta de vidro + painéis e janela com cruz e peitoril
  legíveis nas 3 casas (e nas variantes não usadas 410–411/
  418–419). Sem grade verde fundindo com fachada de listras.

## Não-regressão (medida, não alegada)

Os 74 tiles alterados só ocorrem em Verdanturf (uso célula a
célula em Mauville, Verdanturf, Rotas 110/111/111-sem-Mirage/
117/118 + borders, em `work/mapeamento-mauville-v3.tsv`).
Compartilhados não tocados: tile 0 (vazio) e chão 77/93.
Render novo × v2: **0 px de diff em Mauville e em todas as
rotas**; diff só em Verdanturf (14.294 px, contido nos prédios).
Os 5 prédios aprovados da v2 estão byte/pixel-idênticos — na
folha aparecem declarados "inalterado v2".

## Diff honesto v2 × v3

74 tiles alterados, lista exata em `work/stats-mauville-v3.json`
e `work/mapeamento-mauville-v3.tsv` (tile/assembly/função/slots/
metatiles/células por layout): E 47 · F 27. Todos os outros 438
tiles byte-idênticos à v2.

- `metatiles.bin` (`cb89f9ae…`) e `metatile_attributes.bin`
  (`07e8180a…`) byte-idênticos à base do pin ff218fc e à v2.
- 16 paletas idênticas à v2; animação idêntica à v2.
- Máscara L0/L1 de todos os 74 tiles = base; placeholder 0.
- Arte nova nas paletas existentes (autor Q3; Contest slot 1 do
  primário, telhado slot 6, fachada slot 5); nenhum pixel vanilla
  copiado — vanilla só referência de função/posição. Crédito
  provisório CraftMC/João Gabriel mantido; nenhum tile do autor
  reutilizado diretamente nesta v3.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× do Contest + 3
casas de Verdanturf e dos 5 prédios de Mauville + 4 repetições
(inalterados), NOVO v3 × V2 × VANILLA. Renders 3× novo/v2/vanilla
dos 6 layouts (`render-*-novo.png` etc.; Route111_NoMirageTower
sem render, mesmo tileset, diff medido = 0). Conferido em visão:
porta do Contest lê, casas têm porta/janela, telhados têm
cumeeira/quadril/beiral e volume.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/, v2/ locais; scripts sem caminho
absoluto): diff exato, bins/paletas/anim, máscaras, uso só em
Verdanturf, renders recalculados, não-regressão de Mauville/
rotas, seams/montagem/folha. Resultado no pacote e em cópia
isolada em /tmp com rebuild registrado na entrega (N/N nos dois).

## Ressalvas honestas

- Porta bege do Game Corner e vão do PC: pendência do primário
  `general` (decisão Muzi/Edu), **não mexida** nesta v3.
- Cúpula lê mais "tenda de circo" que o vanilla por causa das
  nervuras retas convergentes; é o padrão pedido (nervuras/
  painéis/contorno/entrada), mas o Muzi julga na folha.
- Sem teste em mGBA/build; renders offline não provam paleta
  carregada nem comportamento em jogo. Integração só depois de
  aprovado visualmente e do gate mGBA/build.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `mauville` v3, Verdanturf (revisão P1) — Contest Hall + 3 casas verdes; Mauville v2 intacta. 74 tiles alterados, verificação 67/67 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
