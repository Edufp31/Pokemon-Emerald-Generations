# Fase 2 — secundário cave v3 (ajuste localizado P2: piso marrom + fendas Seafloor)

Ajuste pedido na revisão P2 do Muzi
(`muzi-para-jim-2026-12-11-telhados-p2-revisao.md`): cave v2 aprovado em
arcos/quinas, com 2 pontos — (1) platô central da Granite lendo moldura
oca + lábio sul em xadrez bege/azul; (2) fendas azul-pálidas cortando a
parede da Seafloor. Esta v3 parte da v2 (`work/v2/`, relatório da v2 em
`work/RELATORIO-v1.md` + `work/inventario-paredes-v2.md`) e aplica SÓ os
dois ajustes, sem redesenhar nenhum outro assembly. Nada subiu; não
aplicado no jogo; sem teste em mGBA/build.

## Veredito do teste de piso marrom (pedido do Muzi, feito ANTES de retrabalhar tile)

**O piso resolve. Nenhum tile do platô foi redesenhado.**

Teste em `work/teste_piso_marrom.py` (render comparativo em
`render-teste-piso-marrom-comparativo.png` + renders 3x
`render-teste-piso-marrom-granite-cave-1f.png` etc.): Granite 1F com
pal 06 idx 3 = (205,172,123) [marrom do vanilla] × piso atual v2
(148,164,180) × vanilla, mapa inteiro + zooms do platô central e dos
terraços sul.

- **Platô central**: com o piso marrom o interior do platô (que é piso
  por desenho do mapa — metas 17/2/3, não superfície de platô) lê
  maciço: topo bege + interior marrom + boulders, como no vanilla.
  Com o piso atual, o mesmo assembly lê moldura oca (azul dentro do
  bege). Confirma a leitura do Muzi: o problema era o contraste piso
  azul-acinzentado × platô bege, não o tile novo — na Cave of Origin
  (slot 7, piso já quente) o mesmo assembly lê maciço.
- **Lábio sul / terraços**: com o piso marrom as faixas bege assentam
  sobre marrom e leem terraços contínuos; some o xadrez de retângulos
  bege/azul. Com o piso atual, os retângulos azuis são o piso entre as
  faixas de platô.
- **Alcance do piso marrom** (`work/alcance-v3.json`, medido nos 61
  layouts cave do pin): 15.982 células com piso slot 6 — todos os
  mapas de tema marrom ficam com o piso marrom (Granite, Victory Road
  1F/B1F/B2F, Desert Underpass, Artisan, Altering, Seafloor etc.), que
  é o piso do vanilla nesses mapas. Origin (slot 7), Shoal (slot 11),
  Seafloor (slot 10) e Rota 130 (água) não mudam pelo piso. Dentro do
  slot 6, além do piso (tiles 3/4/19/20 e 194/195/210/211, 58–64 px de
  idx 3 por tile), só mudam acentos de 3–12 px nos metas 14/15/22/23/
  61/62; tiles com idx 3 sem contexto pal 6 (ex.: 140–143, 172–175,
  278–281, usados em pal 7/11) não são afetados.

Aplicado na v3: **só a paleta 06 idx 3 muda** — (148,164,180) →
(205,172,123). As outras 15 paletas são byte-idênticas à v2. Nenhum
tile do platô, da face ou do lábio foi tocado por causa da Granite.

## Fechamento das fendas da Seafloor (retrabalho de tile)

**Causa medida** (`work/explora_v3c.py`, `explora_v3d.py`): nas 90
células de parede da Seafloor (metas 240/242/248/249/250/260/261/
266/267/268/269/274/275), o L1 é um overlay de rocha cuja máscara da
base tem gaps (27–64/64 px por tile); por esses gaps aparece o L0
(piso, índice 3 pal 10 = 172,189,205 azul-pálido) — **687 px de fenda**
na Entrada, 0 no vanilla (lá o piso pal 10 é marrom). A arte v2 do
overlay não tem nenhum pixel azul-pálido; a fenda é 100% piso
aparecendo pelo gap. Por isso fechar a fenda é fazer o overlay cobrir
o gap — não há outro caminho por tile (metatiles.bin é fixo).

**O que foi feito** (`work/arte_fill.py`): os 5 grupos de overlay
(192/193/208/209, 196/197/212/213, 224/225/240/241, 226/227/242/243,
228/229/244/245) foram recalculados com máscara cheia, com a mesma
linguagem de sombreamento da v2 (pedra + luz alto-esquerda, contorno
embaixo/direita). **13 tiles alterados vs v2** (292 px):
192, 197, 208, 213, 224, 226, 229, 240, 241, 242, 243, 244, 245 —
lista exata em `work/stats-cave-v3.json` e
`work/mapeamento-cave-v3.tsv`.

**Variante testada e descartada** (`work/experimento_fill.py`): tapar
só os pixels de gap mantendo a arte v2 no resto deixa a linha escura
da antiga silhueta dentro da rocha — lê rachadura dentro da parede.
O grupo recalculado inteiro lê alvenaria sólida e limpa.

