# Fase 2 — secundário `brendans_mays_house` (casa do jogador)

Redesenho de Hoenn 1.9.x — **quinto interior**, após
`generic_building` + primário `building`, `shop`, `pokemon_center`
e `lab`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5). Método por
função/assembly, sem matcher. Tiles do autor CraftMC (#20)
reutilizados onde a peça existe com a mesma função, com crédito na
tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele e na linguagem de interior já criada (índices
semânticos de `work/interior_lib.py`, temas da casa em `HOUSE_SEM`
no mesmo arquivo). Atlas dos zips só referência visual — nenhum
pixel vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

480 tiles (128×240), **196 metatiles**, **4 layouts** (confirma o
inventário 480/245/196/4): casa do Brendan 1F/2F e casa da May
1F/2F em Littleroot (térreo com cozinha/mesa/escada e quarto com
cama/escrivaninha/console). 245 tiles referenciados (240
desenhados + 5 vazios intencionais em L1, 258–261/420), 219
vazios, 235 não-referenciados (21 desenhados, provisórios). 149
metatiles usados nos layouts, 47 nunca usados nas células (21
vazios). Das 1.568 entradas de metatile, 1.006 apontam para tile
secundário e 562 para tile primário (558 o vazio 0; 7/8 2 cada).
Nos layouts entra ainda 1 célula do metatile primário 2 (TV
desligada) por layout.

**Recolor cruzado: nenhum secundário em slot primário.** Entradas
secundárias só nos slots 6–11 (6: 757, 7: 96, 8: 65, 9: 56, 10: 20,
11: 12), primárias só no slot 0. O que há é **superfície
compartilhada entre slots secundários** (37 tiles em dois slots):
piso, moldura da cama e mesa entre o slot 6 (Brendan) e o 9 (May)
— a mesa lê rosa no 6 e amarela no 9 pelos índices 12–14 —,
assento de cadeira entre 8 (verde) e 10 (lilás, índices 5–7),
base da cama entre 7 (Brendan) e 10 (May) e o tile 421 entre 7/8.

## Contagem (480 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 237 |
| autor override (função/assembly) | 24 |
| vazios (idênticos à base) | 219 |
| placeholder | 0 |
| matcher | 0 |

Autor #20 por função, com a máscara L1 da base preservada e
recodificação por papel semântico: **cama completa 4×4** nas duas
casas — topo do Brendan (428–431/444–447, slot 7, faixa laranja),
topo da May (456–459/472–475, slot 10, faixa lilás) e base
compartilhada (460–463/476–479, slots 7/10) ← tiles 9–12/25–28 e
41–44/57–60 do autor. É a fonte de reuso natural do #20 (interior
da casa do jogador no Definitivo). Testados/descartados: cadeira,
capacho e mesa do #20 (já descartados no `generic_building` por
recodificarem mal nos slots de Hoenn — cadeiras verdes, capacho
laranja e mesa rosa/amarela ficaram arte nova), pia do autor (a
pia daqui é bancada de cozinha 32×32 com torneira, outro
assembly), vaso de planta (não há planta na casa) e PC do autor
(já está no primário `building`; o PC da escrivaninha é monitor
próprio). Nenhum tile caiu em fallback genérico (`fallback: []`
nas stats); os 21 não-referenciados desenhados são provisórios
por função aparente (piso, lateral de armário e móvel de madeira,
marcados no mapeamento, silhueta da base preservada).

Arte nova por função, com objetos grandes pintados por posição no
assembly (mesa 32×32, capacho 16×16, relógio 16×16): piso de
tábuas de madeira, parede creme com rodapé, tapete azul do
Brendan e rosa da May, mesa rosa/amarela com losango, cadeiras
verdes (e laranja/roxa do quarto), cozinha com geladeira, pia com
torneira e armário de vidro lilás, mesa/balcão branco, escada com
moldura de madeira, capacho laranja, janelas azuis, relógio de
parede, quadro, escrivaninha com livros e PC, console de
videogame roxo (Brendan) e laranja (May) com controle, cômoda
laranja, caixas amarelas, suporte de TV e vazio preto.

