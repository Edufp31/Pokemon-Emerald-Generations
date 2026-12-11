# Fase 2 — secundário `battle_frontier` (Battle Tower/lounges, misto general/building)

Redesenho de Hoenn 1.9.x — **terceira instalação da Battle
Frontier**, depois do `battle_factory`. **Misto**: 11 layouts com
o primário `building` redesenhado **v2** e 1 com o primário
`general` redesenhado **v2** (Reception Gate) — confirmado na
base. Slots 0–5 do pacote = `general` v2 (modelo
facility/contest); a divergência do `building` v2 foi medida
(16/16/16/15/16/16 cores diferentes nos slots 0–5) e registrada
nas stats — em jogo, quem define 0–5 nos 11 layouts de interior
é o primário `building`.

**Irmandade parcial do bloco baixo:** contra o `battle_factory`,
143/320 tiles idênticos no mesmo índice, 124 desenhados (bloco
1–127, exceto o vazio 59 e o 125; 5 metatiles); contra o
`battle_pike` (próxima da fila), 155/320, os mesmos 124
desenhados (18 metatiles). As paletas-base 7/8/9/11 são
idênticas às do factory — os temas desses slots foram reusados
para consistência da Frontier. Contra o `battle_dome` (12/320),
`facility` (14/320), `contest` (63/320) e `generic_building`
(18/320), só vazios idênticos. Acima do bloco baixo a folha é
própria, desenhada por função/assembly na linguagem de interior
já criada, sem matcher. Prova refeita na verificação a partir da
base dos seis, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos a divisão interna
segue o papel do índice da base, repintada com cores e grão
novos — ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

320 tiles (128×160), **509 metatiles**, **12 layouts**: Battle
Tower lobby 25×10, corredor 17×5, sala de batalha 10×9, sala
multi 21×15, corredor multi 17×5, Lounge1 13×8, Lounge2 9×10,
Exchange Service Corner 15×11, casa do Scott 6×8, Battle
Elevator 5×7 e elevador da loja de Lilycove 5×6 (todos
`building`), Reception Gate 9×14 (`general`). Sem layout
unused/leftover. 218 tiles referenciados (217 desenhados + o
vazio 59), 81 vazios no total e **22 desenhados
não-referenciados** (provisórios). Metatiles secundários usados:
41 no Reception Gate, 232 nos layouts `building`, 266 no total,
243 nunca usados; borda = meta primário 1 nos layouts
`building` e 35 no Reception Gate. Células primárias nos mapas:
lobby 1, Lounge1/2 3 cada, Exchange 7, casa do Scott 2,
Reception Gate 10 (meta 94).

**Recolor cruzado medido com cada primário: nenhum tile próprio
em slot primário.** Entradas próprias só nos slots 7 (676), 8
(750), 9 (77), 10 (258) e 11 (369); o slot 6 não tem entradas.
Entradas primárias nos slots 0–5 (1664/192/28/28/8/22): tile
vazio 0 ×1617 mais desenhados do primário. Nos metatiles usados
no Reception Gate (`general`) os únicos tiles primários são
0/262/278; nos de `building`, 0 + 47 desenhados do `building`
(placas pêssego dos balcões 113–137 e capas azuis das máquinas
do lobby são do primário `building` v2, não deste tileset).
12 tiles multi-slot (7/8/11/21–29, slots 7 e 11 — o índice 6 é
amarelo-pálido no 7 e vermelho profundo no 11: balcão/tapete);
16 tiles nas duas camadas. Exceção da base preservada: os
cantos arredondados do tapete (tiles 134/166) têm 3 px de
índice 0 em L0 — em jogo é backdrop; nos renders offline eles
leem magenta igual ao vanilla (artefato do render, não do
pacote).

