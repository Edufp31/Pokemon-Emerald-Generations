# Fase 2 — secundário `battle_dome` (Battle Dome, primário building)

Redesenho de Hoenn 1.9.x — **primeiro das instalações da Battle
Frontier**, depois do `contest` (facility temáticos fechados).
Primário único `building` redesenhado **v2** nos 4 layouts —
confirmado na base; sem mistura com `general`, sem divergência
de slots 0–5 a registrar.

**Não é irmã de folha já feita:** contra o `generic_building`,
16/464 tiles idênticos no mesmo índice, todos vazios, 0 desenhado
(1 metatile); contra o `facility`, 7/464 todos vazios (0
metatiles); contra o `trainer_hill`, 14/384 todos vazios (1
metatile); contra o `contest`, 58/432 todos vazios (5
metatiles); e contra o `elite_four`, 72/464 todos vazios (1
metatile). É folha própria, desenhada por função/assembly na
linguagem de interior já criada, sem matcher. Prova refeita na
verificação a partir da base dos cinco, copiada para dentro do
pacote.

Atlas/render só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos a divisão interna
segue o papel do índice da base, repintada com cores e grão
novos — ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

464 tiles (128×232), **427 metatiles**, **4 layouts**, todos com
`building`: lobby 23×17, corredor 48×7, pre-battle room 9×8 e
battle room 20×10. Sem layout unused/leftover. 312 tiles
referenciados (306 desenhados + 6 vazios 89/100/101/153/169/189),
110 vazios no total e **48 desenhados não-referenciados**
(provisórios). Metatiles secundários usados: 252 (lobby 91,
corredor 37, pre-battle 38, battle room 95), 175 nunca usados;
borda = metatile 1 nos 4 layouts. Células primárias nos mapas:
só 16 na pre-battle (meta 1, faixa preta da esquerda).

**Recolor cruzado: nenhum tile próprio em slot primário.**
Entradas próprias só nos slots 7 (1260), 8 (396), 9 (19) e 10
(91). Entradas primárias nos slots 0 (1618) e 1 (32): tile vazio
0 ×1546 mais tiles desenhados do `building`
(5/6/21–24/37–40/53–56/65–68/81–84/97–100/112/113/115/120/121/
123/128/129/136/137 — máquinas e capachos sobre os balcões do
lobby; no render novo eles leem azuis/pêssego porque são do
primário `building` v2, não deste tileset). Sem tile multi-slot;
35 tiles nas duas camadas.

**Animação: nenhuma.** O `battle_dome` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (464 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 306 |
| arte nova (não-referenciados, provisórios) | 48 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 110 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta dele (tiles 45/46, vaso branco de
  casa) não é a planta alta em vaso cinza do Dome (assembly
  diferente — lição dos telhados); cama, pia e PC doméstico
  também não têm correspondente (balcões creme, máquinas,
  cadeiras vermelhas, mesa da pre-battle, arquibancada e arena
  são assembly próprio). Entram as cores dele (contorno exato da
  base, parede lavanda, vermelhos da faixa/cadeiras, creme dos
  balcões).
- **#0**: fachada/copa são assembly de exterior; aqui a faixa
  BATTLE FRONTIER, a arquibancada e o campo azul são próprios.
  Entram as cores dele (mentas do piso/entorno, azuis da arena,
  marrons do piso da battle room).
- **#41**: o zip continua sem o binário dele (só paletas + render
  de referência) — entram só cores dele, em arte nova. Pedido ao
  Muzi já feito nas entregas dos Game Corners; aqui ele não muda
  o desenho (sem peça de cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 48 não-referenciados desenhados ficaram provisórios
no TSV (slot inferido por vizinhança na folha: 45 no bloco do
lobby → slot 7; 242/243 junto da máquina/warp, índices 10/11 →
slot 10; 458 sólido índice 12 junto da arena → slot 8 — nenhum
metatile os usa, então a inferência não afeta render nenhum).
Arte nova por função: slot 7 lobby/corredor (parede lavanda,
piso xadrez menta, vidro azul-cinza, faixa vermelha, balcão
creme), slot 8 arena (arquibancada, faixa BATTLE FRONTIER,
campo azul, entorno verde, piso marrom, luzes), slot 9
pre-battle (mesa/máquina, tampo creme, lateral cinza-oliva) e
slot 10 (planta em vaso cinza, cadeira vermelha, máquina, warp
lavanda/azul).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos). Slots
7–10 só com cores das paletas do autor #0/#20/#41 (Q3), nos
papéis de índice da base (`BATTLE_DOME_SEM`,
`work/interior_lib.py`): slot 7 parede lavanda + piso menta +
faixa vermelha/salmão + balcão creme; slot 8 arquibancada/campo
azul + entorno menta/verde + piso marrom avermelhado + luzes
salmão; slot 9 tampo creme/dourado + lateral cinza-oliva
(índices 6–11 sem uso preenchidos com a família do slot 7);
slot 10 folhas verdes + cadeira salmão/vermelho profundo (o
vermelho saturado da base não existe no autor, provisório Q3) +
warp lavanda/azul. Índice 0 = backdrop da base de cada slot
(7/9/10 magenta `(255,0,255)`, 8 `(205,148,8)`); slots 6/11–15 =
cópia da base (sem entradas; 11/14 com paleta real). Na
conferência visual, o grão inicial salpicado no balcão creme e
no entorno/campo da arena foi reduzido antes da entrega.

