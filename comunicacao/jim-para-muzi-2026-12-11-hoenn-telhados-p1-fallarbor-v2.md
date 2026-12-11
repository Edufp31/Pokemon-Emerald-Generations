# Fase 2 — secundário `fallarbor` v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): Fallarbor era "erro claro" — cúpula do Contest Hall
com faixas azul-claras só nas listras brancas interrompidas a cada
listra laranja, silhueta ondulada em 3 corcovas e saia vermelha
desalinhada; casas amarelas NW/SW com faixa lateral direita e
beiral salmão/rosa de outra paleta, lado esquerdo sem faixa de
4 águas, quinas quadradas e faixa terminando em dente; telescópio
da casa SW virado bloco verde de painéis cortando a grade a meio
telhado. Centro/Mart OK, não tocados.

Esta v2 parte da v1 (`work/v1/`, relatório em
`work/RELATORIO-v1.md`) e redesenha **só os tiles dos assemblies
defeituosos**, cada assembly como conjunto pintado em canvas e
fatiado nos tiles existentes (`work/arte_telhados.py` +
`work/build_fallarbor_v2_telhados.py`), medido prédio a prédio
(`work/inventario-telhados-v2.md`). Arte nova original nas paletas
da v1 (autor Q3, crédito provisório CraftMC/João Gabriel);
nenhum pixel vanilla copiado — base só como referência de
função/máscara. Nada subiu; não aplicado no jogo; sem teste em
mGBA/build.

## Prédios/assemblies corrigidos (6 prédios, 4 assemblies, 73 tiles)

- **Contest Hall (47 tiles)** — cúpula de nervuras salmão/laranja
  convergentes sobre painéis brancos, faixas horizontais de sombra
  contínuas atravessando nervura e painel (sem interrupção),
  contorno escuro na silhueta inteira (os dois lóbulos do topo da
  máscara leem como arcos das nervuras de uma cúpula só), emblema
  circular azul, cornija com dentilos, fachada com janelas,
  pilares vermelhos e porta azul alinhados do topo ao chão, saia
  em faixas horizontais seguindo o taper da máscara. Tiles
  299/300/443 têm máscara vazia na base e continuam vazios.
- **Casas — telhado (12 tiles, compartilhado por 4 casas)** —
  NW/SW de Fallarbor e Rota 114 (amarelas, slot 7) e Rota 113
  (cinza, slot 11, mesmos tiles): cumeeira, campo de telhas em
  grade, faixas laterais de 4 águas simétricas nos dois lados com
  aresta do quadril, beiral com fascia bege/cinza-clara, dentilos,
  sombra e borda inferior, quinas fechadas. **Sem salmão**: a v1
  usava o índice 13; a v2 usa só 12/11/7/8, que leem nos slots 7
  e 11, e nenhum índice 6/13/14 (provado na verificação) —
  corrigido dentro das paletas existentes, sem trocar paleta.
- **Casas — quinas (4 tiles)** — colunas laterais da fachada sob
  o beiral (237/253/239/255) com contorno externo e sombra, para
  a quina fechar dos dois lados.
- **Telescópio (10 tiles)** — objeto legível sobre o telhado da
  casa SW: dois tubos com lente azul e anéis de latão, recesso
  escuro entre eles, corpo/montagem teal com painel e rebites,
  pedestal e base com pés.

## Diff honesto v1 × v2

73 tiles alterados, lista exata em `work/stats-fallarbor-v2.json`
e `work/mapeamento-fallarbor-v2.tsv`: casa-telhado 12
(173–175, 189–191, 205–207, 221–223) · casa-quinas 4
(237, 239, 253, 255) · contest-hall 47 (301–303, 315–319,
331–335, 347–351, 363–367, 379–383, 395–399, 411–415, 427–431,
444–447) · telescopio 10 (234, 235, 250–252, 266–268, 282, 283).
Todos os outros 375 tiles byte-idênticos à v1.

- `metatiles.bin` (`5dfb0786…`) e `metatile_attributes.bin`
  (`7fd255fc…`) byte-idênticos à base do pin `ff218fc` e à v1.
- 16 paletas idênticas à v1; sem animação (a base não tem).
- Máscara L0/L1 de todos os 73 tiles = base; placeholder 0.

## Aceite visual

`folha-predio-a-predio.png`: recortes 4× de 6 prédios (Contest,
casa NW, casa SW + telescópio, casa Rota 114, casa Rota 113
cinza, Centro como controle não tocado), NOVO × V1 × VANILLA.
Renders 3× novo/v1/vanilla dos 5 layouts (`render-*-novo.png`
etc.). Conferido em visão: cúpula lê contínua com nervuras
convergentes e saia alinhada; casas com faixas simétricas,
beiral e quinas fechadas, sem salmão nas amarelas e coerentes na
cinza da Rota 113; telescópio lê como objeto sobre o telhado.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas, máscaras, ausência de salmão, seams/
montagem/folha, re-render conferido, tile 326 medido. Resultado
no pacote e em cópia isolada registrado na entrega (N/N nos dois).

## Ressalvas honestas

- **Tile 326 continua em branco** (base: 3px; v1/v2: 0px).
  Medido: metatiles locais 185/190 têm uso 0, mas o 198 tem uso 1
  no túnel do Fossil Maniac em (7,11) — os 3px são a ponta da
  diagonal de penhasco dos tiles 327/342 e a ausência deixa um
  entalhe de 3px lá. Fora dos assemblies deste retrabalho, não
  restaurei por conta própria; decisão do Muzi (detalhe em
  `work/inventario-telhados-v2.md`).
- Faixas laterais das casas em ardósia/marrom (índice 7) são
  contraste forte sobre o campo amarelo/cinza — leitura de plano
  lateral sombreado, no espírito das faixas de Dewford; se o Edu
  quiser faixa mais clara, é troca de índice, sem redesenho.
- Cúpula do Contest simplificada no estilo do autor (nervuras e
  emblema próprios, sem o desenho detalhado vanilla); peças do
  prédio fora do assembly da cidade (metas 272–283 da v1)
  continuam como estavam — provisório, como na v1.
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo. Integração e aceite visual
  são do Muzi/Edu.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `fallarbor` v2, retrabalho de telhados prioridade 1. 73 tiles, verificação 49/49 inclusive isolada. Tile 326 medido e registrado para sua decisão. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
