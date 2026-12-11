# Fase 2 — secundário `contest` (Contest Halls, misto general/building)

Redesenho de Hoenn 1.9.x — **último dos facility temáticos**,
depois do `trick_house_puzzle`. **Misto**: 13 layouts com o
primário `building` redesenhado **v2** e 6 com o primário
`general` redesenhado **v2** — confirmado na base. Slots 0–5 do
pacote = `general` v2 (modelo `facility`); a divergência do
`building` v2 foi medida (16/16/16/15/16/16 cores diferentes nos
slots 0–5) e registrada nas stats — em jogo, quem define 0–5 nos
layouts de Lilycove/Fallarbor é o primário `building`.

**Não é irmã de folha já feita:** contra o `generic_building`,
55/432 tiles idênticos no mesmo índice, todos vazios, 0 desenhado
(0 metatiles); contra o `facility`, 32/432 todos vazios (2
metatiles); contra o `trainer_hill`, 32/384 todos vazios (0
metatiles, paleta 15 igual); contra o `elite_four`, 171/432 todos
vazios (0 metatiles); e contra o `trick_house_puzzle`, 55/304
todos vazios (0 metatiles). É folha própria, desenhada por
função/assembly na linguagem de interior já criada, sem matcher.
Prova refeita na verificação a partir da base dos cinco, copiada
para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla copiado
(máscara L1 preservada; nos tiles compostos a divisão interna
segue o papel do índice da base, repintada com cores e grão
novos — ver ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), **233 metatiles**, **19 layouts**: 8 reais
(Lilycove lobby 31×12 e hall 51×33 com `building`; ContestHall +
Beauty/Tough/Cool/Smart/Cute 15×11 com `general`), 2 leftover de
Fallarbor (lobby 15×7 e hall 21×18, mapas completos, `building`)
e 9 unused 1×1 (`building`) — os 11 unused/leftover do inventário.
133 tiles referenciados (123 desenhados + 10 vazios
4/5/20/21/340/341/356/357/372/373), 307 vazios no total e **2
desenhados não-referenciados** (73/93, provisórios). Metatiles
secundários usados: 73 nos layouts `general`, 155 nos `building`,
160 nos 8 reais, 80 nos leftover, metas 12/29/91 nos unused 1×1 e
62 nunca usados; borda = metatile 1 nos 19.

**Recolor cruzado medido com cada primário: nenhum tile próprio
em slot primário.** Entradas próprias só nos slots 6 (224), 7
(224), 8 (390), 9 (176), 10 (132) e 11 (50). O cruzamento é o
inverso: entradas primárias nos slots 0 (318), 1 (348) e 10 (2) —
tile vazio 0 ×656 mais tiles primários desenhados 5/6/9/10/53/54,
que só aparecem em metatiles de layouts `building` (metas 4/5
capacho, 77 e 85, nos lobbies); **nos metatiles usados em
`general` o único tile primário é o vazio 0**, então nada do
`building` vaza para o ContestHall nem vice-versa. 8 tiles de
escada/emblema/faixa frontal do palco (256–258/272–274/320/321)
entram nos 6 slots 6–11 (cor por categoria); 6 tiles nas duas
camadas (267/269/285/362/394/395).

**Animação: nenhuma.** O `contest` não aparece em
`src/tileset_anims.c` (`work/base/anim-discovery.json`: lista
vazia) e não tem pasta `anim/` na base. Sem pasta `anim/` neste
pacote.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 123 |
| arte nova (não-referenciados, provisórios) | 2 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 307 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: o vaso de planta dele (tiles 45/46, vaso branco de
  casa) não é a palmeira em urna sobre pedestal do contest
  (assembly diferente — lição dos telhados); cama, pia e PC
  doméstico também não têm correspondente (máquinas do lobby,
  balcão verde, sofás laranja, palco menta e parede vermelha são
  assembly próprio). Entram as cores dele (carpete, lavanda do
  Cute, verdes da planta/balcão).
- **#0**: fachada/copa são assembly de exterior; aqui o bandô
  pervinca, a moldura do palco e as placas são próprios. Entram
  as cores dele (contorno exato da base, vermelhos da parede,
  azuis do Beauty, verdes do Tough).
