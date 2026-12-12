# Fase 2 — secundário `lilycove` v2 (P3 cosmética: telhados das casas)

Primeiro pacote da P3 do retrabalho de telhados do redesenho de
Hoenn 1.9.x. Escopo: SÓ as casas de Lilycove City — 6 casas azuis
+ casa amarela. Nada subiu; não aplicado no jogo; sem teste em
mGBA/build. Medição completa em `work/medicao-lilycove-v2.md`.

## Resultado em uma frase

**As 6 casas azuis voltam a ler cumeeira, inclinação, beiral e
fachada, com porta (lintel + maçaneta) e janela legíveis — o
retângulo de padrão repetido sumiu; e a casa amarela volta a ser
dourada (rampa 6–12 + escuros 4/5), sem um pixel de menta.**

## O defeito (v1)

- Telhados azuis: a v1 repintou os índices 6/7
  (contorno/costura) como 3/4 nos tiles do telhado — ex.: tile 33
  base `{2:6, 3:18, 4:18, 7:22}` → v1 `{2:9, 3:38, 4:17}` — e
  aplicou o padrão do autor 208/209 nos tiles 258/259/274/275/
  290/291, apagando a moldura e a porta (só o lintel amarelo
  sobreviveu). Paredes 64/65/66/80/81/82 também viraram padrão
  repetido.
- Casa amarela: o ouro vanilla 13/14 é verde-claro/menta no
  slot 5 do general v2; a v1 ainda virou as costuras escuras 6
  em ouro 8/9 e os contornos 7 em ouro claro 7 — prédio lavado,
  sem contorno.

## O que foi feito (60 tiles, diff v1×v2 = 2916 px)

### Casas azuis — 27 tiles slot 8, redesenho original

Mapeamento por função/posição na assembly (nunca por textura):
cumeeira 83/1/2 (tampas claras com costura 7), faixa de
acabamento + início da inclinação 16/17/18 (linha escura 7 +
banda clara 1), inclinação 32/33/34 (painéis verticais com
costura 7 + linhas de fiada em 7 nas fileiras 2 e 5),
beiral 48/49/50 (faixa cinza 6/5 + sombra 7 + face inferior 5),
parede 64/65/66/80/81/82 (painel azul 2/3/4 com costura 7,
borda creme 8, rodapé 7 + base 5), porta 258/259 (lintel
amarelo D/C com borda oliva E + linha 7) / 274/275 (painéis com
travessa 7 e maçaneta branca/laranja B/F na posição vanilla) /
290/291 (painel mais escuro 4 + rodapé 7 + base 5), janela
19/35/51 (moldura 7, vidro claro A/B, peitoril 5). Paleta slot 8
da v1 (cores do autor Q3); nenhum pixel vanilla copiado — o
vanilla serviu só como referência de função/máscara. Máscaras L1
preservadas (= v1 = base). Tiles 33 e 49 (usados em L0 nas metas
91/92) sem índice 0 em nenhum pixel.

### Casa amarela — 33 tiles slot 5, remapeamento

Remap de índices do layout da base para o slot 5 do general v2,
SEM mexer no slot 5 nem nas paletas: `0→0, 1→1, 2→1, 3→2, 4→4,
5→3, 6→4, 7→5, 9→1, 10→2, 11→6, 12→7, 13→12, 14→9` — ouro na
rampa 6/7/12/9, escuros em 4/5, vidro/claro em 1/2. Zero px de
menta/verde (13/14/15) nos 33 tiles. Exceção: tile 185 mantém o
preenchimento da v1 (11) nos 4 px de base-0, porque é usado em L0
(meta 150). Máscaras dos 33 = v1.

## O que NÃO mudou

- `metatiles.bin` (`cb7b2efc0089…`) e `metatile_attributes.bin`
  (`89a199ac8077…`) byte-idênticos à base do pin (`ff218fc`) e à
  v1. 16 paletas byte-idênticas à v1. Sem animação na base — sem
  `anim/` no pacote.
- Outros 372 tiles byte-idênticos à v1. Outros 9 layouts
  (Rotas 121/122/123 + 6 áreas da Safari Zone) re-renderizam
  idênticos v1×v2 — nenhum tile alterado é usado neles.
- Nada de general-v3, battle_pyramid, Mochila, caça a bugs ou
  outro pacote.

## Diff honesto v1 × v2

60 tiles alterados, lista exata em
`work/stats-lilycove-v2.json` e `work/mapeamento-lilycove-v2.tsv`:

