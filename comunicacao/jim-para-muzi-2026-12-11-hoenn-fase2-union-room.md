# Fase 2 — secundário `union_room` (sala de link)

Redesenho de Hoenn 1.9.x — **sétimo interior e último dos
genéricos**, após `generic_building` + primário `building`,
`shop`, `pokemon_center`, `lab`, `brendans_mays_house` e
`cable_club`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#20) tem a mesma função aqui (ver descartes abaixo) — arte nova
original em tudo, só com cores do autor #0/#20 e na linguagem de
interior já criada (índices semânticos de `work/interior_lib.py`,
temas em `UNION_SEM` no mesmo arquivo). Atlas dos zips só
referência visual — nenhum pixel vanilla copiado.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

208 tiles (128×104), **49 metatiles**, **1 layout** (confirma o
inventário 208/60/49/1): `UnionRoom` (15×12), a sala de link do
2F dos Centros Pokémon. 60 tiles referenciados (todos desenhados;
nenhum vazio referenciado), 14 vazios, 148 não-referenciados
(**134 desenhados**, provisórios — a folha guarda muitos objetos
empacotados que nenhum metatile usa). 36 metatiles usados nas
células, 13 nunca usados (0, 8, 36–47, todos vazios). Das 392
entradas de metatile, 184 apontam para tile secundário e 208
para tile primário (200 o vazio 0; 8 o vazio sólido 16 no slot
5, nos cantos 1/40). No layout, 168 células secundárias e 12 do
metatile primário 1 (vazio preto); borda com o primário 1.

**Recolor cruzado: 4 entradas secundárias no slot primário 5** —
os tiles 45/46 (cantos pretos inferiores, metatiles 13/14),
pintados só com o índice 15, que no slot 5 do primário
redesenhado é o vazio preto. Nenhum tile primário desenhado
entra nos metatiles além do sólido 16. **Superfície compartilhada
entre slots: nenhuma** — nenhum tile é usado em mais de um slot
e nenhum serve às duas camadas. Slots secundários usados: só
**8** (parede salmão/vermelha, cantos diagonais e entrada
circular) e **9** (piso verde-menta, emblema Pokébola e máquina
amarela); 6/7/10–15 não usados.

## Contagem (208 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 194 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 14 |
| placeholder | 0 |
| matcher | 0 |

Autor #20: **nenhuma peça com a mesma função** — cama, pia, vaso
de planta e capacho não aparecem nesta sala, e o PC doméstico do
#20 (já reutilizado no primário `building`) não é o terminal
amarelo de parede da Union Room (assembly e função diferentes).
Reuso descartado por função; as cores dos slots usados são do
autor #0/#20 (Q3). Nenhum tile caiu em fallback genérico
(`fallback: []` nas stats); os 134 não-referenciados desenhados
são provisórios por função aparente na folha (faixa/painel,
parede/painel, balcão, máquina/objeto, piso/superfície, base de
parede e canto preto 47 — marcados no mapeamento, silhueta da
base preservada).

Arte nova por função, com objetos grandes pintados por posição
no assembly (emblema 48×48, máquina 32×24, entrada 48×24):
parede salmão com faixa superior branca, traço creme por
metatile e base escura, cantos diagonais vermelhos com listras
verde-azuladas discretas, piso verde-menta liso com bordas de
linhas pálidas nos quatro lados (flips compõem os cantos),
emblema Pokébola creme/branco cercado de 12 pontinhos no centro
do piso, máquina amarela de tela escura com barras
verde-azuladas pendurada na parede e entrada circular embaixo
(arco cinza/branco, anel amarelo, centro branco).

Correções durante a conferência visual (montagem + render):
máquina escura demais e sem moldura (contorno automático
removido, tela encolhida) → moldura amarela legível; listras dos
cantos/parede lateral em menta chamativa e densas → discretas
em verde-azulado; traço da parede picotado a cada tile → um
traço por metatile; bordas do piso apagadas → linha externa
quase branca; anel externo do emblema suavizado; montagem em
escala 3x.

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 8–9 só com
cores das paletas do autor #0/#20 (Q3), nos índices semânticos
comuns (temas em `UNION_SEM`): 5–7 é a parede salmão/vermelha
no 8 e o piso verde-menta no 9, 8 o pálido/creme, 9–11 o
acento (verde-azulado das listras no 8; creme/branco do emblema
e das bordas no 9), 12–14 o amarelo da máquina e da entrada e
15 a tela verde-azulada no 9 (branco quente no 8). Índice 0 =
backdrop da base; slots 6/7/10–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla do **único layout** (`UnionRoom`): parede
salmão com máquina amarela, piso verde-menta com emblema
Pokébola e entrada circular. Montagem, folhas de
metatiles/tiles, grades com IDs e seams em `work/`, conferidos
visualmente com as correções acima. Layout 1:1 com o vanilla;
máquina/emblema/entrada legíveis, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **29/29 PASS** — tiles indexado 128×104
índices 0–15, vazios idênticos (14), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 134 não-referenciados
preservada, bins byte-idênticos (metatiles `9cc30c8e44c9…`,
atributos `80d737f569b8…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário, slots 8–9 só cores do autor, índice 0 =
backdrop da base, slots 6/7/10–15 = cópia da base, entradas
primárias medidas (vazio 0 ×200, sólido 16 slot 5 ×8), entradas
secundárias slots 5/8/9 (4/72/108), recolor cruzado só 45/46 no
slot 5 com índice 15 preto, nenhum tile compartilhado entre
slots nem entre camadas, contagem soma 208,
placeholder/matcher/autor override/fallback 0, 1 layout com
primário `building`, render 3x nas dimensões certas, 49
metatiles/60 referenciados sem vazio referenciado, sem
animação, seams e montagem presentes. Build reproduzível:
`work/build_union.py` (base em `work/fetch_base.py`, exploração
em `work/explora.py` + `work/exploracao-base.md`, mapeamento em
`work/mapeamento-union.tsv`, stats em
`work/stats-union-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: a parede
  virou faixas e traços lisos (sem os relevos finos), a máquina
  é uma moldura amarela com tela de barras (sem os detalhes do
  terminal), o emblema é dois anéis com pontinhos e a entrada
  são anéis concêntricos (sem o sombreado fino do arco).
- **134 dos 194 tiles desenhados são não-referenciados** — o
  maior número proporcional até aqui. Foram pintados como
  provisórios por função aparente na folha, com silhueta
  preservada, e conferidos só pelas folhas em `work/`; se algum
  outro tileset/layout os referenciar um dia, a função real
  precisa ser revista. O tile 47 (canto preto provisório)
  pressupõe o mesmo slot 5 dos vizinhos 45/46.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

Genéricos do inventário fechados
(`fase2-petalburg/fase2-inventario.md` §3): próximo é
`facility` (512/442/511/26, misto `general`/`building`) —
reusando a linguagem de interior e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-union-room-fase2.png` + `redesign-hoenn-fase2-union-room.zip` (tileset completo, renders novo × vanilla). Com ele **fecham os genéricos de interior** (primário `building` + generic_building, shop, pokemon_center, lab, brendans_mays_house, cable_club, union_room). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (inventário): `facility`, já iniciei; se preferir outra ordem, avisa.
