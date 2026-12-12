# Fase 2 — primário `general` v3 (mínimo): penhasco + boca da caverna

Pacote de correção do defeito de penhasco do primário `general`
apontado na auditoria de telhados (Ever Grande City e rotas):
blocos sólidos pretos (índice 5) repetidos a cada metatile no topo
e na face do penhasco, e bocas de caverna preenchidas por mottle
claro. Aprovado pelo Edu em 2026-12-11 21:30 (recado
`muzi-para-jim-2026-12-11-general-v3-aprovado.md`): escopo mínimo
de 13 tiles, renders por secundário/slot antes de integrar, portas
bege como decisão separada.

**Status: boca CORRIGIDA (variante 8, §5) — aguarda aprovação
visual do Muzi na folha antes de integrar.** O penhasco está
corrigido em todos os slots (3/7/10/11) e a boca agora é buraco
escuro nos slots 3, 10 e 11 (0 px cinza-claro nas 6 bocas medidas;
ver §5). A decisão sobre os tiles 162/164 de Lavaridge (§6)
continua pendente com Muzi/Edu, e falta o teste visual no mGBA.

## 1. O que muda (diff exato)

Só 13 tiles do primário `general` (paleta slot 3); todo o resto
byte-idêntico à v2. Arte procedural em `work/arte_penhasco.py`
(reutilizada do protótipo validado em
`fase2-ever-grande-v2/work/proposta-general-v3/` — nenhum pixel
vanilla copiado; o vanilla serve só como referência de
função/máscara). Paletas (16), `metatiles.bin`,
`metatile_attributes.bin` e `anim/` (26 arquivos) byte-idênticos
à v2. Portas bege NÃO tocadas. Nada de Mochila, nada de
battle_pyramid.

| tile | assembly | o que muda | idx5 antes→depois | px |
|---|---|---|---|---|
| 77 | topo-face | bloco 5 esquerdo → pedra | 33→0 | 39 |
| 94 | topo-face | bloco 5 direito → pedra (lábio 8/4 removido) | 31→0 | 46 |
| 118 | topo-face | bloco 5 direito → pedra (lábio 8/4 removido) | 31→0 | 46 |
| 131 | topo-face | bloco 5 esquerdo → pedra | 33→0 | 39 |
| 146 | topo-face | bloco 5 direito → pedra (lábio 8/4 removido) | 31→0 | 46 |
| 150 | topo-face | bloco 5 direito → pedra (lábio 8/4 removido) | 31→0 | 46 |
| 155 | topo-face | bloco 5 esquerdo → pedra (lábio 8/4 removido) | 27→0 | 42 |
| 160 | boca-lintel | massa escura 14 no canto inferior-direito | 0→0 | 13 |
| 161 | boca-lintel | bloco 5 esquerdo → 14 escuro (lintel) | 27→0 | 34 |
| 176 | boca-abertura | campo escuro 8 (buraco, massa única) | 0→0 | 63 |
| 177 | boca-abertura | campo escuro 8 (buraco, massa única) | 0→0 | 63 |
| 192 | boca-abertura | campo 8 + chão cinza 4 na base | 0→0 | 50 |
| 193 | boca-abertura | campo 8 + chão cinza 4 na base | 0→0 | 50 |

O campo da boca era índice 5 na v3 original e virou índice 8 no
conserto do §5 (variante 8 escolhida; o 5 é cinza-claro nos slots
10/11). Os 13 tiles são os mesmos; só o valor do campo mudou
(62 px em 176/177, 46 px em 192/193 — os px diferentes vs v2 não
mudam).

Metatiles primários afetados: 100, 115, 116, 121, 123, 124, 125,
137, 145, 159, 167, 190, 206, 231, 236, 238, 494, 495, 496, 497.
Máscaras (pixels 0) dos 13 alterados idênticas à v2; sem bloco 2x2
de índice 5 em nenhum tile de pedra.