| tiles | assembly | o que mudou |
|---|---|---|
| 83, 1, 2 | cumeeira | tampas claras 1/2 com costura 7, borda superior 7 |
| 16, 17, 18 | faixa/inclinação | linha 7 + banda 1 + painéis com fiada em 7 |
| 32, 33, 34 | inclinação | painéis verticais 4/2/3 com costura 7 + fiadas nas fileiras 2 e 5 |
| 48, 49, 50 | beiral | faixa cinza 6/5 com costura 7, sombra 7, face inferior 5 |
| 64, 65, 66, 80, 81, 82 | parede | painel azul com costura 7, borda creme 8, rodapé 7 + base 5 |
| 258, 259 | lintel/porta topo | lintel amarelo D/C + borda E + linha 7; porta topo 3 com costura 7 |
| 274, 275 | porta meio | painéis 3 com travessa 7; maçaneta B/F em 274 |
| 290, 291 | porta base | painel escuro 4 + rodapé 7 + base 5; base da maçaneta em 290 |
| 19, 35, 51 | janela | moldura 7, vidro A/B, peitoril 5, parede 2 + rodapé 7 + base 5 |
| 184–266 (33) | casa amarela | remap para rampa dourada 6–12 + escuros 4/5 (tabela no build) |

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 6x NOVO × V1 ×
VANILLA, casa a casa — 6 azuis + amarela. Conferido em visão:

- **Azul 1 e 2** (x35-38 e x41-44 y3-6): cumeeira clara com
  costura, faixa de acabamento, inclinação com painéis e fiadas,
  beiral com sombra, porta azul com lintel amarelo e maçaneta
  laranja, janela de 4 vidros. Na v1: retângulo de padrão e porta
  apagada.
- **Azul 3** (x11-14 y11-14, topo 93-95/101-103): idem, telhado
  e porta legíveis; o topo usa L0 de rocha do primário (metas
  93-95/101-103), inalterado.
- **Azul 4 larga** (x37-41 y11-14): duas janelas + porta central,
  todas legíveis; telhado contínuo nas 5 colunas.
- **Azul 5** (x54-57 y12-15, topo misto): idem; sem regressão
  no trecho de penhasco ao lado.
- **Azul 6** (x10-13 y19-22, topo 83/74/84 + 91/92): telhado,
  porta e janela legíveis; a 2a fileira usa as metas 91/92 (L0
  de 33/49 — sem índice 0, conferido).
- **Amarela** (x36-41 y20-24): colunas e telhado dourados com
  costura escura, faixa dourada, letreiro azul-escuro com faixa
  clara, porta de ripas douradas e janela com 2 vidros no térreo.
  Na v1: menta lavado, sem contorno.

Renders 3x novo/v1/vanilla de LilycoveCity
(`render-lilycove-city-{novo,v1,vanilla}.png`). Diff de render
novo×v1 = 23167 px a 1x, todo dentro das 7 casas (0 px fora).

## Verificação

`work/verificacao.py` autocontida (base/, v1/, autor/,
primario-general-v2/ locais; scripts sem caminho absoluto): diff
exato v1×v2 (60 tiles, 2916 px), bins/paletas byte-idênticos,
máscaras = v1, L0 sem índice 0, 33/49 sem índice 0, remap
amarelo = tabela aplicada à base, zero menta, renders =
re-render, diff de render confinado às casas, outros 9 layouts
idênticos, folha/seams/mapeamento presentes, zero
__pycache__/.pyc. Resultado: **38/38 PASS** no pacote e **38/38
PASS** em cópia isolada em /tmp com rebuild (hashes
byte-idênticos nos arquivos conferidos). Rode com
`PYTHONDONTWRITEBYTECODE=1` para não criar `__pycache__`.

## Ressalvas honestas e decisões pendentes

- A inclinação do telhado azul usa um ritmo regular de 8 px (o
  mesmo tile 33 nas duas fileiras): as fiadas não são
  desencontradas entre as fileiras, como no vanilla. Desencontrar
  exigiria um segundo tile de inclinação (ou metatile novo) —
  fora do escopo por-tile desta v2; decisão do Muzi/Edu se
  quiserem o desencontro.
- O telhado azul ficou um tom mais claro que o vanilla (rampa
  1–4 do autor/Q3, já apontado na v1) — provisório até o mGBA.
- A casa amarela é remapeamento de índices do layout da base
  (prescrito para este conserto), não arte nova: a textura
  salpicada da parede do térreo (tiles 190/223) continua a mesma
  do vanilla, só recolorida para claro 1/2.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-lilycove-v2.md` + `lilycove-v2-folha-predio-a-predio.png` + `fase2-lilycove-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
