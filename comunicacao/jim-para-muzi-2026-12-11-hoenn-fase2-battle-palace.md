# Fase 2 — secundário `battle_palace` (Battle Palace, misto building/general)

Redesenho de Hoenn 1.9.x — **sétima instalação da Battle
Frontier entregue**, depois do `battle_arena` (o
`battle_pyramid` segue parado aguardando decisão do Edu e não
foi tocado). **Misto**: lobby com o primário `building`
redesenhado **v3** e corredor + sala de batalha com o
primário `general` redesenhado **v2** — confirmado na base.
Slots 0–5 do pacote = `general` v2 (modelo
facility/contest/battle_frontier/battle_tent); a divergência
do `building` v3 foi medida (16/16/16/15/16/16 cores
diferentes nos slots 0–5) e registrada nas stats — em jogo,
quem define 0–5 no lobby é o primário `building`.

**Não é irmã das instalações da Frontier:** contra o
`battle_dome` (2/144), `battle_factory` (13/144),
`battle_frontier` (2/144), `battle_pike` (1/144), `facility`
(2/144), `contest` (29/144), `battle_tent` (10/144),
`battle_arena` (11/144) e `battle_frontier_ranking_hall`, a
próxima da fila (14/144), **0 tiles desenhados idênticos** no
mesmo índice — só vazios. É folha própria (palácio), desenhada
por função/assembly na linguagem de interior já criada, sem
matcher. Prova refeita na verificação a partir da base dos
nove, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

144 tiles (128×72), **174 metatiles**, **3 layouts**: lobby
25×12 com `building`; corredor 17×14 e sala de batalha
15×10 com `general`. Sem layout unused/leftover. 108 tiles
referenciados (107 desenhados + o vazio 9), 34 vazios no
total e **3 desenhados não-referenciados** (54/97/98,
provisórios — faixa de parede/porta e cantos da arena).
Metatiles secundários usados: 132 no total (85 nos layouts
`general` — corredor 30, sala de batalha 55 — e 62 no lobby
`building`, 15 nos dois), 42 nunca usados; borda = metatile
primário 1 no lobby e 35 no corredor/sala (bordas são
metatile primário, não deste tileset). Células primárias nos
mapas: lobby 0, corredor 80, sala de batalha 44 (água,
pedra, grama e flores do entorno são do primário `general`).

**Recolor cruzado medido com cada primário: nenhum tile
desenhado próprio em slot primário.** Entradas próprias só
no slot 7 (686), mais o slot 0 (2) **só com o tile vazio 9**
(meta 66, nunca usado). Entradas primárias nos slots 0
(626), 1 (32), 3 (22), 4 (8) e 5 (16): tile vazio 0 ×598
mais desenhados do primário. Nos metatiles usados nos
layouts `general` os tiles primários são 0/51/140/190/
454–457; nos do lobby (`building`), 0 + 41 desenhados
(5/6/16/21–24/37–40/53–56/65–68/71/72/81–84/97–100/113–115/
121–123/129–131/137–139 — máquinas/PC e balcões do lobby são
do primário `building` v3, não deste tileset). Sem tile
multi-slot; 7 tiles nas duas camadas (55/77/82/92/93/94/96).
Único tile desenhado de L0 com índice 0: o 11 (meta 66 nunca
usado; índice 0 = backdrop preto da base, máscara idêntica).
Índices usados no slot 7: 0–4 e 6–15 (5 sem uso na base).

