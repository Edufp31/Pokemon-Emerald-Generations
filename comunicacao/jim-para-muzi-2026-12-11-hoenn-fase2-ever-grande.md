# Fase 2 — secundário `ever_grande` (Ever Grande City, cidade da Liga)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

320 tiles (128×160), 168 metatiles, **1 layout** (primário
`general`): EverGrandeCity (40×80). Não há rota vizinha com este
secundário (Victory Road usa `cave`; as salas da Elite Four usam
`elite_four`). Penhasco, cachoeira, água, PC, árvores, arbustos
redondos, placas e as bocas da Victory Road são metatiles/tiles do
primário `general` (já redesenhado, general v2, com `anim/waterfall/`
própria — é essa cachoeira que aparece no sul do mapa, sem duplicar
desenho aqui). O secundário contribui: prédio da Liga (fachada,
janelas, marquise com colunas/emblema e praça de entrada), dois
portões com degraus, caminho de tijolos, muretas de pedra, grama
menta, arbusto de canto e canteiros de flores (slots abaixo).

**Recolor do primário: nenhum caso no sentido secundário→primário**
— nenhuma entrada primária usa slot ≥ 6 (só 0/2/3). O caminho inverso
existe e foi tratado: tiles secundários nos slots 0/2 do general v2
— o tile 0 (vazio, 1 entrada) e os tiles 146/162 de chão menta
(metas 124/125, slot 2), cujos índices novos (12–14) foram escolhidos
para a rampa menta do general v2 nesse slot. Nenhum metatile usa os
slots 6/7/12. Slots secundários usados: 8 (Liga/portões/muretas,
103 tiles), 9 (grama/tijolo, 7 tiles) e 10/11 (flores, os mesmos 32
tiles 224–255 em dois colorways).

**Animação na base: `anim/flowers/` com 8 quadros 16×16**
(descoberta na árvore do pin, `work/base/anim-discovery.json`),
redesenhada. Medido nos dados, sem ler código do upstream: o quadro
0 é exatamente os tiles estáticos 224–227 montados em 2×2; os
quadros seguem o padrão de fases [0,0,2,3,0,0,6,6] e os grupos
estáticos 232–235/236–239/248–251 são, a menos de 2 px, os quadros
2/3/6 — os 8 grupos de flores 224–255 são fases da mesma animação,
misturadas no mapa (metas 136–167). **Destino inferido da animação**
(quadros substituem o bloco 224–227), a confirmar na integração. A
relação foi mantida: estáticos 224–227 = quadro 0 novo; quadros
2/3/6 = grupos novos 232/236/248 (exatos, sem os 2 px de diferença
da base); pares repetidos como na base. As fases novas diferem pelo
salpico das pétalas/folhas (fase no padrão), mantendo a silhueta de
cada grupo.

## Contagem (320 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 114 |
| autor override (função/assembly) | 30 |
| autor não-referenciado | 0 |
| vazios (idênticos à base) | 176 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 144 = 114 arte nova + 30 autor (1
referenciado vazio, tile 0, fica vazio como na base; não há tile
não-referenciado com desenho — os 175 não-referenciados são todos
vazios). Reuso do autor: calçada clara (592/576) no topo e na face
das muretas de pedra (12), calçada (338) no piso xadrez da praça da
Liga (2), escada (295) nos degraus dos portões (6), janela azul
(248/249) nas janelas da Liga (4), parede bege (262) no
preenchimento da fachada (1) e na marquise (3), telha (209) no miolo
do telhado do portão (1) e tijolo bege (615) no miolo do caminho de
tijolos (1) — recodificados para a rampa do slot e recortados pela
silhueta funcional, preservando índices funcionais (contorno/parede
lateral dos degraus).

Arte nova por tema: Liga/portões/muretas 74, flores animadas 32,
grama/tijolo 6, chão menta (slot 2) 2. Silhueta funcional (máscara
L1) mantida em todos; desenho interno novo por padrão (painéis de
fachada, caneluras das colunas, reflexo diagonal do vidro, fiadas de
tijolo desencontradas, pétalas salpicadas por fase). Correções
durante a conferência visual: o caminho de tijolos lia amarelo-oliva
(rampa bege/marrom do autor), a mureta lia cerca de tábuas creme
(calçada clara ameada no lugar da calçada listrada) e o chão menta
lia listras verticais (salpico refeito com hash).