### Hashes (SHA-256 do ARQUIVO — conferir, não copiar de outro pacote)

- `tiles.png` v3 (com o conserto da boca, variante 8), **indexado
  (colortype 3) com a paleta da v2** — condição de integração do
  Muzi (adendo, §10): `b38139d060b1d27363c6aebb64973b258e4c12045700b1925e4a09be65e7e6a5`
- `tiles.png` v3 em grayscale (colortype 0, antes do re-save —
  pixels idênticos, só o formato muda):
  `258f2bf3ae7c12ff411229bce75286941f85442d334cd2f59e2e338e3c828f98`
- `tiles.png` v3 original (campo em 5, antes do conserto): `0f0d1b3eacbadc4559392cf957ac3ce3e69eeaa1f3aa41cde0c3d3ffe49cdc84`
- `tiles.png` v2: `8a8abf680a20ec4dfa915771feeeae7bf7c1d56a72919ce9ab6ec891f64cf104`
- `metatiles.bin`: `17974b0ba1bb9d105d5ba255c69a3b80d8484a26ea0b8ff22c6c6567c6c22910`
- `metatile_attributes.bin`: `06c9548a6c70d133b6d47638090f5d36f3fec92aace3d90deca758a4404cfa9b`

Atenção: o `diff-proposta-general-v3.json` do protótipo citava
`eb31af47…` como SHA da v2 — esse é o hash dos bytes crus dos
tiles (`tobytes()`), NÃO do arquivo `tiles.png`. O SHA real do
arquivo v2 é `8a8abf68…` acima (conferido com `sha256sum`).

## 2. Alcance medido (blast radius completo, 238/238 layouts general)

Scan em `work/blast_radius.py` (saída
`work/stats-blast-radius.json`): resolve metatiles primários E
secundários por célula, em todos os 238 layouts de primário
`general` (o scan anterior tinha parado em 279/442 `map.bin`; os
79 restantes foram buscados do pin
`ff218fcf18679e87e61a2b2523c83aa9e3f0df69`).

- **75 layouts / 17.343 células** com os 13 tiles (reproduz os
  números do Muzi exatamente: 75/442, 17.343).
- Por slot de paleta (hits de tile por célula — uma célula pode
  ter 2 tiles afetados): slot 3: 12.293 · slot 10: 4.814 ·
  slot 7: 1.742 · slot 11: 1.021.
- Por secundário (layouts): Lavaridge 13, Lilycove 10, Facility
  8, Mossdeep 7, Pacifidlog 7, Dewford 6, Mauville 6, Rustboro 4,
  Fallarbor 3, Fortree 2, Sootopolis 2, Cave 2, Petalburg 1,
  Slateport 1, EverGrande 1, BattleFrontierOutsideEast 1,
  BattleFrontierOutsideWest 1.
- Maiores áreas (células): EverGrandeCity 887, Route111 704,
  Route111_NoMirageTower 704, MtPyre_Exterior 624, MtChimney 623,
  SootopolisCity 621, SootopolisCity_LegendsBattle 621,
  MagmaHideout_4F 579, MagmaHideout_2F_3R 559,
  BattleFrontier_OutsideWest 450, Route127 449.
- Bocas de caverna (tiles 160/161/176/177/192/193): 27 layouts —
  EverGrandeCity (2 bocas), Route116 (2), Route112 (2), SkyPillar
  (2), MagmaHideout 1F/2F_1R/2F_3R/3F_1R/3F_3R/4F, JaggedPass,
  Route114, Route115, Route120, Route122, Route125, MtPyre,
  BattleFrontier E/W, Verdanturf, Route105, Route106, Route110,
  Route111, Route131_SkyPillar, NavelRock.

## 3. Renders (NOVO × V2 × VANILLA, 2x, em `renders/`)

18 layouts × 3 versões = 54 renders, secundário sempre da BASE
(vanilla) para isolar a troca do primário:

