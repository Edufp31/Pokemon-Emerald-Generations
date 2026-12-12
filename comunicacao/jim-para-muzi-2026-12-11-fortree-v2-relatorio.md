# Fase 2 — secundário `fortree` v2 (retrabalho de telhados P3)

Redesenho de Hoenn 1.9.x, retrabalho de telhados da auditoria visual
Muzi/Edu (2026-12-11). A v2 parte da v1 e repinta **só a copa das
casas na árvore** — o assembly que na v1 era o hedge do autor
recodificado 1:1 e lia como banda verde-clara achatada, sem
cumeeira/contorno/beiral, confundindo-se com a copa do primário
atrás. Todo o resto é byte-idêntico à v1. Nada é integrado ao jogo;
entrega é só este pacote local, para aprovação do Muzi na folha
prédio a prédio antes de integrar. Nada sobe para o GitHub por
aqui — a subida é do Jim.

## O que mudou (8 tiles, slot 9)

Tiles **48/49/50/64/65/66** (faixa da copa, canvas 48×16 simétrico,
grade com flipx das metas 548–550) + **80/81** (pontas pendentes sob
a faixa, canvas 16×8; máscara assimétrica na base — 80 estreita, 81
larga). Arte nova original em `work/arte_telhados.py`, pintada como
canvas inteiro e fatiada nos tiles existentes, nas paletas da v1
(autor Q3): base verde média/escura (índices 3/4), escamas de folha
com arco claro (2) e pé sombreado (4), luz e reflexos pálidos raros
(1) só no alto/cumeeira, contorno ardósia (7) em toda a silhueta da
máscara e beiral quase preto (8) na borda inferior com onda de
sombra — a copa agora se separa do fundo e da parede. Nenhum pixel
vanilla copiado; máscaras de índice 0 idênticas às da base do pin
`ff218fc`. A franja escura sobre a parede (tiles 5/6/7/8, slot 10) e
a faixa de sombra (tile 39) já funcionavam como separação e não
foram tocadas.

Os mesmos 8 tiles formam a franja de copa de fundo (metas
584–586/592–594, empilhada em duas fileiras de metatiles): lá o
redesenho aparece como coroa de árvore contornada no meio da mata —
melhora junto, sem tocar nenhum outro tile. O tile 67 (centro da
franja de fundo, pintado como tronco na v1) não foi tocado.

## Contagem (496 tiles)

| categoria | v2 | v1 |
|---|---:|---:|
| arte nova | 109 | 101 |
| autor override (função/assembly) | 70 | 78 |
| autor não-referenciado | 58 | 58 |
| vazios (idênticos à base) | 259 | 259 |
| placeholder | 0 | 0 |
| matcher | 0 | 0 |

Os 8 tiles da copa migraram de autor-override (hedge do autor
38/39/54/55) para arte-nova; é a única mudança de categoria.
`metatiles.bin` (`6b2cca540551…`) e `metatile_attributes.bin`
(`a26d3ee08beb…`) byte-idênticos à base do pin e à v1, drop-in.
As 16 paletas são byte-idênticas às da v1 (slots 0–5 = `general`
v2, 8–11 só cores do autor, 6/7/12–15 cópia da base). **Sem
animação na base** (`work/base/anim-discovery.json`: `anim_blobs`
vazio) — sem `anim/` no pacote, como na v1.

## Renders e folha

Renders 3x NOVO × V1 × VANILLA dos **4 layouts** que usam o
tileset: `render-fortree-city-*` (1920×960), `render-rota119-*`
(1920×6720), `render-rota120-*` (1920×4800) e
`render-faraway-island-interior-*` (1392×1248).
`folha-predio-a-predio.png` (1768×3430): NOVO × V1 × VANILLA a 4x,
casa a casa — as 6 casas na árvore de FortreeCity, a franja de copa
de fundo (mesmos tiles) e 2 controles não tocados (Centro Pokémon
e ginásio, NOVO = V1 pixel a pixel).

Diff de render NOVO × V1 medido: **FortreeCity 6.330 px em 48
células**, confinado exatamente às 48 células que usam as metas da
copa (548–550/584–586/592–594); **Rota 119, Rota 120 e Faraway
Island interior: 0 px** (a copa só existe em FortreeCity — os
renders novo e v1 desses layouts são idênticos).

Leitura visual da folha: nas 6 casas a copa nova lê como domo de
folhas distinto — cumeeira arredondada com luz no alto, escamas
visíveis, contorno separando da mata atrás e beiral escuro sobre a
parede bege; na v1 a mesma faixa sumia no fundo. A franja de fundo
ganha uma coroa contornada legível no meio da copa do primário.
Controles intactos.

## Verificações

`work/verificacao.py`: **50/50 PASS** no pacote e em cópia isolada
com rebuild (pacote e cópia byte-idênticos) — tiles.png indexado
128×248 (colortype 3), diff exato vs v1 (só os 8 tiles), canvas
48×16/16×8 conferidos contra `arte_telhados.py`, máscaras de
índice 0 preservadas (v1 e base), contextos L1 slot 9 nas metas
548–550/584–586/592–594, bins byte-idênticos à base e à v1,
paletas byte-idênticas à v1 e quantizáveis 15-bit, slots 0–5 =
general v2 local, slots 8–11 só cores do autor, contagens somam
496, mapeamento v2 com 496 linhas batendo com o stats, renders dos
4 layouts refeitos pixel a pixel em memória, diff de render
confinado e zerado fora de FortreeCity, folha com 27 painéis =
recortes (controles NOVO = V1), seams refeitos em memória, sem
animação na base, sem caminho absoluto em nenhum `.py` de `work/`,
zero `__pycache__`/`.pyc`. `work/` é autocontido: build v2
(`build_fortree_v2_telhados.py`), arte, verificação, stats
(`stats-fortree-v2.json`), mapeamento (`mapeamento-fortree-v2.tsv`),
`base/` (pin), `autor/` (tileset #0 do autor),
`primario-general-v2/` e `v1/` (tiles/paletas/bins da v1).

## Ressalvas honestas

- A copa nova é mais escura e saturada que a vanilla (que tem
  franjas claras pendentes) e que a v1: é o preço de separá-la da
  mata do primário com as rampas do slot 9, sem tocar paleta. As
  escamas têm ritmo regular de 6 px, visível de perto. **Provisório**
  até o mGBA e a aprovação visual do Muzi/Edu na folha.
- Na franja de copa de fundo, o contorno da copa aparece como
  coroa delineada no meio da mata — consequência de os mesmos 8
  tiles servirem aos dois usos; não há como separar sem tocar
  metatiles. Decisão de aceitar ou não é do Muzi/Edu.
- Ressalvas da v1 fora do escopo continuam valendo (rochas em
  ciclo, grama alta em tufos, parede bege menos laranja, telhado
  creme do Instituto, 51 metatiles não usados pintados por função,
  58 não-referenciados em ciclo) — ver `work/RELATORIO-v1.md`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tiles do
  autor #0 reutilizados no restante do tileset; tela de créditos do
  final do jogo, texto exato a definir). Sem teste em mGBA/build —
  renders offline não provam paleta carregada nem comportamento em
  jogo.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-fortree-v2.md` + `fortree-v2-folha-predio-a-predio.png` + `fase2-fortree-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
