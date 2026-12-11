# Redesenho de Hoenn — fase 1, passada de reutilização (tileset primário `general`)

**Entrega nesta pasta:** este relatório + `render-rota101-reuso.png` + `render-rota102-reuso.png` + `render-oldale-reuso.png` + `redesign-hoenn-fase1-reuso.zip` (tiles.png completo sem placeholder, palettes/, metatiles.bin, metatile_attributes.bin, anim/, renders novo × vanilla dos 3 mapas, tabelas de mapeamento e cópia deste relatório). Pronto para a sua revisão, Muzi — nada aplicado no jogo; só você sobe. Decisões Q2/Q3 aplicadas como você decidiu por delegação.

## O que foi feito

Os 235 placeholders xadrez e os 21 provisórios do piloto foram trocados por
tiles do autor (CraftMC / João Gabriel, tileset #0 Main Outside do FireRed
Definitivo, conforme o `LEIA-ME.md` do zip), mapeados **por função** — os
metatiles do autor (640, layout Kanto) e os do `general` (512, layout Hoenn)
têm ordens diferentes, e o mapeamento por índice foi testado e rejeitado
(133 tiles atribuídos com 63 conflitos). O tileset #20 não foi usado
(metatiles não verificados; interior, fora do escopo).

Decisões aplicadas (Muzi por delegação do Eduardo, 2026-12-10 23:42 BRT):

- **Q2 penhasco**: penhasco do autor, definitivo (não provisório). Isso
  incluiu substituir também 67 tiles de penhasco/rocha/ledge que o piloto
  tinha pintado como arte nova final por compartilhamento com metatiles
  classe (b) — sem isso, o penhasco misturaria dois estilos no mesmo mapa.
- **Q3 paletas**: as lacunas foram adaptadas às paletas do autor, não o
  contrário (detalhe abaixo).

`metatiles.bin` e `metatile_attributes.bin` continuam **byte-idênticos à
base** do pin `ff218fc` (composição, atributos e comportamento intactos —
drop-in).

## Contagem final (512 tiles)

| categoria | tiles | o que é |
|---|---|---|
| autor (matcher) | 180 | placeholder/provisório trocado por tile do autor via matcher por função |
| autor-override | 43 | troca manual conferida peça a peça (árvores, arbusto, flores, placas, letreiros) |
| autor-penhasco (Q2) | 67 | penhasco/rocha/ledge do autor, incl. tiles que eram arte nova compartilhada |
| autor-nao-referenciado | 40 | slots sem uso em nenhum metatile do `general`, preenchidos com tile do autor p/ não restar xadrez (não renderizam) |
| lacuna-recolorida | 128 | arte nova do piloto (lacunas de Hoenn + materiais compartilhados: grama, grama clara/alta, água, areia, cinzas etc.), recolorida p/ as paletas do autor |
| vazio | 54 | tiles vazios na base, continuam vazios |
| **placeholder xadrez restante** | **0** | conferido por script (`work/verificacao.py`) |

Total do autor: **330** · arte nova: **128** · vazio: **54** = 512.

Observação honesta sobre a categoria "lacuna-recolorida": a classificação do
piloto marcava como "final" todo tile usado em algum metatile classe (b),
inclusive materiais compartilhados com classe (a) (grama 2/3, grama alta,
água, areia, cinzas). Esses ficaram como arte nova recolorida — coerentes
nos renders porque a recolorização usa as cores do autor — em vez de trocados
por tiles do autor. Se o Eduardo preferir, grama/água/areia do autor podem
substituir esses slots numa passada de polimento; o mapeamento é por tile e
a troca é localizada.

## Método de mapeamento

1. Inventários visuais dos dois lados (`work/inventario-autor.md`,
   `work/inventario-hoenn.md`) a partir de folhas de tiles/metatiles com ID
   (`work/*-tiles-ids-*.png`, `work/autor-metatiles-ids-*.png`) e contextos
   (`work/contextos-hoenn.tsv`, `work/contextos-autor.tsv`: metatile, camada,
   quadrante, flips, paleta).
