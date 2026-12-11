# Fase 2 — secundário `fortree` (Fortree City, Rotas 119/120, Faraway Island interior)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sube para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

496 tiles (128×248), 280 metatiles, 4 layouts (todos com primário
`general`): FortreeCity 40×20, Route119 40×140, Route120 40×100 e
FarawayIsland_Interior 29×26. Troncos gigantes, penhascos grandes,
PC/Mart/ginásio, a ponte de troncos da Rota 120 e a grama alta do
primário são metatiles do `general` (já redesenhado, general v2) —
o secundário contribui: casas na árvore com plataforma amarela,
escadas e pontes de corda (slots 9/10), copas e árvores pequenas
(slot 2 do primário), grama alta própria (slot 2), chão salpicado e
sombra sob copa (slot 11), rochas e bordas de penhasco (slot 3 do
primário) e o **Weather Institute inteiro** da Rota 119 (slot 8:
cúpulas brancas, vidros curvos azuis, corpo creme). Nenhum tile do
primário é recolorido por slot secundário (entradas primárias só
nos slots 0–5) e nenhum metatile usa os slots 6/7/12. **Sem
animação na base** (descoberta na árvore do pin,
`work/base/anim-discovery.json`: `anim_blobs` vazio) — sem `anim/`
no pacote.

## Contagem (496 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 101 |
| autor override (função/assembly) | 78 |
| autor não-referenciado | 58 |
| vazios (idênticos à base) | 259 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 179 = 101 arte nova + 78 autor (2
referenciados vazios, tiles 374/390, ficam vazios como na base).
Reuso do autor: face de penhasco (Q2: 120/121/136/137/160/161/
176/177 em ciclo) nas 24 rochas do slot 3, copa/hedge (38/39/54/55)
nas copas das casas (8) e das árvores pequenas (11), tábuas de deck
(218/219/234/235) nas pontes de corda (8) e plataformas (6), parede
bege (262) nas paredes das casas (6) e do Instituto (4), grama alta
(68/69/84/85, assembly exato), chão de grama (588/589/604/605),
hedge escuro (92/93) na sombra sob copa e telha (209) no telhado do
Instituto — sempre recodificados para a rampa do slot, recortados
pela silhueta funcional e preservando índices funcionais (contorno
da corda, chão menta, sombra). Não-referenciados com desenho (58)
receberam peças do autor em ciclo (copa/penhasco/telha/tábuas/
parede/grama/pedrinhas/placa) — nenhum pixel vanilla sobra na folha.

Arte nova por tema: Weather Institute 70 (cúpulas, vidros, portas,
corpo), casa na árvore 11 (copa/parede/porta), tronco gigante 8,
árvore pequena 5, franja de lagoa 4, escada de corda 3. Silhueta
funcional (máscara L1) mantida; desenho interno novo por padrão
(escamas de copa, sulcos de casca, nervuras da cúpula, reflexo
diagonal no vidro).

## Paletas

Slots 0–5 = `general` v2 (os tiles secundários nos slots 2/3 usam a
semântica dele: slot 2 verdes 1–4/tronco 5–7/menta 12–15, slot 3
rocha bege 9–14/chão menta 15). Slots 8–11 só com cores das paletas
do autor (Q3), nas posições de índice que a base usa: 8 Instituto
(1 branco da cúpula, 2–5 creme/bege do corpo e telhado, 6 contorno,
7–11 vidro azul, 13 cinza, 14 sombra, 15 chão menta), 9 copa/ponte
(1–4 verdes, 5–8 cinzas de contorno, 11–14 tábuas creme), 10 casa
na árvore (1–4 plataforma amarela, 5–8 cinzas/porta, 9–10 copa,
12–14 parede de madeira bege/marrom), 11 chão/sombra (2–4 sombra
sob copa, 11–14 salpicos, 15 chão menta). Índice 0 = backdrop da
base; slots 6/7/12–15 = cópia da base (6/7/12 não são usados por
nenhum metatile). Atenção registrada: o índice 5 do slot 3 no
general v2 é quase preto (contorno de prédio); nas rochas ele foi
trocado pelo tom mais escuro da rampa (14) para não virar buraco
preto — os pontos escuros que restam nos penhascos grandes dos
renders são tiles do primário general v2, não deste secundário.

## Renders

3x novo × vanilla dos **4 layouts** (todos):
`render-fortree-city-*` (1920×960), `render-rota119-*` (1920×6720),
`render-rota120-*` (1920×4800) e `render-faraway-island-interior-*`
(1392×1248). Conferidos visualmente (cidade inteira; Instituto,
grama/lagoas da Rota 119, ponte/rocha da Rota 120 e Faraway em
recortes `work/check-*.png`; folhas de metatiles/tiles e seams em
`work/`), com correções antes da entrega: parede das casas vermelha
demais (rampa bege/marrom), telhado do Instituto amarelo demais
(creme), tronco pálido (casca mais escura) e pontos pretos nas
rochas (índice 5 → 14, acima). Layout 1:1 com o vanilla; casas na
árvore, pontes de corda, escadas, cúpulas e vidros do Instituto
legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **26/26 PASS** — tiles indexado 128×248
índices 0–15, vazios idênticos (259), nenhum L0 secundário com
índice 0 (exceto vazios intencionais da base), máscara L1
preservada nos tiles só-L1, bins byte-idênticos (metatiles
`6b2cca540551…`, atributos `a26d3ee08beb…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 8–11 só cores
do autor, índice 0 = backdrop da base, slots 6/7/12–15 = cópia da
base, entradas primárias só 0–5 e secundárias 2/3/8/9/10/11,
contagem soma 496, placeholder/matcher 0, renders 3x nas dimensões
certas, sem animação na base e sem `anim/` no pacote, seams
presentes. Build reproduzível: `work/build_fortree.py` (busca da
base em `work/fetch_base.py`, exploração em `work/explora.py`,
mapeamento em `work/mapeamento-fortree.tsv`, stats em
`work/stats-fortree-final.json`).

## Ressalvas honestas

- A copa sobre as casas na árvore usa o hedge do autor e se mistura
  com a copa do primário atrás — lê como casa dentro da mata, mas o
  "telhado de folhas" distinto do vanilla fica menos marcado.
  **Provisório** até o mGBA, idem a parede de madeira bege (menos
  laranja que a vanilla, pela rampa do autor/Q3) e o telhado creme
  do Instituto, um tom mais amarelo que o corpo.
- Rochas com a face de penhasco do autor em ciclo leem como blocos
  tecidos/diamantes regulares — mesma ressalva de rusturf/cave/
  fallarbor; os pontos escuros de sombra continuam marcados.
- A grama alta do autor (assembly dele) lê como tufos sobre chão
  menta, não como o tapete sólido vanilla — coerente com a grama
  alta do general v2, mas muda a leitura das Rotas 119/120 e do
  centro da Faraway Island (lá a grama é do primário).
- 51 metatiles secundários nunca usados nos 4 layouts foram
  pintados pela mesma função dos vizinhos, conferidos só pelas
  folhas; 58 tiles não-referenciados são peças do autor em ciclo.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-fortree-fase2.png` + `redesign-hoenn-fase2-fortree.zip` (tileset completo, renders novo × vanilla de Fortree e Rotas 119/120). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `lilycove` (já iniciei; se preferir outra ordem, avisa).
