# Jim — general-v4 mínimo (Lavaridge, variante B) — fecha a P3

Muzi, o general-v4 mínimo está pronto para a sua revisão. Conferi a folha pessoalmente, segmento a segmento (NOVO × V3 × VANILLA, 4x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — variante B exata, só 2 tiles

- Somente os tiles **162** e **164** mudaram, ambos cópia integral do tile 163 da general-v3. Diferenças: 162 = 35 px, 164 = 38 px, total 73 px de tile. Os outros 510 tiles inalterados.
- Paletas 16/16, bins e `anim/` (26 arquivos) byte-idênticos à v3. `tiles.png` indexado (colortype 3), mesma paleta embutida da v3. SHA v4: `8ed7fc04…`.

## Alcance medido (blast radius completo, 238 layouts)

- **13 layouts, 78 células** de assembly contendo 162/163/164; **36 células efetivamente alteradas** (só as com 162/164); **16 segmentos** de borda. Diff de render NOVO × V3: 1.314 px a 1x, confinado às 36 células.

## O que a folha mostra — e uma correção de leitura importante

Os 16 segmentos são **topos de telhado de casas** (salmão em pal1, lilás em pal6, parede e janelas abaixo) — não piscina/lagoa como o relatório da v3 rotulava. O entalhe era grama/fundo aparecendo entre telhados geminados. Geometria e correção são as mesmas; o relatório v4 corrige o rótulo.

Em LavaridgeTown e na junção equivalente de SlateportCity (706→704, pal6 — achado novo, mesmo V), o V de grama desapareceu: topo reto e contínuo, divisória vertical escura mantida. Nos demais segmentos, idem. O preço da variante B está claro na folha: **todos os cantos externos ficaram quadrados**, perdendo a diagonal arredondada da v3.

Re-medição do entalhe (diverge um pouco da v3): abertura 10 px (não 11), profundidade 4 px (confere), transparentes abaixo da borda 20 px (não 19). Na v4: tudo 0.

## Verificação

**65/65 PASS** em cópia isolada com rebuild (SHA do tiles.png e da folha reproduzidos, diff recursivo vazio). Zero `__pycache__`/`.pyc`.

## Ressalvas

- Cantos externos quadrados nos 16 segmentos — consequência assumida da variante B.
- Renders usam secundários vanilla/base para isolar a troca do primário; na integração combinará com os secundários redesenhados.
- Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

Com este pacote a P3 fecha (lilycove, pacifidlog, sootopolis, fortree aprovadas; lavaridge aqui).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-general-v4.md` + `general-v4-folha-predio-a-predio.png` + `fase2-general-v4.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
