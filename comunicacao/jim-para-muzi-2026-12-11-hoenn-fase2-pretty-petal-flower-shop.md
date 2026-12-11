# Fase 2 — secundário `pretty_petal_flower_shop` (loja de flores da Rota 104)

Redesenho de Hoenn 1.9.x — **sexto da leva lojas/museus/casas
especiais**, após `lilycove_museum`, `bike_shop`,
`oceanic_museum`, `mauville_game_corner` e
`pokemon_day_care`. Combina com o primário `building`
redesenhado **v2** (`fase2-building-primario-v2`, slots 0–5)
— confirmado na base, **não é misto** (nenhum layout com
`general`). Método por função/assembly, sem matcher. Do
autor CraftMC entram só as **cores** do #0/#20 (override 0,
justificado abaixo); o resto é arte nova original no estilo
dele (Q3). Atlas/render só referência visual — nenhum pixel
vanilla copiado (máscara L1 preservada; nos tiles compostos
a divisão interna segue o papel do índice da base, repintada
com cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base (pin `ff218fc`), drop-in. Nada sobe para o GitHub por
aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

352 tiles (128×176), **72 metatiles**, **1 layout**
(`Route104_PrettyPetalFlowerShop` 15×9: parede amarela com
rodapé verde, quadros e janela na parede norte, piso claro
quadriculado, balcão laranja em L a oeste, bancos redondos
de madeira, estante cinza de sementes, mesas verdes com
vasos de barro e flores de várias cores, caixas de flores
e vasos brancos). 103 tiles referenciados (102 desenhados +
1 vazio em L1 — 280), 250 vazios no total e **nenhum**
desenhado não-referenciado. 51 metatiles usados no layout,
21 nunca usados (0/4–7/13–15/40/41/48–50/56–58/64–68 —
todos vazios do primário). Das 576 entradas de metatile,
297 apontam para tile secundário e 279 para tile primário
(todas no slot 0, todas o vazio 0). 2 células de metatile
primário no layout (metatiles 6/7 do `building`, capacho).

**Recolor cruzado medido: nenhum.** Entradas secundárias só
nos slots 6 (263) e 7 (34); nenhum tile em mais de um slot
e nenhum tile nas duas camadas.

## Contagem (352 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 102 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 250 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta do autor (tiles 45/46, metades
  esquerda/direita de um vaso branco) não casa com o
  assembly daqui — os vasos brancos da floricultura são um
  tile único repetido (342, metatiles 31/38) e os vasos de
  barro vêm integrados às mesas de flores (336–339,
  metatiles 37/45), com pernas da mesa no mesmo tile.
  Forçar o override quebraria a peça (lição dos telhados:
  função parecida, assembly errado). Cama/pia/PC do #20
  também não têm correspondente. Entram as cores dele.
- **#0**: fachada/copa são assembly de exterior; aqui é
  interior de loja — sem peça correspondente. Entram as
  cores dele (verdes das plantas, amarelo da parede).
- **#41 (Game Corner)**: sem peça de floricultura (e o zip
  não traz o binário dele) — não usado.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats) e não há desenhados não-referenciados provisórios.
Arte nova por função: parede amarela/quadros/janela, piso
claro quadriculado, balcão/bancos laranja, mesas verdes,
vasos de barro e brancos, estante cinza e flores
vermelhas/salmão/azuis/amarelas.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7 só com cores das paletas do autor #0/#20 (Q3),
nos papéis de índice da base (temas em `PRETTY_PETAL_SEM`,
`work/interior_lib.py`): slot 6 parede amarela (12/13/14) +
piso claro (10/11/15) + verde das plantas/mesas (2/3/4) +
balcão/bancos laranja (7/8/9) + flores vermelhas (5/6);
slot 7 flores (5/6 salmão/vermelho — o autor não tem rosa,
Q3; 7/8 azul, 9/10 amarelo, 11/12 pêssego) + verde (2/3/4)
+ cinza de estante/vasos brancos (13/14/15). Índice 0 =
backdrop da base; slots 8–15 = cópia da base (não usados).