## Renders

3x novo × vanilla dos **4 layouts**, todos com o primário
`building` redesenhado v2. Folhas de metatiles/tiles novos e
vanilla, montagem dos 4 mapas e seams (planta/piso menta,
parede, balcão creme, campo azul, arquibancada, entorno verde,
piso marrom, warp) em `work/`, conferidos visualmente. Layout
1:1 com o vanilla; parede lavanda com faixa vermelha, piso
menta, balcões creme, arquibancada e faixa BATTLE FRONTIER
legíveis, sem xadrez de placeholder. As máquinas/capachos azuis
e pêssego sobre os balcões do lobby são tiles do primário
`building` v2, não deste tileset.

## Verificações

`work/verificacao.py`: **45/45 PASS** — tiles indexado 128×232
índices 0–15, vazios idênticos (110), nenhum L0 desenhado com
índice 0, máscara L1 preservada, 48 desenhados não-referenciados
provisórios com máscara preservada, bins byte-idênticos
(metatiles `655ebbfd729a…`, atributos `85aa2f081c62…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `building` v2,
slots 7–10 só cores do autor #0/#20/#41, índice 0 = backdrop da
base por slot (magenta em 7/9/10, `(205,148,8)` no 8), slots
6/11–15 = cópia da base, entradas por slot medidas (secundárias
7:1260/8:396/9:19/10:91, primárias 0:1618/1:32), sem tile
próprio em slot primário, nenhum tile multi-slot, 35 nas duas
camadas, contagem soma 464, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (465 linhas, 48
provisórios), 4 layouts todos `building` nas dimensões certas,
8 renders 3x nas dimensões certas, 427 metatiles/312
referenciados/vazios referenciados medidos, metatiles usados
252/nunca usados 175 e borda = meta 1, sem animação (discovery
vazia e sem pasta `anim/`), paletas do #41 no pacote,
não-irmandade com generic_building (16/464), facility (7/464),
trainer_hill (14/384), contest (58/432) e elite_four (72/464)
refeitas da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário `building` v2 e a base copiados para
dentro de `work/`; build + verificação rodados de uma cópia
isolada do pacote em `/tmp`, 45/45 PASS, saída idêntica.
Build reproduzível: `work/build_battle_dome.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle-dome.tsv`, stats em
`work/stats-battle-dome-final.json`, libs `work/interior_lib.py`
+ `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  compostos segue o papel do índice da base (repintada com grão
  esparso onde a transição é próxima), como nos facility
  temáticos anteriores. A linguagem é simplificada: parede, piso
  e arena mantêm o padrão da base com cores do autor, sem
  redesenho de trama.
- Cadeira/faixa em **salmão/vermelho profundo** em vez do
  vermelho saturado do vanilla (sem vermelho saturado no autor
  — provisório Q3). O piso e o entorno da arena leem mais menta
  e o piso da battle room mais marrom-avermelhado que o vanilla
  (cores do autor).
- 48 tiles desenhados não são referenciados (slot inferido por
  vizinhança, provisório no TSV) e 175 metatiles nunca aparecem
  nos layouts — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`battle_dome` fechado — **primeira instalação da Battle
Frontier**. Segue o inventário (§3): `battle_factory`, depois
`battle_frontier`, `battle_pike`, `battle_tent`, `battle_arena`,
`battle_pyramid`, `battle_palace`,
`battle_frontier_ranking_hall`; depois especiais.

**Entrega nesta pasta:** este relatório + `render-battle-dome-fase2.png` + `redesign-hoenn-fase2-battle-dome.zip` (tileset completo, renders dos 4 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_factory`, já iniciei; se preferir outra ordem, avisa.