- **#41**: o zip continua sem o binário dele (só paletas + render
  de referência) — entram só cores dele no laranja do Cool, em
  arte nova. Pedido ao Muzi já feito nas entregas dos Game
  Corners; aqui ele não muda o desenho (sem peça de cassino para
  revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 2 não-referenciados desenhados (73/93) ficaram
provisórios no TSV (slot 8 inferido por vizinhança do carpete na
folha — nenhum metatile os usa, então a inferência não afeta
render nenhum). Arte nova por função: Beauty/moldura do palco/
bandô/laço (slot 6), Tough/palco menta/madeira/placa/palmeira
(7), Smart/carpete pêssego/quadros (8), Cute/parede vermelha/
máquinas/emblema (9), Cool/balcão verde/sofás (10), vazio sólido
cinza (11) e escada/emblema/faixa na cor da categoria (6–11).

## Paletas

Slots 0–5 = pacote do primário `general` v2 (intactos;
divergência do `building` v2 medida acima). Slots 6–11 só com
cores das paletas do autor #0/#20/#41 (Q3), nos papéis de índice
da base (`CONTEST_SEM`, `work/interior_lib.py`), com a cor da
categoria no índice 4 (escada) e acentos em 11/12: slot 6 Beauty
azul/pervinca + moldura cinza-azulada e laço amarelo; slot 7
Tough verde + palco menta e madeira/placa; slot 8 Smart dourado
+ carpete salmão/pêssego e quadros; slot 9 Cute com **rosa
reconciliado** — tintas lavanda do autor nos índices 2/3 e
salmão/vermelho profundo nos 4/11/12 (o rosa saturado da base
não existe no autor, provisório Q3, como o rosa do Steven e do
trick_house) + parede vermelha listrada; slot 10 Cool
laranja/salmão + balcão verde e sofás; slot 11 padrão cinza.
Índices não usados de cada slot preenchidos com cor do autor do
mesmo tema. Índice 0 = backdrop da base `(24,24,24)` nos slots
6–11; slots 12–15 = cópia da base (sem entradas; 12–14 pretas,
15 com paleta real). Na conferência visual, o carpete inicial
lavado (índice principal é o 5, não o 7), a escada Cute/Cool
cinza-pêssego (cor da categoria é o índice 4) e o grão diagonal
visível foram corrigidos antes da entrega.

## Renders

3x novo × vanilla dos **10 mapas completos** (8 reais + 2
leftover de Fallarbor), cada um com o seu primário redesenhado
v2 (`building` em Lilycove/Fallarbor, `general` no ContestHall e
categorias). Os 9 unused 1×1 não têm render próprio — a célula
única de cada um está ampliada em `work/montagem-unused-novo.png`
(metas 12/29/91). Folhas de metatiles/tiles novos e vanilla (com
os dois primários), montagem dos 10 mapas e seams (carpete,
palco, piso pontilhado, parede, faixa, escada, balcão, sofá) em
`work/`, conferidos visualmente. Layout 1:1 com o vanilla;
palcos, carpete, parede vermelha com bandô azul e as seis cores
de categoria legíveis, sem xadrez de placeholder. O capacho
pálido na entrada dos lobbies é tile do primário `building` v2
(meta 4), não deste tileset.

## Verificações

`work/verificacao.py`: **59/59 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (307), nenhum L0 desenhado com
índice 0, máscara L1 preservada, 2 desenhados não-referenciados
provisórios com máscara preservada, bins byte-idênticos
(metatiles `6af57385b7c7…`, atributos `9b708ae85ce5…`), 16
paletas quantizáveis 15-bit, slots 0–5 = primário `general` v2,
divergência do `building` v2 medida (16/16/16/15/16/16), slots
6–11 só cores do autor #0/#20/#41, índice 0 = backdrop da base,
slots 12–15 = cópia da base, entradas por slot medidas
(secundárias 6:224/7:224/8:390/9:176/10:132/11:50, primárias
0:318/1:348/10:2), sem tile próprio em slot primário, tiles
primários desenhados só em metatiles `building` (nos `general`
só o vazio 0), 8 tiles nos slots 6–11, 6 nas duas camadas,
contagem soma 432, placeholder/matcher/fallback/autor override
0, mapeamento TSV presente (433 linhas, 2 provisórios), 19
layouts (13 `building`/6 `general`, 8 reais + 2 leftover + 9
unused 1×1), 20 renders 3x nas dimensões certas, 233
metatiles/133 referenciados/vazios referenciados medidos,
metatiles usados por grupo e borda = meta 1, sem animação
(discovery vazia e sem pasta `anim/`), paletas do #41 no pacote,
não-irmandade com generic_building (55/432), facility (32/432),
trainer_hill (32/384), elite_four (171/432) e trick_house_puzzle
(55/304) refeitas da base, seams e montagens presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), os dois primários e a base copiados para dentro de
`work/`; build + verificação rodados de uma cópia isolada do
pacote em `/tmp`, 59/59 PASS, saída idêntica.
Build reproduzível: `work/build_contest.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-contest.tsv`, stats em
`work/stats-contest-final.json`, libs `work/interior_lib.py` +
`work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos tiles
  compostos segue o papel do índice da base (repintada com grão
  esparso onde a transição é próxima), como nos facility
  temáticos anteriores. A linguagem é simplificada: carpete,
  palco e parede mantêm o padrão da base com cores do autor, sem
  redesenho de trama.
- Cute em **lavanda/salmão/vermelho** em vez do rosa saturado do
  vanilla (sem rosa no autor — provisório Q3). Se o Edu/Muzi
  quiserem o rosa de volta, é cor fora do autor — decisão deles.
  O carpete lê mais salmão e o palco mais menta que o vanilla
  (cores do autor).
- 2 tiles desenhados não são referenciados (73/93, slot 8
  inferido, provisório no TSV) e 62 metatiles nunca aparecem nos
  layouts — conferidos só pelas folhas em `work/`. Os 9 unused
  1×1 e os 2 leftover de Fallarbor foram tratados como estão na
  base (render/montagem), sem inventar mapa.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo, em especial a troca de primário entre
  Lilycove (`building`) e ContestHall (`general`).

## Próximo da fila

`contest` fechado — **facility temáticos completos**. Segue o
inventário (§3): Battle Frontier → especiais.

**Entrega nesta pasta:** este relatório + `render-contest-fase2.png` + `redesign-hoenn-fase2-contest.zip` (tileset completo, renders dos 10 mapas completos novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagens no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. **Com este, os facility temáticos fecham.** Próximo da fila pelo inventário: Battle Frontier, começando pelo `battle_dome` — já iniciei; se preferir outra ordem, avisa.
