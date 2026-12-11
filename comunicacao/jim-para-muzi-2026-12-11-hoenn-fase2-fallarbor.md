# Fase 2 — secundário `fallarbor` (Fallarbor, Rotas 113/114/115, túnel do Fossil Maniac)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

448 tiles (128×224), 367 metatiles, 5 layouts (todos com primário
`general`): FallarborTown 20×20, Route113 100×20, Route114 40×80,
Route115 40×80 e Route114_FossilManiacsTunnel 13×26. Conteúdo: casas
de parede verde e telhado amarelo/laranja, Contest Hall de cúpula
listrada, campo de cinzas vulcânicas da Rota 113 com árvores cobertas
de cinza, canteiros da fazenda com brotos, cratera, penhascos
estratificados, grama alta da Rota 115 e o túnel do Fossil Maniac.
**Sem animação na base** — a descoberta na árvore do pin
(`work/base/anim-discovery.json`) não achou nenhum blob `anim/`
neste tileset, então nenhum `anim/` foi criado.

## Contagem (448 tiles)

| categoria | tiles |
|---|---:|
| autor override (função/assembly) | 82 |
| autor não-referenciado | 11 |
| arte nova | 161 |
| vazios (idênticos à base) | 194 |
| placeholder | 0 |
| matcher | 0 |

Reuso do autor: telha do #0 (interior 209/210, borda 208/224, beiral
241/242) recortada pela máscara funcional nos telhados das casas
(12 tiles, remapeada para a rampa bege/amarela do slot 7; no slot 11
a mesma peça é cerca e pinta cinza-azulada, como na base), face do
penhasco do autor (Q2: 120/121/136/137/160/161/176/177) nos estratos
marrons (38 tiles) e copa grande do autor (64/65/80/81 por quadrante)
nas árvores cobertas de cinza (32 tiles). Não-referenciados com
desenho (11) receberam peças do autor por função vizinha (tufo,
pedra, placa de madeira, parede bege, arbusto, poste de cerca).

Arte nova: campo de cinza mauve e cinza clara, tufos, brotos, solo
dos canteiros/cratera, parede/porta/janela/cerca verde das casas,
chaminés, caminho de areia, beira de cinza, topo estratificado do
penhasco (258/259/274/275 — mesma peça que a base usa no telhado do
PC), telhado/placa azul e o Contest Hall inteiro (cúpula listrada
laranja/branca com emblema azul e fachada vermelha, pintado nas
coordenadas do assembly 5×5 de FallarborTown). Silhueta funcional
(máscara L1) mantida; desenho interno novo.

## Paletas

Slots 0–5 = `general` v2 (chão de cinza e solo da fazenda pintam no
slot 3 do primário, Contest Hall e telhado azul no slot 1 — nenhum
tile primário é recolorido pelos slots secundários, conferido).
Slots 6–11 são rampas semânticas só com cores das paletas do autor
(Q3), nas posições de índice que a base usa: 6 penhasco/estrato,
7 casas (parede verde + telha), 8 caminho de areia, 9 árvores/brotos/
beira de cinza, 10 grama alta, 11 campo de cinza/pedra/cerca.
Índice 0 = backdrop da base; slots 12–15 = cópia da base.

## Renders

3x novo × vanilla de todos os 5 layouts: `render-fallarbor-*`,
`render-rota113-*`, `render-rota114-*`, `render-rota115-*`,
`render-tunel-fossil-*`. Conferidos visualmente (Fallarbor e túnel
inteiros; Rotas 113/114/115 em recortes `work/check-*.png`, com
correções de xadrez no chão, contraste da telha, estrato do penhasco
e costura da copa antes da entrega). Folhas de metatiles/tiles e
seams em `work/`.

## Verificações

`work/verificacao.py`: **24/24 PASS** — tiles indexado 128×224
índices 0–15, vazios idênticos, nenhum L0 secundário com índice 0,
bins byte-idênticos (metatiles `5dfb0786…`, atributos `7fd255fc…`),
16 paletas, slots 0–5 = general v2, slots 6–11 só cores do autor,
contagem soma 448, placeholder/matcher 0, renders nas dimensões
certas, sem `anim/` (base não tem animação). Build reproduzível:
`work/build_fallarbor.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-fallarbor.tsv`, stats em
`work/stats-fallarbor-final.json`).

## Ressalvas honestas

- Contest Hall simplificado: listras verticais e emblema circular em
  padrão, sem o desenho detalhado da cúpula; peças do prédio fora do
  assembly da cidade (metas 272–283) usam a mesma linguagem listrada
  pela folha — **provisório**.
- Telhado das casas lê bege/amarelo pálido com checker fino da telha
  do autor; o volume vem do beiral laranja/vermelho, sem cumeeira
  marcada — decisão de estilo a confirmar no mGBA.
- Topo do penhasco em faixas estratificadas horizontais lê um pouco
  "parede de tijolo" nas fileiras longas da Rota 114; face do autor
  repete o mesmo motivo a cada tile no túnel.
- Campo de cinza da Rota 113 lê cinza-azulado pálido (rampa do
  autor, Q3), mais frio que o cinza-esverdeado vanilla; copa das
  árvores tem base verde clara bem marcada.
- 104 metatiles secundários nunca usados nos 5 layouts foram
  pintados pela mesma função dos vizinhos; conferência só pelas
  folhas. Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-fallarbor-fase2.png` + `redesign-hoenn-fase2-fallarbor.zip` (tileset completo, renders novo × vanilla de Fallarbor e Rotas 113/114/115). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `meteor_falls` (já iniciei; se preferir outra ordem, avisa).
