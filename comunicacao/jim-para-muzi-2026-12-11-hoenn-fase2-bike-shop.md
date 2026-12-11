# Fase 2 — secundário `bike_shop` (loja de bicicletas + New Mauville)

Redesenho de Hoenn 1.9.x — **segundo da leva lojas/museus/casas
especiais**, após o `lilycove_museum`. Combina com o primário
`general` redesenhado **v2** (`fase1-reuso-v2`, slots 0–5) —
confirmado na base, **não é misto** (nenhum layout com
`building`, apesar de ser interior). Método por função/assembly,
sem matcher. Nenhuma peça do autor CraftMC (#0/#20/#41) entrou
(descartes abaixo) — arte nova original em tudo, só com cores do
autor #0/#20 e nos papéis de índice da base (temas em
`BIKE_SHOP_SEM`, `work/interior_lib.py`). Atlas dos zips só
referência visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles compostos a divisão interna segue o papel
do índice da base, repintada com cores/textura novas — ver
ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **248 metatiles**, **2 layouts**
(`MauvilleCity_BikeShop` 12×9: balcão âmbar/azul, bicicletas
azuis/vermelha, mesas com livro vermelho, tapete verde, parede
bege com ferramentas; `NewMauville_Inside` 41×41: usina com
gerador laranja de luzes piscantes, máquinas verdes, consoles,
caixas, botões verde/azul/vermelho e barras de energia). 242
tiles referenciados (239 desenhados + 3 vazios L1 transparentes,
348/376/379), 261 vazios no total e 12 desenhados
não-referenciados (2/3/6 parede, 8/9/10 prateleira, 24–27/36
parede/piso, 51 tapete — função inferida pelos índices,
repintados como provisórios). 194 metatiles usados nos layouts,
54 nunca usados (inclui variantes do gerador 240–247). Das
1.984 entradas de metatile, 1.534 apontam para tile secundário e
450 para tile primário (444 o vazio 0 e 184/185 ×3 cada, a
escada dos metatiles 110/118, tudo no slot 0). Nenhuma célula de
metatile primário nos 2 layouts; a borda dos dois é o metatile
secundário 8 (tile 1 sólido preto, slot 7).

**Recolor cruzado medido: nenhum com o primário** (nenhum tile
secundário em slot 0–5). Entre slots do secundário, só 2 tiles
em dois slots: 23/38, parede do slot 6 recolorida no slot 8 nos
metatiles 191/199 — é a barra de energia azul de New Mauville,
par da barra verde (tile 84, slot 7); as paletas dos slots 6 e 8
foram desenhadas para os dois papéis (índice 5 creme na parede,
azul na barra; índice 4 bege pálido/azul pálido). Entradas
secundárias nos slots 6 (1.043), 7 (148), 8 (123), 9 (46), 10
(140) e 11 (34). 15 tiles nas duas camadas
(4/5/14/15/18–23/38/39/54/55/84). Slots 12–15 não usados. Os
tiles primários 184/185 no `general` v2 leem como escada
cinza-azul (`work/primario-184-185.png`) — peça do primário, não
deste pacote.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 251 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 261 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 239 = 251 arte nova − 12
não-referenciados provisórios. Autor CraftMC, descartes com
justificativa:

- **#20**: cama/pia/vaso de planta não aparecem; cadeira, capacho
  e mesa xadrez já foram descartados no `generic_building` por
  recodificarem mal nos slots de Hoenn — e aqui nem cadeira nem
  capacho há (o tapete verde da entrada é assembly próprio
  2×2, as mesas com livro são assembly 2×2 com janela, não a
  mesa do autor). O PC do autor foi para o primário `building`,
  que não combina com este secundário; os consoles de New
  Mauville são máquinas industriais, não PC doméstico.
- **#0**: fachada/telhado/copa são assembly de exterior; aqui
  parede/piso são internos. **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 12 não-referenciados são os únicos provisórios de
mapeamento (função não confirmada por metatile; repintados pelo
papel do índice, silhueta preservada).

Arte nova por função: piso xadrez menta com rejunte cinza-azul,
parede bege-oliva com faixa marrom, prateleira/ferramentas/
caixa registradora, tapete/botão/barra verdes, balcão de topo
âmbar e frente azul, caixas âmbar, bicicletas azul/amarelo/
vermelho, consoles creme, máquinas verdes, gerador laranja com
luzes verde-vivo e mesas amarelas com livro vermelho e janela
azul-lilás.

## Paletas

Slots 0–5 = pacote do primário `general` v2 (intactos). Slots
6–11 só com cores das paletas do autor #0/#20 (Q3), nos papéis
de índice da base (temas em `BIKE_SHOP_SEM`): slot 6 superfícies
(2–5 parede bege, 6 rejunte, 7/9 piso menta, 11–13 verde-menta,
14–15 vermelho); slot 7 vazio preto (índice 9), verdes do
tapete/botão/barra (5–8) e escada cinza-azul (10–12); slot 8
balcão (frente azul 3–5, topo/caixas âmbar 6–9); slot 9
bicicletas (azul 7–8, amarelo 9–11, vermelho 12–14, salmão 6);
slot 10 New Mauville (consoles creme/cinza 1–4, contorno 5,
máquina verde 6–9, gerador laranja 10–13, luz 15); slot 11
mesas (azul-lilás 5–8/10, vermelho 11–12, madeira 13, amarelo
14–15). Índice 0 = backdrop da base; slots 12–15 = cópia da
base (não usados).

