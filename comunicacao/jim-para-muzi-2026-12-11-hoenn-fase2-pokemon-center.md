# Fase 2 — secundário `pokemon_center` (Centros Pokémon)

Redesenho de Hoenn 1.9.x — **terceiro interior**, após
`generic_building` + primário `building` e `shop`. Combina com o
primário `building` redesenhado (`fase2-building-primario`, slots
0/1/5). Método por função/assembly, sem matcher. Tiles do autor
CraftMC (#20) reutilizados onde a peça existe com a mesma função,
com crédito na tela de créditos do final do jogo; arte nova
original nas lacunas, no estilo dele e na linguagem de interior já
criada (índices semânticos de `work/interior_lib.py`, temas do
Centro em `PC_SEM` no mesmo arquivo). Atlas dos zips só referência
visual — nenhum pixel vanilla copiado. `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin `ff218fc`),
drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

480 tiles (128×240), **232 metatiles**, **4 layouts** (confirma o
inventário 480/337/232/4): Centro Pokémon 1F, 2F (link/pilares),
Lavaridge 1F e Liga Pokémon 1F (Ever Grande). 337 tiles
referenciados (333 desenhados + 4 vazios intencionais em L1,
418/419/422/423), 136 vazios, 143 não-referenciados (11 desenhados,
provisórios). 161 metatiles usados nos layouts, 71 nunca usados nas
células (o 1 é a borda preta; 0/20/174/199 vazios). Das 1.856
entradas de metatile, 1.296 apontam para tile secundário e 560 para
tile primário (todas o vazio 0). Nos layouts entra ainda 1 célula do
metatile primário 4 (PC desligado) por layout.

**Recolor cruzado: secundário em slot primário.** 6 entradas
secundárias usam o slot 0 do primário (metatiles 131/133/159):
os vazios 418/419/422/423 e o tile 361 (faixa inferior da frente do
balcão, também usado no slot 7) — pintado só com índices neutros
(3/5/8), legíveis nos dois slots. Nenhum tile primário desenhado é
referenciado pelos metatiles do secundário. Slots usados: 6 piso
creme + parede salmão + tampo do balcão + máquinas/TV/janela/vão
azul, 7 frente lilás do balcão + enfeite Pokébola vermelho, 8
planta verde + mesa de vidro/escada rolante teal + mapa/estante/PC,
9 banqueta amarela, 11 vazio preto dos cantos. Slot 10 não usado.

## Contagem (480 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 342 |
| autor override (função/assembly) | 2 |
| vazios (idênticos à base) | 136 |
| placeholder | 0 |
| matcher | 0 |

Autor #20 por função, recodificado por cor mais próxima no slot 8
e com a máscara L1 da base preservada: **vaso de planta**
(45/46 → 356/357). É a única peça do #20 com a mesma função aqui (o
PC é do primário, já com o PC do autor; cama/pia não aparecem;
cadeira/capacho/mesa já descartados no `generic_building`). Nenhum
tile caiu em fallback genérico (`fallback: []` nas stats); os 11
não-referenciados desenhados são provisórios por função aparente
(vazio/borda/tampo/capacho/máquina, marcados no mapeamento).

Arte nova por função, com objetos grandes pintados por posição no
assembly (máquina de cura 16×32, mesa de vidro 32×32, mapa 32×16,
estante 32×16, TV): piso creme pontilhado, Pokébola do piso em
pontos salmão/branco, parede salmão com cornija e rodapé, balcão
creme com frente lilás e enfeites Pokébola vermelhos, máquina de
cura escura com luzes laranja e painel azul, máquina do balcão, TV,
mapa de Hoenn (terra verde/mar menta), estante de revistas com
lombadas coloridas, copa da planta, banquetas amarelas, mesa de
vidro teal, escada rolante teal com degraus escuros, capacho,
pilares e máquinas de link do 2F, janelas/vão azuis, emblema do piso
do 2F e cantos pretos.

Correções durante a conferência visual (montagem dos 4 layouts +
renders): padrões xadrez/pontilhados densos (máquina de cura, mesa,
planta, mapa, parede listrada) → blocos sólidos no estilo do autor;
objetos grandes repintados por posição no assembly (sem grade de
tile); Pokébola do balcão em faixa pontilhada → vermelho sólido com
faixa preta e base branca; vão azul claro demais → azul escuro;
emblema do 2F em riscos → preenchimento bege sólido (simplificado).

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–9 e 11 só com
cores das paletas do autor #0/#20 (Q3), nos índices semânticos
comuns (temas em `PC_SEM`): 6 salmão/creme/lilás/azul, 7 lilás +
vermelho da Pokébola, 8 verde + teal + vermelho-laranja, 9 amarelo,
11 preto do vazio (índice 15). Índice 0 = backdrop da base; slots
10 e 12–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin — a
máquina de cura não anima via tileset). A animação de interior é a
do primário (`tv_turned_on`, pacote `fase2-building-primario`).

## Renders

3x novo × vanilla dos **4 layouts** (todos): Centro 1F (balcão/
máquina de cura/TV/mapa/PC/estante/planta/mesa/escada), Centro 2F
(pilares/link/janelas/emblema/plantas), Lavaridge 1F (placa azul/
plantas) e Liga 1F (vão central/balcões/Pokébola grande). Montagem
dos 4 layouts, folhas de metatiles/tiles e seams em `work/`,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; balcão/máquina/mesa/escada legíveis, sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **34/34 PASS** — tiles indexado 128×240
índices 0–15, vazios idênticos (136), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`22e260e7dff8…`, atributos `7c6373eced25…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–9/11 só cores do
autor, índice 0 = backdrop da base, slots 10/12–15 = cópia da base,
entradas primárias só tile 0 slot 0 e secundárias slots
0/6/7/8/9/11, recolor cruzado medido (361/418/419/422/423 no slot
0, 361 só índices neutros), contagem soma 480,
placeholder/matcher/fallback 0, 4 layouts todos com primário
`building`, 4 renders 3x nas dimensões certas, vazios referenciados
mantidos, 232 metatiles/337 referenciados, sem animação, seams e
montagem presentes. Build reproduzível:
`work/build_pokemon_center.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-pokemon_center.tsv`, stats em
`work/stats-pokemon_center-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: a máquina de
  cura é um bloco escuro com luzes e painel (sem o arco/slots
  finos), a TV lê como tela azul simples, o mapa é terra verde/mar
  menta em blocos, o emblema do 2F virou preenchimento bege sólido
  e a Pokébola do piso é pontos salmão/branco (o vanilla tem
  círculos maiores).
- 71 metatiles nunca usados nas células dos 4 layouts (variantes de
  escada rolante espelhada, TV grande, balcão/link) foram pintados
  pela mesma função dos vizinhos e conferidos só pelas folhas em
  `work/`; os 11 tiles não-referenciados são provisórios.
- A escada rolante perdeu o corrimão vermelho (lateral teal sólida
  com degraus escuros); banquetas são amarelas sólidas com contorno.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`lab`, `brendans_mays_house`, `cable_club`, `union_room` — reusando
a linguagem de interior e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-pokemon-center-fase2.png` + `redesign-hoenn-fase2-pokemon-center.zip` (tileset completo, renders novo × vanilla dos 4 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `lab`, já iniciei; se preferir outra ordem, avisa.