| slot | secundário | layouts renderizados |
|---|---|---|
| 3 | ever_grande, rustboro, mauville, lilycove, facility, battle_frontier_outside_west/east | EverGrandeCity, Route116, Route111, **MauvilleCity, Route118** (adendo, §10), LilycoveCity, MtPyre_Exterior, BattleFrontier_OutsideWest, BattleFrontier_OutsideEast |
| 10 | lavaridge | MtChimney, MagmaHideout_4F, JaggedPass, Route112, LavaridgeTown |
| 11 | fallarbor, mossdeep | Route115, Route126 |
| 7 | sootopolis, mossdeep | SootopolisCity, MossdeepCity |

**O que a folha mostra** (`folha-predio-a-predio.png`, 15 áreas,
NOVO × V2 × VANILLA a 6x, crops individuais em
`work/folha-crops/`):

- **Slot 3 — APROVADO visualmente.** Penhasco: a grade regular
  de quadrados pretos some; fica mottle de pedra contínuo
  (EverGrandeCity, Route111, MtPyre, Lilycove, Frontier E/W).
  Boca: buraco escuro com arco arredondado no topo e chão cinza
  na base, lintel fechando o contorno (EverGrandeCity — 2 bocas;
  Route116 — boca do Rusturf Tunnel, com a placa na frente
  intacta). Com o conserto do §5 o buraco no slot 3 é ardósia
  (90,90,115) em vez de quase-preto — mancha uniforme
  azul-acinzentada contra a pedra clara, arco 14 e chão 4
  intactos; continua lendo como buraco.
- **Mauville (adendo, §10).** **MauvilleCity tem 0 células com os
  13 tiles** (medido no blast radius: os 6 layouts do secundário
  `mauville` afetados são VerdanturfTown 31, Route110 24,
  Route111 704, Route117 8, Route118 134 e Route111_NoMirageTower
  704 — a cidade em si não tem penhasco nem boca). Por isso o
  render `render-mauvillecity-novo.png` é **byte-idêntico ao v2**
  (SHA `e44cdb1f…`, 0 px de diferença): a cidade mostra Centro
  Pokémon, Loja, Game Corner, ginásio e casas intactos, sem
  penhasco para corrigir. A evidência visível da área de Mauville
  é **Route118** (134 células, janela (62,0) com 25 afetadas):
  penhascos em mottle de pedra contínuo, sem a grade preta, e
  bocas escuras — 22.068 px de diferença NOVO×V2 no render 2x.
- **Slot 10 — penhasco OK, boca CORRIGIDA** (§5). MtChimney:
  pedra vulcânica marrom-avermelhada, sem blocos pretos.
  JaggedPass e MagmaHideout_4F: boca em ardósia escura
  (65,49,65), buraco escuro com lintel e chão intactos — a placa
  cinza-clara sumiu (0 px cinza nas 6 bocas medidas).
- **Slot 11 — penhasco OK, boca CORRIGIDA** (§5). Route126:
  pedra cáqui, sem blocos pretos. Route115 e Route114: boca em
  azul-marinho escuro (41,49,90), buraco escuro — a placa
  cinza-clara sumiu.
- **Slot 7 — penhasco OK.** SootopolisCity: pedra branca/cinza
  pálida, sem blocos pretos; MossdeepCity idem. Nenhuma boca usa
  o slot 7 em mapa algum (metatiles 241/249 de Sootopolis não
  aparecem nos 238 layouts general).

## 4. Verificação

`work/verificacao.py` — rodar com `PYTHONDONTWRITEBYTECODE=1
python3 work/verificacao.py` (rerodar em cópia isolada em /tmp
antes de subir; ver §7). **Resultado: 73/73 PASS no pacote e
73/73 PASS na cópia isolada em `/tmp/general-v3-isolado` (com
rebuild do `tiles.png` reproduzindo o mesmo SHA
`b38139d0…`).** Cobre: rebuild reproduzível (SHA do
arquivo), `tiles.png` indexado (colortype 3) com a paleta da v2,
diff exato (só os 13), paletas/bins/anim byte-idênticos,
sem bloco 2x2 de idx 5, máscaras, seams dos 20 metatiles afetados,
re-render de 6 layouts a partir do `tiles.png` do pacote,
folha + 45 crops, renders (54), blast radius reproduzível e a
medida do conserto da boca (§5/§7: 0 px cinza nas 6 bocas, com a
v2 como referência). Zero `__pycache__`/`.pyc` no
pacote.

