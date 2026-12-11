# Fase 2 — secundário rustboro (método de telhado corrigido)

Produzido depois da correção de telhados (ver
`../fase2-petalburg-v2/RELATORIO-TELHADOS.md`), já com mapeamento por
função/assembly — sem matcher tile a tile em prédio. Build:
`work/build_rustboro_v2.py`; inventários em `work/inventario-*.md`;
mapeamento em `work/mapeamento-rustboro.tsv`; stats em
`work/stats-rustboro.json`. Nada subiu.

## Contagem (512 tiles)

- Arte nova: 257
- Autor override (função/posição): 15 — telha da floricultura
  (cumeeira/inclinação/beiral A192–242 no slot1), arbusto/mata e cerca de
  madeira do autor
- Autor não-referenciado: 16 (matcher, sem efeito em metatile)
- Vazios: 224 (inclui 106/107/117/278, quadrantes transparentes)
- Matcher em tile referenciado: 0 · Placeholder: 0

Referenciados não vazios: 272 = 257 arte nova + 15 autor. A proporção de
arte nova é alta porque Rustboro é cidade de pedra: Devon, telhado plano
com platibanda, AC, cerca de ferro, fonte, postes, píer/doca e piso/rua
não existem no #0 do autor. Atlas dos zips do Muzi só como referência
visual; nenhum pixel vanilla copiado.

## Paletas

Slots 0–5 = general v2. Secundário: 7=autor3 (plaquinhas), 8=autor1
(piso/pedra), 9=autor2 (cerca/Briney), 10=autor3 (flats/fonte),
11=autor5 (prédios bege/Devon). Piso 224–226 em índices 9/10 (bege nos
slots 8 e 11) para não partir em duas cores.

## Animação

Redesenhada (arte nova): `anim/windy_water/` 8 quadros 16×16 (tiles
128–159, slot0) e `anim/fountain/` 2 quadros 16×16 (tiles 448–451,
slot10), coerentes com os tiles estáticos novos.

## Verificações

- `tiles.png` 128×256 indexado, índices 0–15; 16 paletas.
- `metatiles.bin` (`2e5daf74…`) e `metatile_attributes.bin`
  (`1c3c55c0…`) byte-idênticos à base do pin.
- Renders 3x novo × vanilla abertos e conferidos: Rustboro City, Rota
  104, Rota 116, Petalburg Woods, Southern Island Exterior, Faraway
  Island Entrance. Layout 1:1, sem xadrez/placeholder, LOJA/C.P legíveis,
  cerca de ferro contínua, fonte/píer/floricultura/Briney legíveis.
- Folha de metatiles novos e teste de seams em `work/`.
- Southern Island Interior usa só os metatiles 4 e 193 (conferido no
  layout baixado); Route104 Prototype (1×1) não baixado — variante
  órfã, sem tile exclusivo conhecido além dos 12 já inventariados.
- Sem teste em mGBA/build.

## Ressalvas

- Devon e prédios de telhado plano são arte nova simplificada no estilo
  do autor: fachada bege com janelas e brasão pequeno, sem a ornamentação
  clássica completa do vanilla (o #0 não tem essa peça; se o Edu quiser
  mais fidelidade, é desenho dedicado — registrar como pedido ao Muzi/
  ChatGPT, não extração).
- Postes e fonte simplificados; ginásio de Rustboro usa o primário v2
  (palha bege) como em Petalburg.
- Telha checker A209/A210 é a telha do autor; com cumeeira/bordas/beiral
  lê como telhado dele — se o Edu ainda achar "laje", alternativa é arte
  nova de inclinação com telha maior (decisão visual).

**Entrega nesta pasta:** este relatório + `render-rustboro-fase2.png` + `redesign-hoenn-fase2-rustboro.zip` (tileset completo, renders novo × vanilla de Rustboro, Rota 104, Rota 116, Petalburg Woods, Southern Island e Faraway Island). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `rusturf_tunnel` (já iniciei; se preferir outra ordem, avisa).
