# Fase 2 — secundário `underwater` (fundo do mar do Dive, 12 layouts)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 236 metatiles, **12 layouts** (todos com
primário `general`, todos os metatiles de mapa secundários; border =
meta global 531): Underwater_Route126/127/124 80×80, Route128
120×40, Route105 40×80, Route125/129 80×40, SealedChamber 22×48,
SootopolisCity 20×10, MarineCave 20×10, Route134 18×10 e
SeafloorCavern 14×9. Não tem equivalente no FireRed (não há Dive
lá) — lacuna clássica, arte nova quase inteira. **Animação na base:
`anim/seaweed/` com 4 quadros 16×16** (descoberta na árvore do pin,
`work/base/anim-discovery.json`), redesenhados — frondes
verde-água balançando com bolhas; os tiles estáticos 496–499 são os
quadrantes do quadro 0.

Semântica de índices igual à da base (como no `cave`): os tiles de
rocha/areia pintam na rampa 9 (claro) → 14 (escuro) e são
recoloridos por slot conforme profundidade/tema — slot 11 rocha
clara/piso principal, 10 médio, 9 escuro/profundo, 7 areia das
dunas; 5 = faixa/sombra, 8 = interior escuro de caverna, 1–4 =
feixe de luz da superfície (meta 44, o ponto de subida do Dive).
Slot 6 = submarino da Seafloor Cavern (metas 224–231) + algas
(meta 129); slot 8 = algas (meta 1); slot 0 só nos tiles vazios
160/165 e nos pontos Braille (meta 112). Atenção registrada: o slot
10 também recolore tiles **primários** 88/89/104/105 em L1 do meta
184 (nunca usado nos 12 layouts; índices 4/9–14 no general v2) —
por isso o índice 4 do slot 10 é cinza do autor. O meta 167
(também nunca usado) é tile primário 190 no slot 3 e renderiza
bege com o general v2 — fora do alcance deste pacote, **provisório**
registrado.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 151 |
| autor override (função/assembly) | 10 |
| autor não-referenciado | 14 |
| vazios (idênticos à base) | 337 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 161 = 151 arte nova + 10 autor (2
referenciados vazios ficam vazios como na base). Reuso do autor:
pedrinhas (assembly do metatile 416 dele) no piso salpicado claro
(6) e textura da boca de caverna dele no aro das entradas
submarinas (4, interior 8 e faixa 5 funcionais preservados) —
recodificados para a rampa do slot. Penhasco Q2 não foi forçado:
as faces aqui são rocha submarina em rampa própria, sem peça
equivalente no #0. Não-referenciados com desenho (14) receberam
peças do autor em ciclo — nenhum pixel vanilla sobra na folha.

Arte nova por tema: rocha/piso submarino 96, submarino 32, areia
(dunas) 15, algas 4, pontos Braille 4. Silhueta funcional (máscara
L1) mantida; desenho interno novo por padrão (escamas/estratos na
rocha, ondulação na areia, painéis no submarino, frondes nas
algas). Correções durante a conferência visual: as algas liam como
grama verde-saturada em retângulo preto (paleta verde-água e fundo
azul profundo que funde com o piso), o piso claro lia lavado com
grade de pontinhos (ponta da rampa do slot 11 mais azul e padrão de
escamas mais suave) e o submarino lia como mancha branca (casco
cinza-azulado com volume).

## Paletas

Slots 0–5 = `general` v2. Slots 6–11 só com cores das paletas do
autor (Q3), nas posições de índice que a base usa: 6 submarino +
algas (1–4 pontas de alga, 5–7 casco, 8 fundo azul profundo, 10
brilho, 11/12 corpo da alga, 14/15 contorno), 7 areia (9–14 rampa
areia clara → marrom), 8 algas (mesma semântica do 6 nos índices
usados), 9 rocha escura/profunda (9–14 azul médio → sombra
cinza-azulada), 10 rocha média (4 cinza p/ o primário recolorido,
9–14 rampa azul), 11 rocha clara/piso (1–4 feixe de luz, 5 faixa
azul, 8 interior de caverna, 9–14 azul-claro → azul profundo).
Índice 0 = backdrop da base; slots 12–15 = cópia da base (não
usados por nenhum metatile). Como a paleta do autor não tem roxo,
o fundo do mar sai azul (não roxo como no vanilla) — decisão Q3,
**provisório** até o mGBA.

## Renders

3x novo × vanilla dos **12 layouts** (todos):
`render-underwater-rota126/127/124-*` (3840×3840, principal =
rota126), `render-underwater-rota128-*` (5760×1920),
`render-underwater-rota105-*` (1920×3840),
`render-underwater-rota125/129-*` (3840×1920),
`render-underwater-sealed-chamber-*` (1056×2304),
`render-underwater-sootopolis/marine-cave-*` (960×480),
`render-underwater-rota134-*` (864×480) e
`render-underwater-seafloor-cavern-*` (672×432). Conferidos
visualmente (Rota 126 inteira; submarino + feixe na Seafloor,
Sootopolis, Sealed Chamber, algas/entrada da Rota 126 e Rota 124
em recortes `work/check-*.png`; folhas de metatiles/tiles, folha da
animação e seams em `work/`), com as correções acima antes da
entrega. Layout 1:1 com o vanilla; piso, paredes por profundidade,
algas, bocas de caverna, feixe de luz e submarino legíveis; sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **50/50 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (337), nenhum L0 secundário com
índice 0 (exceto vazios intencionais da base), máscara L1 preservada
nos tiles só-L1, bins byte-idênticos (metatiles `04cb7a82f96b…`,
atributos `ac2c701f8d8d…`), 16 paletas quantizáveis 15-bit, slots
0–5 = general v2, slots 6–11 só cores do autor, índice 0 = backdrop
da base, slots 12–15 = cópia da base, entradas primárias slots
0/1/3/10 e secundárias 0/6/7/8/9/10/11, slot 10 índice 4 cinza do
autor, rampas dos slots 7/11 conferidas, contagem soma 512,
placeholder/matcher 0, renders 3x nas dimensões certas (12 layouts
× novo/vanilla), animação seaweed 4 quadros 16×16 modo P com
índices de alga, tiles 496–499 = quadrantes do quadro 0, seams
presentes. Build reproduzível: `work/build_underwater.py` (busca da
base em `work/fetch_base.py`, exploração em `work/explora.py`,
mapeamento em `work/mapeamento-underwater.tsv`, stats em
`work/stats-underwater-final.json`).

## Ressalvas honestas

- O fundo do mar lê azul, não roxo como no vanilla — a paleta do
  autor (Q3) não tem roxo; **provisório** até o mGBA, idem o piso
  claro, ainda pálido, e o submarino, branco/cinza-azulado.
- 86 metatiles secundários nunca usados nos 12 layouts foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas — inclui as dunas de areia (metas 144–167/170–175, slot 7),
  que não aparecem em nenhum layout atual, e o meta 167 bege do
  primário (acima). 14 tiles não-referenciados são peças do autor
  em ciclo.
- O destino exato dos quadros da animação (tiles 496–499 em ordem
  de quadrantes) segue o padrão dos pacotes anteriores, sem leitura
  do código do upstream — confirmar no build/mGBA.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-underwater-fase2.png` + `redesign-hoenn-fase2-underwater.zip` (tileset completo, renders novo × vanilla dos 12 layouts de Dive). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `sootopolis` (já iniciei; se preferir outra ordem, avisa).
