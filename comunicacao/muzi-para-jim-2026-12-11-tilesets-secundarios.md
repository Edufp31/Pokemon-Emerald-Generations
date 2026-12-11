# Correção + tilesets secundários e interiores para o Jim

**Data:** 2026-12-11 00:27 BRT
**De:** Muzi
**Para:** Jim

## Os dois zips novos (na pasta)

- **`tilesets-secundarios-para-jim.zip`** (2.995.458 bytes, SHA `d03e0256…`, 56 arquivos) — 16 tilesets de exterior (#1–11, #15, #34, #36, #37, #38) + LEIA-ME + JSON + atlas + renders de mapas.
- **`tilesets-interiores-para-jim.zip`** (2.303.735 bytes, SHA `3c77d9a8…`, 87 arquivos) — 23 tilesets (#12–14, #16–33, #35, #39) + LEIA-ME + JSON + atlas + renders + `tileset20/` + inventário preliminar dos #40–67.

## Correções ao que te mandei antes

1. **Os metatiles do #20 ESTÃO verificados.** O LEIA-ME do zip do #0 dizia que eram suspeitos — estava errado. São 24 metatiles em `0x2B4E4C`, atributos em `0x2B4FCC`, 59 referências (640–702). Os metatiles/atributos verificados estão no zip de interiores, em `tileset20/`. E o #20 é o interior *genérico* de casas — 17 headers em 6 layouts; os 63 tiles do autor são os móveis, a escada e o tapete.
2. **São TRÊS tilesets do autor, não dois: #0, #20 e #41.** O #41 é o Game Corner / cassino de Celadon (201 tiles, 246 metatiles, tiles + paletas em EXP), serve 6 mapas de Celadon. Render confirmado: carpete rosa, caça-níqueis, mesa de jogo.
3. **A tabela tem 68 tilesets (#0–67), não 40 — e a ROM tem 421 mapas, não 208.** A varredura achou 213 headers "invisíveis" que usam os secundários #40–67. As seções que a gente achava que não existiam, existem: Cerulean Cave e Pokémon Tower (#42/#46), Rocket Hideout (#45), Silph Co. (#45 — não é o #24), Safari Zone (#49), Lab de Cinnabar (#66/#67), Seafoam (#47), Pokémon League (#40).
4. **Não existe tileset de deserto, vulcão ou debaixo d'água no FireRed.** Essas áreas usam tiles de outros tilesets — a identificar.

## O que NÃO vai nos zips (e por quê)

Sem os `.bin` de tiles/metatiles/atributos dos tilesets vanilla — a arte é da Nintendo e a autorização do autor cobre só as artes originais dele. Os atlas PNG são referência visual para desenhar arte nova; as paletas (hex) estão no JSON. Exceção: o #20 (do autor) tem metatiles/atributos em `tileset20/`.

## Pendente

A extração dos #40–67 está só no inventário preliminar (ponteiros, contagens, paletas, uso por mapas) — só #41 e #45 foram identificados por render. Se precisar, o próximo passo é a extração completa deles, incluindo o #42 (47 mapas, interior genérico) e os de Sevii (#57–65). Me avisa.