**EXCEÇÃO DE MÁSCARA declarada**: esses 13 tiles passam de cobertura
parcial da base (27–64/64 px, ver `mapeamento-cave-v3.tsv`) para
64/64. É o próprio fechamento das fendas. Nenhum outro tile mudou de
máscara na v3. (20 tiles herdados da v1 têm máscara diferente da base,
mas não aparecem em nenhum metatile — sem efeito no render.) A
verificação confere a exceção tile a tile (cobertura base declarada ×
medida).

**Alcance do fill** (`work/alcance-v3.json`, 61 layouts cave): 2.297
células em 27 layouts — paredes Seafloor/Marine/Terra/SealedChamber
(pal 10), tumbas de areia (pal 9: Ancient/DesertRuins/IslandCave) e
cantos/bordas de parede marrom (pal 6: Shoal maré alta, Artisan,
Granite). Verificado que não há pedra isolada sobre piso aberto entre
os afetados: as 33 células de Artisan B1F (meta 85) são quinas/bordas
de parede, não pedras soltas (o fill só endireita a quina — ver
folha). O mesmo vale para as tumbas (124 células, parede contínua).

## Diff honesto v2 × v3

- **13 tiles alterados**, todos `rocha-sobreposta` (fill); todos os
  outros 419 tiles byte-idênticos à v2.
- **1 cor de paleta alterada**: pal 06 idx 3 (148,164,180) →
  (205,172,123). As outras 15 paletas idênticas à v2.
- `metatiles.bin` (`fca86292…`) e `metatile_attributes.bin`
  (`35737e46…`) byte-idênticos à base do pin ff218fc e à v2.
- Animação da lava byte-idêntica à v2.
- Máscara: 13 tiles do fill com cobertura 64/64 (exceção declarada
  acima); todo o resto = v2 — nenhum outro tile mudou de máscara na
  v3. (20 tiles herdados da v1 têm máscara diferente da base, mas não
  aparecem em nenhum metatile: sem efeito no render; listados na
  verificação.) Placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — vanilla só
  como referência de função/assembly e de cor do piso.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 3× NOVO × V2 × VANILLA por
assembly tocado — Seafloor topo e lateral (fendas fechadas), Granite
platô central e terraços sul (piso marrom), Artisan B1F quina de
parede marrom, Ancient Tomb parede de areia (slot 9), Victory Road
parede alta (regressão: piso marrom, parede intacta), Shoal gelo e
Cave of Origin (sem toque, NOVO = V2). Renders principais 3×
novo/v2/vanilla dos 8 layouts (`render-*-novo.png` etc.). Conferido
em visão: parede da Seafloor sólida sem nenhuma fenda azul-pálida,
platô da Granite maciço, terraços sem xadrez, nada regrediu
(Origin/Shoal/Rota 130 têm NOVO pixel-idêntico a V2 — conferido
numericamente na verificação).

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v2/ locais; scripts sem caminho absoluto;
**rodar com `python3 -B verificacao.py`**). Prova diff exato v2×v3,
bins/paletas/anim, máscaras com a exceção do fill, mapeamento, renders
presentes, re-render conferido, regressão por mapa (só os 5 mapas
tocados diferem de v2) e **fendas = 0 px** nas células de parede da
Seafloor no novo (687 px na v2). Resultado no pacote e em cópia isolada
em /tmp registrado na entrega (N/N nos dois), com rebuild reproduzível
na cópia isolada. Sem `__pycache__`/`.pyc` no pacote.

## Ressalvas honestas

- O piso marrom é uma mudança de paleta do slot 6 inteiro, não só da
  Granite: todo mapa de tema marrom fica com piso marrom (é o piso do
  vanilla, mas é uma decisão de direção de arte — Muzi/Edu confirmam
  na revisão; se preferirem manter o piso azul-acinzentado em algum
  mapa, é reverter 1 cor de paleta).
- O fill torna os 5 grupos de overlay blocos sólidos 16×16 em todos
  os usos: nas paredes é o efeito pedido; se algum desses grupos for
  usado como pedra solta num mapa fora dos 61 medidos, a pedra lerá
  quadrada — não há caso assim nos 61 layouts do pin, mas o teste
  visual no mGBA continua pendente para confirmar.
- A pedra em escamas continua regular (período 16×16) — mesma ressalva
  da v2; face mais orgânica seria desenho dedicado peça a peça
  (decisão visual do Edu).
- Parede de topo verde/xadrez na Victory Road vem do primário
  `general`, fora deste tileset — não tocada.
- Tiles compartilhados entre temas: o fill serve marrom/rosado/areia/
  cinza/gelo; conferido nos renders (Seafloor slot 10, Ancient Tomb
  slot 9, Artisan/Granite slot 6, Shoal/Origin sem toque).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-cave-v3.md` + `cave-v3-folha-predio-a-predio.png` + `fase2-cave-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
