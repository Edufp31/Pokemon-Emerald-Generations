# Fase 2 — secundário `shop` (Poké Marts / Dept. Store)

Redesenho de Hoenn 1.9.x — **segundo interior**, após
`generic_building` + primário `building`. Combina com o primário
`building` redesenhado (`fase2-building-primario`, slots 0/1/5).
Método por função/assembly, sem matcher. Tiles do autor CraftMC
(#20) reutilizados onde a peça existe com a mesma função, com
crédito na tela de créditos do final do jogo; arte nova original
nas lacunas, no estilo dele e na linguagem de interior já criada
(índices semânticos de `work/interior_lib.py`, temas do shop em
`SHOP_SEM` no mesmo arquivo). Atlas dos zips só referência visual —
nenhum pixel vanilla copiado. `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin `ff218fc`),
drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

512 tiles, **289 metatiles**, **10 layouts** (confirma o inventário
512/302/289/10): Mart, Herb Shop de Lavaridge, entrada da Safari
Zone (Rota 121), entrada da Cycling Road (Rota 110) e Lilycove
Dept. Store 1F–5F + Rooftop. 302 tiles referenciados (301
desenhados + tile 165 vazio intencional em L1), 188 vazios, 210
não-referenciados (23 desenhados, provisórios). 219 metatiles
usados nos layouts, 70 nunca usados (281–287 são vazios). Das
2.312 entradas de metatile, 1.557 apontam para tile secundário e
755 para tile primário (741 o vazio 0, 10 o vazio sólido 16 no
slot 5, 5/6 e 53/54 1 cada).

**Recolor cruzado: nenhum.** Entradas secundárias só nos slots
6–11 (6: 827, 7: 258, 9: 212, 11: 146, 10: 70, 8: 44), primárias
só 0/5, nenhum tile em dois slots. Temas: 6 piso menta + parede
creme com faixa pêssego + balcão menta/vitrine, 7 prateleiras de
produtos/caixa/bancos/placas/portas do elevador, 8 capacho
laranja + planta (tema herdado do `generic_building`), 9 piso
amarelo-âmbar + floreiras, 10 escada rolante + fachada azul do
terraço, 11 piso xadrez pastel do 5F + coração/janelas.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 320 |
| autor override (função/assembly) | 4 |
| vazios (idênticos à base) | 188 |
| placeholder | 0 |
| matcher | 0 |

Autor #20 por função, recodificado por cor mais próxima no slot 8
e com a máscara L1 da base preservada: **vaso de planta**
(45/46 → 338/339 e 340/341, as duas variantes de planta em vaso).
É a única peça do #20 com a mesma função no shop (cama/PC/pia não
aparecem; cadeira/capacho/mesa já descartados no
`generic_building` por recodificarem mal). Nenhum tile caiu em
fallback genérico (`fallback: []` nas stats); os 23
não-referenciados desenhados são provisórios por função aparente
(piso/objeto/frente de balcão, marcados no mapeamento).

Arte nova por função: pisos (menta xadrez, amarelo-âmbar
pontilhado, xadrez pastel 5F, laje do terraço com losango menta),
parede creme com cornija/faixa/rodapé, balcão menta e frente de
balcão (tiles 448–501), balcão/vitrine de vidro azul, gôndolas de
produtos coloridos, caixa registradora, relógio, pôster, portas
vermelhas do elevador com placa de andar desenhada (1F–5F
legível), escada rolante, fachada do terraço com janelas, coração
do 5F (menta/pêssego com coraçãozinho amarelo, montado em 12
tiles), floreiras, topo da planta em vaso, bancos/cadeiras azuis,
banqueta xadrez e capacho laranja.

Correções durante a conferência visual (montagem dos 10 layouts +
renders): parede pêssego com faixa dupla → creme pálido com faixa
única; piso menta xadrez saturado → menta suave; piso amarelo com
diagonais → pontilhado; pôster com cruz vermelha → pôster com
linhas; placa do elevador genérica → dígitos 1F–5F; coração em
listras → coração desenhado na montagem dos tiles; vaso do autor
com halo pêssego → preenchimento cinza-claro; balcão com cara de
parede → balcão menta; floreira xadrez → folhagem pontilhada.

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–11 só com
cores das paletas do autor #0/#20 (Q3), nos índices semânticos
comuns (temas em `SHOP_SEM`): 6 menta/creme/pêssego/vidro azul,
7 cinza-azulado + azul + produtos vermelho/laranja/amarelo,
8 laranja + verde (herdado), 9 âmbar + verde, 10 azul da
fachada/escada, 11 pastel menta/pêssego/creme. Índice 0 =
backdrop da base; slots 12–15 = cópia da base (não usados).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla de 8 layouts que cobrem as peças e os temas:
Mart (piso menta/vitrine/gôndolas/relógio), Herb Shop (piso
âmbar/balcão de vidro/floreiras), Safari Entrance (balcão/bancos/
plantas/PC do primário), Cycling Road Entrance (balcão/floreiras/
capachos), Dept. Store 1F (elevador 1F/piso âmbar/banqueta),
2F (piso menta/gôndolas/balcão de vidro/janelas), 5F (xadrez
pastel/coração/placa 5F) e Rooftop (laje/gradil/floreiras/bancos/
fachada com janelas). 3F/4F são variações do 2F (mesmas peças,
placa e balcão em outra posição) — ficam na montagem dos 10
layouts em `work/`, junto com folhas de metatiles/tiles e seams,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; balcão/prateleiras/elevador legíveis, sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **41/41 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (188), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`f7a58c91b3c8…`, atributos `195c8f4e535f…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–11 só cores do
autor, índice 0 = backdrop da base, slots 12–15 = cópia da base,
entradas primárias só slots 0/5 e secundárias só 6–11, sem
recolor cruzado, contagem soma 512, placeholder/matcher/fallback
0, 10 layouts todos com primário `building`, 8 renders 3x nas
dimensões certas, tile 165 vazio mantido, 289 metatiles/302
referenciados, sem animação, seams e montagem presentes. Build
reproduzível: `work/build_shop.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-shop.tsv`, stats em
`work/stats-shop-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: gôndolas são
  prateleiras com blocos de produto coloridos, sem o sombreamento
  fino de cada item; o piso menta virou xadrez suave (o vanilla é
  octógono), o âmbar perdeu os círculos (ficou pontilhado) e o
  xadrez pastel do 5F é maior que o vanilla.
- 70 metatiles nunca usados nos 10 layouts foram pintados pela
  mesma função dos vizinhos e conferidos só pelas folhas em
  `work/`; os 23 tiles não-referenciados são provisórios.
- Bancos/cadeiras são azuis (o autor não tem roxo saturado nas
  paletas #0/#20); portas do elevador são painéis vermelhos com
  barras, sem o detalhe fino do vanilla; a banqueta xadrez do 1F
  lê como expositor pequeno (é o mesmo tile de gôndola).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`pokemon_center`, `lab`, `brendans_mays_house`, `cable_club`,
`union_room` — reusando a linguagem de interior e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-shop-fase2.png` + `redesign-hoenn-fase2-shop.zip` (tileset completo, renders novo × vanilla de Mart, Herb Shop, Safari/Cycling entrances e Dept. Store). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `pokemon_center`, já iniciei; se preferir outra ordem, avisa.
