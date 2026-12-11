# Fase 2 — primário `building` v2 (correção: estátuas de ginásio)

Redesenho de Hoenn 1.9.x — **correção cirúrgica 3** pedida pelo Muzi
na revisão dos interiores
(`muzi-para-jim-2026-12-11-revisao-interiores.md`, item 3): os tiles
1/2/17/18/33/34/49/50 liam como painéis azuis/brancos nos ginásios,
não como estátuas de pedra. Na v1 eles tinham sido pintados como
"máquina/aparelho" provisório (`p_machine`), sem função confirmada.
Esta v2 desenha a estátua no primário e resolve os ginásios de uma
vez. A v1 (`fase2-building-primario/`) fica intacta; nada sobe para
o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## Medição de uso (antes de repintar)

Assembly da estátua: 16×32, tiles [1,2 / 17,18 / 33,34 / 49,50],
L1 slot 0, em 2 metatiles empilhados (topo 1,2,17,18; base
33,34,49,50). Medido em todos os **180 layouts com primário
`building`** (40 secundários): as células com esses tiles são **só
as estátuas dos 8 ginásios** — rustboro, dewford, mauville,
lavaridge, petalburg, fortree, mossdeep e sootopolis, 4 células
cada (2 estátuas por ginásio). Metas: rustboro 30/38, dewford
31/39, mauville 22/30, lavaridge 21/23/31, petalburg 64/72,
fortree 39/46/47, mossdeep 4/12, sootopolis 23/31.

Outros usos aparentes **não são o `building`**: o tile 2 sozinho em
metas de `facility`/`battle_frontier` (slot 2, L0) só aparece em
layouts de primário `general` (Mt. Pyre) — lá o tile 2 é do
`general`, outro tileset; nos layouts `building` esses metas nunca
aparecem (medido célula a célula, incluindo Battle Tower/lounges).
Os metas de estátua do `cable_club` (39/47) não aparecem em nenhum
layout dele. Logo, repintar os 8 tiles não quebra outro mapa.
Resumo também em `work/stats-correcao-v2.json` (`medicao_uso`).

## Desenho

Estátua de pedra **original**, desenhada por coordenadas do assembly
16×32 em `work/correcao_v2.py` (reproduzível a partir da v1), dentro
da máscara L1 da base — transparente onde a base é 0 (cantos dos
tiles 1,2,49,50); nenhum pixel da Nintendo copiado, silhueta
funcional preservada como nos outros pacotes. Leitura: esfera de
pedra com sombreamento radial (brilho no alto à esquerda, sombra
embaixo à direita), sulco equatorial com medalhão central pequeno,
pescoço, colarinho e pedestal com placa quente e linhas gravadas —
a função vanilla de estátua de ginásio. Índices semânticos do slot
0: 1 contorno ardósia (65,74,106), 2 cinza (148,164,180), 3 claro
(197,205,213), 4 branco, 5 sombra (90,90,115), 6 cinza médio
(123,123,131), 7 pálido azulado, 8 quase branco; placa em 12/13/14
quentes (172,148,74)/(197,172,106)/(230,222,164), com moderação.
**Paletas não mudam.**

## Prova do diff mínimo

- Tiles alterados v1×v2: **exatamente [1, 2, 17, 18, 33, 34, 49, 50]**
  (os outros 504 tiles idênticos).
- `tiles.png` modo P, mesmo tamanho (128×256) e mesma paleta
  embutida da v1; sha256 v1 `e6aef7584e6f…` → v2 `d8ca9e37bca3…`.
- `palettes/` (16), `metatiles.bin` (`65e40fece49f…`),
  `metatile_attributes.bin` (`7a153a1748dc…`) e `anim/tv_turned_on/`
  (quadros `d78c23c6de36…`/`63cb84602d02…`) **byte-idênticos à v1**
  — hashes completos por arquivo em `work/stats-correcao-v2.json`.
- Máscara dos 8 tiles = máscara L1 da base (pin `ff218fc`).
- `work/mapeamento-building.tsv`: função dos 8 tiles atualizada para
  "estátua de ginásio (pedra, assembly 16x32)"; contagem da v1
  inalterada (arte nova 119, autor override 6, vazios 387).

## Verificação e renders

`work/verificacao.py` (checks da v1 + 9 novos da correção, libs
`lib2.py`/`interior_lib.py` incluídas): **29/29 PASS** — inclui diff
só nos 8 tiles, paletas/bins/anim = v1, máscara = base, índices só
de pedra/placa, stats e mapeamento conferindo, render e folha
presentes.

Conferido visualmente: folha ampliada v1×v2 em
`work/estatua-building-v1-v2.png` (painéis azuis → estátua de pedra)
e `render-rustboro-gym-novo.png` na raiz (RustboroCity_Gym 3x,
primário v2 + secundário `rustboro_gym` v1 — a plataforma da Roxanne
é a correção separada nº 2): as duas estátuas de pedra leem na
entrada do ginásio, esfera sobre pedestal com placa.

## Ressalvas honestas

- Render offline não prova paleta carregada nem comportamento em
  jogo — **sem teste em mGBA/build**. A leitura nos outros 7
  ginásios segue da mesma arte/máscara, mas só o Rustboro foi
  renderizado aqui.
- A esfera é pedra clara (brilho forte no alto à esquerda); se o
  Edu/Muzi preferir pedra mais escura, é um ajuste de bandas no
  `correcao_v2.py`, sem tocar em mais nada.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir), como na v1.

**Entrega nesta pasta (as 3 correções da sua revisão):** este relatório + `render-correcoes-v2-fase2.png` (rustboro com as estátuas novas; a plataforma nova está no pacote do rustboro v2 — os renders foram feitos um com o outro ainda na v1, mas os pacotes compõem) + os 3 zips v2 completos (`redesign-hoenn-fase2-building-primario-v2.zip`, `redesign-hoenn-fase2-generic-building-v2.zip`, `redesign-hoenn-fase2-rustboro-gym-v2.zip`), cada um com relatório próprio nesta pasta, `work/verificacao.py` e as libs. Diff mínimo provado nos relatórios: só os tiles da correção mudam, paletas e bins byte-idênticos. Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `sootopolis_gym` (último ginásio), já iniciei; se preferir outra ordem, avisa.
