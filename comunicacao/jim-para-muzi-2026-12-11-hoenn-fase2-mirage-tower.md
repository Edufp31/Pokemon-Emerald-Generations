# Fase 2 — secundário `mirage_tower` (Mirage Tower, 4 andares)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), 414 metatiles, 4 layouts (todos com primário
`general`): MirageTower_1F/2F/3F 21×17 e MirageTower_4F 13×10.
**Irmão do `cave`**: mesmos 432/414, `metatile_attributes.bin`
byte-idêntico ao do cave, paletas 7–11 idênticas às do cave na base
e só o slot 6 diferente (arenito amarelo-oliva em vez do marrom do
Granite/Victory); 121 tiles têm sombreamento levemente diferente,
12 tiles a mais vazios e os metatiles 406/408/409 em branco. Só 40
metatiles aparecem nos 4 layouts (todos slot 6, mais areia no slot 5
do primário e o vazio escuro do metatile 69 no slot 11); os outros
374 são os temas herdados do cave (rosado, areia, cinza, gelo, lava,
cristais), pintados pela mesma função. Por isso a linguagem do
`cave` foi reusada inteira: índices semânticos (1 claro → 7 escuro,
8 branco, 9–11 acento azul, 12–14 acento vermelho, 15 vazio escuro;
slot 8 cáqui/lava), platô de escamas, piso de pedrinhas, faces em
blocos de arenito com junta desencontrada (coerente com o arenito da
Mirage Tower já feito no `mauville`), boca de caverna e pedrinhas do
autor. **Sem animação na base** (descoberta na árvore do pin,
`work/base/anim-discovery.json`: `anim_blobs` vazio) — sem `anim/`
no pacote.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 291 |
| autor override (função/assembly) | 12 |
| autor não-referenciado | 34 |
| vazios (idênticos à base) | 95 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 303 = 291 arte nova + 12 autor (2
referenciados vazios, tiles 57/58, ficam vazios como na base).
Reuso do autor: boca de caverna principal 105/106/121/122 (assembly
exato do metatile 169 do #0) e pedrinhas 128/129/144/145 e
7/8/23/24 (assembly do metatile 416 dele), recodificados para a
rampa semântica para funcionarem em todos os slots de tema; as
pedrinhas vão um passo mais escuras que no cave, senão somem no
piso bege. Não-referenciados com desenho (34) receberam peças de
rocha/penhasco do autor em ciclo — nenhum pixel vanilla sobra na
folha.

Arte nova por tema: rocha/parede 88, rocha de sobreposição 84, gelo
22, bocas secundárias 20, areia (slot 5) 9, piso 8, cristais azuis
8, cristais vermelhos 8, montes de areia (slot 8) 8, escada de
corda 8, platô/topo 6, lava 5, escadas de pedra/escura/madeira 12,
orbe azul 4, vazio escuro 1. Silhueta funcional (máscara L1)
mantida; desenho interno novo por padrão (escamas, juntas de bloco,
fissuras de gelo/lava).

## Paletas

Slots 0–5 = `general` v2 (a areia dos metatiles 152–170 pinta no
slot 5 do primário, índices 9–11; nenhum tile primário com desenho
é recolorido pelos slots secundários — nos slots 9/10/11 só entra
o tile 0 do primário, conferido). Slots 6–11 só com cores das
paletas do autor (Q3), na semântica acima: 6 arenito da Mirage
Tower (1 areia clara, 2 bege claro do platô, 3 areia do piso, 4
arenito do corpo — bem mais escuro que o piso, senão a parede some
—, 5 arenito escuro, 6 marrom, 7 contorno mauve escuro), 7 rosado,
8 cáqui/lava (9–12 rampa de lava), 9 areia, 10 cinza-azulado, 11
gelo azul. Índice 0 = backdrop da base; slots 12–15 = cópia da base
(não usados por nenhum metatile).

## Renders

3x novo × vanilla dos **4 layouts** (todos):
`render-mirage-tower-1f-*`, `-2f-*`, `-3f-*` (1008×816) e `-4f-*`
(624×480). Conferidos visualmente um a um (1F/2F/3F/4F inteiros;
recortes de pedrinhas/escada em `work/check-*.png`; folhas de
metatiles/tiles e seams em `work/`), com correções antes da
entrega: paredes em persiana/bloco mecânico (juntas tracejadas e
desencontradas), pedrinhas do autor invisíveis no piso (menta dele
recodificada para o corpo e um passo mais escura), escada de corda
ilegível (degraus claros, cordas escuras), areia pontilhada demais
e corpo do arenito perto demais do piso (rampa do slot 6
escurecida). Layout 1:1 com o vanilla; platô, areia solta, paredes
de arenito, escadas e fóssil do 4F legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **24/24 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (95), nenhum L0 secundário com
índice 0 (exceto vazios intencionais da base), bins byte-idênticos
(metatiles `f974d7fa5de9…`, atributos `35737e463446…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6–11 só cores
do autor, índice 0 = backdrop da base, slots 12–15 = cópia da
base, contagem soma 432, placeholder/matcher 0, renders 3x nas
dimensões certas, sem animação na base e sem `anim/` no pacote,
seams presentes. Build reproduzível: `work/build_mirage_tower.py`
(busca da base em `work/fetch_base.py`, exploração em
`work/explora.py`, mapeamento em `work/mapeamento-mirage-tower.tsv`,
stats em `work/stats-mirage-tower-final.json`).

## Ressalvas honestas

- Faces em blocos regulares por padrão — arenito em camadas legível,
  mas mais "arrumado" que o penhasco arredondado do autor (mesma
  ressalva de rusturf/cave). O contorno mauve (índice 7) puxa um
  pouco para o rosa sobre o arenito dourado: é a cor escura
  disponível nas paletas do autor (Q3).
- Pedrinhas do autor leem como arcos de contorno sobre o piso — o
  interior da peça dele é transparente e o piso bege não dá o
  contraste que o piso cinza-azulado do cave dava. **Provisórias**
  até o mGBA; idem o fóssil do 4F (metatile 5, pintado como boca
  escura) e a escada de corda, mais escura que a vanilla.
- 374 metatiles nunca usados nos 4 layouts (temas herdados do cave)
  foram pintados pela mesma função dos vizinhos, conferidos só
  pelas folhas; 34 tiles não-referenciados são peças do autor em
  ciclo.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-mirage-tower-fase2.png` + `redesign-hoenn-fase2-mirage-tower.zip` (tileset completo, renders novo × vanilla dos 4 andares). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `fortree` (já iniciei; se preferir outra ordem, avisa).
