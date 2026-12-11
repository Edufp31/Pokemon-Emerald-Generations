# Fase 2 — secundário `rustboro_gym` v2 (plataforma da Roxanne)

Redesenho de Hoenn 1.9.x — correção cirúrgica sobre a v1
(`fase2-rustboro-gym`, intacta). Pedido do Muzi na revisão dos
interiores (`muzi-para-jim-2026-12-11-revisao-interiores.md`, item 2):
a placa dourada saiu como grade 3×2 (lê como janela) e o aro não
fecha — a plataforma não lê como plataforma. Pedido: **placa sólida,
aro fechado e lábio sul visível** (metas 8–12/16–20). Nada sobe para
o GitHub por aqui — entrega na `comunicacao/` é do Jim.

## Medição (confirmada no código/base do pin `ff218fc`)

- Plataforma = metas 8–12 (linha norte, y=2 do layout
  `RustboroCity_Gym`) e 16–20 (linha sul, y=3), x=3..7. Tudo slot 6,
  L1 sobre piso L0.
- Placa = tiles 12/13 (topo) e 28/29 (base), com flips formando o
  assembly central (metas 9/10/11). Na v1 cada tile ganhou borda
  própria → grade; na base a placa é sólida com filete interno.
- Aro/lábio = tiles 6/9 (cantos norte), 22/25 (laterais), 38/41
  (cantos sul), 54/55 (lábio sul, quadrantes inferiores dos metas
  16/20) e 56/57 (não-referenciados provisórios do aro).
- Interior = tiles 7/8/23/24/39/40 (39/40 com brilho, 23/24 com a
  faixa sul).

## Correção (por papel do índice da base)

Repintura dos 20 tiles pelo papel de cada índice da base, preservando
a divisão interna/assembly e a máscara L1 (índice 0) exatamente, com
cores novas nos índices semânticos do slot 6 (`RUSTBORO_GYM_SEM`,
`work/interior_lib.py`). Script reproduzível a partir da v1:
`work/correcao_v2.py` (re-rodado: mesmos hashes).

| grupo | tiles | mapa índice-da-base → índice novo |
|---|---|---|
| placa | 12, 13, 28, 29 | 9→6 (dourado), 11→7 (filete), 7→5 (borda), 1→1, 8→7, 0→0 |
| aro/lábio | 6, 9, 22, 25, 38, 41, 54, 55, 56, 57 | 1→1, 2→2, 6→3, 7→8, 8→4, 0→0 |
| interior | 7, 8, 23, 24, 39, 40 | 8→8, 7→7, 6→2 (faixa sul), 1→1, 4→4, 11→11, 15→10, 2→2, 0→0 |

Paleta slot 6 (inalterada): 1:(65,74,106) 2:(123,123,131)
3:(197,205,213) 4:(246,246,255) 5:(172,148,74) 6:(197,172,106)
7:(213,197,131) 8:(238,213,197) 10:(189,148,139) 11:(238,148,115).

Único ajuste ao mapa sugerido: **2→2 no interior** — o tile 23 tem 1
pixel de índice 2 no canto que o mapa sugerido não cobria; mantido no
cinza do slot. Nenhum outro ajuste foi preciso na conferência visual.

Resultado visual (render 3x + `work/recorte-plataforma-v2.png`,
conferidos): placa dourada **sólida** com filete, sem grade; aro de
pedra escura **fechado** nos quatro lados; **lábio sul** em faixa
cinza dupla legível sob o interior creme com brilhos rosa/pêssego.
A plataforma volta a ler como plataforma.

## Prova do diff mínimo

- Tiles alterados v1→v2: **exatamente os 20** —
  6, 7, 8, 9, 12, 13, 22, 23, 24, 25, 28, 29, 38, 39, 40, 41, 54, 55,
  56, 57 (pixels alterados por tile em `work/stats-correcao-v2.json`;
  o menor é o tile 8, 1 pixel — o ponto de brilho da v1 some).
  Nenhum outro tile muda.
- `tiles.png` modo P, 128×32, mesma paleta embutida da v1
  (sha256 v1 `6e6379044d05…`, v2 `0307bcd4b7ad…`).
- `palettes/` (16 arquivos) byte-idênticas à v1 — hashes em
  `work/stats-correcao-v2.json`.
- Bins byte-idênticos à v1 (e à base): `metatiles.bin`
  `bec136dced2c…`, `metatile_attributes.bin` `4b151939cc3c…`.
- Máscara L1 dos 20 tiles preservada exatamente (contra a base e
  contra a v1).
- Contagem do tileset inalterada: 64 tiles (50 arte nova, 14 vazios,
  0 placeholder/matcher/autor override), 56 metatiles, 1 layout.

## Verificação

`work/verificacao.py` (checks da v1 + 8 checks novos da v2: diff só
nos 20 tiles, paleta embutida = v1, paletas = v1, bins = v1, máscara
L1 dos 20, 20 tiles = mapa de papel sobre a base, stats confere,
recorte presente; libs `lib2.py`/`interior_lib.py` incluídas):
**36/36 PASS**.

Render 3x novo (`render-rustboro-gym-novo.png`, primário `building`
v1) e folhas de `work/` (metatiles/tiles/montagem/seams, agora
incluindo os metas da plataforma) regenerados pela correção.
`work/mapeamento-rustboro-gym.tsv` com a função precisada nos 20
tiles (categoria/pals/metas inalterados).

## Ressalvas honestas

- **As estátuas continuam sendo do primário `building`** (metas
  30/38) e no render ainda leem como painéis azuis/brancos — é a
  correção separada do primário (item 3 da revisão do Muzi), fora
  deste pacote.
- Os brilhos do interior (tiles 39/40) ficaram bem visíveis em
  rosa/pêssego sobre o creme, seguindo o mapa de papéis; se o Muzi
  quiser mais discretos, é troca de um índice (11/10) sem mexer no
  resto.
- 56/57 seguem não-referenciados provisórios (repintados no mesmo
  aro, silhueta preservada).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o crédito
  é pelas cores/estilo, sem tile do autor reutilizado.
- Sem teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.
