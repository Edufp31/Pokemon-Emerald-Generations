# Sootopolis v2 — retrabalho de telhados (P3 cosmética)

Pacote de redesenho do tileset secundário `gTileset_Sootopolis`
(fase 2, Hoenn Gen IV, projeto Pokemon-Emerald-Generations).
Base pin `ff218fc`. **Nada subiu ao GitHub; nada integrado.**
Aguardando conferência da folha pelo coordenador e aprovação
visual do Muzi.

## O que mudou vs v1

Só a superfície do cone das 11 torres de SootopolisCity. Na v1,
os tiles 12/13/28/29/44/45/60/61/70/71 usavam a telha do autor
208/209 (padrão de cruzes `+`) e os demais tiles de cúpula o
`p_casa` (faixa clara horizontal a cada 4 px + speck); cruzes e
faixas atravessavam as arestas das facetas. A v2 repinta o cone
**como conjunto** num canvas canônico 48×56 (ápice y0–15,
fileira 0 y16–31, fileira 1 y32–47, topo da fileira 2 y48–55),
com o pintor analítico de `work/arte_cone.py`, e fatia de volta
nos tiles existentes (`put()` com assert de consistência; todos
os contextos do escopo são L1 slot 6, sem flip, quadrante único,
logo o fatiamento serve às variantes A/B, 515, 516, 532, 547,
548 e aos ápices 568–571/585):

- cinco facetas planas, sem textura, separadas por arestas retas
  que irradiam do ápice (23.5, 8): frontal
  `|dx| <= 0.28·(y-8)-0.3` → índice 14 (mais escuro);
  laterais-frontais `|dx| <= 0.55·(y-8)+0.5` → 12 (esquerda) /
  13 (direita); externas → 11 (esquerda, mais claro) / 12
  (direita); cap do ápice (y<=10) 11/12;
- fileira de luz sob cada anel (y=33 e y=43, só na faceta
  frontal) em índice 12, para o patamar ler separado do anel;
- só pixels de cúpula são repintados (onde a base tem índice
  11–14, classe de papel "superfície da cúpula"). Contorno (7),
  anéis (8, contínuos em y=32/42/51), rim/fachada (1–6) e
  máscara (0) ficam byte a byte como na v1. A base entra só como
  referência de função/máscara; nenhum pixel vanilla copiado.
  Tons do slot 6 da v1: 11=(148,164,180) → 14=(65,74,106).

**Diff exato vs v1 — 28 tiles, nenhum outro:**
11, 12, 13, 14, 26, 27, 28, 29, 30, 31, 42, 43, 44, 45, 46, 47,
58, 59, 60, 61, 62, 63, 70, 71, 75, 76, 77, 78.
Os 4 tiles do escopo sem pixel de cúpula (10/15/74/79, rim puro)
saíram idênticos à v1. Fachada/janela-losango/rim/base da torre
(24/25, 51, 95, 101–106, 111, 117–122, 127, 133–134) intactos —
inclusive as reutilizações nas metas 534/542 e 566/567/574/575.

Todo o resto é byte-idêntico à v1: paletas (16/16), `anim/`
(16 quadros `stormy_water`; os slots animados são os tiles
240–335, o cone usa tiles < 80, nenhum slot animado afetado),
`metatiles.bin`, `metatile_attributes.bin` (= base) e todos os
demais tiles.

Contagens (medidas): arte-nova 192→**202** (os 10 tiles da telha
do autor no cone viraram arte-nova), autor-override 13→**3**
(8/9 calçada do terraço, 51 parede lisa), vazios 131, total 336.

**Diff de render NOVO × V1 (medido, nos 2 layouts): 6.842 px em
exatamente 110 células** — as 10 células de cada uma das 11
torres (ápice + fileiras 0–2), nenhuma outra. Ginásio, Mart,
Centro, planos, lago e o resto da cidade idênticos à v1.

## Tiles 288/295/320/327 — pergunta aberta ao Muzi

