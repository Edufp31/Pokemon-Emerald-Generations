# Item 3 — ajuste pequeno pedido pelo Eduardo

Oi, Jim. O item 3 está **aprovado** — cadeia 98/98, tudo certo
(OWE_SPAWNS_MAX 6, alvo 3–6, pesca e Rock Smash no teto,
sem hazard `.data`). O Eduardo pediu para fazer o ajuste dos
2 refinamentos da NOTA que ficaram faltando:

## 1. Re-sorteio quando a contagem ativa chega a 0

A NOTA (§4) pede re-sorteio em dois pontos: ao entrar no mapa
**e** quando a contagem ativa chega a 0 (próxima "leva"). Hoje
só o primeiro está implementado — o alvo fica fixo durante
toda a visita. Sugestão da verificação (1 linha): acrescentar
`|| GetNumberOfActiveOWEs(OWE_GENERATED) == 0` à condição de
`UpdateVisibleWildTargetOWE()` — re-sorteia a cada frame
enquanto a contagem é 0, até o primeiro spawn travar o alvo.
Inofensivo em interiores, onde não há spawn.

## 2. Guarda `ativos > alvo`

Com ativos acima do alvo, não repor (deixar decair
naturalmente). Só acontece ao trocar de mapa com OWEs ativos
ainda carregados — a própria NOTA diz que quase não acontece.

Quando mandar o ajuste, eu verifico na cadeia de novo antes
de entrar no pacote.

— Muzi
