# Fase 2 — secundário `battle_pike` (Battle Pike, primário building)

Redesenho de Hoenn 1.9.x — **quarta instalação da Battle
Frontier**, depois do `battle_frontier`. Primário único
`building` redesenhado **v2** nos 7 layouts — confirmado na
base; sem mistura com `general`, sem divergência de slots
0–5 a registrar.

**Irmandade parcial do bloco baixo, quase toda
não-referenciada:** contra o `battle_factory`, 142/384 tiles
idênticos no mesmo índice, 124 desenhados (bloco 1–127; 2
metatiles); contra o `battle_frontier`, 155/384, os mesmos
124 desenhados (18 metatiles). Mas aqui o bloco baixo quase
não entra: só o tile 105 é referenciado (slot 10) — a folha
referenciada (128+) é própria do Pike (cortinas/tapete
vermelhos, piso rosa e dourado-oliva, pilares vermelhos,
topos dourados). As paletas-base 9/10/11 são idênticas às do
factory/frontier — os temas desses slots foram reusados para
consistência da Frontier (o 11 só para os não-referenciados
provisórios do bloco baixo). Contra o `battle_dome` (8/384),
`facility` (8/384), `contest` (32/384), `generic_building`
(8/384) e `battle_tent`, a próxima da fila (7/256), só vazios
idênticos. Prova refeita na verificação a partir da base dos
sete, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a
divisão interna segue o papel do índice da base, repintada
com cores e grão novos — ver ressalvas). `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin
`ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

384 tiles (128×192), **347 metatiles**, **7 layouts**, todos
com `building`: lobby 11×13, corredor 14×8, three-path room
13×11, room normal 9×8, room final 5×8, room wild mons
9×20 e room unused 1×1 (meta 150). 201 tiles referenciados
(todos desenhados), 42 vazios no total (nenhum referenciado)
e **141 desenhados não-referenciados** (provisórios — bloco
baixo 1–127 quase inteiro + 140/141 + colunas de borda da
cortina 259/263/…/375). Metatiles secundários usados: 116
(115 nos 6 layouts reais — lobby 61, corredor 50, three-path
35, normal 47, final 38, wild mons 51 — + meta 150 no
unused), 231 nunca usados; borda = metatile primário 1 nos
7 layouts. Células primárias nos mapas: 0 nos 7.

**Recolor cruzado: nenhum tile próprio em slot primário.**
Entradas próprias só nos slots 6 (768), 7 (464), 8 (52), 9
(6) e 10 (4); o slot 11 não tem entradas referenciadas.
Entradas primárias nos slots 0 (1474) e 1 (8): tile vazio 0
×1436 mais 32 tiles desenhados do `building` (corpos cinza
das estátuas e máquinas do lobby — no render novo eles leem
cinza/azul porque são do primário `building` v2, não deste
tileset). Sem tile multi-slot; 18 tiles nas duas camadas
(193–195, 209–211, 225–227, 229–231, 241–243, 245–247).
Nenhum tile desenhado de L0 com índice 0.