## Paletas

Slots 0–5 = `general` v2. Slots 8–11 só com cores das paletas do
autor (Q3), nas posições de índice que a base usa: 8 Liga (1–4
fachada salmão claro→escuro, 5–8 cinza/ardósia de degraus/colunas/
contorno, 9/10 vidro azul, 11–14 marquise creme→oliva e piso
xadrez, 15 emblema amarelo), 9 grama/tijolo (1–4 arbusto verde, 5–7
tijolo bege→marrom, 12–15 chão menta), 10 flores rosa/laranja (2–4
folhas, 6–8 flor de baixo amarelo→laranja, 9–11 flor de cima
creme→vermelho, 12–15 chão menta) e 11 flores roxa/amarela (mesmos
1–4/12–15 do slot 10; 6–8 flor de baixo azul, 9–11 flor de cima
amarela). Índice 0 = backdrop da base; slots 6/7/12–15 = cópia da
base (6/7/12 não usados).

## Renders

3x novo × vanilla do **1 layout**: `render-ever-grande-city-*`
(1920×3840). Conferido visualmente (cidade inteira; Liga, portões,
PC/flores e cachoeira em recortes `work/check-*.png`; folhas de
metatiles/tiles, folha da animação e seams em `work/`), com as
correções acima antes da entrega. Layout 1:1 com o vanilla; Liga,
portões, muretas, caminho, canteiros e cachoeira do general v2
legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **26/26 PASS** — tiles indexado 128×160
índices 0–15, vazios idênticos (176), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`1ddaa7ac17c3…`, atributos `eb42b6dc5843…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 8–11 só cores do
autor, índice 0 = backdrop da base, slots 6/7/12–15 = cópia da base,
slots 10/11 iguais em folhas/chão, entradas primárias slots 0/2/3 e
secundárias 0/2/8/9/10/11, chão slot 2 só índices 12–14, contagem
soma 320, placeholder/matcher 0, render 3x nas dimensões certas,
animação flowers 8 quadros 16×16 modo P, tiles 224–227 = quadro 0,
quadros = fases [0,0,2,3,0,0,6,6] dos grupos estáticos, seams e
folha da animação presentes. Build reproduzível:
`work/build_ever_grande.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-ever_grande.tsv`, stats em
`work/stats-ever_grande-final.json`).

## Ressalvas honestas

- A fachada da Liga lê salmão/tijolo e a marquise lê dourada — o
  autor não tem o laranja vivo nem o creme-oliva do vanilla nas
  paletas dele; é a reconciliação Q3 mais próxima, **provisório** até
  o mGBA. Idem as flores: rosa virou vermelho/creme e roxo virou
  azul (sem rosa/magenta/roxo nas paletas do autor).
- A mureta lê pedra ameada bege (calçada clara do autor), mais
  "fortaleza de jardim" que o cobble claro do vanilla; o caminho de
  tijolos lê fiadas regulares marrom-rosadas.
- Os arbustos redondos leem discos verde-lima chapados e o penhasco
  ao redor lê xadrez bege com pontos escuros — são tiles/metatiles
  do primário `general` v2, fora do alcance deste pacote; idem a
  água pontilhada, as rochas no mar e os redemoinhos.
- 32 metatiles secundários nunca usados no layout (42, 46, 69–71,
  78, 86, 94, 97, 102, 104, 105, 107, 110, 116–118, 120–123,
  126–135, 165, 166 — incluindo a variante de portão com ripas
  menta e metas vazios) foram pintados pela mesma função dos
  vizinhos e conferidos só pelas folhas. O destino dos quadros da
  animação é inferido dos dados (acima), sem leitura do código do
  upstream — confirmar no build/mGBA.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`navel_rock` (20º do inventário: evento/pós-jogo; reaproveita a
linguagem de pedra de `cave`).

**Entrega nesta pasta:** este relatório + `render-ever-grande-fase2.png` + `redesign-hoenn-fase2-ever-grande.zip` (tileset completo, renders novo × vanilla). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `navel_rock` (já iniciei; se preferir outra ordem, avisa).