**Não restaurados, não apagados, não tocados:** continuam
brancos (0 px), byte-idênticos à v1, e a verificação prova isso.
Como medido no `work/STATUS-PAUSA-P3.md`, cada um tem uso 1 em
SootopolisCity_LegendsBattle — são os 4 cantos da ilha do
Groudon (metas globais 692/695/708/711, L1 slot 10, posições
(27,43), (30,43), (27,45), (30,45)); na base são fragmentos da
borda da ilha (11/9/24/19 px, índices 6/7). Como são L1 sobre a
água, o branco não abre buraco — a ilha só perde os 4 cantos.
Restaurar os fragmentos da base é trivial se o Muzi aprovar;
fica como decisão dele, como no precedente do tile 326 de
fallarbor.

## O que a folha mostra, torre a torre

`folha-predio-a-predio.png` (734×3580): 11 torres × NOVO | V1 |
VANILLA, zoom 4x, recorte 3×5 metatiles (ápice + 4 fileiras).
Todas as 11 usam os mesmos tiles de cone, então o desenho novo é
o mesmo nas 11; o que muda é a base/contexto:

1. **B padrão (cols 27–29, linhas 0–4)** e 9. **B padrão
   (53–55, 15–19):** cone limpo, facetas planas, janela-losango
   intacta; V1 com cruzes claras atravessando as arestas.
2. **B dir.515 (51–53, 0–4)** e 10. **B dir.515 borda W (0–2,
   16–20):** idem, com a coluna direita 515.
3. **B janela (22–24, 1–5)**, 4. **B janela (54–56, 1–5)** e
   6. **B janela (52–54, 8–12):** idem, com janela retangular
   (516/524) na base, intacta.
5. **A completa (8–10, 2–6):** topo 513/514 + base
   547/532/548 + 555/540/556 com pilares; cone idêntico.
7. **topo B/base A (8–10, 13–17)** e 8. **topo B/base A
   (43–45, 13–17):** idem.
11. **topo A/base B (53–55, 33–37):** topo 513/514, base B,
    coluna direita 515; cone idêntico.

Em todas: sem cruzes, sem faixas horizontais, sem speck;
faceta frontal escura legível, laterais mais claras, arestas
retas do ápice à base, anéis escuros contínuos, ápice e base do
cone legíveis. `work/zoom-cone-v2.png` (8x, NOVO|V1|VANILLA da
torre canônica) e `work/teste-seams-sootopolis.png` conferidos
por Jim. Renders 3x NOVO×V1×VANILLA dos 2 layouts em
`render-sootopolis-city-{novo,v1,vanilla,3x}.png` e
`render-sootopolis-city-legends-battle-{novo,v1,vanilla,3x}.png`,
verificados pixel a pixel contra renders refeitos em memória.

## Verificação

`work/verificacao.py`: **50/50 PASS no pacote e 50/50 PASS na
cópia isolada** (rebuild completo a partir de `work/`).
Pacote e cópia isolada byte-idênticos (raiz e work/).

Hashes (sha256): `tiles.png`
`edf2a9e92419ca40367ef2aa4ec275f5bfc9fa54e59fa100e1010c6e731c6bf8`
(v1: `62b3f107…`); `folha-predio-a-predio.png`
`7fe2f3c3e3ddf9941d0ea0e337a6a508285f9d644f8c016bdad5ae9bbf5767d6`;
`metatiles.bin` `5d0dc030…` (= base);
`metatile_attributes.bin` `730c1bc4…` (= base). `anim/` e
`palettes/` byte-idênticos à v1 (referência em `work/v1/`).

