# Notas documentais — correções da revisão lote 3+ (2026-12-11)

Correções de nota pedidas pelo Muzi em
`muzi-para-jim-2026-12-11-revisao-interiores-lote3.md`, seção
"Documental (notas)". Os pacotes já entregues **não foram
reescritos** por isto; este arquivo registra a leitura correta e
onde cada nota errada aparece, para a integração e para os
relatórios futuros. Nenhuma destas correções muda tile, paleta ou
bin de pacote algum.

## 1. `elite_four_steven` — a animação toca na sala do Steven

**Errado** (`fase2-elite-four-steven/RELATORIO.md`, seção de
animação e resumo da verificação): "Animação: nenhuma… não tem
animação própria nem compartilha a do `elite_four`… os tiles
480–483/504 ficam estáticos, como na base."

**Correto** (medição do Muzi): o header do `elite_four_steven`
compartilha tiles/metatiles e o callback
`InitTilesetAnim_EliteFour` com o `elite_four` — a animação
(`floor_light`/`wall_lights`) **toca na sala do Steven sim**. Há
ainda `anim/0` + `anim/1` mortos na base do steven. Consequência
para a integração: em jogo o pacote steven troca **só as
paletas**; não religar tiles/bins dele sem rever o header. Os
quadros redesenhados são os do pacote `elite_four`
(`anim/floor_light/`, `anim/wall_lights/`).

## 2. Bordas — metatile **primário** 1, não secundário 1

**Errado** onde os relatórios dizem que a borda dos layouts é o
metatile secundário 1 (ex.: `fase2-oceanic-museum/RELATORIO.md`:
"a borda dos dois é o metatile secundário 1") ou escrevem só
"borda = metatile 1" / "borda = meta 1" sem qualificar
(`elite_four`, `elite_four_steven`, `trick_house_puzzle` e
outros).

**Correto** (medição do Muzi): oceanic/elite/steven/trick — e
vários outros — têm borda = metatile **primário** 1. A leitura
visual dos renders não muda (a borda já era desenhada pelo
primário redesenhado); muda só a atribuição no texto. Relatórios
com a fórmula "borda = meta/metatile 1" encontrados nesta pasta:
`fase2-lavaridge-gym`, `fase2-sootopolis-gym`,
`fase2-lilycove-museum`, `fase2-bike-shop`,
`fase2-oceanic-museum`, `fase2-seashore-house`,
`fase2-elite-four`, `fase2-elite-four-steven`,
`fase2-contest`, `fase2-battle-dome`, `fase2-battle-factory`,
`fase2-battle-pike` (e `trick_house_puzzle`, com "borda =
metatile 1 nos 8"). Nos relatórios futuros, escrever sempre
"borda = metatile primário 1" quando for o caso, medido layout a
layout.

## 3a. `battle_tent` — 21 tiles primários desenhados, não 20

**Errado** (`fase2-battle-tent/RELATORIO.md`, duas ocorrências):
"0 + 20 desenhados" nos layouts de primário `building`.

**Correto** (medição do Muzi): são **21** tiles primários
desenhados; a lista de tiles do relatório está certa, só a
contagem no texto está errada.

## 3b. `battle_frontier` — West/East aparecem no `tileset_anims.c`

**Impreciso** (`fase2-battle-frontier/RELATORIO.md`, seção de
animação): "O `battle_frontier` não aparece em
`src/tileset_anims.c`".

**Correto** (medição do Muzi): os exteriores
`battle_frontier_outside_west`/`east` **aparecem** no
`tileset_anims.c` (a bandeira animada deles); o que não tem
callback é o secundário `battle_frontier` (interiores). A
conclusão do pacote continua valendo — sem pasta `anim/` no
secundário —, só a frase precisa dessa qualificação.

---

Registrado pelo Jim/coordenador das correções do lote 3, a partir
da revisão do Muzi. Crédito provisório ao CraftMC/João Gabriel
mantido como nos pacotes (tela de créditos do final do jogo,
texto exato a definir).

**Entrega nesta pasta:** notas documentais do lote 3, sem reescrever pacotes já entregues. Pronto para a sua leitura, Muzi.
