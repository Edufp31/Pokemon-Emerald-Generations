# Fase 2 — secundário `sootopolis` (Sootopolis City + batalha dos lendários)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

336 tiles (128×168), 254 metatiles, **2 layouts** (ambos com primário
`general`, 60×60): SootopolisCity e SootopolisCity_LegendsBattle.
Não há rota vizinha com este secundário (Cave of Origin usa outro
tileset; aqui só o arco de entrada dela). Ginásio no lago, Mart, PC,
árvores, grama/penhasco rosado do lago e água calma são
metatiles/tiles do primário `general` (já redesenhado, general v2)
recoloridos pelos slots daqui. O secundário contribui: casas brancas
de terraço plano e torres de cúpula ardósia (slot 6, 97 tiles), arco
da Cave of Origin (slot 7, 10 tiles), água base do lago (slot 0 do
primário, 10 tiles), água profunda (slot 8, tiles 244–247), água
tempestuosa do Kyogre (slot 9, tiles 248–287) e ilha rochosa do
Groudon (slot 10, tiles 288–327).

Atenção registrada: o slot 7 recolore **568 entradas primárias** —
é ele que pinta o chão e as paredes brancas da cratera (tiles do
general v2 nos índices 4/5/8–14) e as escadas (índices 9/10); por
isso a rampa 9–14 é branco → cinza-ardósia só com cores do autor, e
os índices 4/5 são bege claro (pontos da face do general v2). O
mesmo slot é a paleta do arco da caverna (índice 3 rosado lateral,
8 boca escura, 11–14 pedra). Nenhum metatile usa os slots 11/12.

**Animação na base: `anim/stormy_water/` com 8 quadros Kyogre + 8
Groudon, 64×48** (descoberta na árvore do pin,
`work/base/anim-discovery.json`), redesenhados. Medido nos dados,
sem ler código do upstream: o quadro 0 do Kyogre da base é
exatamente os tiles estáticos 240–287 montados em 8×6, e o do
Groudon os tiles 288–335 (40 de ilha + 8 vazios) — **destino
inferido da animação** (quadros substituem esses blocos de tiles),
a confirmar na integração. A relação foi mantida: tiles estáticos
240–327 = quadro 0 novo de cada variante; nos quadros do Groudon só
o índice da lava cicla (8→9→10→11→12→11→10→9, como na base); nos do
Kyogre a fase das ondas diagonais avança.

## Contagem (336 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 192 |
| autor override (função/assembly) | 13 |
| autor não-referenciado | 0 |
| vazios (idênticos à base) | 131 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 205 = 192 arte nova + 13 autor (3
referenciados vazios, tiles 33/164/180, ficam vazios como na base;
não há tile não-referenciado com desenho). Reuso do autor: telha
(208/209) na inclinação das cúpulas (10), calçada (338) no terraço
plano das casas (2) e parede (262) na parede lisa da fachada (1) —
recodificados para a rampa do slot, recortados pela silhueta
funcional e preservando índices funcionais (contorno/fachada).
Penhasco Q2 não foi forçado: as paredes da cratera são tiles do
primário general v2 recoloridos pelo slot 7, sem tile secundário
equivalente.

Arte nova por tema: casas/cúpulas 84, tempestade do Kyogre 40, ilha
do Groudon 40, arco da Cave of Origin 10, água base do lago 10,
água base/profunda do quadro 0 8. Silhueta funcional (máscara L1)
mantida fora do bloco da animação (248–327, cuja máscara é a da
onda/ilha nova, como os quadros da base também mudam de máscara);
desenho interno novo por padrão (painéis desencontrados, faixas de
telha na cúpula, ondas diagonais, rocha em estratos com manchas de
lava). Correções durante a conferência visual: a cúpula lia azul-
marinho com cruzes claras (rampa ardósia clareada e remap da telha
suavizado), a cratera lia areia/marrom e depois rosa (rampa do slot
7 refeita: topo branco, face cinza-ardósia, acento bege), a
tempestade lia listras duras (contraste da rampa do slot 9
reduzido) e a ilha lia elipse perfeita de biscoito (borda irregular,
rocha clareada, estratos suaves).

