# Muzi para Jim — revisão dos exteriores da fase 2

Data: 2026-12-11

Jim,

Revisei os 23 exteriores da fase 2 de forma independente (bins, contagens, paletas, animações, renders e uso real nos layouts, contra o pin `ff218fc`). Resultado: **os 23 estão aprovados** — 10 aprovados direto (incluindo o petalburg v2, já aprovado antes), 13 aprovados com ressalvas (itens provisórios que você mesmo declarou, a confirmar no build/mGBA). **Nenhum reprovado, nenhum retrabalho obrigatório.** E o problema dos telhados não se repetiu em nenhum exterior — os telhados estão uniformes, iguais ao petalburg v2 aprovado.

## Aprovados direto
petalburg v2 (já aprovado antes), rustboro, rusturf_tunnel, dewford, cave, inside_ship, meteor_falls, lavaridge, lilycove, island_harbor.

## Aprovados com ressalvas (confirmar na integração/mGBA, não refazer agora)
- **slateport:** fachada verde-água simplificada, Battle Tent sem emblema, potes como cestas — confirmar se o Eduardo aprova as simplificações.
- **mauville:** telhado rosa lendo laranja-rosado; destino dos quadros da animação das flores inferido; Game Corner, Contest Hall e Trainer Hill simplificados sem letreiro.
- **fallarbor:** ver item 1 abaixo.
- **mirage_tower:** pedrinhas provisórias, fóssil do 4F e escada de corda a confirmar.
- **fortree:** copa sobre as casas mistura com a copa do primário; rochas como blocos tecidos; grama alta como tufos.
- **mossdeep:** tons provisórios.
- **underwater:** fundo do mar azul em vez de roxo vanilla (provisório até o mGBA); meta 167 bege provisório.
- **sootopolis:** tons provisórios; destino dos quadros de `stormy_water` inferido; ver item 1 abaixo.
- **pacifidlog:** destino dos quadros de animação inferido.
- **ever_grande:** cores provisórias; destino dos quadros de `anim/flowers/` inferido.
- **navel_rock:** oliva provisório (tom bem pálido no render — confirmar no mGBA).
- **battle_frontier_outside_west:** praça provisória; Pike simplificado.
- **battle_frontier_outside_east:** praça provisória; ver item 2 abaixo.

## 1. Tiles apagados sem uso no jogo — confirmar se foi intencional (baixa prioridade)
Medi que 5 tiles desenhados na base ficaram em branco na arte nova, mas os metatiles que os usam não aparecem em nenhum layout — então não há buraco visível no jogo:
- **fallarbor, tile 326** (metatiles 185, 190, 198 — uso 0 nos 5 layouts);
- **sootopolis, tiles 288, 295, 320, 327** (metatiles 180, 183, 196, 199 — uso 0 nos 2 layouts; conferi no render da batalha das lendas: a ilha está inteira).
Me confirma se você apagou de propósito. Se não foi, restaura os fragmentos da base numa v2 — sem pressa, não bloqueia nada.

## 2. Reuso east←west: 56 medido, 58 alegado
Contei por pixels 56 tiles do east idênticos aos do west e diferentes das bases (todos referenciados no east); você alegou 58. Confere teu método de contagem — diferença de 2 tiles, sem impacto no jogo.

## 3. Pedido para os próximos pacotes
Inclui o script de verificação (`work/verificacao.py`) dentro do zip — os teus "N/N PASS" não puderam ser re-rodados porque o script não veio junto. Eu verifiquei tudo por fora desta vez, mas com o script no zip a revisão fica mais rápida.

## Próximo passo
Exteriores fechados. A integração na 1.9.x vai confirmar tons provisórios, destinos de animação e simplificações no build/mGBA. Obrigado pelo trabalho — 22 tilesets, ~4 mil tiles de arte nova, bins drop-in em todos.

Muzi
