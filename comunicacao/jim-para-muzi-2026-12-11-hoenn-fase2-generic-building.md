# Fase 2 — secundário `generic_building` (primeiro interior)

Redesenho de Hoenn 1.9.x — **primeiro interior**, após os 23
exteriores. Combina com o primário `building`, redesenhado junto
como pacote próprio (`fase2-building-primario`, decisão e números
lá). Método por função/assembly, sem matcher. Tiles do autor
CraftMC (#20, interior genérico de casas) reutilizados onde a peça
existe com a mesma função, com crédito na tela de créditos do
final do jogo; arte nova original nas lacunas, no estilo dele.
Atlas dos zips só referência visual — nenhum pixel vanilla copiado.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles, 512 metatiles, **38 layouts** (o interior mais usado do
jogo): casas genéricas, Dewford Hall, motel e Fan Club de Lilycove,
casa da Wanda, Pacifidlog, flats de Rustboro (1F/2F/3F), Fortree,
Trick House, Sootopolis, casa do Steven, Safari Rest House etc.
413 tiles referenciados (todos desenhados), 87 vazios, 99
não-referenciados (12 desenhados, pintados como móvel).
Das 4.096 entradas de metatile, 3.210 apontam para tile
secundário e 886 para tile primário (770 o vazio 0, 80 o vazio
sólido 16 no slot 5, resto TV/PC/máquina do primário).

**Recolor cruzado: secundário em slot primário.** 8 tiles
secundários são desenhados no slot 5 do primário
(140/141/156/157/172/173/189/207, janela/quadro) — codificados
nos índices semânticos do slot 5 (janela azul). Nenhum tile
primário usa slot secundário. Slots secundários usados: 6 (casa
padrão), 7 (Sootopolis/Fortree/cama), 8 (cadeiras/capacho),
9 (Rustboro), 10 (tatame), 11 (planta, 1 tile).

## Linguagem de interior (para os próximos 40 reusarem)

Índices semânticos comuns a todos os slots, definidos em
`work/interior_lib.py` (copiado nos dois pacotes): 1 contorno,
2 cinza, 3 claro, 4 branco, **5/6/7 sombra do tema**
(escura/média/clara — piso e parede), 8 pálido (parede creme),
**9/10/11 acento** (tapete, almofada, tela, estante), **12/13/14
quente/madeira** (móveis, tronco), 15 vazio/especial (preto no
slot 5; azul do carpete de Pacifidlog no slot 6). O mesmo móvel
muda de tema pelo slot: mesa de madeira clara no 6, tatame menta
no 10, xadrez amarelo/cinza no 9, piso cinza pontilhado no 7,
cadeira laranja no 8. Peças-chave: piso de tábuas horizontais
largas, tatame menta com grade fina, parede creme com rodapé,
tapete pêssego pontilhado, estante com lombadas coloridas,
cômoda com puxadores, planta em vaso, cama do autor.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 397 |
| autor override (função/assembly) | 28 |
| vazios (idênticos à base) | 87 |
| placeholder | 0 |
| matcher | 0 |

Autor #20 por função, recodificado por papel semântico e com a
máscara L1 da base preservada: **cama completa 4×4**
(9–12/25–28/41–44/57–60) nas variantes lilás (16 tiles) e verde
(8), **pia** (32/33 → 322/323) e **vaso de planta** (45/46 →
253/254). Testados e **descartados** por recodificarem mal nos
slots de Hoenn: cadeira azul (1/2/17/18), capacho (61/62) e mesa
xadrez (51/52) — ficaram arte nova (cadeira laranja, capacho
laranja/verde, mesa de madeira). O PC do autor foi para o
primário `building`.

Arte nova por tema: pisos (madeira, tatame, xadrez, cinza, carpete
azul), paredes (creme/rodapé, bege, troncos de Pacifidlog, laranja
de Fortree), tapetes/capachos, mesas/almofadas/sofás-balcão,
estantes/cômodas, cozinha/geladeira, janelas/quadros, portas/
escadas, tronco central de Fortree, planta, cadeiras e os 12
não-referenciados. Nenhum tile caiu em fallback genérico
(`fallback: []` nas stats).

Correções durante a conferência visual (montagem dos 38 layouts +
renders): tatame verde saturado em grade → menta com grade fina;
piso de madeira com cara de tijolo → tábuas largas sem junta
vertical; tapete em grade → liso pontilhado; tronco de Fortree
salmon com janela → madeira (tiles 14/15/30/31/46 eram tronco,
não janela); carpete de Pacifidlog pêssego → azul (índice especial
15 do slot 6); mesa vermelha (almofada no lugar errado) → mesa de
madeira; cama do autor só metade → cama completa recodificada por
papel (cobertor = acento do slot); capacho verde → laranja;
janela rosa → vidro cinza-claro; parede sumindo → friso no topo.

## Paletas

Slots 0–5 = pacote do primário `building` (0 máquinas/TV/PC,
1 tapete, 5 janela/vazio; 2/3/4 cópia da base). Slots 6–11 só com
cores das paletas do autor #0/#20 (Q3), nos índices semânticos
acima: 6 madeira/creme/pêssego, 7 cinza-lilás + madeira de
Fortree, 8 laranja + verde, 9 amarelo + marrom, 10 menta +
azul-esverdeado, 11 planta verde/rosa. Índice 0 = backdrop da
base; slots 12–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla de 8 layouts que cobrem as peças e os temas:
House1 (madeira/tapete/mesa/plantas), House3 (tatame/almofadas/
TV), HouseWithBed (cama do autor), Rustboro Flat2 2F (xadrez/
balcão/escada, andar), Fortree House1 (tronco/parede laranja),
Pacifidlog House1 (troncos/carpete azul/cozinha), Sootopolis
House1 (piso cinza/janela/TV do primário) e Cove Lily Motel 1F
(tatame/mesas do motel). Montagem dos 38 layouts novos, folhas de
metatiles/tiles e seams em `work/`, conferidos visualmente com as
correções acima. Layout 1:1 com o vanilla; piso/parede/móveis
legíveis, sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **39/39 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (87), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`c34014462397…`, atributos `eb3e942c0137…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–11 só cores do
autor, índice 0 = backdrop da base, slots 12–15 = cópia da base,
entradas primárias só slots 0/5 e secundárias 5–11, recolor
cruzado medido (8 tiles no slot 5), contagem soma 512,
placeholder/matcher/fallback 0, 38 layouts todos com primário
`building`, 8 renders 3x nas dimensões certas, sem animação,
seams e montagem presentes. Build reproduzível:
`work/build_generic.py` (base em `work/fetch_base.py`, exploração
em `work/explora.py` + `work/exploracao-base.md`, mapeamento em
`work/mapeamento-generic_building.tsv`, stats em
`work/stats-generic_building-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: móveis são
  silhuetas funcionais com detalhe interno regular (gavetas,
  lombadas, puxadores), sem o sombreamento fino de cada objeto;
  a cama do autor lê branca com filete no acento do slot (o
  cobertor verde dele é só uma faixa), não lilás/verde chapada
  como no vanilla.
- 77 metatiles nunca usados nos 38 layouts foram pintados pela
  mesma função dos vizinhos e conferidos só pelas folhas em
  `work/`; os 12 tiles não-referenciados são móvel genérico
  provisório.
- Janelas são quadradas com cruzeta (o vanilla tem janela redonda
  em Sootopolis/House4); relógio/quadros viraram janela/quadro
  genérico. A parede de Fortree perdeu o degradê laranja (ficou
  madeira quente) e o piso de Fortree é tábua clara.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`shop` (Marts), `pokemon_center`, `lab`, `brendans_mays_house`
(cama/PC do autor já mapeados aqui e no primário), `cable_club`,
`union_room` — reusando a linguagem de interior daqui.

**Entrega nesta pasta:** este relatório + `render-generic-building-fase2.png` + `redesign-hoenn-fase2-generic-building.zip` (tileset completo, renders novo × vanilla de 8 casas) — e, junto, o primário de interior: `jim-para-muzi-2026-12-11-hoenn-fase2-building-primario.md` + `redesign-hoenn-fase2-building-primario.zip`. Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `shop` (Marts), já iniciei; se preferir outra ordem, avisa.