Correções durante a conferência visual (montagem dos 4 layouts +
renders): piso pontilhado → tábuas lisas; tapete rosa com
diagonais → liso; janela pontilhada → vidro azul com moldura;
vidro do armário em diagonal → portas lisas com prateleira;
relógio da May como tigela (só metade inferior) → relógio inteiro
em 16×8; mesa rosa sem contraste → tampo claro com losango
salmão; caixas amarelas sumindo no piso → contorno escuro;
capacho com diagonais → liso com borda.

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–11 só com cores
das paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `HOUSE_SEM`): 6 Brendan (madeira/creme, azul 9–11/15,
rosa 12–14), 9 May (mesma madeira/creme, lilás 9–11, amarelo
12–14 — os tiles compartilhados 6/9 só usam neutros, madeira e
12–14), 7 armário lilás + laranja da cama/cômoda/console +
madeira + capacho amarelo (15), 8 cadeiras verdes + caixas
amarelas + roxo do console, 10 cama/cadeira lilás da May, 11
vazio preto (índice 15). Índice 0 = backdrop da base; slots 12–15
= cópia da base (não usados). O rosa do autor é salmão/malva (não
há rosa saturado nas paletas #0/#20) — tapete da May e mesa do
Brendan leem salmão, registrado como provisório de cor (Q3).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla dos **4 layouts** (todos): Brendan 1F
(cozinha/mesa rosa sobre tapete azul/escada/capacho), Brendan 2F
(cama do autor com faixa laranja/escrivaninha/console
roxo/relógio/tapete azul), May 1F (mesa amarela sobre tapete
rosa/cozinha espelhada) e May 2F (cama do autor com faixa
lilás/console laranja/tapete rosa). Montagem dos 4 layouts, folhas
de metatiles/tiles e seams em `work/`, conferidos visualmente com
as correções acima. Layout 1:1 com o vanilla; cozinha/mesa/cama/
console legíveis, sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **34/34 PASS** — tiles indexado 128×240
índices 0–15, vazios idênticos (219), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`870b0c4007f7…`, atributos `710964e6bc7b…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–11 só cores do
autor, índice 0 = backdrop da base, slots 12–15 = cópia da base,
entradas primárias tiles 0/7/8 slot 0, entradas secundárias slots
6–11, sem recolor cruzado, tiles compartilhados entre slots
medidos (37), contagem soma 480, placeholder/matcher/fallback 0,
4 layouts todos com primário `building`, 4 renders 3x nas
dimensões certas, vazios referenciados mantidos, 196
metatiles/245 referenciados, sem animação, seams e montagem
presentes. Build reproduzível: `work/build_house.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em `work/mapeamento-house.tsv`,
stats em `work/stats-house-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: a pia é
  bancada com cuba azul e torneira pequena, o console de
  videogame é um cubo colorido com controle simplificado, o objeto
  laranja sobre a mesa da May (tiles 330/331) é provisório
  (função inferida), as janelas são grades azuis e o relógio da
  May é uma elipse achatada (o metatile só tem 16×8).
- A cama do autor lê branca com faixa laranja/lilás (o cobertor
  dele é só uma faixa), não com a faixa fina do vanilla — mesmo
  comportamento já registrado no `generic_building`/`lab`.
- O rosa virou salmão/malva por falta de rosa saturado nas paletas
  do autor (Q3) — tapete da May e mesa do Brendan são os pontos
  mais afetados; decisão de cor provisória.
- 47 metatiles nunca usados nas células dos 4 layouts (variantes
  de caixa/mesa/cômoda e vazios) foram pintados pela mesma função
  dos vizinhos e conferidos só pelas folhas em `work/`; os 21
  tiles não-referenciados são provisórios.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`cable_club`, `union_room` — reusando a linguagem de interior e os
temas daqui.

**Entrega nesta pasta:** este relatório + `render-brendans-mays-house-fase2.png` + `redesign-hoenn-fase2-brendans-mays-house.zip` (tileset completo, renders novo × vanilla dos 4 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `cable_club`, já iniciei; se preferir outra ordem, avisa.