**Animação: nenhuma.** O `battle_frontier` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (320 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 217 |
| arte nova (não-referenciados, provisórios) | 22 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 81 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta dele (tiles 45/46, vaso branco de
  casa) não é a palmeira em vaso cinza da Frontier (assembly
  diferente — lição dos telhados); cama, pia e PC doméstico
  também não têm correspondente (balcões amarelos, portas do
  elevador, tapete vermelho, sofás laranja e prateleiras
  douradas são assembly próprio). Entram as cores dele
  (contorno exato da base, lavandas, vermelhos da faixa,
  cremes).
- **#0**: fachada/copa são assembly de exterior; aqui o piso
  azul, a parede lavanda e a faixa vermelha são próprios.
  Entram as cores dele (amarelo do balcão, verdes da planta e
  das portas, azuis do piso).
- **#41**: o zip continua sem o binário dele (só paletas + render
  de referência) — entram só cores dele, em arte nova (laranja
  da máquina/prateleira). Pedido ao Muzi já feito nas entregas
  dos Game Corners; aqui ele não muda o desenho (sem peça de
  cassino para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 22 não-referenciados desenhados ficaram provisórios
no TSV (slot inferido por função/vizinhança na folha e índices
usados — 7:6, 8:2, 9:3, 10:6, 11:5; nenhum metatile os usa,
então a inferência não afeta render nenhum). Arte nova por
função: slot 7 parede lavanda/balcão amarelo-pálido/portas
verde-menta do elevador/faixa vermelha (71 tiles), slot 8
planta em vaso + piso azul (39), slot 9 máquina/PC (10), slot
10 balcão/prateleira dourada e pêssego (32), slot 11 tapete
vermelho/sofás/placas/tan (53) e slots 7/11 compartilhados
balcão/tapete (12).

## Paletas

Slots 0–5 = pacote do primário `general` v2 (intactos;
divergência do `building` v2 medida acima). Slots 7/8/9/10/11 só
com cores das paletas do autor #0/#20/#41 (Q3), nos papéis de
índice da base (`BATTLE_FRONTIER_SEM`, `work/interior_lib.py`):
os temas 7/8/9/11 são os mesmos do `battle_factory` (paletas-
base idênticas) — slot 7 lavanda/amarelo-pálido/verde-menta/
faixa vermelha, slot 8 folhas + gradiente azul do piso, slot 9
máquina lavanda/azul com laranja do #41, slot 11 tapete
vermelho/sofás/tan; slot 10 novo aqui (balcão/prateleira
dourada e pêssego, marrom-laranja no índice 12). Índices não
usados de cada slot (magenta na base) preenchidos com cor do
autor do mesmo tema. Índice 0 = backdrop da base (magenta
`(255,0,255)`) nos slots 7–11; slots 6/12–15 = cópia da base
(sem entradas, pretos). Na conferência visual, o piso lê azul
mais suave que o ciano saturado do vanilla e a faixa/tapete em
vermelho profundo/salmão (cores do autor, provisório Q3) —
legível e consistente com dome/factory, sem correção necessária
antes da entrega.

## Renders

3x novo × vanilla dos **12 layouts**, cada um com o seu primário
redesenhado v2 (`building` nos 11 interiores, `general` no
Reception Gate). Folhas de metatiles/tiles novos e vanilla (com
os dois primários), montagem dos 12 mapas e seams (piso azul,
piso X, piso estrela, tapete vermelho, planta, prateleira,
porta do elevador, parede xadrez/faixa vermelha) em `work/`,
conferidos visualmente. Layout 1:1 com o vanilla; piso azul,
balcões amarelos, portas verde-menta, tapete vermelho do
Reception Gate, sofás laranja e prateleiras douradas legíveis,
sem xadrez de placeholder. As placas pêssego em frente aos
balcões do lobby e as capas azuis das máquinas são tiles do
primário `building` v2, não deste tileset.

## Verificações

`work/verificacao.py`: **63/63 PASS** — tiles indexado 128×160
índices 0–15, vazios idênticos (81), L0 com índice 0 só onde a
base tem (134/166, 3 px), máscara L1 preservada, 22 desenhados
não-referenciados provisórios com máscara preservada, bins
byte-idênticos (metatiles `4fba58222486…`, atributos
`b2f2eef49f0d…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `general` v2, divergência do `building` v2 medida
(16/16/16/15/16/16), slots 7–11 só cores do autor #0/#20/#41,
índice 0 = backdrop da base (magenta), slots 6/12–15 = cópia da
base, entradas por slot medidas (secundárias 7:676/8:750/9:77/
10:258/11:369, primárias 0:1664/1:192/2:28/3:28/4:8/5:22),
sem tile próprio em slot primário, tiles primários nos
metatiles `general` = [0, 262, 278] e nos `building` = 0 + 47
desenhados, 12 tiles multi-slot (7/11), 16 nas duas camadas,
contagem soma 320, placeholder/matcher/fallback/autor override
0, mapeamento TSV presente (321 linhas, 22 provisórios), 12
layouts (11 `building`/1 `general`, nenhum unused), 24 renders
3x nas dimensões certas, 509 metatiles/218 referenciados/vazio
referenciado [59] medidos, metatiles usados por grupo e bordas
medidos, sem animação (discovery vazia e sem pasta `anim/`),
paletas do #41 no pacote, irmandade com battle_dome (12/320),
battle_factory (143/320, 124 desenhados), facility (14/320),
contest (63/320), generic_building (18/320) e battle_pike
(155/320, 124 desenhados) refeitas da base, seams e montagem
presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), os dois primários e a base copiados para dentro de
`work/`; build + verificação rodados de uma cópia isolada do
pacote em `/tmp`, 63/63 PASS, saída idêntica e `tiles.png`
idêntico ao do pacote.
Build reproduzível: `work/build_battle_frontier.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-battle_frontier.tsv`, stats em
`work/stats-battle_frontier-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  compostos segue o papel do índice da base (repintada com grão
  esparso onde a transição é próxima), como nas instalações da
  Battle Frontier anteriores. A linguagem é simplificada:
  parede, piso e tapete mantêm o padrão da base com cores do
  autor, sem redesenho de trama.
- Faixa/tapete em **vermelho profundo/salmão** em vez do
  vermelho/laranja saturados do vanilla e piso em azul mais
  suave que o ciano do vanilla (sem essas cores saturadas no
  autor — provisório Q3, consistente com dome/factory).
- 22 tiles desenhados não são referenciados (slot inferido por
  função/vizinhança, provisório no TSV) e 243 metatiles nunca
  aparecem nos layouts — conferidos só pelas folhas em `work/`.
  Os cantos do tapete (134/166) leem magenta nos renders
  offline, igual ao vanilla; em jogo é backdrop.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo, em especial a troca de primário entre
  os interiores (`building`) e o Reception Gate (`general`).

## Próximo da fila

`battle_frontier` fechado — **terceira instalação da Battle
Frontier**. Segue o inventário (§3): `battle_pike`, depois
`battle_tent`, `battle_arena`, `battle_pyramid`,
`battle_palace`, `battle_frontier_ranking_hall`; depois
especiais.

**Entrega nesta pasta:** este relatório + `render-battle-frontier-fase2.png` + `redesign-hoenn-fase2-battle-frontier.zip` (tileset completo, renders dos 12 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (Battle Frontier): `battle_pike`, já iniciei; se preferir outra ordem, avisa.