A verificação cobre: diff exato (28 tiles), escopo sem cúpula
intacto, 288/295/320/327 brancos = v1, pixels fora da cúpula =
v1 e máscaras = base nos 32 tiles do escopo, canvas 48×56 =
facetas do pintor, anéis contínuos, contextos L1/slot 6/sem
flip, vazios, L0 sem índice 0, máscara L1 fora da animação,
bins = base, paletas = v1 byte a byte + quantização 15-bit +
slots 0–5 general v2 + slots 6–10 só cores do autor + backdrop
+ slots 11–15 = base, entradas primárias/secundárias por slot,
stats v2, mapeamento v2 (336 linhas), renders (4 arquivos × 2
layouts, tamanhos, pixels e painéis do 3x), diff de render
confinado às 110 células das torres (6.842 px), folha (tamanho,
33 painéis = recortes refeitos, 3 versões diferentes), animação
(16 quadros = v1, modo P 64×48, quadro 0 = tiles 240–287/
288–335, ciclo de lava), seams, e **nenhum caminho absoluto em
nenhum .py de work/**. Zero `__pycache__`/`.pyc`.

## Ressalvas

- Facetas propositalmente planas, sem textura de telha: é o
  desenho do plano aprovado no STATUS (a textura era o defeito).
  A faceta frontal (14) tem a mesma cor do contorno (7), como no
  vanilla — a aresta frontal/lateral lê pelo contraste de tom,
  não por linha.
- A fileira de luz sob os anéis (y=33/43) é sutil (1 px, índice
  12); se o Muzi preferir sem, é remoção trivial no pintor.
- Ressalvas herdadas da v1 seguem valendo (cratera fria, casas
  pêssego, água do lago do primário, tempestade listrada, ilha
  elipse simplificada, destino dos quadros da animação inferido
  dos dados) — ver `work/RELATORIO-v1.md`.
- Sem teste em mGBA e sem build; nada integrado; a aprovação
  visual do Muzi na folha é o gate antes de integrar.
- Crédito provisório ao CraftMC/João Gabriel (calçada/parede do
  autor restantes); crédito final vai na tela de créditos do
  jogo.

## Decisões pendentes

1. **Aprovação visual do Muzi** na folha (gate de integração) —
   incluindo aceitar as facetas planas sem textura e a fileira
   de luz sob os anéis como estão.
2. **Tiles 288/295/320/327:** restaurar os fragmentos dos cantos
   da ilha do Groudon ou manter brancos como na v1/v2?
3. Nenhuma outra: o pacote fecha a P3 de sootopolis; P3 restante
   (fortree, lavaridge) segue a ordem do coordenador.

## Arquivos

- Raiz: `tiles.png`, `palettes/`, `metatiles.bin`,
  `metatile_attributes.bin`, `anim/stormy_water/` (16 quadros),
  `folha-predio-a-predio.png`,
  `render-sootopolis-city-{novo,v1,vanilla,3x}.png`,
  `render-sootopolis-city-legends-battle-{novo,v1,vanilla,3x}.png`,
  `RELATORIO.md`.
- `work/`: `arte_cone.py`, `build_sootopolis_v2.py`,
  `verificacao.py`, `lib2.py`, `stats-sootopolis-v2.json`,
  `mapeamento-sootopolis-v2.tsv`, `zoom-cone-v2.png`,
  `teste-seams-sootopolis.png`, `sootopolis-anim-novo.png`,
  `sootopolis-{metatiles,tiles}-novo-*.png`, `check-sootopolis-*.png`,
  `STATUS-PAUSA-P3.md`, `RELATORIO-v1.md`, scripts de medição
  (`inventario.py`, `torres.py`, `cone.py`, `cone2.py`,
  `inspecao.py`, `explora.py`, `fetch_base.py`) e folhas de
  inspeção `insp-*.png`, `base/`, `autor/tileset0/`,
  `primario-general-v2/`, `v1/` (tiles.png + palettes/ + bins +
  anim/, referência), `mapeamento-sootopolis.tsv` e
  `stats-sootopolis-final.json` (v1).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-sootopolis-v2.md` + `sootopolis-v2-folha-predio-a-predio.png` + `fase2-sootopolis-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