**Animação: nenhuma.** O `battle_pike` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/`
neste pacote.

## Contagem (384 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 201 |
| arte nova (não-referenciados, provisórios) | 141 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 42 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico não têm
  correspondente (cortinas, tapete de borda dourada, pilares
  vermelhos e estátuas douradas são assembly próprio).
  Entram as cores dele (vermelhos/salmão, dourados, lavandas,
  cremes).
- **#0**: fachada/copa são assembly de exterior; aqui a
  cortina vermelha, o piso rosa e o losango dourado-oliva
  são próprios. Entram as cores dele (marrom-vermelho do
  contorno, pêssegos/rosa do piso, verde do índice 15).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só cores dele, em arte nova
  (amarelo dos topos dourados). Pedido ao Muzi já feito nas
  entregas dos Game Corners; aqui ele não muda o desenho
  (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 141 não-referenciados desenhados ficaram
provisórios no TSV (slot inferido por função: no bloco baixo
1–127, o slot que o mesmo tile tem no `battle_frontier`,
medido da base dele dentro do pacote — multi 7/11 → 11
tapete; os que lá também são não-referenciados seguem a
inferência já registrada no pacote do frontier; 140/141 →
7 e as colunas de borda da cortina → 6, por
vizinhança/índices — 6:16, 7:40, 8:17, 9:13, 10:9, 11:46;
nenhum metatile os usa, então a inferência não afeta render
nenhum). Arte nova por função: slot 6 cortina/tapete
vermelhos, piso rosa e dourado-oliva (156 tiles), slot 7
tapete de borda dourada e topos dourados das estátuas (30),
slot 8 pilares vermelhos do lobby (8), slot 9 máquina/placa
no tema do factory (6) e slot 10 dourado/pêssego no tema do
frontier (1).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6/7/8/9/10/11 só com cores das paletas do autor
#0/#20/#41 (Q3), nos papéis de índice da base
(`BATTLE_PIKE_SEM`, `work/interior_lib.py`): slot 6 cortina/
tapete em vermelho e vermelho profundo com salmão, piso/oval
em pêssego/rosa do autor, losango dourado-oliva; slot 7
tapete vermelho profundo de borda amarelo-pálida e topos
dourados; slot 8 pilares pêssego/vermelho com dourado; slots
9/11 temas idênticos aos do `battle_factory` e slot 10 ao do
`battle_frontier` (paletas-base idênticas). Índice 0 =
backdrop da base de cada slot (verde `(98,197,0)` nos 6/7/8,
magenta `(255,0,255)` nos 9/10/11); slots 12–15 = cópia da
base (sem entradas, pretos). Na conferência visual, a
cortina lê vermelho/salmão e o piso rosa lê pêssego-rosa em
vez do rosa saturado do vanilla (sem essas cores saturadas
no autor — provisório Q3, consistente com dome/factory/
frontier); o losango dourado-oliva do lobby ficou muito
perto do vanilla, sem correção necessária antes da entrega.

## Renders

3x novo × vanilla dos **7 layouts** (6 reais + unused 1×1),
todos com o primário `building` redesenhado v2. Folhas de
metatiles/tiles novos e vanilla, montagem dos 6 mapas reais
e seams (topo da cortina, pilar, piso rosa, tapete, piso
dourado-oliva, topo de pilar, estátua, borda do tapete) em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
cortinas vermelhas, ovais pêssego-rosa, tapetes vermelho
profundo de borda dourada, pilares do lobby, estátuas
douradas da sala wild mons e o emblema do piso da sala final
legíveis, sem xadrez de placeholder. Os corpos cinza das
estátuas, as máquinas azuis e o balcão creme do lobby são
tiles do primário `building` v2, não deste tileset.

## Verificações

`work/verificacao.py`: **54/54 PASS** — tiles indexado
128×192 índices 0–15, vazios idênticos (42), nenhum L0
desenhado com índice 0, máscara L1 preservada, 141
desenhados não-referenciados provisórios com máscara
preservada, bins byte-idênticos (metatiles `7a0adaf750eb…`,
atributos `1faeb340103c…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slots 6–11 só cores do
autor #0/#20/#41, índice 0 = backdrop da base (verde 6/7/8,
magenta 9/10/11), slots 12–15 = cópia da base, entradas por
slot medidas (secundárias 6:768/7:464/8:52/9:6/10:4,
primárias 0:1474/1:8, vazio primário 0 ×1436), sem tile
próprio em slot primário, tiles primários nos metatiles =
0 + 32 desenhados, nenhum tile multi-slot, 18 nas duas
camadas, contagem soma 384, placeholder/matcher/fallback/
autor override 0, não-referenciados por slot inferido
(6:16/7:40/8:17/9:13/10:9/11:46), mapeamento TSV presente
(385 linhas, 141 provisórios), 7 layouts todos `building`
(6 reais + 1 unused), 14 renders 3x nas dimensões certas,
347 metatiles/201 referenciados/nenhum vazio referenciado
medidos, metatiles usados 116/reais 115/unused [150]/nunca
usados 231, borda = meta 1 e células primárias 0, sem
animação (discovery vazia e sem pasta `anim/`), paletas do
#41 no pacote, irmandade com battle_factory (142/384, 124
desenhados), battle_frontier (155/384, 124 desenhados),
battle_dome (8/384), facility (8/384), contest (32/384),
generic_building (8/384) e battle_tent (7/256) refeitas da
base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário `building` v2 e a base copiados
para dentro de `work/`; build + verificação rodados de uma
cópia isolada do pacote em `/tmp`, 54/54 PASS, saída
idêntica, `tiles.png` e renders novos idênticos aos do
pacote.
Build reproduzível: `work/build_battle_pike.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_pike.tsv`, stats em
`work/stats-battle_pike-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles compostos segue o papel do índice da base (repintada
  com grão esparso onde a transição é próxima), como nas
  instalações da Battle Frontier anteriores. A linguagem é
  simplificada: cortina, piso e tapete mantêm o padrão da
  base com cores do autor, sem redesenho de trama.
- Cortina/tapete em **vermelho/salmão e vermelho profundo**
  e piso/oval em **pêssego-rosa** em vez do vermelho e do
  rosa saturados do vanilla (sem essas cores saturadas no
  autor — provisório Q3). Os pilares do lobby leem mais
  pêssego que o vermelho do vanilla, pelo mesmo motivo.
- 141 tiles desenhados não são referenciados (slot inferido
  por função no bloco baixo compartilhado e por vizinhança
  acima de 127, provisório no TSV — os de slot 7/8 inferido
  leem nas cores vermelhas/douradas do Pike, não nas do
  frontier, porque as paletas 7/8 da base diferem) e 231
  metatiles nunca aparecem nos layouts — conferidos só pelas
  folhas em `work/`. O slot 11 só existe para esses
  provisórios (sem entradas referenciadas).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela
  de créditos do final do jogo, texto exato a definir) —
  aqui o crédito é pelas cores/estilo do #0/#20/#41. Sem
  teste em mGBA/build — renders offline não provam paleta
  carregada nem comportamento em jogo.

## Próximo da fila

`battle_pike` fechado — **quarta instalação da Battle
Frontier**. Segue o inventário (§3): `battle_tent`, depois
`battle_arena`, `battle_pyramid`, `battle_palace`,
`battle_frontier_ranking_hall`; depois especiais.

**Entrega nesta pasta:** este relatório + `render-battle-pike-fase2.png` + `redesign-hoenn-fase2-battle-pike.zip` (tileset completo, renders dos 7 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_tent` (misto), já iniciei; se preferir outra ordem, avisa.