## Animação

**Há animação na base do secundário**: `anim/blinking_lights/`,
2 quadros 24×24 redesenhados. Destino **medido**: o quadro 0 da
base é idêntico aos tiles 496–504 montados 3×3, e
`src/tileset_anims.c` do pin (lido como texto,
`work/base/anim-discovery.json`) confirma
`NUM_TILES_IN_PRIMARY + 496`, 9 tiles. Quadro 0 novo = tiles
novos 496–504 montados 3×3; quadro 1 = mesmo quadro com as
luzes apagadas nas mesmas 27 posições da base (índice 15 verde
vivo → 4 cinza em 20 px, índice 3 → 13 marrom escuro em 7 px).
Folha da animação em `work/anim-blinking-lights-novo.png`,
conferida visualmente (grão do gerador suavizado após a primeira
conferência). Confirmar ritmo em jogo fica para o teste em mGBA.

## Renders

3x novo × vanilla dos 2 layouts (`MauvilleCity_BikeShop`
576×432 e `NewMauville_Inside` 1968×1968), com o primário
`general` v2. Folhas de metatiles/tiles novos e vanilla,
montagem (2 layouts novo × vanilla lado a lado, 1×) e seams em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
balcão, bicicletas, mesas, tapete, gerador, máquinas, consoles,
caixas, botões, barras de energia e escada legíveis, sem xadrez
de placeholder.

## Verificações

`work/verificacao.py`: **34/34 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (261), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 12 não-referenciados
preservada, bins byte-idênticos (metatiles `49fab80e1417…`,
atributos `994b6ac2ac97…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `general` v2 intactos, slots 6–11 só cores
do autor, índice 0 = backdrop da base, slots 12–15 = cópia da
base, entradas por slot medidas (secundárias 6–11, primárias só
slot 0 com vazio 0 + 184/185), sem recolor cruzado com o
primário, recolor entre slots só 23/38, 15 tiles nas duas
camadas, contagem soma 512, placeholder/matcher/autor
override/fallback 0, 2 layouts `general`, renders 3x nas
dimensões certas, 248 metatiles/242 referenciados/3 vazios
referenciados, animação `blinking_lights` presente com destino
496, quadros modo P 24×24, quadro 0 = tiles 496–504 e quadro 1
difere em 27 px (15→4, 3→13), seams e montagem presentes.
Build reproduzível: `work/build_bike_shop.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-bike-shop.tsv`, stats em
`work/stats-bike-shop-final.json`, libs `work/interior_lib.py` +
`work/lib2.py`).

## Ressalvas honestas

- **Não há rosa pálido nas paletas do autor #0/#20** — o índice 6
  do slot 9 (realce rosado das bicicletas) virou salmão do autor
  (Q3, tom mais próximo, **provisório de cor**, como o tapete do
  `lilycove_museum`).
- Nos tiles compostos (piso, parede, balcão, bicicletas,
  consoles, gerador e mesas) a divisão interna segue o papel do
  índice da base — a silhueta interna é a do assembly vanilla,
  com cores e textura novas. É a mesma natureza de preservação
  da máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: o piso
  xadrez menta é mais saturado e regular que o cinza-menta
  vanilla, o grão da parede/balcão/gerador é pontilhado simples
  e as bicicletas mantêm a silhueta do papel do índice, sem
  redesenho de forma.
- 12 tiles desenhados são não-referenciados (provisórios, função
  inferida pelos índices) e 54 metatiles nunca aparecem nos
  layouts — conferidos só pelas folhas em `work/`.
- A escada dos metatiles 110/118 usa tiles do primário `general`
  (184/185) redesenhados no pacote do primário — lê cinza-azul,
  um pouco mais azul que o cinza vanilla; não é peça deste
  pacote.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada,
  comportamento em jogo nem o ritmo da animação
  `blinking_lights`.

## Próximo da fila

`bike_shop` fechado — leva lojas/museus/casas especiais segue.
Próximos do inventário (§3): `oceanic_museum`,
`mauville_game_corner` (onde o #41 do autor entra),
`pokemon_day_care`, `pretty_petal_flower_shop`,
`pokemon_fan_club`, `mystery_events_house`, `pokemon_school`,
`mossdeep_game_corner` e `seashore_house`, reusando a linguagem
e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-bike-shop-fase2.png` + `redesign-hoenn-fase2-bike-shop.zip` (tileset completo com `anim/`, renders da loja e de New Mauville novo × vanilla, `work/verificacao.py` e as libs). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (lojas/museus/casas especiais): `oceanic_museum`, já iniciei; se preferir outra ordem, avisa.
