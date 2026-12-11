# Fase 2 — primário `secret_base` (decoração da Secret Base)

Redesenho de Hoenn 1.9.x — primário do especial Secret
Base, pacote próprio porque **ele não é mínimo**: o
inventário dizia "512 tiles, 2 metatiles, 2 tiles
referenciados, slots [0,4]", mas isso só conta os
metatiles próprios. Medido na base do pin `ff218fc`, os
324 metatiles secundários compartilhados referenciam
**452 tiles desenhados deste primário** — mats, posters,
plantas, tents, bricks, PC e toda a decoração que o
jogador coloca na base. Sem este pacote, o secundário
novo (`fase2-secret-base/`) ficaria com decoração
vanilla. Renders aqui usam o secundário novo.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; divisão interna segue o
papel do índice da base, repintada com cores e grão
novos). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base, drop-in. Nada sobe para o GitHub
por aqui — entrega na `comunicacao/` é do Jim.

## Medição de uso (antes de repintar)

Célula a célula (`work/medicao_uso.py`, resumo em
`work/stats-medicao-uso.json`): dos **442 layouts** do
pin, só os **24 de Secret Base** usam este primário
(general 238, building 180) — repintar não quebra outro
mapa. Nesses 24, **0 células primárias** (tudo metatile
secundário) e só 21 metatiles aparecem no map.bin; os
outros **303 são decoração colocada dinamicamente**
(`ShowDecorationOnMap` em `src/decoration.c`, chamado de
`src/secret_base.c` — conferido como texto na base).
Folha 512 tiles (128×256): **462 desenhados, 50 vazios**;
referenciados 453 (452 desenhados + o vazio 0);
não-referenciados desenhados **10** (11, 27, 97, 113,
249, 365, 381, 394, 395, 463 — provisórios). Metatiles
próprios: 2 (vazio; tile 95 ×4 no slot 4 — é a borda/
preenchimento, também nas duas camadas junto com o 0).

**Slots:** desenhados só em **1 (36 tiles), 2 (95), 3
(70), 4 (173) e 5 (142)**; slot 0 só o tile vazio 0 (267
entradas). Entradas nos metatiles secundários: 0:267,
1:36, 2:181, 3:137, 4:407, 5:348. **44 tiles multi-slot**
(2/3/4 — recolor de planta/brick: o mesmo desenho lê
rosa/verde/azul conforme o slot, papéis de índice
preservados nas três paletas). Bordas dos layouts são
metatile secundário 16/8 (ver pacote do secundário), não
deste primário. **Animação: nenhuma** (discovery vazia,
callback NULL, sem pasta `anim/`).

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 452 |
| arte nova (não-referenciados, provisórios) | 10 |
| autor override | 0 |
| vazios (idênticos à base) | 50 |
| placeholder | 0 |

Autor CraftMC: nenhum tile do #0/#20/#41 entra como peça
(override 0) — a decoração é assembly próprio por objeto;
entram as **cores** dele nos slots 0–5
(`SECRET_BASE_PRIMARY_SEM`, `work/interior_lib.py`).
Crédito provisório ao CraftMC/João Gabriel mantido (tela
de créditos do final do jogo, texto exato a definir).

## Paletas

Slots 0–5 só com cores do autor #0/#20/#41 (Q3), nos
papéis de índice da base de cada slot (1 vermelho/rosa/
azul/verde/amarelo dos mats e posters, 2 rampa vermelha
+ rosa/lilás + verde, 3 rampa amarela + azul, 4 azul +
laranja do PC/brick/tent, 5 bege/madeira + verdes das
plantas; slot 0 sem tile desenhado, definido nos papéis
da base por consistência). Índice 0 = backdrop da base.
Slots 6–15 = cópia da base (slot 6 com paleta real da
base, sem entradas do primário; 7–15 pretos).
Aproximações Q3: roxo/rosa saturados viram lilás do
#20/#41, rosa do slot 5 vira salmão, verde-acinzentado
aproxima pelo verde do #41.

## Renders

3x novo × vanilla do layout 1 de cada variante (6×2 na
raiz, com o secundário novo; principal:
`render-blue-cave-1-novo.png`). Folhas de metatiles/tiles
novos, montagem das 6 variantes, seams de decoração (PC,
mat, mesa, poster, brick, planta) e folhas de decoração
nova × vanilla (`work/decoracao-*-blue_cave.png`, 27
metatiles de decoração sobre o piso blue_cave) em
`work/`, conferidos visualmente: mats vermelho/amarelo/
azul, posters, plantas rosa/verde, PC e bricks legíveis
nas cores do autor, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **36/36 PASS** — tiles indexado
128×256, vazios idênticos (50), máscara L1 preservada
nos 462, 10 não-ref provisórios, bins byte-idênticos
(metatiles `142a87530bc3…`, atributos `df3f619804a9…`),
slots 0–5 só cores do autor, slots 6–15 cópia da base,
entradas/tiles por slot medidos, slot 0 só vazio, 44
multi-slot, 2 nas duas camadas, 2 metatiles próprios,
contagem soma 512, placeholder/matcher/fallback/override
0, mapeamento TSV (513 linhas, 10 provisórios), medição
célula a célula (442/24/0 células primárias/303
decoração dinâmica), 24 layouts, 12 renders 3x, cópia do
secundário novo coerente (slots 0–5 = este primário, slot
6 autor), sem animação, paletas do #41 no pacote, seams/
montagem/decoração presentes. **Autocontida**: base,
autor (#0/#20/#41) e secundário novo copiados para
`work/`; build + medição + verificação rodados de cópia
isolada em `/tmp`, **36/36 PASS**, `tiles.png`, renders
novos e bins idênticos aos do pacote; libs sem caminhos
absolutos. Build reproduzível:
`work/build_secret_base_primario.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, medição em
`work/medicao_uso.py`, mapeamento
`work/mapeamento-secret_base_primario.tsv`, stats
`work/stats-secret_base_primario-final.json` +
`work/stats-exploracao.json` + `work/stats-medicao-uso.json`,
libs `work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  452 tiles de decoração segue o papel do índice da base
  com grão esparso nas rampas do slot (multi-slot só nas
  rampas comuns 1–3/5–7/cinzas). É a simplificação
  declarada deste pacote: objetos mantêm silhueta e
  leitura, sem redesenho objeto a objeto.
- 10 tiles desenhados não são referenciados (provisórios
  no TSV, nenhum metatile usa) e a decoração dinâmica só
  foi conferida pelas folhas de metatiles — colocação em
  jogo não é provada por render offline.
- Q3: lilás no lugar de roxo/rosa saturado, salmão no
  lugar do rosa do slot 5 (ver Paletas).
- Sem teste em mGBA/build — paleta carregada e decoração
  colocada em jogo pendentes de integração.

**Entrega nesta pasta:** relatório + render principal + zip completo do `secret-base-primario`. Primário redesenhado em pacote próprio (452 tiles de decoração referenciados); verificação 36/36 inclusive isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
