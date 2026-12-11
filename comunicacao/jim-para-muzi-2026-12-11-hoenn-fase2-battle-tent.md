# Fase 2 — secundário `battle_tent` (Battle Tents, misto building/general)

Redesenho de Hoenn 1.9.x — **quinta instalação da Battle
Frontier**, depois do `battle_pike`. **Misto**: 3 layouts com o
primário `building` redesenhado **v2** (lobby, corredor, sala
de batalha) e 1 com o primário `general` redesenhado **v2**
(sala de batalha de Verdanturf) — confirmado na base. Slots
0–5 do pacote = `general` v2 (modelo
facility/contest/battle_frontier); a divergência do `building`
v2 foi medida (16/16/16/15/16/16 cores diferentes nos slots
0–5) e registrada nas stats — em jogo, quem define 0–5 nos 3
layouts de interior é o primário `building`.

**Não é irmã das instalações da Frontier:** contra o
`battle_dome`, 8/256 tiles idênticos no mesmo índice, só 2
desenhados (30/31, borda de balcão; 19 metatiles); contra o
`battle_factory` (4/256), `battle_frontier` (6/256),
`battle_pike` (7/256), `facility` (8/256), `contest` (34/256)
e `battle_arena`, a próxima da fila (11/272), só vazios
idênticos. É folha própria, desenhada por função/assembly na
linguagem de interior já criada, sem matcher. Prova refeita na
verificação a partir da base dos sete, copiada para dentro do
pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

256 tiles (128×128), **269 metatiles**, **4 layouts**: lobby
13×10, corredor 5×8 e sala de batalha 10×9 com `building`;
sala de batalha de Verdanturf 13×9 com `general`. Sem layout
unused/leftover. 179 tiles referenciados (173 desenhados + 6
vazios 140/156/172/173/188/189), 40 vazios no total e **43
desenhados não-referenciados** (provisórios — bordas de
balcão/parede, faixa vermelha 102–107 e as máquinas não
usadas do bloco 200–253). Metatiles secundários usados: 152
no total (122 nos layouts `building` — lobby 71, corredor 18,
sala de batalha 48 — e 40 em Verdanturf, 10 nos dois), 117
nunca usados; borda = metatile primário 1 nos layouts
`building` e 35 em Verdanturf. Células primárias nos mapas:
lobby 2, corredor 0, sala de batalha 0, Verdanturf 59 (grama,
flores e entorno azul da arena são do primário `general`).

**Recolor cruzado medido com cada primário: nenhum tile
desenhado próprio em slot primário.** Entradas próprias só
nos slots 7 (713) e 9 (120), mais o slot 0 (53) **só com os
6 tiles vazios** (140/156/172/173/188/189 — metas 176/184 em
Verdanturf, 15 nos layouts `building`, 24/32/41/49 nunca
usados). Entradas primárias nos slots 0 (1193), 1 (24), 3
(30) e 5 (19): tile vazio 0 ×1173 mais desenhados do
primário. Nos metatiles usados em Verdanturf (`general`) os
tiles primários são 0/254/286/302 (entorno azul da arena);
nos de `building`, 0 + 20 desenhados (5/6/16/21/22/37/38/
53/54/65–68/81–84/97–100 — máquinas e frente dos balcões do
lobby são do primário `building` v2, não deste tileset). Sem
tile multi-slot; 10 tiles nas duas camadas (25/41/70–73/
86–89). Nenhum tile desenhado de L0 com índice 0.

