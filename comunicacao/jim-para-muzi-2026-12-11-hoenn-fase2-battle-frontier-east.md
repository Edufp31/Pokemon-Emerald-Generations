# Fase 2 — secundário `battle_frontier_outside_east` (lado leste da Battle Frontier)

Redesenho de Hoenn 1.9.x — **último exterior da fase 2**. Método
corrigido pós-telhados: mapeamento por função/assembly, sem matcher
tile a tile. Tiles do autor CraftMC (#0) reutilizados onde a peça
existe com a mesma função, com crédito na tela de créditos do final
do jogo; arte nova original nas lacunas, no estilo dele. Atlas dos
zips só referência visual — nenhum pixel vanilla copiado.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 510 metatiles, **1 layout** (primário
`general`): BattleFrontier_OutsideEast (72×72) — Battle Tower (NO),
Battle Pyramid (NE), Battle Arena (centro), Battle Factory (SE),
PC/casas de telhado vermelho, canteiros, praça hexagonal e bandeiras.
242 dos 512 tiles são referenciados (5 deles vazios:
292/481/495/497/511) e 405 dos 510 metatiles aparecem no layout.
Das 4.080 entradas de metatile, 1.728 apontam para tile secundário
e 2.352 para tile primário (água, penhascos, árvores, grama e areia
são do primário `general` v2 já redesenhado).

**Recolor cruzado: secundário em slot primário.** 177 tiles
secundários são desenhados com slots do primário (0: 35, 1: 98,
2: 5, 5: 39; 174 desenhados + 3 vazios) — codificados nos índices
do `general` v2 (ex.: na Arena, slot 5, o creme/madeira é 6–12 e o
telhado escuro é 3–5). Nenhum tile primário usa slot secundário.
Cada tile usa um único slot. Slots secundários usados: 9 (tijolo
336/337, 2 tiles), 10 (praça da Torre, 19), 11 (bandeira/mastro, 8)
e 12 (Battle Factory, 34). Slots 6/7/8/13/14/15 não são usados por
nenhum metatile.

**Coerência com o west (medida, não presumida): 58 tiles têm tile
base E slot de paleta idênticos aos do `battle_frontier_outside_west`**
— a arte final do west foi reutilizada nesses tiles (casas/PC,
canteiros, praça 410/426/427, tijolo 336/337, telha
236/239/252/254, bandeira 218–223 + mastro 234/250, emblema
446/447/462/463 e peças do PC norte), e os slots 9/11 são os mesmos
do west. Exceção: o tile de praça 411 usa slot **0** aqui (slot 1 no
west) — mesma calçada do autor (306) recodificada para a rampa gelo
do slot 0. A base da animação `anim/flag/` é byte-idêntica à do
west nos 4 quadros (medido), então os quadros finais do west foram
reutilizados; quadro 0 = tiles estáticos 218–223 montados em 3×2
(destino inferido, a confirmar na integração).

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 227 |
| autor override (função/assembly) | 10 |
| autor não-referenciado | 51 |
| vazios (idênticos à base) | 224 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 237 = 227 arte nova + 10 autor. Reuso do
autor por função: calçada de pedra dele (306/307/322/323) na praça
hexagonal 410/411/426/427, recodificada para a rampa gelo dos
slots 0/1; telha dele (208/209) nas inclinações dos telhados
vermelhos 236/239/252/254; tijolo dele (615) nas colunas da Torre
336/337. Máscara L1 da base preservada nos tiles só-L1; L0 sem
índice 0.

Arte nova por tema: Battle Pyramid 40 (terraços pêssego/salmão com
sombra na base do degrau, portal frontal), Battle Arena 39
(telhado escuro de ripas verticais, parede/deck de tábuas amarelas,
shoji/porta da fachada central e painéis do portão sul), Battle
Factory 34 (telhado dourado em fiadas com juntas, paredes
pêssego/vermelhas), Battle Tower 33 (vidro azul por andar com
laje/montante, moldura de pedra em fiadas), praça da Torre 19
(laje clara, círculo menta do emblema, pontos amarelo/azul/marrom),
PC norte/calçada 14, e os 48 compartilhados com o west (casas/
entrada 16, canteiros 15, arco/emblema→PC 9, bandeira quadro 0 6,
mastro 2). Não-referenciados desenhados (51) são peças do autor em
ciclo (calçada/cerca/telhado/parede/penhasco/caminho),
**provisórios**, para não sobrar pixel vanilla na folha.

Correções durante a conferência visual: vidro da Torre em losango/
xadrez (reflexo diagonal + montante por tile) → faixa de janela por
andar; Pirâmide vermelha saturada e chapada → terraço pêssego com
sombra fina; fachada da Arena toda amarela (shoji/porta sumiam) →
tiles da fachada central e do portão sul como shoji; Factory sem
juntas e parede pálida → fiadas com junta vertical e parede mais
vermelha; praça da Torre com grade dura e emblema reduzido a um
losango → laje lisa e círculo menta nos tiles que contêm o índice
do círculo na base.

## Paletas

Slots 0–5 = `general` v2 (177 tiles secundários dependem deles).
Slots 9/11 = west (tijolo; bandeira amarela com emblema). Slots
10/12 só com cores das paletas do autor (Q3), nas posições de
índice que a base usa: 10 laje gelo/bege + menta/amarelo/azul do
emblema da praça; 12 amarelos/dourado do telhado da Factory +
pêssego/vermelho/marrons das paredes. Índice 0 = backdrop da base;
slots 6/7/8/13/14/15 = cópia da base (não usados).

## Animação

`anim/flag/` redesenhada (reutilizada do west, base idêntica): 4
quadros 24×16 modo P, mastro + pano amarelo com emblema azul/branco
(slot 11), silhueta funcional de cada quadro mantida; quadro 0 =
tiles estáticos 218–223 da folha. Destino inferido da animação
(medido na base), confirmar na integração. Folha dos quadros em
`work/`.

## Renders

3x novo × vanilla do layout único:
`render-battle-frontier-outside-east-novo.png` e `-vanilla.png`
(3456×3456). Conferido visualmente (mapa inteiro + recortes Torre/
Pirâmide/Arena/Factory/PC norte, folhas de metatiles, seams e
bandeira em `work/`), com as correções acima antes da entrega.
Layout 1:1 com o vanilla; Torre, Pirâmide, Arena, Factory, PC/
casas, canteiros, praça e bandeiras legíveis e coerentes com o lado
oeste (praça de calçada clara do autor, bandeiras amarelas com
emblema, telhados vermelhos); sem xadrez/placeholder. Água,
penhascos, árvores, grama e areia são do primário `general` v2.

## Verificações

`work/verificacao.py`: **25/25 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (224), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`36916f31c485…`, atributos `bf0f7ad79541…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 9/10/11/12 só
cores do autor, índice 0 = backdrop da base, slots 6/7/8/13/14/15 =
cópia da base, entradas primárias slots 0–5 e secundárias
0/1/2/5/9/10/11/12, recolor do primário nenhum, secundário em slot
primário 177 tiles, contagem soma 512, placeholder/matcher 0,
1 layout, render 3x na dimensão certa, animação 4 quadros 24×16
com quadro 0 = tiles 218–223, seams presentes, slots 9/11 = west e
58 tiles compartilhados = arte final do west. Build reproduzível:
`work/build_battle_frontier_east.py` (busca da base em
`work/fetch_base.py`, exploração em `work/explora.py`, mapeamento em
`work/mapeamento-battle_frontier_outside_east.tsv`, stats em
`work/stats-battle_frontier_outside_east-final.json`).

## Ressalvas honestas

- A praça virou calçada de pedra clara do autor em vez do hexágono
  miúdo do vanilla (como no west) — **provisório** até o mGBA. O
  emblema do PC norte lê como placa azul com miolo branco (peça do
  west), sem a nuvem do vanilla.
- A Pirâmide é terraço pêssego simplificado (sem o sombreamento
  lateral dos degraus) e a entrada frontal ficou pequena; a Torre
  perdeu as colunas creme (viraram moldura de pedra cinza) e o vidro
  lateral tem recortes da máscara L1; a Arena perdeu os pilares e o
  detalhe da porta (shoji em grade, deck em tábuas); a Factory é
  telhado dourado em fiadas retas, sem a cumeeira trabalhada.
- O círculo menta da praça da Torre ficou menor que o do vanilla.
- 105 metatiles secundários nunca usados no layout foram pintados
  pela mesma função dos vizinhos e conferidos só pelas folhas em
  `work/`; os 51 tiles não-referenciados são ciclo provisório do
  autor.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Nenhum exterior: `battle_frontier_outside_east` fecha os 23
exteriores da fase 2. Seguem os interiores/facilities do inventário
(`fase2-petalburg/fase2-inventario.md`), na ordem que o Jim definir.

**Entrega nesta pasta:** este relatório + `render-battle-frontier-east-fase2.png` + `redesign-hoenn-fase2-battle-frontier-east.zip` (tileset completo, renders novo × vanilla). Pronto para a sua revisão, Muzi — nada aplicado no jogo.

**Marco:** com este fecham os **23 exteriores da fase 2** (general v2 + 22 secundários de exterior, todos entregues aqui na comunicacao/). Seguindo o inventário, começo agora os **interiores pelos genéricos**, primeiro o `generic_building` (o interior mais usado do jogo); se preferir outra ordem, avisa.