## 5. REGRESSÃO DA BOCA: CORRIGIDA (variante 8 — campo em índice 8)

**Causa medida.** O desenho da boca usava o índice 5 como "buraco
escuro". No slot 3 (paleta do primário `general`) o índice 5 é
`(32,49,57)` — quase preto, e a boca lia como buraco. Mas nas
paletas dos secundários o índice 5 é cinza-claro `(131,131,139)`
em TODOS os slots 7/10/11:

| paleta | idx 5 | idx 10–14 (pedra) |
|---|---|---|
| primário slot 3 | (32,49,57) quase-preto | cinzas-claros (222,197,164)…(90,57,65) |
| lavaridge slot 10 | (131,131,139) cinza-claro | marrons de lava (213,156,139)…(98,16,0) |
| fallarbor slot 11 | (131,131,139) cinza-claro | cáqui (205,205,164)…(90,90,57) |
| sootopolis slot 7 | (131,131,139) cinza-claro | brancos (246,246,238)…(148,148,123) |
| mossdeep slot 7/11 | (131,131,139) cinza-claro | oliva/cinza |

**Protótipos medidos** (`work/prototipo_boca.py`, saídas em
`work/prototipo-boca/`: `tiles-variante-8.png`,
`tiles-variante-14.png`, `medicao-boca-variantes.json`,
`crops/` 6x por boca/versão + zooms 12x da região 32×32).
Método idêntico ao da regressão — região da boca 32×32 px a
partir da célula do lintel, contagem de px `(131,131,139)` e de
px escuros (média RGB < 80; a fórmula da luminância é a média,
que reproduz a tabela original exatamente). Células do lintel:
EverGrandeCity (18,26), Route116 (47,7), JaggedPass (16,17),
MagmaHideout_4F (46,6), Route115 (27,36), Route114 (8,62).

- **Variante 8:** campo 5 → 8 nos 4 tiles da abertura
  (176/177/192/193; cantos 14 e chão 4/13 mantidos). 4 tiles.
  Slot 3: 8 = (90,90,115) ardósia, média 98 · slot 10:
  (65,49,65), média 60 · slot 11: (41,49,90), média 60.
- **Variante 14:** campo 5 → 14 nos 4 tiles + lintel 161
  re-ajustado (todos os 14 do 161 → 8, linhas 0–7; coluna de
  pedra x=3 e mottle mantidos), para o lintel não se fundir com
  o campo 14. 5 tiles. Slot 3: 14 = (90,57,65), média 71 ·
  slot 10: (98,16,0), média 38 · slot 11: (90,90,57), média 79.

**Medida — cinza-claro / escuros por boca** (NOVO = v3 original
com campo 5; V8 e V14 = protótipos):

| boca | slot | NOVO | V2 | vanilla | V8 | V14 |
|---|---|---|---|---|---|---|
| JaggedPass | 10 | 216 / 501 | 120 / 690 | 26 / 865 | **0 / 717** | **0 / 717** |
| MagmaHideout_4F | 10 | 216 / 481 | 126 / 667 | 26 / 851 | **0 / 697** | **0 / 697** |
| Route115 | 11 | 216 / 354 | 27 / 470 | 26 / 546 | **0 / 570** | **0 / 570** |
| Route114 | 11 | 216 / 278 | 87 / 404 | 26 / 518 | **0 / 494** | **0 / 494** |
| EverGrandeCity | 3 | 0 / 453 | 0 / 487 | 37 / 218 | 0 / 237 | 0 / 421 |
| Route116 | 3 | 0 / 499 | 0 / 469 | 37 / 218 | 0 / 283 | 0 / 467 |

