# Fase 2 — secundário `battle_dome` (Battle Dome, primário building) — v2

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

**v2 (correção da revisão de interiores lote 3 do Muzi,
2026-12-11):** a v1 errou a nota de animação — o Dome tem
animação de paleta e o slot 8 novo seria sobrescrito em jogo
pelos quadros vanilla. A v2 entrega `anim/dome_anim1–4.pal`
redesenhados a partir do slot 8 novo (seção Animação abaixo) e
corrige a nota. Diff v1×v2 declarado: novos `anim/` (4 `.pal`),
`render-battle-room-anim-quadros.png`, `work/anim_v2.py` e os
`dome_anim*.pal` vanilla em `work/base/graphics/battle_frontier/`
(buscados com o `fetch_base.py` do pacote, pin `ff218fc`);
alterados este relatório, `work/verificacao.py`,
`work/fetch_base.py` (busca + descoberta da animação de paleta),
`work/base/anim-discovery.json`, `work/exploracao-base.md`,
`work/build_battle_dome.py` e `work/stats-battle-dome-final.json`
(campo `anim`); removido `work/__pycache__/`. Tiles, paletas,
bins e renders da v1 byte-idênticos (SHA-256 embutidos na
verificação).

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

**Animação de paleta (corrigido na v2).** Sem blobs `.4bpp` nem
pasta `anim/` no tileset da base — foi por isso que a descoberta
da v1 (só blobs) perdeu — mas o callback `TilesetAnim_BattleDome`
(`src/tileset_anims.c`) copia `dome_anim1–4.pal` para o slot 8
(`BG_PLTT_ID(8)`) a cada 4 frames. Como o slot 8 novo diferia dos
4 quadros vanilla em 13/16 cores, em jogo as áreas de slot 8
mostrariam a paleta vanilla animada, não o redesenho. Medição
nos arquivos da base (`work/base/graphics/battle_frontier/
dome_anim{1..4}.pal`): os quadros diferem entre si **só nos
índices 13 e 15**; `dome_anim1` é o próprio slot 8 vanilla; o
ciclo quente A `(255,123,32)` → B `(255,156,65)` → C
`(255,189,98)` → D `(255,222,131)` roda com 13 = A,B,C,D
(clareando) e 15 = D,C,B,A (escurecendo, em contrafase).
Redesenho na mesma estrutura sobre o slot 8 novo
(`anim/dome_anim1–4.pal`, gerados por `work/anim_v2.py`): os 14
índices não-variantes são o slot 8 novo e 13/15 seguem o ciclo
S0→S1→S2→S3 / reverso, com S0 = índice 13 novo `(230,139,98)`
`#E68B62`, S1 = `(238,172,82)` `#EEAC52`, S2 = `(255,205,139)`
`#FFCD8B` e S3 = índice 15 novo `(255,230,156)` `#FFE69C` —
quadro 1 = slot 8 novo, como na base; S1/S2 são cores do autor
#0/#20/#41 (Q3) interpolando o clareamento salmão→creme, e
nenhuma cor vanilla A–D foi mantida. Na integração, os 4 arquivos
vão para `graphics/battle_frontier/dome_anim{1..4}.pal` (o
`anim/` daqui é só a pasta de entrega do pacote).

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
no entorno/campo da arena foi reduzido antes da entrega. Os
quadros `anim/dome_anim1–4.pal` são o slot 8 acima com 13/15 no
ciclo S0–S3 da seção Animação.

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
`building` v2, não deste tileset. Prova da animação (v2):
`render-battle-room-anim-quadros.png`, battle room 3x em grade
2×2 com cada `dome_anim` aplicado ao slot 8 — as luzinhas do piso
ao redor das plataformas alternam salmão→âmbar→pêssego→creme no
índice 13 e o reverso no 15, na linguagem nova; conferido
visualmente.

## Verificações

`work/verificacao.py`: **55/55 PASS** — tiles indexado 128×232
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
252/nunca usados 175 e borda = meta 1, animação de paleta
(descoberta registrada com callback/slot/período; medição vanilla
só 13/15 com quadro 1 = slot 8 vanilla e ciclo A–D em contrafase;
`anim/` com 4 `.pal` JASC-PAL quantizáveis; cada quadro novo
difere do slot 8 novo só em 13/15, quadro 1 = slot 8 novo, ciclo
S0–S3 em contrafase e 4 quadros distintos; cores 13/15 só do
autor e nenhuma vanilla A–D mantida; tiles/paletas/bins
byte-idênticos à v1 por SHA-256 embutidos; render de prova dos
4 quadros; relatório com a animação descrita), paletas do #41
no pacote,
não-irmandade com generic_building (16/464), facility (7/464),
trainer_hill (14/384), contest (58/432) e elite_four (72/464)
refeitas da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), o primário `building` v2 e a base (incl. os
`dome_anim*.pal` vanilla) copiados para dentro de `work/`, sem
caminhos absolutos; verificação rodada de uma cópia isolada do
pacote em `/tmp`, 55/55 PASS, saída idêntica.
Build reproduzível: `work/build_battle_dome.py` +
`work/anim_v2.py` (quadros e render de prova; base em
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
- O ciclo novo salmão→creme tem contraste menor que o laranja→
  pálido vanilla (é a linguagem do slot 8 novo; S1 âmbar segura
  a leitura das luzes no render). Sem teste em mGBA da animação
  — o render de prova é offline, quadro a quadro.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`battle_dome` fechado (v2 com a animação) — **primeira instalação da Battle
Frontier**. Segue o inventário (§3): `battle_factory`, depois
`battle_frontier`, `battle_pike`, `battle_tent`, `battle_arena`,
`battle_pyramid`, `battle_palace`,
`battle_frontier_ranking_hall`; depois especiais.

**Entrega nesta pasta:** relatório corrigido + render dos 4 quadros de animação + zip completo do `battle_dome` v2 (correção do lote 3: `dome_anim1–4.pal` redesenhados do slot 8 novo, verificação 55/55 inclusive em cópia isolada). Pronto para a sua revisão, Muzi — nada aplicado no jogo.