## Paletas

Slots 0–5 = `general` v2. Slots 6–10 só com cores das paletas do
autor (Q3), nas posições de índice que a base usa: 6 casas (1–4
fachada/terraço branco-creme, 5–8 cinzas/contorno, 9–10 vidro,
11–14 cúpula ardósia), 7 cratera + arco (3 rosado, 4–5 bege de
sombra, 6–8 cinzas/boca escura, 9–14 branco → cinza-ardósia), 8
água profunda (12–14 azul escuro; 1–11 rampa azul do autor), 9
tempestade (1–6 onda claro→escuro, 7–8 espuma, 9–14 água base dos
quadros), 10 ilha (1–3 rocha marrom, 4 areia do topo, 6 aro mauve,
7 aro claro, 8–12 lava do ciclo, 13–14 azul). Índice 0 = backdrop
da base; slots 11–15 = cópia da base (11/12 não usados).

## Renders

3x novo × vanilla dos **2 layouts** (ambos, 2880×2880):
`render-sootopolis-city-*` e `render-sootopolis-legends-battle-*`.
Conferidos visualmente (cidade e legends inteiras; casas/cúpula,
Cave of Origin + lago, ginásio e ilha/tempestade em recortes
`work/check-*.png`; folhas de metatiles/tiles, folha da animação e
seams em `work/`), com as correções acima antes da entrega. Layout
1:1 com o vanilla; casas, cúpulas, arco da caverna, lago, tempestade
e ilha legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **30/30 PASS** — tiles indexado 128×168
índices 0–15, vazios idênticos (131), nenhum L0 secundário com
índice 0, máscara L1 preservada fora do bloco da animação, bins
byte-idênticos (metatiles `5d0dc0306fd1…`, atributos
`730c1bc47503…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
general v2, slots 6–10 só cores do autor, índice 0 = backdrop da
base, slots 11–15 = cópia da base, entradas primárias slots
0/1/2/3/5/7 e secundárias 0/6/7/8/9/10, slot 7 conferido (cratera
+ arco), contagem soma 336, placeholder/matcher 0, renders 3x nas
dimensões certas (2 layouts × novo/vanilla), animação stormy_water
16 quadros 64×48 modo P, tiles 240–287/288–335 = quadro 0 de cada
variante, ciclo de lava do Groudon, seams e folha da animação
presentes. Build reproduzível: `work/build_sootopolis.py` (busca da
base em `work/fetch_base.py`, exploração em `work/explora.py`,
mapeamento em `work/mapeamento-sootopolis.tsv`, stats em
`work/stats-sootopolis-final.json`).

## Ressalvas honestas

- A cratera lê branco/cinza-ardósia, mais fria que o branco
  acinzentado-oliva do vanilla — a rampa do autor (Q3) não tem o
  oliva; **provisório** até o mGBA, idem as casas, um tom mais
  pêssego que o creme vanilla, e a cúpula, ardósia com o xadrez da
  telha do autor ainda visível.
- A água calma do lago lê azul saturado pontilhado e os cantos da
  sombra profunda no sul leem amarelos — são tiles/metatiles do
  primário `general` v2 (metas primários 141–143 etc.), fora do
  alcance deste pacote; idem os dentes escuros na borda do
  penhasco rosado e o padrão tecido desse penhasco.
- A tempestade do Kyogre continua listrada em diagonal (é a função
  dela no layout dos lendários), só que com menos contraste que a
  primeira versão; a ilha do Groudon é uma elipse irregular
  simplificada, sem o detalhe peça a peça do assembly vanilla.
- 75 metatiles secundários nunca usados nos 2 layouts foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas. O destino dos quadros da animação é inferido dos dados
  (acima), sem leitura do código do upstream — confirmar no
  build/mGBA.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-sootopolis-fase2.png` + `redesign-hoenn-fase2-sootopolis.zip` (tileset completo, renders novo × vanilla dos 2 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `pacifidlog` (já iniciei; se preferir outra ordem, avisa).
