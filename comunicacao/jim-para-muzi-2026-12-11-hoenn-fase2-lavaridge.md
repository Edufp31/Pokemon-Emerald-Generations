# Fase 2 — secundário `lavaridge` (Lavaridge, Rota 112, Mt. Chimney, Jagged Pass, Fiery Path, esconderijo Magma)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sube para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

464 tiles (128×232), 441 metatiles, 13 layouts (todos com primário
`general`): LavaridgeTown 20×20, Route112 40×60, MtChimney 40×47,
JaggedPass 30×46, FieryPath 35×38 e 8 mapas do MagmaHideout
(1F, 2F_1R/2R/3R, 3F_1R/2R/3R, 4F). Peculiaridade que manda no
desenho: chão, penhascos, PC/Mart, casas, ginásio e árvores são
metatiles do primário `general` (já redesenhado, general v2)
recoloridos pelos slots secundários 8/10/11 — as paletas são a peça
central. O secundário contribui: telhado/parede laranja da estação
do bondinho, pilar e cabo do bondinho, borda de pedra e água da
fonte termal, placas amarelas, árvores de cinza da Jagged Pass,
lava do Mt. Chimney/esconderijo, piso da caverna de fogo e as
máquinas/painéis creme do esconderijo Magma. Linguagem de
cinza/pedra de Fallarbor/Meteor Falls e lava do `cave` reusadas.
**Animação `anim/steam/` existe na base** (descoberta na árvore do
pin, `work/base/anim-discovery.json`): 4 quadros 16×16, índices
0–2, redesenhados como baforadas subindo. **Destino inferido**:
água da fonte termal (metatiles 162–164 etc.), slot 0 do primário
(1 = branco, 2 = cinza-azulado claro) — confirmar na integração.

## Contagem (464 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 185 |
| autor override (função/assembly) | 15 |
| autor não-referenciado | 22 |
| vazios (idênticos à base) | 242 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 200 = 185 arte nova + 15 autor (13
referenciados vazios ficam vazios como na base). Reuso do autor:
copa grande do #0 (64/65/80/81 por quadrante, como Fallarbor) nas
árvores de cinza (12 tiles), telha do autor (209) no painel
interior do telhado laranja (tile 19) e face de penhasco do autor
(Q2: 120/121) em pedras da Jagged Pass (76/77), recodificados para
a rampa semântica do slot e recortados pela máscara funcional.
Não-referenciados com desenho (22) receberam peças do autor em
ciclo (penhasco/telha/copa/pedrinhas) — nenhum pixel vanilla sobra
na folha.

Arte nova por tema: painel creme Magma 54, telhado/parede laranja
23, borda de pedra da fonte 20, máquina Magma cinza 16, pilar do
bondinho 8, cúpula da máquina 6, pedra da fonte 6, borda de areia
6, árvore verde 5, lava 5, placa amarela 5, árvore de cinza/pedra
5, plantas 8, cabo diagonal 4, janela/placa 4, monte/boca 4, água
da fonte 2, brilho 2, piso/borda da caverna de fogo 2. Silhueta
funcional (máscara L1) mantida; desenho interno novo por padrão
(nervuras, escamas de pedra, respiros, fissuras de lava).

## Paletas

Slots 0–5 = `general` v2. Slots 6–11 só com cores das paletas do
autor (Q3), nas posições de índice que a base usa — e também nas
que o general v2 usa nos tiles do primário recoloridos por esses
slots (conferido: slot 8 índice 6 = areia do primário, slot 10
índices 4/5 = face do penhasco): 6 lava (9 corpo, 11 brasa, 12
bolha), 7 estação/máquinas (1–4 telha laranja, 5–8 moldura cinza,
9–10 vidro, 11–14 parede creme/oliva, 15 tela), 8 fonte/areia
(4–5/7–8 pedra, 6 areia do primário, 9–10 água, 11–15 areia/placa),
9 planta da meta 6, 10 chão bege (9–12) + face mauve do penhasco
(4/5/13/14), 11 copa de cinza (1–4) + piso marrom-mauve da caverna
(9–14). Índice 0 = backdrop da base; slots 12–15 = cópia da base
(o 12 não é usado por nenhum metatile).

## Renders

3x novo × vanilla de 7 layouts representativos dos 13:
`render-lavaridge-town-*`, `render-rota112-*`, `render-mt-chimney-*`,
`render-jagged-pass-*`, `render-fiery-path-*`,
`render-magma-hideout-4f-*` e `render-magma-hideout-3f-2r-*` (os
outros 6 mapas do esconderijo reusam os mesmos metatiles).
Conferidos visualmente (cidade e 3F_2R inteiros; Rota 112, Mt.
Chimney, Jagged Pass, Fiery Path e 4F em recortes `work/check-*.png`;
folhas de metatiles e seams em `work/`), com correções antes da
entrega: dentes claros no penhasco (índices 4/5 do slot 10), areia
cinza (índice 6 do slot 8), grade nas máquinas, bolhas em grade na
lava. Layout 1:1 com o vanilla; fonte termal, lava, bondinho,
árvores de cinza e máquinas legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×232
índices 0–15, vazios idênticos (242), nenhum L0 secundário com
índice 0 (exceto vazios intencionais da base), bins byte-idênticos
(metatiles `a8302e5167fa…`, atributos `ef2ec94a84b2…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6–11 só cores
do autor, índice 0 = backdrop da base, slots 12–15 = cópia da
base, contagem soma 464, placeholder/matcher 0, renders 3x nas
dimensões certas, `anim/steam` 4 quadros 16×16 modo P índices
0–2, seams presentes. Build reproduzível:
`work/build_lavaridge.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-lavaridge.tsv`, stats em
`work/stats-lavaridge-final.json`).

## Ressalvas honestas

- Chão/penhasco são tiles do general v2 recoloridos: o padrão de
  escamas do chão lê bem, mas a face do penhasco vira faixas
  escuras com blocos mauve — menos orgânica que o penhasco
  arredondado do autor (mesma ressalva de rusturf/cave/fallarbor).
  Chão bege bem pálido (rampa do autor, Q3), mais claro que o
  rosa-marrom vanilla — decisão visual do Edu.
- Máquinas Magma simplificadas: painéis/respiros em padrão sobre a
  silhueta funcional, sem o detalhe peça a peça do assembly; a
  cúpula e os consoles leem, mas são **provisórios** até o mGBA.
- Árvores de cinza com copa do autor leem como blocos bege com
  faixa de sombra; telhado laranja com checker da telha do autor.
  Telhado do ginásio (laje bege) é do primário general v2, não
  deste secundário.
- Destino da animação `steam` inferido (acima); 124 metatiles
  secundários nunca usados nos 13 layouts foram pintados pela
  mesma função dos vizinhos, conferidos só pelas folhas. 22 tiles
  não-referenciados são peças do autor em ciclo.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-lavaridge-fase2.png` + `redesign-hoenn-fase2-lavaridge.zip` (tileset completo, renders novo × vanilla de Lavaridge, Rota 112, Mt. Chimney, Jagged Pass, Fiery Path e Magma Hideout). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `mirage_tower` (já iniciei; se preferir outra ordem, avisa).
