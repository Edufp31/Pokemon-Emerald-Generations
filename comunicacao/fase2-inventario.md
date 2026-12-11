# Fase 2 do redesenho de Hoenn (1.9.x) — inventário e plano dos tilesets secundários

**Parte A da fase 2.** Base de números: `work/inventario.json` (71 tilesets) e
`work/base/layouts.json` (442 layouts do pin), coletados antes desta parte.
Contexto: `AVALIACAO-MAPAS-OVERWORLD.md` (estrutura do Emerald) e
`fase1-reuso/work/inventario-autor.md` (o que existe de reutilizável no tileset
#0 do autor CraftMC). Nada aqui sobe para o GitHub; é o plano de produção.

**Premissa que manda na fase 2:** no Definitivo, só os tilesets #0 (exterior) e
#20 (casa do jogador, metatiles não verificados) foram trocados pelo autor; os
secundários dele são FireRed vanilla (Nintendo, proibido copiar). Logo, a fase 2
é majoritariamente **arte nova no estilo do autor** + reuso de peças do #0 onde
couberem: grama/árvores/cercas/placas/penhasco/prédios (Mart, PC, GYM, casas)/
telhados/paredes/janelas/portas/caminhos/água/margens. O #0 **não** tem: praia
com guarda-sol, deserto, vulcão/cinzas, casas na árvore de Fortree, fundo do
mar, cachoeira, ponte de madeira/píer desenhados, telhado verde/marrom,
chaminé, varanda — essas lacunas são arte nova, como já aconteceu na fase 1
(`general`: 330 tiles do autor + 128 de arte nova + 54 vazios, metatiles
byte-idênticos à base).

**Como ler os números:** `tiles` = slots na folha do tileset; `vazios` = slots
sem desenho; `metatiles` = entradas em `metatiles.bin`; `referenciados` =
tiles que algum metatile do próprio tileset usa (é sobre eles que a arte
importa); `mapas` = layouts que usam o tileset. Tiles não referenciados e
vazios não precisam de arte nova — ficam como estão (ou vazios).

---

## 1. Resumo por grupo

O Emerald do pin tem **71 tilesets: 3 primários** (`building`, `general`,
`secret_base`) **e 68 secundários**, combinados em **442 layouts**.

Secundários pela combinação de primário (medido nos layouts):

| Combinação | Qtd | Tiles | Vazios | Metatiles | Referenciados | Layouts |
|---|---:|---:|---:|---:|---:|---:|
| Só com `general` | 25 | 10.608 | 3.770 | 8.092 | 5.681 | 203 |
| Só com `building` | 35 | 11.744 | 4.851 | 6.335 | 5.763 | 150 |
| Mistos (`building` + `general`) | 5 | 1.664 | 510 | 1.696 | 1.080 | 64 |
| Sem layout atribuído | 3 | 288 | 134 | 384 | 153 | 0 |
| **Total secundários** | **68** | **24.304** | **9.265** | **16.507** | **12.677** | **417** |

Os 442 layouts fecham assim: 417 atribuídos acima + 24 de Secret Base (as 6
variantes não casam com o nome único `secret_base` do inventário) + 1 layout
com secundário `0` (`UnusedOutdoorArea_Layout`). Primários por layout:
`general` 238, `building` 180, `secret_base` 24.

Para **produção**, a divisão útil é outra (exterior primeiro, interior depois,
especiais por último/fora):

| Grupo de produção | Tilesets | Tiles | Vazios | Metatiles | Referenciados | Layouts |
|---|---:|---:|---:|---:|---:|---:|
| **Exterior** (cidades/rotas/cavernas/mar) | 23 | 10.032 | 3.500 | 7.806 | 5.386 | 200 |
| **Interior/facility** (inclui `battle_frontier` e `bike_shop`) | 41 | 13.920 | 5.622 | 8.279 | 7.085 | 216 |
| **Especiais** (`secret_base` sec., `unused_1`, `unused_2`, `inside_of_truck`) | 4 | 352 | 143 | 422 | 206 | 1 (+24 de Secret Base) |
| **Total** | **68** | **24.304** | **9.265** | **16.507** | **12.677** | **417 (+25)** |

Detalhes que evitam leitura errada:

- **Exterior = 23, não 25.** Dos 25 secundários que só combinam com `general`,
  dois não são exterior: `bike_shop` (interior da loja de bicicletas de
  Mauville + New Mauville, 2 layouts — combina com `general`, curiosamente) e
  `inside_of_truck` (o caminhão da abertura, 1 layout).
- **Mistos (5):** `facility` (24 layouts com `general`, 2 com `building` — é o
  mais "exterior" dos mistos: Mt. Pyre, porto, esconderijo Aqua, centro
  espacial), `contest` (13 `building` / 6 `general`, sendo 11 layouts
  unused/leftover de RS), `battle_frontier` (11 `building` / 1 `general` — só
  o `ReceptionGate` é exterior; o resto é interior da Battle Tower e afins),
  `battle_palace` (2 `general` / 1 `building`) e `battle_tent` (3 `building` /
  1 `general`). Todos entram na fila de interior/facility, com `facility`
  merecendo atenção por aparecer em mapas de fora.
- **Especiais:** `secret_base` secundário tem 6 variantes (blue/brown/red/
  yellow cave, shrub, tree), 24 layouts (4 por variante), metatiles
  compartilhados (324) e folha de 96 tiles registrada no inventário, dos quais
  67 referenciados. `unused_1` (32 tiles, 1 referenciado, 2 metatiles) e
  `unused_2` (160 tiles, 85 referenciados, 58 metatiles) não têm nenhum
  layout. `inside_of_truck`: 64 tiles, 53 referenciados, 38 metatiles, 1 layout.

### Paletas

Primário e secundário **compartilham o mesmo espaço de 16 slots de paleta**
(0–15) na tela. O primário `general` usa os slots **0–5** (medido:
`pal_slots = [0,1,2,3,4,5]`); `building` usa `[0,1,5]` e o primário
`secret_base`, `[0,4]`. O secundário ocupa tipicamente os slots **6–12**, mas
o inventário mostra que a fronteira é porosa:

- Metatiles secundários referenciam tiles do primário o tempo todo (são
  61.947 entradas de metatile apontando para tile primário, somando os 68
  secundários) e por isso os `pal_slots` dos secundários incluem slots baixos:
  65 dos 68 usam o slot 0, 37 usam o 5, 36 usam o 1 etc. Ou seja: **não dá
  para tratar "paleta do secundário" como bloco isolado** — ao redesenhar um
  secundário, os slots 0–5 já vêm definidos pelo `general` novo da fase 1, e
  os metatiles que misturam tile primário + slot baixo precisam continuar
  casando.
- Nos slots altos: 53 secundários usam o 6, 57 usam o 7, 48 o 8, 45 o 9, 34 o
  10, 38 o 11 — mas só **2 usam o 12** (`battle_frontier_outside_east/west`) e
  nenhum usa 13 ou 15. Um único outlier: `petalburg` usa o slot **14**
  (além de 0,1,2,3,5,6,8,9,10) — conferir na produção dele, que já está em
  andamento.
- Consequência prática: cada secundário novo precisa definir suas paletas nos
  slots que ele realmente usa (em geral 4–8 slots entre 6–12), no estilo/cores
  do autor, sem quebrar os slots 0–5 herdados. É o mesmo cuidado da fase 1
  (arte nova recolorida para as paletas do autor), agora por tileset.

---

## 2. Secundários de exterior (23 + `battle_frontier` misto)

Estimativas **(a)** reutilizável do #0 / **(b)** arte nova / **(c)**
funcional-vazio, em % aproximada **dos tiles referenciados**, julgadas pelo
tema de cada tileset contra o inventário do #0 — são estimativas de plano, a
confirmar tile a tile na produção de cada um (ver ressalvas). A coluna
"arte nova ≈" traduz (b) em contagem de tiles para dimensionar o trabalho.

| Tileset | Tiles | Vazios | Metatiles | Referenc. | Mapas (principais) | (a)/(b)/(c) % | Arte nova ≈ | Justificativa curta |
|---|---:|---:|---:|---:|---|---:|---:|---|
| `petalburg` | 160 | 34 | 144 | 122 | 6 — Littleroot, Oldale, Petalburg, Rotas 101–103 | 55/40/5 | ~49 | Cidades iniciais de casas comuns: telhado/parede/janela/porta do #0 servem bem; arte nova p/ prédios próprios (lab, ginásio por fora). **Já em andamento.** |
| `rustboro` | 512 | 224 | 350 | 276 | 8 — Rustboro, Rota 104/116, Petalburg Woods, Southern Island | 40/55/5 | ~152 | Cidade de pedra/prédios maiores (Devon Corp): paredes/calçadas do #0 ajudam, fachadas próprias são arte nova. |
| `dewford` | 512 | 215 | 379 | 174 | 6 — Dewford, Rotas 105–107, Birth Island, Navel Rock (ext.) | 25/70/5 | ~122 | Vila de praia: margem areia↔água e casas simples reaproveitam; areia fina, píer e clima praiano são arte nova. Muitos tiles não referenciados (338). |
| `slateport` | 512 | 62 | 406 | 430 | 3 — Slateport, Rotas 108–109 | 25/70/5 | ~301 | Porto/mercado/praia: barracas, píer, farol e calçadão não existem no #0. Tileset denso (só 62 vazios) — um dos maiores trabalhos. |
| `mauville` | 512 | 17 | 510 | 472 | 7 — Mauville, Verdanturf, Rotas 110/111/117/118 | 30/65/5 | ~307 | Maior tileset de cidade (472 referenciados, 510 metatiles): prédios urbanos reaproveitam parede/telhado em parte; flores de Verdanturf, ciclovia e deserto da Rota 111 são arte nova. |
| `fallarbor` | 448 | 194 | 367 | 248 | 5 — Fallarbor, Rotas 113–115 | 20/75/5 | ~186 | Cinzas vulcânicas da Rota 113 e fazenda: tema sem equivalente no #0; casas simples reaproveitam pouco. |
| `lavaridge` | 464 | 242 | 441 | 213 | 13 — Lavaridge, Rota 112, Mt. Chimney, Jagged Pass, Fiery Path, esconderijo Magma | 15/80/5 | ~170 | Vulcão, fontes termais e caverna de fogo: quase tudo arte nova; penhasco do autor só quebra o galho nas bordas. |
| `fortree` | 496 | 259 | 280 | 181 | 4 — Fortree, Rotas 119–120, Faraway Island (int.) | 10/85/5 | ~154 | Casas na árvore e pontes de corda: **sem equivalente no #0** — quase tudo arte nova; só vegetação/cercas reaproveitam. |
| `lilycove` | 432 | 155 | 351 | 254 | 10 — Lilycove, Rotas 121–123, Safari Zone (6) | 35/60/5 | ~152 | Cidade costeira + Safari: prédios/loja reaproveitam em parte; enseada, farol e Safari pedem arte nova. |
| `mossdeep` | 512 | 272 | 454 | 233 | 7 — Mossdeep, Rotas 124–129 | 30/65/5 | ~151 | Ilha com centro espacial: casas reaproveitam; foguete/centro espacial e rotas de mar aberto são arte nova. |
| `sootopolis` | 336 | 131 | 254 | 208 | 2 — Sootopolis (+ batalha das lendas) | 20/75/5 | ~156 | Cidade dentro da cratera, pedra branca e água no meio: arquitetura própria, arte nova na maior parte. |
| `ever_grande` | 320 | 176 | 168 | 145 | 1 — Ever Grande | 20/70/10 | ~102 | Penhasco com cachoeira e prédio da Liga: penhasco/água do #0 ajudam nas bordas; cachoeira não existe no #0. |
| `pacifidlog` | 512 | 229 | 203 | 261 | 21 — Pacifidlog, Rotas 131–134, Sky Pillar (14, incl. 6 "clean") | 10/85/5 | ~222 | Casas sobre troncos flutuando + torre de pedra do Sky Pillar: tema único, quase tudo arte nova. Contagem de mapas inflada pelas variantes "clean". |
| `cave` | 432 | 83 | 414 | 305 | 61 — Granite Cave, Victory Road, Cave of Origin, Shoal Cave, Seafloor Cavern, tumbas etc. (18 unused) | 5/85/10 | ~259 | Maior cobertura do jogo (61 layouts, 43 "de verdade"): interior de caverna/gelo/lava não existe no #0 (só a boca de caverna). Arte nova, mas **um tileset resolve dezenas de mapas**. |
| `underwater` | 512 | 337 | 236 | 163 | 12 — fundo do mar das Rotas 105/124–129/134, Sootopolis, Seafloor etc. | 5/85/10 | ~139 | Fundo do mar/algas: sem equivalente no #0. Muitos vazios (337) — o trabalho real é menor do que a folha sugere. |
| `meteor_falls` | 464 | 111 | 159 | 246 | 5 — Meteor Falls (4 + caverna do Steven) | 5/90/5 | ~221 | Caverna com cachoeiras internas: arte nova quase total. |
| `mirage_tower` | 432 | 95 | 414 | 305 | 4 — Mirage Tower 1F–4F | 5/90/5 | ~274 | Torre de areia/fósseis no deserto: arte nova; reaproveita a linguagem de pedra que `cave`/`rusturf` criarem. |
| `rusturf_tunnel` | 144 | 43 | 83 | 81 | 1 — Rusturf Tunnel | 10/85/5 | ~69 | Túnel curto de pedra: pequeno e cedo no jogo — bom "primeiro bioma de pedra" para criar a linguagem que `cave` reusa. |
| `navel_rock` | 432 | 67 | 451 | 302 | 7 — Navel Rock (entrada, topo, fundo, escadas) | 10/85/5 | ~257 | Ilha-rocha de evento (Ho-Oh/Lugia): pedra/caverna reaproveitam a linguagem de `cave`, mas o desenho é arte nova. Pós-jogo/evento. |
| `island_harbor` | 512 | 92 | 470 | 56 | 1 — Island Harbor | 30/65/5 | ~36 | Porto das ilhas de evento: só 56 tiles referenciados (o resto dos 470 metatiles usa tile primário — 3.330 entradas). Trabalho pequeno apesar da folha cheia. |
| `inside_ship` | 352 | 183 | 252 | 170 | 14 — Abandoned Ship (10) + S.S. Tidal (4) | 10/85/5 | ~144 | Interior/deck de navio: tábuas do #0 servem de deck improvisado; cabines/corredores são arte nova. Entra com Slateport. |
| `battle_frontier_outside_west` | 512 | 55 | 510 | 299 | 1 — Battle Frontier (oeste) | 30/65/5 | ~194 | Fachadas das instalações da Frontier: caminhos/prédios genéricos reaproveitam; cada instalação tem fachada própria (arte nova). Pós-jogo. |
| `battle_frontier_outside_east` | 512 | 224 | 510 | 242 | 1 — Battle Frontier (leste) | 30/65/5 | ~157 | Idem lado leste; reaproveita peças criadas para o lado oeste. |
| `battle_frontier` *(misto)* | 320 | 81 | 509 | 218 | 12 — Battle Tower (lobby/corredores/salas), lounges, Reception Gate, casa do Scott | 5/90/5 | ~196 | **Predominantemente interior** (11/12 layouts com `building`): listado aqui só por ser misto; na fila, vai com os interiores da Frontier. |

**Totais do exterior (23, sem `battle_frontier`):** 5.386 tiles referenciados;
pelas estimativas acima, ≈ **1.111 reutilizáveis do #0 (20%)**, ≈ **3.975 de
arte nova (74%)** e ≈ 300 funcionais/vazios (6%). Ou seja: mesmo reaproveitando
tudo que o #0 oferece, a fase 2 exterior é um trabalho de ~4 mil tiles de arte
nova — bem maior que as 128 lacunas da fase 1. Os maiores blocos individuais:
`mauville` (~307), `slateport` (~301), `mirage_tower` (~274), `cave` (~259),
`navel_rock` (~257) e `pacifidlog` (~222). Os menores: `island_harbor` (~36),
`petalburg` (~49) e `rusturf_tunnel` (~69).

Observação de cobertura: `cave` (61 layouts), `pacifidlog` (21) e `inside_ship`
(14) são os que mais mapas destravam por tileset; nas cidades, o secundário
costuma cobrir a cidade + rotas vizinhas (ex.: `mauville` cobre também
Verdanturf e 4 rotas; `lilycove` cobre a Safari Zone inteira).

---

## 3. Primários restantes e interiores/facility (depois dos exteriores)

### Primários

- **`general`** — feito na fase 1 (512 tiles, 512 metatiles, 421 referenciados,
  slots 0–5). É a base visual de todos os exteriores acima.
- **`building`** — primário de interior quase vazio: 512 tiles na folha, mas só
  **8 metatiles próprios** e **18 tiles referenciados** (387 vazios, slots
  0/1/5), combinando com 180 layouts. O grosso do visual de interior está nos
  secundários abaixo; o `building` em si é trabalho mínimo (definir os 18
  tiles/paletas no estilo novo quando os interiores começarem — ele é a
  "moldura" que todos compartilham).
- **`secret_base`** (primário) — 512 tiles, só **2 metatiles** e 2 tiles
  referenciados (50 vazios, slots 0/4), 24 layouts. Idem: mínimo; o visual
  real está no secundário de 6 variantes.

### Secundários de interior/facility (41), agrupados

Interiores entram **depois** dos exteriores: o jogador passa a maior parte do
tempo fora, o #0 é um tileset de exterior (quase nada dele serve dentro de
prédio — no máximo porta/janela/tábua), e a linguagem visual criada nas
cidades (paredes, telhados, paletas) alimenta os interiores. Estimativa
agregada do bloco: **(a) reutilizável do #0 ≈ 0–5%** dos 7.085 tiles
referenciados; o resto é arte nova — **mas com reaproveitamento interno
forte**: móveis/pisos/paredes criados para um interior genérico servem para
dezenas de outros (o equivalente, dentro de casa, ao que o #0 fez fora).
Por isso o custo real é bem menor que "7 mil tiles novos": o primeiro lote
genérico destrava o resto.

| Grupo | Tilesets | Tiles | Vazios | Metatiles | Referenc. | Layouts | Observações |
|---|---:|---:|---:|---:|---:|---:|---|
| Genéricos do dia a dia | 7 | 3.216 | 1.253 | 1.692 | 1.757 | 67 | `generic_building` (512 tiles/413 ref./512 metas/38 layouts — o interior mais usado do jogo), `shop` (512/302/289/10 — Marts), `pokemon_center` (480/337/232/4), `lab` (512/206/158/5), `brendans_mays_house` (480/245/196/4), `cable_club` (512/194/256/5), `union_room` (208/60/49/1). **Começar por aqui nos interiores**: é o que o jogador vê em toda cidade. |
| Ginásios | 8 | 1.168 | 505 | 846 | 657 | 10 | `petalburg_gym` (160/117/224), `mauville_gym` (160/81/117), `sootopolis_gym` (496/191/122 — folha grande, pouco referenciado), `mossdeep_gym` (96/65/117), `fortree_gym` (64/59/80), `dewford_gym` (64/50/69), `rustboro_gym` (64/49/56), `lavaridge_gym` (64/45/61). Pequenos e temáticos; cada um herda o tema da cidade já feita no exterior. |
| Battle Frontier (instalações) | 9 | 2.880 | 680 | 2.572 | 1.681 | 56 | `battle_dome` (464/312/427), `battle_factory` (432/228/354), `battle_frontier` (320/218/509), `battle_pike` (384/201/347/7 layouts), `battle_tent` (256/179/269), `battle_arena` (272/168/177), `battle_pyramid` (464/160/221/19 layouts — andares repetidos), `battle_palace` (144/108/174), `battle_frontier_ranking_hall` (144/107/94). Pós-jogo: por último entre os interiores. |
| Facility e grandes temáticos | 6 | 2.656 | 1.047 | 2.082 | 1.530 | 67 | `facility` (512/442/511/26 — o maior interior; misto, aparece em Mt. Pyre, porto, Devon, centro espacial: **candidato a subir na fila**, logo após os genéricos), `trainer_hill` (384/309/486/6), `elite_four` (512/221/332/7) + `elite_four_steven` (512/221/331/1 — quase gêmeo do anterior: desenhar um, adaptar o outro), `trick_house_puzzle` (304/204/189/8), `contest` (432/133/233/19, mas 11 layouts unused/leftover — trabalho real bem menor). |
| Lojas/museus/casas especiais | 11 | 4.000 | 2.137 | 1.087 | 1.460 | 16 | `lilycove_museum` (432/271/143), `bike_shop` (512/242/248/2 — combina com `general`), `oceanic_museum` (320/212/122), `mauville_game_corner` (480/137/96), `pokemon_day_care` (368/111/68), `pretty_petal_flower_shop` (352/103/72), `pokemon_fan_club` (320/98/104), `mystery_events_house` (512/75/67/3), `pokemon_school` (288/72/58), `mossdeep_game_corner` (96/70/53), `seashore_house` (320/69/56). Folhas grandes com muito vazio/não referenciado: o custo é o dos referenciados, não o da folha. |
| **Total interior/facility** | **41** | **13.920** | **5.622** | **8.279** | **7.085** | **216** | |

Nota sobre o #20 do autor (casa do jogador, 63 tiles): metatiles não
verificados e formas vanilla — **não contar com ele** como fonte de reuso para
interiores; se um dia for verificado e autorizado, seria um bônus pequeno
para `brendans_mays_house` e casas genéricas.

---

## 4. Ordem de produção proposta (exteriores)

Critérios, nesta ordem de peso: **(1)** ordem de progressão do jogo — o que o
jogador vê primeiro fica pronto primeiro, e cada entrega deixa o começo do
jogo visualmente fechado; **(2)** reaproveitamento de peças entre tilesets
vizinhos/temáticos (casas de cidade, linguagem de pedra/caverna, fachadas da
Frontier); **(3)** impacto/cobertura (mapas destravados por tileset);
**(4)** biomas únicos intercalados — nem todos no fim (senão o meio do jogo
fica com buraco visual), nem cedo demais (são os mais caros em arte nova).

1. **`petalburg`** — já em andamento; fecha Littleroot/Oldale/Petalburg e as
   Rotas 101–103, o cartão de visitas do jogo. Também valida o processo
   (incl. o slot de paleta 14) no menor tileset de cidade.
2. **`rustboro`** — próxima cidade da progressão; reaproveita as casas de
   `petalburg` e introduz prédio de pedra/cidade grande.
3. **`rusturf_tunnel`** — pequeno (81 referenciados), fica no caminho
   Rustboro↔Verdanturf e cria a linguagem de pedra/túnel que `cave` vai reusar.
4. **`dewford`** — primeira praia; cria areia/píer/margem que Slateport e
   Lilycove reaproveitam.
5. **`cave`** — intercalado cedo de propósito: Granite Cave é visitada logo
   após Dewford e o tileset cobre 61 layouts (43 reais) do jogo inteiro —
   maior impacto por tileset da fase. É arte nova pesada (~259), mas resolve
   Victory Road, Cave of Origin, Shoal Cave etc. de uma vez.
6. **`slateport`** — porto/mercado; reaproveita praia de Dewford e casas das
   cidades anteriores. Um dos maiores (~301 de arte nova).
7. **`inside_ship`** — colado em Slateport (Abandoned Ship na Rota 108; S.S.
   Tidal depois). Fecha o tema náutico enquanto ele está "quente".
8. **`mauville`** — maior tileset de cidade; cobre também Verdanturf e as
   Rotas 110/111/117/118. Vem depois de Slateport porque reaproveita peças
   urbanas dos dois anteriores.
9. **`fallarbor`** — cinzas/fazenda; bioma único intercalado no meio, antes de
   Lavaridge, seguindo a progressão (Rota 113 é o caminho).
10. **`meteor_falls`** — caverna com cachoeira no caminho de Fallarbor;
    reaproveita a linguagem de `cave` + cria a cachoeira que Ever Grande usa.
11. **`lavaridge`** — vulcão/fontes termais/esconderijo Magma (13 layouts);
    reaproveita cinza/pedra de Fallarbor e Meteor Falls.
12. **`mirage_tower`** — torre do deserto; reaproveita pedra/areia criadas.
    (Acesso pleno é mais tarde, mas o tema já está pronto aqui.)
13. **`fortree`** — casas na árvore: o bioma mais "sem equivalente" das
    cidades; vem na progressão natural (após Lavaridge) já com a vegetação do
    `general` e das rotas de chuva para apoiar.
14. **`lilycove`** — cidade costeira + Safari Zone; reaproveita porto/praia de
    Slateport/Dewford e prédios de Mauville.
15. **`mossdeep`** — ilha/centro espacial + rotas de mar; prepara o leste do
    mapa e o mergulho.
16. **`underwater`** — logo após Mossdeep: é quando o jogador ganha o Dive e o
    fundo do mar vira caminho obrigatório (Sootopolis). Bioma único, mas com
    só 163 referenciados.
17. **`sootopolis`** — cidade-cratera; reaproveita água/pedra e fecha o arco
    dos lendários.
18. **`pacifidlog`** — troncos flutuantes + Sky Pillar; tema único, vem depois
    de Sootopolis na progressão e reaproveita água/madeira.
19. **`ever_grande`** — penhasco/cachoeira/Liga; reaproveita a cachoeira de
    Meteor Falls e o penhasco do autor. Fecha a história principal.
20. **`navel_rock`** — evento/pós-jogo; reaproveita a linguagem de pedra de
    `cave` já madura.
21. **`island_harbor`** — evento/pós-jogo e pequeno (56 referenciados): rápido
    de fechar junto com Navel Rock.
22. **`battle_frontier_outside_west`** — pós-jogo; fachadas das instalações.
23. **`battle_frontier_outside_east`** — idem, reaproveitando as peças do lado
    oeste. Fecha os exteriores.

Depois dos exteriores: interiores na ordem genéricos → `facility` → ginásios
(na ordem das cidades) → lojas/museus/casas especiais → facility temáticos
restantes (Trick House, Elite Four, Contest, Trainer Hill) → instalações da
Battle Frontier → especiais (ver §5).

---

## 5. Ressalvas honestas

- **As estimativas (a)/(b)/(c) são por tema, não medição.** Foram julgadas
  comparando o assunto de cada tileset com o inventário do #0, sem abrir tile a
  tile. Na produção de cada tileset elas precisam ser confirmadas com o
  inventário visual dele (como foi feito para o `general` na fase 1) — e podem
  mudar bastante em tilesets mistos (ex.: `mauville` mistura cidade, flores e
  deserto; `pacifidlog` mistura troncos e torre de pedra). Tratar os % como
  ordem de grandeza para planejar, não como compromisso.
- **(c) funcional-vazio é chute informado** (5–10%): tiles referenciados mas
  transparentes/estruturais existem (na fase 1, o `general` tinha vazios
  usados), mas o inventário não separa "referenciado e vazio" de
  "referenciado com desenho". Só a passada tile a tile resolve.
- **Não referenciado ≠ trabalho.** Somando os exteriores, são 4.646 tiles não
  referenciados e 3.500 vazios que **não** precisam de arte. O mesmo vale para
  interiores (6.835 não referenciados). Quem olhar só o tamanho das folhas
  (10.032 tiles de exterior) superestima o trabalho em quase 2×; o número que
  importa é o dos referenciados (5.386).
- **Contagens de mapas incluem layouts mortos.** `cave` tem 18 layouts
  unused, `contest` 11, `pacifidlog` 6 variantes "clean" do Sky Pillar,
  `facility` 3 unused do esconderijo Aqua, `rustboro` 1 prototype. Cobertura
  "de verdade" é um pouco menor que a da tabela — mas o tileset é o mesmo, o
  custo de arte não muda.
- **`secret_base`: recomendo por último, mas não fora do escopo.** São 24
  layouts que o jogador decora e revisita; o custo é uma folha de 96 tiles
  (67 referenciados) com metatiles compartilhados entre as 6 variantes — ou
  seja, desenha-se uma vez e recolore-se por variante, mais o primário mínimo
  (2 metatiles). Barato no fim, quando a linguagem de caverna/árvore já
  existir. Fazer antes seria gastar com conteúdo opcional enquanto cidade
  principal espera.
- **`unused_1`/`unused_2`: fora do escopo.** Nenhum layout usa os dois;
  redesenhar seria arte para ninguém ver. Idem o layout
  `UnusedOutdoorArea` (secundário `0`). Se algum dia forem reaproveitados
  para conteúdo novo, entram como tileset novo, não como redesenho.
- **`inside_of_truck`: pequeno e visível — encaixar quando der.** É a primeira
  tela do jogo (64 tiles, 53 referenciados), mas é interior fechado sem reuso
  do #0; pode ir junto com o primeiro lote de interiores genéricos, sem
  travar a fila dos exteriores.
- **Paletas são o risco silencioso.** Como metatiles secundários referenciam
  tiles e slots do primário, um secundário "pronto" pode quebrar visualmente
  se os slots 6–12 dele colidirem com o uso que outro secundário faz dos
  mesmos slots em mapas diferentes — não, slots são por mapa (primário +
  secundário carregados juntos), então a colisão é só dentro do par. O risco
  real é o par: cada secundário precisa ser conferido **junto** com o
  `general` novo, mapa a mapa, como na fase 1. O slot 14 do `petalburg` é o
  primeiro caso a conferir.
- **Sem teste visual ainda.** Este documento é inventário e plano a partir dos
  dados coletados; nenhum tileset secundário foi redesenhado, renderizado ou
  testado no mGBA nesta parte. A ordem proposta também assume produção
  sequencial por tileset; se houver paralelismo (lotes simultâneos), os blocos
  independentes são: cidades comuns (2, 6, 8, 14), pedra/caverna (3, 5, 10,
  12, 20) e biomas únicos (9, 11, 13, 16, 18).