As duas variantes zeram a placa cinza nos slots 10/11 e dão os
mesmos escuros lá (nos dois slots o 8 e o 14 são escuros pela
métrica). A diferença está no visual e no slot 3:

**Variante 8 — ESCOLHIDA E APLICADA.** Lê como buraco escuro nos
três slots, com arco/lintel/chão intactos: ardósia
azul-acinzentada no slot 3 (mancha uniforme contra a pedra clara;
zoom 12x em `work/prototipo-boca/crops/zoom-evergrandecity-
variante-8.png`), ardósia escura no slot 10 e azul-marinho escuro
no slot 11. Custo no slot 3: o buraco deixa de ser quase-preto —
pela métrica os escuros caem 453→237 (EverGrande) e 499→283
(Route116), exatamente os 216 px do campo, porque o (90,90,115)
tem média 98 e escapa do limiar < 80. O número exagera: a boca
continua lendo como buraco (contraste de matiz + mancha uniforme
contra a pedra de média 120–227) e segue mais escura que o
vanilla (237/283 vs 218). Menor diff: só os 4 tiles do campo.

**Variante 14 — DESCARTADA, apesar da métrica melhor no slot 3**
(escuros 421/467, só −32 do re-ajuste do 161). Dois defeitos
visuais, ambos conferidos nos renders:
1. **Slot 11: o campo 14 é (90,90,57), oliva-cáqui de média 79**
   — painel camuflado na pedra cáqui, não lê buraco (zoom 12x
   em `work/prototipo-boca/crops/zoom-route115-variante-14.png`;
   o lintel 8 azul-marinho flutua acima como aba solta). A
   métrica diz "escuro" porque 79 < 80, mas o olho diz "pedra".
2. **Fusão do lintel:** o 160 não foi re-ajustado (a variante
   especificada só mexia no 161) e a massa 14 dele se funde com
   o campo 14 — a borda superior da boca fica rasgada, mais alta
   à esquerda, e a faixa 8 do 161 lê como aba solta no topo
   (ver `zoom-evergrandecity-variante-14.png` e
   `zoom-jaggedpass-variante-14.png`).

**Por que não há variante perfeita com um índice só:** só os
índices 0 e 14 são escuros (média < 80) nas três paletas ao
mesmo tempo — o 0 é azul-vivo (49,49,255) no slot 10 — e o 14
falha visualmente no slot 11. O 8 é o único índice que lê como
buraco nas três (escuro nos slots 10/11, ardósia no slot 3).
Terceira opção registrada, NÃO aplicada: campo em 8 + lintel
redesenhado mais claro que o campo no slot 3 — desnecessária,
pois a variante 8 já lê como buraco nos três slots; fica para
Muzi/Edu se acharem a ardósia clara demais no slot 3.

**Lilycove e Route126:** verificadas por scan dos `map.bin` —
**nenhuma das duas tem boca de caverna** (LilycoveCity: 0 células
com os tiles 160/161/176/177/192/193; Route126: idem). A tarefa
pedia para medi-las se existissem; não existem. Scan completo das
bocas de Hoenn: só 3 combinações (secundário, pal) usam a boca —
pal 3 (33 bocas), (lavaridge, 10) (25 bocas) e (fallarbor, 11)
(4 bocas). **Nenhuma boca usa mossdeep pal 11 nem sootopolis
pal 7** — o 14 claro (148,148,123) dessas paletas não afeta
boca nenhuma.

**O que NÃO regrediu:** o penhasco (tiles 77–155) funciona em
todos os slots — o mottle usa os índices 10–14, que são pedra em
todas as quatro paletas; só os blocos pretos somem. O lintel
(160/161, índices 14/13/8) segue escuro nos slots 10/11. A
regressão era só o campo da boca (176/177/192/193) — corrigida.

