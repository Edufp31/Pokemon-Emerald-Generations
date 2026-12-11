# Fase 2 — secundário `lab` (Birch / Lanette / Weather Institute)

Redesenho de Hoenn 1.9.x — **quarto interior**, após
`generic_building` + primário `building`, `shop` e
`pokemon_center`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5). Método por
função/assembly, sem matcher. Tiles do autor CraftMC (#20)
reutilizados onde a peça existe com a mesma função, com crédito na
tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele e na linguagem de interior já criada (índices
semânticos de `work/interior_lib.py`, temas do lab em `LAB_SEM` no
mesmo arquivo). Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **158 metatiles**, **5 layouts** (confirma o
inventário 512/206/158/5): laboratório do Prof. Birch (com e sem a
mesa branca), casa da Lanette e Weather Institute 1F/2F. 206 tiles
referenciados (205 desenhados + 1 vazio intencional em L1, 425),
299 vazios, 306 não-referenciados (8 desenhados, provisórios). 135
metatiles usados nos layouts, 23 nunca usados nas células (o 1 é a
borda preta; 0/150/151 vazios). Das 1.264 entradas de metatile,
1.029 apontam para tile secundário e 235 para tile primário (229 o
vazio 0; 5/6/7/8 e 53/54 1 cada). Nos layouts entra ainda 1 célula
do metatile primário 4 (PC desligado) no Weather 1F. O `map.bin`
do Birch com mesa tem 2 bytes zero extras no fim (truncados na
leitura dos renders).

**Recolor cruzado: nenhum secundário em slot primário.** Entradas
secundárias só nos slots 6–11 (6: 380, 7: 184, 8: 168, 9: 71,
10: 222, 11: 4), primárias no slot 0 (232) e 3 entradas do tile 0
vazio no slot 10. O que há é **superfície compartilhada entre dois
slots secundários**: 12 tiles de piso/parede (1, 17, 33, 49–52,
65–69) são desenhados no slot 6 (bege, Birch/Lanette) e no slot 10
(cinza, Weather Institute) — pintados só com índices semânticos de
superfície (5/6/7/8), que leem nos dois temas.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 195 |
| autor override (função/assembly) | 18 |
| vazios (idênticos à base) | 299 |
| placeholder | 0 |
| matcher | 0 |

Autor #20 por função, com a máscara L1 da base preservada:
**cama completa 4×4** (9–12/25–28/41–44/57–60 →
263–266/279–282/295–298/311–314, recodificada por papel semântico;
é a cama do Weather Institute, metas 108/109/116/117) e **vaso de
planta** (45/46 → 413/414, recodificado por cor mais próxima a
partir da paleta 0 do autor no slot 8). Testados/descartados:
cadeira e mesa do #20 (já descartadas no `generic_building` por
recodificarem mal nos slots de Hoenn — as cadeiras verde/azul e as
mesas amarelas ficaram arte nova) e o PC do autor (já está no
primário `building`; o PC de mesa do lab é outro assembly, com
torre e monitor próprios). Nenhum tile caiu em fallback genérico
(`fallback: []` nas stats); os 8 não-referenciados desenhados são
provisórios por função aparente (degrau de escada e armário,
marcados no mapeamento, silhueta da base preservada).

Arte nova por função, com objetos grandes pintados por posição no
assembly (máquina de cúpula 32×32, livros 16×16, monitor/cadeiras
16×16): piso em grade bege/cinza em dois tons, parede creme/cinza
com cornija e rodapé, capacho vermelho, papéis na parede, mesas
amarelas com livros vermelho/azul, PC de mesa com tela azul,
monitor de costas, aparelho redondo e máquina de Pokébola sobre a
mesa, estante com lombadas coloridas e gavetas cinza, caixas
amarelas, planta em vaso, cadeiras verde e azul, mesa branca,
armários cinza, pilares brancos do Weather Institute, escada,
porta escura e vazio preto.

Correções durante a conferência visual (montagem dos 5 layouts +
renders): piso pontilhado branco denso → grade lisa em dois tons;
livros/PC/monitor/cadeiras em grade de tile (cruzeta) → pintados
por posição no assembly; tampo da mesa xadrez denso → amarelo com
pontos esparsos; mesa branca em grade → tampo liso; base da
estante como caixa amarela → gaveta cinza (tiles 400–403); vaso do
autor recodificado da paleta 0 dele (não da 8).

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–11 só com cores
das paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `LAB_SEM`): 6 bege + capacho vermelho, 7 mesa amarela +
livros/cama laranja + cadeira azul (índice 15), 8 verde da planta/
cadeira + caixas amarelas + máquina vermelha + livro azul (15),
9 pilares/escada cinza-azulados + porta escura (15), 10 cinza do
Weather (mesmos papéis do 6), 11 vazio preto (índice 15). Índice 0
= backdrop da base; slots 12–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla dos **5 layouts** (todos): Birch (estantes/
máquina de cúpula/mesas/PC), Birch com mesa (mesa branca central),
Lanette (estantes/caixas/mesas), Weather 1F (pilares/cama do
autor/mesas com monitor) e Weather 2F (fileira de estantes/porta).
Montagem dos 5 layouts, folhas de metatiles/tiles e seams em
`work/`, conferidos visualmente com as correções acima. Layout 1:1
com o vanilla; mesas/estante/máquina/pilares legíveis, sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **36/36 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (299), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`7adcba2176ff…`, atributos `f161a8b56219…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–11 só cores do
autor, índice 0 = backdrop da base, slots 12–15 = cópia da base,
entradas primárias tiles 0/5/6/7/8/53/54 slots 0/10, entradas
secundárias slots 6–11, sem recolor cruzado, tiles compartilhados
6/10 medidos (12), contagem soma 512, placeholder/matcher/fallback
0, 5 layouts todos com primário `building`, 5 renders 3x nas
dimensões certas, tile 425 vazio referenciado mantido, 158
metatiles/206 referenciados, sem animação, seams e montagem
presentes. Build reproduzível: `work/build_lab.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em `work/mapeamento-lab.tsv`,
stats em `work/stats-lab-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: a máquina de
  cúpula é um domo vermelho sobre corpo cinza listrado (sem o arco
  e os detalhes finos), a tela do PC é azul chapada, os livros são
  blocos de cor, a cadeira verde de lado lê como silhueta verde e
  a máquina de Pokébola da Lanette ficou pequena.
- A cama do autor lê branca com faixa laranja (o cobertor dele é
  só uma faixa), não laranja chapada como no vanilla — mesmo
  comportamento já registrado no `generic_building`.
- 23 metatiles nunca usados nas células dos 5 layouts foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas em `work/`; os 8 tiles não-referenciados são provisórios.
- O piso manteve a grade de 8px do lab vanilla (identidade do
  lugar), em dois tons bege/cinza; o contraste dos dois tons no
  Weather é mais forte que no vanilla.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`brendans_mays_house`, `cable_club`, `union_room` — reusando a
linguagem de interior e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-lab-fase2.png` + `redesign-hoenn-fase2-lab.zip` (tileset completo, renders novo × vanilla dos 5 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `brendans_mays_house`, já iniciei; se preferir outra ordem, avisa.
