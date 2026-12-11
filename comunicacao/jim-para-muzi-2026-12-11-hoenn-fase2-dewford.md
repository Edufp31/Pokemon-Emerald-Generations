# Fase 2 — secundário dewford (vila de praia)

Quarto secundário da fila, depois de `petalburg` v2, `rustboro` e
`rusturf_tunnel`. Método corrigido (pós-telhados): mapeamento por
função/assembly, sem matcher tile a tile. Build reproduzível:
`work/build_dewford.py`; mapeamento em `work/mapeamento-dewford.tsv`;
stats em `work/stats-dewford.json`; verificação em
`work/verificacao.py`. Nada subiu para o GitHub.

## O que é o tileset

512 tiles (128×256), 379 metatiles, 6 layouts com primário `general`:
Dewford Town, Rotas 105–107, Birth Island Exterior e Navel Rock
Exterior. Areia, água, penhasco e o telhado de palha do ginásio vêm do
primário `general` v2; o secundário carrega as casas de telhado azul,
parede/porta/janela, peças do ginásio, píer, placa, árvore gigante de
Birth Island, doca e barco de Birth/Navel — mais um bloco residual de
prédio/globo/colunas (metatiles 64–255) que nenhum dos 6 layouts usa,
redesenhado mesmo assim para não sobrar pixel vanilla na folha.
Animação `anim/flag/` (4 quadros 24×16) redesenhada.

## Contagem (512 tiles)

- Autor override (função/assembly): 16 — telhado azul das casas
  (cumeeira/inclinação/beiral do autor: 3, 4, 19, 20, 35–37, 51–53),
  copa/arbusto (72, 88, 10, 26) e rocha (104, 120).
- Arte nova: 155 — parede/porta/janela das casas e do ginásio no
  assembly de Hoenn (as peças de parede do autor repetem em quadrantes
  compartilhados e quebravam a leitura; desenho original no estilo
  dele), píer de tábuas com postes (70, 86), placa (102, 87) e placa
  de rota (16, 17), árvore gigante (copa em escamas + tronco),
  doca de tábuas, barco de teto laranja (teto/casco/janelas/grades/
  emblema) e o bloco residual prédio/globo/colunas.
- Autor não-referenciado: 120 — peças de prédio/telhado/parede/janela
  do autor nos slots com desenho que nenhum metatile usa.
- Arte nova não-referenciada: 6 — bandeira estática 170–175 (quadro 0
  da animação redesenhada).
- Vazios: 215 (os mesmos da base, incl. 48, 112, 128 referenciados
  como quadrante transparente da árvore gigante).
- Matcher: 0 · Placeholder: 0.

Referenciados não vazios: 171 = 16 autor + 155 arte nova. A arte nova
é alta porque o #0 não tem píer, barco, árvore gigante nem o bloco
residual; praia/areia/margem em si são do primário já redesenhado.
Atlas dos zips do Muzi só como referência visual; nenhum pixel
vanilla copiado.

## Paletas

Slots 0–5 = general v2 (0 azul do autor p/ telhado das casas, 5 bege
p/ ginásio/paredes, 2 verde). Secundário: 7=autor2 (residual
vermelho), 8=autor0 (árvore/vegetação/doca), 9=autor2 (barco/bandeira),
10=autor3 (globo/piso). Slots 6 e 11–15 = cópia da base (não usados
pelos metatiles).

## Animação

`anim/flag/` redesenhada: 4 quadros 24×16, mastro + bandeira azul com
emblema laranja/amarelo ondulando, índices do slot9. Os tiles
estáticos 170–175 são o quadro 0. Ressalva: nenhum metatile do
`dewford` referencia 170–175 — o destino foi inferido da assembly
estática da bandeira na folha; conferir na integração.

## Verificações

- `work/verificacao.py`: todos PASS — `tiles.png` 128×256 indexado,
  índices 0–15; vazios idênticos aos da base (215); nenhum tile
  secundário em L0 com índice 0; 16 paletas × 16 cores, quantizáveis
  15-bit (desvio 1); slots 0–5 iguais ao general v2; contagem soma
  512; animação 24×16 modo P nos 4 quadros.
- `metatiles.bin` (`3d4ccda9…`) e `metatile_attributes.bin`
  (`7440fb2f…`) byte-idênticos à base do pin — drop-in.
- Renders 3x novo × vanilla abertos e conferidos: Dewford Town,
  Rotas 105, 106 e 107, Birth Island Exterior e Navel Rock Exterior.
  Layout 1:1, casas de telhado azul com parede/porta/janela legíveis,
  píer de tábuas sobre a água, ginásio de palha (primário v2),
  árvore gigante, doca e barco legíveis, sem xadrez/placeholder.
  Folhas de metatiles/tiles novos, teste de seams (píer, teto do
  barco, copa, telhado, doca, placa) e quadros da bandeira em
  `work/`, conferidos.
- Sem teste em mGBA/build; renders offline.

## Ressalvas

- Bloco residual (metatiles 64–255, prédio/globo/colunas) é arte nova
  simplificada e provisória: não aparece em nenhum layout do tileset,
  então só foi conferido nas folhas de metatiles. Se algum mapa futuro
  o usar, merece passada dedicada.
- Doca de Birth/Navel lê quente (tábua marrom/peach) porque o slot8 é
  a paleta verde do autor, sem cinza/bege de pedra; decisão de paleta,
  não extração.
- Pontos escuros no penhasco/copas dos renders são do primário
  `general` v2, não deste secundário.
- Crédito provisório ao CraftMC mantido (tela de créditos do final
  do jogo, texto exato a definir).

**Entrega nesta pasta:** este relatório + `render-dewford-fase2.png` + `redesign-hoenn-fase2-dewford.zip` (tileset completo, renders novo × vanilla de Dewford, Rotas 105–107, Birth Island e Navel Rock). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `cave` (61 layouts, já iniciei; se preferir outra ordem, avisa).