2. Matcher automático (`work/matcher.py`) pontuando cada tile Hoenn contra os
   640 do autor: IoU da máscara opaca (com flips), similaridade de família de
   cor, afinidade de quadrante/camada/paleta, penalidade p/ órfão.
   Candidatos em `work/candidatos.json` e `work/candidatos-penhasco.json`;
   pares conferidos visualmente em `work/pares-0..3.png`.
3. Overrides manuais (`work/overrides.py`, 43) onde o matcher errava a função:
   copa/base/tronco da árvore redonda (metatiles do autor 30/31/38/39),
   arbusto (12/13/28/29) e flores (508–511) — mesmos IDs/função no autor —,
   placa de rua (304/305/320/321), letreiros **LOJA** (225/226, já vinham do
   matcher), **C.P** (211/227) e **GYM** (382/383).
4. Tiles do autor desenhados p/ camada de cima têm cantos transparentes; em
   slot Hoenn só de camada de baixo, os cantos onde o vanilla era opaco
   foram preenchidos com a cor de fundo dominante do tile vanilla
   (grama/rocha), remapeada p/ a paleta final. Sem isso, as árvores ganhavam
   cantos pretos.

Tabelas: `work/mapeamento.tsv` (tile Hoenn → tile do autor, score, origem) e
`work/mapeamento-metatiles.tsv` (metatile → peças). Build reproduzível:
`work/build_reuso.py` (usa `work/reuso_lib.py`, `work/overrides.py` e os
candidatos). Stats em `work/stats-reuso.json`.

### Mapeamentos incertos / provisórios (não afirmar como definitivos)

- **11 mapeamentos com score < 0,75** (lista em `work/verificacao.py`):
  381, 217, 201, 233, 428, 427, 191, 287 (vários sem uso ou raros, casados
  com flor/copa do autor), 360, 259, 403.
- **Ponte/píer**: o #0 não tem ponte nem píer desenhados (inventário do
  autor). Os tiles Hoenn 498/499 (ponte) e postes de cerca/píer foram
  aproximados pelo matcher (máscara parecida); é o ponto mais fraco do
  mapeamento e candidato a arte nova ou aos secundários do autor.
- **Letreiro GYM**: no Hoenn ele ocupa 3 metatiles (448–450); o do autor cabe
  num só (360). O centro (449) recebeu GYM do autor; as laterais (342/359)
  são aproximação do matcher.
- **Prédios**: ao contrário do esperado no briefing, o #0 **contém** Mart,
  PC, GYM e casas — os prédios do `general` foram montados com tiles do
  autor (renders de Oldale: LOJA e C.P legíveis). Telhados laterais e alguns
  cantos são aproximação por máscara, não peça idêntica.
- **Caverna**: o autor tem uma boca de caverna (metatile 169); as variantes
  de Hoenn reutilizam as peças dela por máscara.

## Paletas (Q3) e como reverter

Base = 7 paletas reais do autor (0–6). Slots Hoenn 0–5 receberam as paletas
do autor **[3, 2, 0, 1, 6, 5]** respectivamente (slot 0 = prédio azul/água,
1 = prédio vermelho, 2 = folhagem/grama, 3 = penhasco, 4 = água
profunda/cachoeira, 5 = areia/terra). A paleta 4 do autor (água escura) foi
absorvida por remapeamento de cor mais próxima para os slots 0/4. Slots
6–15 mantêm a cópia do piloto/base (o `general` não os usa).

Tiles do autor: índices remapeados da paleta de origem p/ o slot Hoenn por
cor mais próxima (na prática, identidade quando a paleta de origem é a do
slot). Arte nova das lacunas: índices remapeados das paletas do piloto p/ as
paletas finais, também por cor mais próxima, com três ajustes manuais
documentados no `build_reuso.py`:

- índice 0 de cada slot mantém o backdrop do piloto;
- slot 1, índice 10 (creme, 9 px no autor) vira o verde-grama do autor
  (pal0 idx13) — a paleta 2 do autor não tem verde e as lacunas têm pixels
  de grama nesse slot; o índice 15 continua o azul do autor (a água do
  tile 286 mora no slot 1);