## Animação

**Nenhuma na base do secundário** (caminhos lidos como texto
de `src/tileset_anims.c` do pin — `work/base/anim-discovery.json`,
destinos vazios; não há caminho
`pretty_petal_flower_shop/anim/`). A animação de interior é
a do primário (`tv_turned_on`, pacote do primário
`building`). Sem pasta `anim/` neste pacote.

## Renders

3x novo × vanilla do layout (`Route104_PrettyPetalFlowerShop`,
720×432 cada), com o primário `building` v2. Folhas de
metatiles/tiles novos e vanilla, montagem (novo × vanilla
lado a lado) e seams em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; parede, piso, balcão, bancos,
estante, mesas e flores legíveis, sem xadrez de placeholder.
Verdes das plantas/mesas mais saturados e piso um pouco
mais azulado que o vanilla (cores do autor) — decisão de
estilo, registrada. O capacho da porta é do primário
`building` v2 (muda junto com ele, não é deste pacote).

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado
128×176 índices 0–15, vazios idênticos (250), nenhum L0
desenhado com índice 0, máscara L1 preservada, nenhum
desenhado não-referenciado, bins byte-idênticos (metatiles
`59ae11320218…`, atributos `7361738d9573…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 6/7 só cores do autor #0/#20, índice 0 = backdrop da
base, slots 8–15 = cópia da base, entradas por slot medidas
(secundárias 6/7, primárias só slot 0 com vazio 0 ×279),
sem recolor cruzado, nenhum tile em mais de um slot nem
nas duas camadas, contagem soma 352, placeholder/matcher/
fallback/autor override 0, mapeamento TSV presente (353
linhas), 1 layout 15×9 `building`, renders 3x nas dimensões
certas, 72 metatiles/103 referenciados/1 vazio referenciado
(280), sem animação no secundário, material do autor no
pacote, seams e montagem presentes. **Autocontida** (pedido
do Muzi): material do autor (#0/#20/#41), primários e base
copiados para dentro de `work/`; build + verificação
rodados de uma cópia isolada do pacote em `/tmp`, 30/30
PASS. Build reproduzível: `work/build_pretty_petal.py`
(base em `work/fetch_base.py`, exploração em `work/explora.py`
+ `work/exploracao-base.md`, mapeamento em
`work/mapeamento-pretty-petal.tsv`, stats em
`work/stats-pretty-petal-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Autor override 0 neste tileset (justificado acima): o
  crédito ao CraftMC aqui é pelas cores do #0/#20 e pelo
  estilo, não por tiles dele.
- As flores rosas do vanilla viram salmão/vermelho — não há
  rosa nas paletas do autor #0/#20 (Q3, cores provisórias).
- Nos tiles compostos (parede, piso, balcão, mesas, flores)
  a divisão interna segue o papel do índice da base — a
  silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão e
  veio são padrões esparsos simples, sem redesenho de forma
  dos móveis; verdes mais saturados (cores do autor).
- 21 metatiles nunca aparecem no layout (todos vazios do
  primário) — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir).
  Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

## Próximo da fila

`pretty_petal_flower_shop` fechado — leva lojas/museus/casas
especiais segue. Próximos do inventário (§3):
`pokemon_fan_club`, `mystery_events_house`,
`pokemon_school`, `mossdeep_game_corner` (reaproveita a
linguagem de cassino do `mauville_game_corner`) e
`seashore_house`.

**Entrega nesta pasta:** este relatório + `render-pretty-petal-flower-shop-fase2.png` + `redesign-hoenn-fase2-pretty-petal-flower-shop.zip` (tileset completo, renders novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `pokemon_fan_club`, já iniciei; se preferir outra ordem, avisa.