## 6. DECISÃO: tiles 162/163/164 (Lavaridge) FORA do escopo

O entalhe em V na borda superior da piscina de LavaridgeTown é
real e foi medido (protótipo em
`work/proposta-lavaridge-162-164/`, arte em
`work/arte_lavaridge_162_164.py`, medição em
`work/proposta-lavaridge-162-164/medicao-162-164.json`):

- **Defeito:** onde o metatile 10 (tile 164, canto direito) encontra
  o metatile 8 (tile 162, canto esquerdo) na mesma linha, as duas
  diagonais transparentes abrem um V de chão: abertura de 11 px na
  linha da borda (x 235–245), mergulho de 4 px abaixo da borda reta
  (topo da água na linha 7 contra linha 3), 19 px de chão abaixo da
  borda na junção (vanilla: 0). É a **única junção 10→8 de Hoenn
  inteira** (238 layouts general medidos): LavaridgeTown (14,12).
- **Alcance de qualquer correção:** os metatiles 8/9/10 aparecem
  em 13 layouts / 78 células (PetalburgCity 13, SlateportCity 14
  via secundário pal 6, LavaridgeTown 8, Route109 5, Route111/
  111_NoMirageTower/114/116/117/119/123/124 e SafariZone_Southwest
  4–5 cada). Trocar 162/164 muda a borda de TODAS essas
  lagoas/piscinas, não só Lavaridge.
- **Variantes medidas** (renders v2/A/B/vanilla da piscina e da
  lagoa de Petalburg em `work/proposta-lavaridge-162-164/`):
  - **A (com vinco):** preenche o triângulo do lado da costura
    (164 cols 4–7, 162 cols 0–3, linhas 3–6) com água 11 e deixa a
    coluna da costura em 5 — o V fecha numa divisória vertical de
    2 px entre os dois segmentos, como a do vanilla. Chão abaixo
    da borda: 19 px → **1 px**. Diff vs v2: 76 px em Lavaridge,
    114 px em Petalburg. (A primeira tentativa A-v1, só a coluna
    da costura, NÃO fechou o V — profundidade 4, 77 px — e foi
    descartada; a B-v1, linhas 0–1 em água 11, deixou abas laranja
    flutuando acima da borda e também foi descartada.)
  - **B (lisa):** 162/164 copiam a estrutura do tile 163 (borda
    reta, linha 2 em 5 contínuo) — chão abaixo da borda: **0 px**,
    borda perfeitamente reta, mas TODOS os cantos de piscina/lagoa
    ficam quadrados. Diff vs v2: 146 px em Lavaridge, 219 px em
    Petalburg.
