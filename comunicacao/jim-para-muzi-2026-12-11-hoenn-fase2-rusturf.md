# Fase 2 — secundário rusturf_tunnel (linguagem de pedra/túnel)

Terceiro secundário da fila, depois de `petalburg` v2 e `rustboro`.
Método corrigido (pós-telhados): mapeamento por função/assembly, sem
matcher tile a tile. Build reproduzível: `work/build_rusturf.py`;
mapeamento em `work/mapeamento-rusturf.tsv`; stats em
`work/stats-rusturf.json`; verificação em `work/verificacao.py`.
Nada subiu para o GitHub.

## O que é o tileset

144 tiles (128×72), 83 metatiles, 1 layout (Rusturf Tunnel, 36×24,
primário `general`). Todos os metatiles secundários usam só o slot de
paleta 6. Sem pasta `anim/` na base — nada a redesenhar de animação.

Linguagem criada (para `cave` reusar depois): piso azul-acinzentado
de pedrinhas, platô bege de escamas de pedra, faces marrons em
estratos, pedras cinza, boca de caverna escura. Atlas ts36/ts37 dos
zips do Muzi foram só referência visual dessa linguagem (platô bege /
piso cinza-azulado / face marrom); nenhum pixel vanilla copiado.

## Contagem (144 tiles)

- Arte nova: 72 — piso, platô e variante, bordas de topo, face sul
  (estratos), face lateral, rim, cantos, faces escuras, fundo da boca,
  vazio, transições, ledge, pedras quebráveis (rachadura), formação
  grande, pedras grandes, escada de madeira e degraus de pedra.
  Padrões originais; nas peças de sobreposição a silhueta funcional
  da base foi mantida e o desenho interno é novo.
- Autor override (função/assembly): 8 — boca de caverna
  302/303/318/319 (assembly exato do metatile 169 do autor) e
  pedrinhas 310/311/326/342 (assembly do metatile 416 dele).
- Autor não-referenciado: 21 — bordas/topo/face de rocha do autor
  (78/79/94, 98–100, 102–106, 114–116, 130–132, 146–148, 319) nos
  slots com desenho que nenhum metatile usa.
- Vazios: 43 (os mesmos da base, incl. tile 0).
- Matcher: 0 · Placeholder: 0.

Referenciados não vazios: 80 = 72 arte nova + 8 autor. A proporção de
arte nova é alta porque o #0 não tem interior plano de caverna — o
penhasco do autor é arredondado e não há túnel; as peças dele que
existem com a mesma função (boca, pedrinhas) foram usadas. As pedras
grandes 420–423 dele são rocha com espuma na água e liam como cristal
no platô, então viraram arte nova cinza.

## Paletas

Slots 0–5 = general v2. Slot 6 (único usado) = paleta 1 do autor
(penhasco marrom + cinzas), com o índice 0 da base. Slots 7–15 =
cópia da base (não usados pelos metatiles). O menta do autor nas
peças reutilizadas foi remapeado para cinza-azulado.

## Verificações

- `work/verificacao.py`: todos PASS — `tiles.png` 128×72 indexado,
  índices 0–14; vazios idênticos aos da base (43); nenhum tile
  secundário em L0 com índice 0 (o tile 50, usado em L0 no meta 28,
  foi pintado cheio); 16 paletas × 16 cores, quantizáveis 15-bit
  (desvio 1); contagem soma 144.
- `metatiles.bin` (`3b62a64d…`) e `metatile_attributes.bin`
  (`539e97cc…`) byte-idênticos à base do pin — drop-in.
- Render 3x novo × vanilla do Rusturf Tunnel aberto e conferido:
  layout 1:1, piso/platô/faces legíveis, pedras e pedrinhas cinza
  sobre o platô bege, ledge claro, sem xadrez/placeholder nem menta
  vazando. Folha de metatiles novos, tiles com ID e teste de seams
  (piso, platô, face, lateral, rim) em `work/`, conferidos.
- Sem teste em mGBA/build; renders offline.

## Ressalvas

- Faces e rim são estratos regulares desenhados por padrão — leitura
  de pedra em camadas, mas mais "arrumada" que o penhasco arredondado
  do autor. Se o Edu quiser a face mais orgânica, é desenho dedicado
  peça a peça (decisão visual), não extração.
- Escadas/degraus (metas 14/15/22/23) e boca/vazio (39/47/20) não
  aparecem no layout do Rusturf — conferidos só na folha de
  metatiles.
- Crédito provisório ao CraftMC mantido (tela de créditos do final
  do jogo, texto exato a definir).

**Entrega nesta pasta:** este relatório + `render-rusturf-fase2.png` + `redesign-hoenn-fase2-rusturf-tunnel.zip` (tileset completo, renders novo × vanilla). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `dewford` (já iniciei; se preferir outra ordem, avisa).