**Animação: nenhuma.** O `battle_tent` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/`
neste pacote.

## Contagem (256 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 173 |
| arte nova (não-referenciados, provisórios) | 43 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 40 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (balcões amarelos, arcos laranja da tenda,
  portas azuis e as máquinas não usadas são assembly
  próprio). Entram as cores dele (contorno exato da base,
  lavandas/mauvas do piso, vermelhos da faixa, creme da
  arena).
- **#0**: fachada/copa são assembly de exterior; aqui a
  parede rosa-cinza, o piso xadrez lavanda e o gradiente
  laranja dos arcos são próprios. Entram as cores dele
  (laranjas/salmão dos arcos — índices 12/13 exatos na base
  —, azuis das portas, vermelho profundo da faixa).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só cores dele, em arte nova
  (a família lavanda/mauve é compartilhada com o #20).
  Pedido ao Muzi já feito nas entregas dos Game Corners;
  aqui ele não muda o desenho (sem peça de cassino para
  revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 43 não-referenciados desenhados ficaram
provisórios no TSV (slot 7 inferido por função/vizinhança na
folha e índices usados — bordas de balcão/arena pelo índice
15, parede/faixa 34–37/102–107 e as máquinas 200–253 pelos
cinzas/azuis/vermelhos do slot 7, que nelas leem certo; no
slot 9 a arena lia verde-menta. Nenhum metatile os usa, então
a inferência não afeta render nenhum). Arte nova por função:
slot 7 piso xadrez lavanda, balcões/arena amarelo-creme,
parede rosa-cinza, faixa vermelha e piso azul-cinza do
corredor (123 tiles) e slot 9 arcos laranja da tenda, portas
azuis e tapete warp laranja (50 tiles).

## Paletas

Slots 0–5 = pacote do primário `general` v2 (intactos;
divergência do `building` v2 medida acima). Slots 7/9 só com
cores das paletas do autor #0/#20/#41 (Q3), nos papéis de
índice da base (`BATTLE_TENT_SEM`, `work/interior_lib.py`):
slot 7 contorno exato da base, parede lavanda-cinza, piso
xadrez em mauvas/lavandas do autor, piso do corredor
azul-cinza, faixa/linhas em vermelho profundo/vermelho/
laranja-pêssego e arena/balcões amarelo-creme; slot 9 branco,
azuis de porta (índice 9 exato na base), cinzas de máquina,
contorno azul-marinho exato e gradiente laranja dos arcos
(índices 12/13 exatos na base), com os índices não usados
(2/4/8/15) preenchidos com cor do autor do mesmo tema.
Índice 0 = backdrop da base de cada slot (magenta
`(255,0,255)` no 7, azul-marinho `(24,41,82)` no 9); slots
6/8/10–15 = cópia da base (sem entradas; o 8 com paleta real
na base, igual à do dome, os demais pretos). Na conferência
visual, o grão do slot 9 lia como pontinhos no tecido dos
arcos e no entorno azul e foi removido antes da entrega
(papel puro, como slots do contest); o piso xadrez lê
lavanda-rosa em vez do roxo saturado do vanilla (sem esse
roxo no autor — provisório Q3, consistente com as
instalações anteriores).

## Renders

3x novo × vanilla dos **4 layouts**, cada um com o seu
primário redesenhado v2 (`building` no lobby/corredor/sala
de batalha, `general` em Verdanturf). Folhas de
metatiles/tiles novos e vanilla (com os dois primários),
montagem dos 4 mapas e seams (piso xadrez, arena, parede/
faixa, arco, porta, tapete warp, balcão, piso do corredor)
em `work/`, conferidos visualmente. Layout 1:1 com o
vanilla; balcões amarelo-creme, arcos laranja, portas azuis,
arena com linhas vermelhas e tapetes warp legíveis, sem
xadrez de placeholder. As máquinas e a frente azul dos
balcões do lobby são tiles do primário `building` v2, e a
grama, as flores e o entorno azul pontilhado da arena de
Verdanturf são do primário `general` v2 — não deste tileset.

## Verificações

`work/verificacao.py`: **49/49 PASS** — tiles indexado
128×128 índices 0–15, vazios idênticos (40), nenhum L0
desenhado com índice 0, máscara L1 preservada, 43
desenhados não-referenciados provisórios com máscara
preservada, bins byte-idênticos (metatiles `8ad0537aa81b…`,
atributos `f146c78aafab…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `general` v2, divergência do
`building` v2 medida (16/16/16/15/16/16), slots 7/9 só
cores do autor #0/#20/#41, índice 0 = backdrop da base
(magenta no 7, azul-marinho no 9), slots 6/8/10–15 = cópia
da base, entradas por slot medidas (secundárias 0:53/
7:713/9:120, primárias 0:1193/1:24/3:30/5:19, vazio
primário 0 ×1173), slot 0 próprio só com os 6 vazios,
tiles primários nos metatiles `general` = [0, 254, 286,
302] e nos `building` = 0 + 20 desenhados, cross do slot 0
medido, nenhum tile multi-slot, 10 nas duas camadas,
contagem soma 256, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (257 linhas, 43
provisórios), 4 layouts (3 `building`/1 `general`, nenhum
unused), 8 renders 3x nas dimensões certas, 269
metatiles/179 referenciados/vazios referenciados medidos,
metatiles usados por grupo, bordas e células primárias
medidos, sem animação (discovery vazia e sem pasta
`anim/`), paletas do #41 no pacote, não-irmandade com
battle_dome (8/256, 2 desenhados), battle_factory (4/256),
battle_frontier (6/256), battle_pike (7/256), facility
(8/256), contest (34/256) e battle_arena (11/272) refeitas
da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), os dois primários e a base copiados para
dentro de `work/`; build + verificação rodados de uma cópia
isolada do pacote em `/tmp`, 49/49 PASS, saída idêntica,
`tiles.png` e renders novos idênticos aos do pacote.
Build reproduzível: `work/build_battle_tent.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_tent.tsv`, stats em
`work/stats-battle_tent-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima, slot 7; slot
  9 em papel puro), como nas instalações da Battle Frontier
  anteriores. A linguagem é simplificada: piso, parede e
  arcos mantêm o padrão da base com cores do autor, sem
  redesenho de trama.
- Piso xadrez em **lavanda-rosa/mauve** em vez do roxo
  saturado do vanilla e faixa em vermelho profundo/salmão
  (sem essas cores saturadas no autor — provisório Q3). O
  piso do corredor lê azul-cinza mais fechado que o
  verde-água do vanilla, pelo mesmo motivo.
- 43 tiles desenhados não são referenciados (slot 7
  inferido por função/vizinhança, provisório no TSV) e 117
  metatiles nunca aparecem nos layouts — conferidos só pelas
  folhas em `work/`. O slot 8 só existe como paleta real da
  base (sem entradas), copiada como está.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo, em especial a troca
  de primário entre os interiores (`building`) e Verdanturf
  (`general`).

## Próximo da fila

`battle_tent` fechado — **quinta instalação da Battle
Frontier**. Segue o inventário (§3): `battle_arena`, depois
`battle_pyramid`, `battle_palace`,
`battle_frontier_ranking_hall`; depois especiais.

**Entrega nesta pasta:** este relatório + `render-battle-tent-fase2.png` + `redesign-hoenn-fase2-battle-tent.zip` (tileset completo, renders dos 4 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_arena`, já iniciei; se preferir outra ordem, avisa.