- slot 2, índice 7 era o magenta marcador do autor (sem uso) e vira o marrom
  escuro dele (pal0 idx6).

**Reversão**: tudo é gerado por `work/build_reuso.py` a partir do piloto e do
zip do autor; trocar a direção de Q3 = trocar `SLOT2AUT`/tabelas de
remapeamento e rodar de novo. Nenhum arquivo do piloto foi alterado.

## Animação

O zip do autor não traz quadros de animação separados identificáveis (os
órfãos incluem tiles soltos, mas sem config de animação). Os quadros do
piloto (`water`, `waterfall`, `land_water_edge`, `sand_water_edge`, `flower`)
foram mantidos e recoloridos p/ as paletas finais. A flor animada continua a
do piloto recolorida.

## Verificações (feitas, com evidência em `work/`)

- Estruturais (`work/verificacao.py`): `tiles.png` 128×256, modo P, índices
  0–15; 16 paletas × 16 cores; cores do autor herdadas da extração da ROM,
  quantizáveis p/ 15-bit com desvio máximo de 2/255 ao expandir de volta
  (sem perda além da expansão); `metatiles.bin` SHA-256
  `17974b0b…2910` e `metatile_attributes.bin` `06c9548a…fa9b`, **idênticos à
  base**; zero tiles xadrez; quadros de anim com tamanhos/índices válidos.
- Seams 4×4 (`work/teste-seams-reuso.png`): grama, grama clara, grama alta,
  areia, água e cinzas repetem sem costura gritante; face de penhasco e copa
  mostram o padrão de repetição do próprio desenho do autor (notches
  escuros da face; linhas verticais da copa) — observação de polimento, não
  erro de mapeamento. O penhasco do autor (marrom arredondado) destoa do
  penhasco vanilla de Hoenn, como esperado pela decisão Q2; nos renders ele
  lê coerente com o resto do estilo do autor.
- Renders 3× conferidos visualmente (novo × vanilla, layout 1:1):
  - **Rota 101** (`render-rota101-novo.png`): 400/400 células primárias;
    árvores redondas do autor, grama alta/clara, ledges marrons, placa
    legível, nenhum xadrez, nenhum tile trocado gritante.
  - **Rota 102** (`render-rota102-novo.png`): 992/1000 primárias; lago,
    flores, placa e ledges coerentes.
  - **Oldale** (`render-oldale-novo.png`): 362/400 primárias; Mart "LOJA" e
    PC "C.P" do autor legíveis. As casas são do tileset secundário
    `petalburg` (vanilla, fase 2) e destoam do primário novo — esperado até
    os secundários entrarem. Nos renders, metatiles secundários usam tiles
    primários novos quando referenciam o primário e vanilla quando
    referenciam o secundário.
- Folha de metatiles (`work/metatiles-general-reuso.png`) conferida:
  prédios, caverna, água, areia, píer e penhasco reconhecíveis; quadrados
  pretos são metatiles vazios da base.

## O que falta

- **Tilesets secundários do autor** (~14 de exterior + caverna/debaixo
  d'água) p/ as fases seguintes; sem eles, mapas mistos destoam (casas de
  Oldale).
- Ponte/píer e laterais do GYM: peça do autor inexistente no #0 —
  secundários ou arte nova.
- Polimento opcional: grama/água/areia compartilhadas ainda são arte nova
  recolorida (128 tiles incluem as lacunas de verdade); seams de face de
  penhasco/copa do autor.
- Quadros/config de animação do autor, se existirem.
- **Teste no mGBA** (nada aqui foi testado em jogo; renders são offline).
- Texto exato do crédito (decisão registrada: tela de créditos do final do
  jogo).

## Crédito (provisório)

Tiles de mapa reutilizados de Pokémon FireRed Definitive Edition, por
CraftMC (João Gabriel) — crédito na tela de créditos do final do jogo, texto
exato a definir. Nenhum pixel de outra fonte foi usado; só o zip fornecido e
a arte nova do piloto.