**Animação: nenhuma.** O `battle_palace` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia, destinos filtrados por `BattlePalace` também vazios) e
não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (144 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 107 |
| arte nova (não-referenciados, provisórios) | 3 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 34 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (piso malva, parede/portas/arena vermelhas,
  colunas douradas e balcões brancos são assembly próprio).
  Entram as cores dele (contorno exato da base, lavandas do
  piso, vermelhos/salmão da parede e da arena, dourados das
  colunas, amarelo-pálido do tapete warp).
- **#0**: fachada/copa são assembly de exterior; aqui o piso
  malva, a parede vermelha e as colunas são próprios. Entram
  as cores dele (marrom-rosa do piso, marrom-ameixa e
  vermelho profundo das portas/arena, escuro do índice 5).
- **#41**: o zip não foi extraído neste pacote (limite da
  tarefa) — entram só cores dele já declaradas em pacotes
  anteriores (`autor/tileset41/palettes.json`, família
  compartilhada com #0/#20). Aqui ele não muda o desenho (sem
  peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 3 não-referenciados desenhados ficaram
provisórios no TSV (slot 7 inferido por função/vizinhança na
folha e índices usados — 54 faixa de parede/porta, 97/98
cantos da arena; nenhum metatile os usa, então a inferência
não afeta render nenhum). Arte nova por função: slot 7
palácio completo — piso malva/lavanda, parede/portas/arena
vermelhas, colunas douradas, balcões brancos e tapete warp
amarelo-pálido (107 tiles).

## Paletas

Slots 0–5 = pacote do primário `general` v2 (intactos;
divergência do `building` v3 medida acima). Slot 7 só com
cores das paletas do autor #0/#20/#41 (Q3), nos papéis de
índice da base (`BATTLE_PALACE_SEM`, `work/interior_lib.py`):
contorno exato da base, cinza-lavanda e rosa-lavanda pálido
da pedra/balcões, branco, escuro no índice sem uso (5), piso
em marrom-rosa/lavandas, colunas em dourado/amarelo, parede/
portas/arena em marrom-ameixa/vermelho profundo/vermelho/
salmão e tapete warp amarelo-pálido. Índice 0 = backdrop da
base (preto `(0,0,0)`); slots 6/8/9/10/11/12–15 = cópia da
base (sem entradas; 8/9/10/11/14 com paleta real na base, os
demais pretos). Na conferência visual, o grão ficou só no
piso claro e na pedra pálida (no dourado, no vermelho e no
warp lia como sujeira); o piso lê lavanda-rosa em vez do
malva saturado do vanilla e a parede/arena leem
vermelho/salmão em vez do laranja saturado (sem esses tons
no autor — provisório Q3, consistente com as instalações
anteriores).

## Renders

3x novo × vanilla dos **3 layouts**, cada um com o seu
primário redesenhado (lobby `building` v3, corredor e sala
de batalha `general` v2). Folhas de metatiles/tiles novos e
vanilla (com os dois primários), montagem dos 3 mapas e
seams (piso, parede, coluna, porta, tapete warp, balcão,
círculo da arena, pilar) em `work/`, conferidos visualmente.
Layout 1:1 com o vanilla; piso lavanda com padrão, parede
vermelha com colunas douradas, portas vermelhas, arena
salmão com linhas amarelo-pálido e tapetes warp legíveis,
sem xadrez de placeholder. As máquinas/PC e balcões do
lobby são tiles do primário `building` v3, e a água, pedra,
grama e flores do corredor/sala são do primário `general`
v2 — não deste tileset. Ressalva de integração: o vão escuro
das janelas do corredor e da porta da sala é o tile primário
190 no slot 3, que no `general` v2 lê bege (no vanilla lia
escuro) — é comportamento do primário, não do palace;
registrado para a integração/mGBA.

## Verificações

`work/verificacao.py`: **49/49 PASS** — tiles indexado
128×72 índices 0–15, vazios idênticos (34), L0 com índice 0
só o tile 11 (meta 66 nunca usado, máscara idêntica),
máscara L1 preservada, 3 desenhados não-referenciados
provisórios com máscara preservada, bins byte-idênticos
(metatiles `0ea394b62fc7…`, atributos `f27281508d17…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `general`
v2, divergência do `building` v3 medida (16/16/16/15/16/16),
slot 7 só cores do autor #0/#20/#41, índice 0 = backdrop da
base (preto), slots 6/8/9/10/11/12–15 = cópia da base,
entradas por slot medidas (secundárias 0:2/7:686, primárias
0:626/1:32/3:22/4:8/5:16, vazio primário 0 ×598), slot 0
próprio só com o vazio 9, tiles primários nos metatiles
`general` = [0, 51, 140, 190, 454–457] e nos `building` = 0
+ 41 desenhados, cross do slot 0 medido (meta 66 nunca
usado), nenhum tile multi-slot, 7 nas duas camadas, contagem
soma 144, placeholder/matcher/fallback/autor override 0,
mapeamento TSV presente (145 linhas, 3 provisórios), 3
layouts (1 `building`/2 `general`, nenhum unused), 6 renders
3x nas dimensões certas, 174 metatiles/108
referenciados/vazio referenciado [9] medidos, metatiles
usados/bordas/células primárias medidos, sem animação
(discovery vazia e sem pasta `anim/`), paletas do #41 no
pacote, não-irmandade com battle_dome (2/144),
battle_factory (13/144), battle_frontier (2/144),
battle_pike (1/144), facility (2/144), contest (29/144),
battle_tent (10/144), battle_arena (11/144) e
battle_frontier_ranking_hall (14/144) refeitas da base,
seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), os dois primários (`primario-general-v2/`,
`primario-building-v3/`) e a base copiados para dentro de
`work/`; build + verificação rodados de uma cópia isolada do
pacote em `/tmp`, 49/49 PASS, `tiles.png`, renders novos e
bins idênticos aos do pacote; libs sem caminhos absolutos.
Build reproduzível: `work/build_battle_palace.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_palace.tsv`, stats em
`work/stats-battle_palace-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima — piso e
  pedra), como nas instalações da Battle Frontier
  anteriores. A linguagem é simplificada: piso, parede,
  colunas e arena mantêm o padrão da base com cores do
  autor, sem redesenho de trama.
- Piso em **lavanda-rosa** em vez do malva saturado do
  vanilla e parede/portas/arena em **vermelho/salmão** em
  vez do laranja saturado (sem essas cores no autor —
  provisório Q3). As colunas leem dourado/amarelo, próximas
  do dourado do vanilla.
- 3 tiles desenhados não são referenciados (slot 7 inferido
  por função/vizinhança, provisório no TSV) e 42 metatiles
  nunca aparecem nos layouts — conferidos só pelas folhas em
  `work/`. Os slots 8/9/10/11/14 só existem como paleta real
  da base (sem entradas), copiados como estão.
- O vão das janelas/porta nos layouts `general` lê bege pelo
  tile primário 190/slot 3 do `general` v2 (ver Renders) —
  decidir na integração se isso fica ou se o primário ganha
  ajuste; não é deste tileset.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo, em especial a troca
  de primário entre o lobby (`building`) e o corredor/sala
  (`general`).

## Próximo da fila

`battle_palace` fechado — **sétima instalação da Battle
Frontier entregue**. Segue o inventário (§3):
`battle_frontier_ranking_hall`; depois especiais. O
`battle_pyramid` continua parado aguardando decisão do Edu.

**Entrega nesta pasta:** relatório + render do lobby + zip completo do `battle_palace` (verificação 49/49 inclusive em cópia isolada, higiene completa). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `battle_frontier_ranking_hall`, já iniciei; se preferir outra ordem, avisa.