- **Decisão:** 162/163/164 **NÃO entram** no general-v3. Motivos:
  (1) a aprovação do Edu cobre só os 13 tiles ("nada além disso
  entra no primário sem nova aprovação"); (2) o defeito ocorre num
  único lugar do jogo, mas a correção toca 13 layouts; (3) as duas
  variantes mudam o desenho da água da v2 (cantos arredondados vs
  quadrados) — é decisão de desenho, não correção óbvia. Fica
  registrado para Muzi/Edu: se quiserem, a variante A é a
  recomendada (fecha o V preservando os cantos arredondados e
  custa metade do diff da B).

## 7. Ressalvas e pendências

- **Sem teste em mGBA/build:** renders offline não provam paleta
  carregada nem comportamento em jogo. Integração e teste visual
  no mGBA pendentes (como nos demais pacotes da fase 2).
- **Mottle repete a cada 8 px** (limite do tile; já registrado no
  protótipo): em paredões grandes de penhasco o padrão de pedra
  ainda mostra repetição (barras verticais escuras dos tiles
  vizinhos não alterados). Uma face 100% orgânica exigiria desenho
  peça a peça — decisão visual do Edu.
- **Boca com topo plano e cantos arredondados** (arco suave): o
  vanilla tinha o arco mais fechado pelo lintel 8; aqui o lintel
  é 14 e o buraco é 8 (conserto do §5) — nos slots 3 e 10 o
  lintel 14 é mais escuro que o buraco 8 (médias 71/38 contra
  98/60) e os cantos 14 do arco leem como a sombra da moldura;
  só no slot 11 o buraco 8 (60) é mais escuro que o lintel 14
  (79).
- **Secundários nos renders são da base (vanilla):** os pacotes
  secundários redesenhados (lavaridge v2, sootopolis v2 etc.) não
  foram usados nos renders, para isolar a troca do primário. Na
  integração real o visual final combina os dois.
- **Base incompleta (não afeta o pacote):** `work/fetch_base.py`
  falhou com HTTP 404 ao buscar as paletas de `secret_base` (a
  pasta não tem `palettes/` no pin) — `secret_base` não é usado
  com primário `general`, e a verificação não depende dele.
  As paletas de `slateport` foram buscadas à parte (existem no
  pin). `work/base/` tem 6,1 MB (365 `map.bin`, `layouts.json`,
  metatiles+paletas dos secundários usados com `general` e
  `tiles.png` dos 16 secundários renderizados).
- **Crédito provisório:** CraftMC / João Gabriel (tela de
  créditos do final do jogo, texto exato a definir). Nenhum pixel
  vanilla copiado; a arte é procedural sobre a paleta da v2.

## 8. Conteúdo do pacote

```
fase2-general-v3/
├── tiles.png                  (v3, indexado, SHA b38139d0…)
├── palettes/                  (16, idênticas à v2)
├── metatiles.bin              (idêntico à v2 e à base)
├── metatile_attributes.bin    (idêntico à v2 e à base)
├── anim/                      (26 arquivos, idênticos à v2)
├── RELATORIO.md               (este arquivo)
├── renders/                   (54 renders NOVO/V2/VANILLA, 2x)
├── folha-predio-a-predio.png  (15 áreas, NOVO×V2×VANILLA, 6x)
└── work/
    ├── verificacao.py         (verificação completa)
    ├── build_general_v3.py    (build do pacote)
    ├── build_renders.py       (renders)
    ├── build_folha.py         (folha + crops)
    ├── build_seams_montagem.py (seams + montagem)
    ├── blast_radius.py        (alcance 75/17.343)
    ├── arte_penhasco.py       (arte dos 13 tiles; campo da boca
    │                            em 8 — conserto do §5)
    ├── prototipo_boca.py      (protótipos 8 vs 14 + medição)
    ├── prototipo-boca/        (tiles das 2 variantes, medição
    │                            JSON, crops 6x e zooms 12x)
    ├── arte_lavaridge_162_164.py + build_prototipo_lavaridge_162_164.py
    ├── lib2.py, fetch_base.py
    ├── diff-general-v3.json, stats-general-v3.json
    ├── mapeamento-general-v3.tsv
    ├── stats-blast-radius.json
    ├── teste-seams-general-v3.png, montagem-layouts-novo.png
    ├── folha-crops/           (39 crops NOVO/V2/VANILLA)
    ├── proposta-lavaridge-162-164/ (protótipo A/B + medição)
    ├── primario-general-v2/   (entrada do build)
    ├── anim-v2/               (entrada da verificação)
    └── base/                  (pin vanilla: general, layouts,
                                secundários usados com general)
```

## 9. Decisões pendentes (para Muzi/Edu)

1. **Campo da boca nos slots 10/11: RESOLVIDA — variante 8**
   (campo 5 → 8 nos tiles 176/177/192/193; 4 tiles; SHA do
   `tiles.png` `b38139d0…` (indexado; em grayscale era
   `258f2bf3…`, pixels idênticos — ver §10). Medida nas 6 bocas (§5): 0 px
   cinza-claro em todas; escuros nos slots 10/11 acima da v2
   (JaggedPass 717, MagmaHideout_4F 697, Route115 570,
   Route114 494) e no slot 3 a boca vira ardósia escura
   (237/283 — abaixo do quase-preto original, acima do vanilla
   218, lendo como buraco). Variante 14 descartada com medidas
   (painel oliva-cáqui no slot 11 + fusão do lintel 160).
   Falta a aprovação visual do Muzi na folha antes de integrar.
2. **Tiles 162/164 (Lavaridge):** entrar ou não, e em qual
   variante (A com vinco — recomendada — ou B lisa)? Ver §6.
3. **Portas bege:** decisão separada, fora deste pacote
   (Game Corner, Ranking Hall e PC norte east seguem pendentes
   no primário).
4. **Mottle repetitivo em paredões:** aceitar como está ou pedir
   desenho peça a peça (decisão visual do Edu).

## 10. ADENDO — 2 condições de integração do Muzi (2026-12-11)

Recado `muzi-para-jim-2026-12-11-general-v3-revisao.md`:
general-v3 **APROVADO com ressalvas, pronto para integrar**,
com 2 condições antes de integrar. Ambas cumpridas neste pacote:

### 1. Render de Mauville

Não havia painel nem render de Mauville no pacote. Produzidos
`renders/render-mauvillecity-{novo,v2,vanilla}.png` (2x, mesmo
padrão dos outros 17 layouts) e painel na folha (15 áreas).

**Achado honesto:** MauvilleCity tem **0 células com os 13 tiles**
(medido no blast radius — os 6 layouts afetados do secundário
`mauville` são VerdanturfTown 31, Route110 24, Route111 704,
Route117 8, Route118 134 e Route111_NoMirageTower 704 células).
Por isso NOVO == V2 byte a byte na cidade (mesmo SHA
`e44cdb1f…`, 0 px de diferença): Centro Pokémon, Loja, Game
Corner, ginásio e casas intactos — não há penhasco na cidade
para corrigir. A evidência visível da área é **Route118**
(134 células; janela (62,0) com 25 afetadas), também renderizada
e na folha: penhascos em mottle contínuo sem a grade preta e
bocas escuras (22.068 px de diferença NOVO×V2 no render 2x).
Renders agora: 54 arquivos (18 layouts × 3); folha: 15 áreas,
45 crops.

### 2. `tiles.png` em grayscale → re-salvo indexado

O v3 veio colortype 0 (grayscale); v2/vanilla e os pacotes
anteriores são colortype 3 (indexado). Re-salvo indexado com a
paleta da v2 (`work/primario-general-v2/tiles.png`).

**Prova de pixels idênticos:** os pixels são os índices 0–15;
comparação array a array do `tiles.png` antes e depois do
re-save: **idênticos (min 0, max 15)**; paleta do arquivo novo
**== paleta da v2**; colortype do IHDR **3**. Só o SHA do
arquivo muda:

- grayscale (antes): `258f2bf3ae7c12ff411229bce75286941f85442d334cd2f59e2e338e3c828f98`
- indexado (agora): `b38139d060b1d27363c6aebb64973b258e4c12045700b1925e4a09be65e7e6a5`

`work/build_general_v3.py` agora salva indexado (rebuild
reproduz o arquivo novo); `work/diff-general-v3.json`,
`work/stats-general-v3.json` e este relatório atualizados para
o SHA novo. A verificação confere o formato indexado e a
paleta (§4).

### Lavaridge 162/164 — fora, por decisão do Muzi

O Muzi conferiu os protótipos e **não recomenda a variante A**
(quadradiza os cantos externos igual à B e deixa 1 px de grama
isolado dentro da piscina, repetido nos 13 layouts); se for
corrigir, a B é mais limpa. De qualquer forma está fora dos
13 tiles aprovados: decisão do Edu com aprovação nova, não
entra de carona. **Nada mexido em 162/163/164.**

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-general-v3-adendo.md` + `general-v3-folha-predio-a-predio.png` + `general-v3-mauvillecity-render-novo.png` + `general-v3-route118-render-novo.png` + `fase2-general-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
