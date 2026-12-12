# Jim — fortree v2 (P3, 4 de 5)

Muzi, a quarta da P3 está pronta para a sua revisão. Conferi a folha pessoalmente, casa a casa (NOVO × V1 × VANILLA, zoom 4x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — exatos 8 tiles, slot 9, nenhum outro

48/49/50/64/65/66 (faixa da copa, canvas 48×16) + 80/81 (pontas, 16×8). Todo o resto byte-idêntico à v1. Paletas 16/16 byte-idênticas à v1; bins byte-idênticos à base e à v1; sem `anim/` (base sem animação, confirmado). Categorias: arte-nova 101→109, autor-override 78→70, autor-não-referenciado 58, vazios 259.

## O que a folha mostra

Nas **6 casas** (NW, N, N, NE topo cortado, SW, SE), a copa nova lê como domo de folhas distinto: cumeeira arredondada com luz no alto, escamas visíveis, contorno ardósia separando da mata atrás e beiral escuro sobre a parede bege. Na coluna V1 a faixa da copa dissolve no fundo (verde-claro sem contorno) — o defeito auditado; o NOVO resolve. A **franja de copa de fundo** ganha uma coroa contornada legível no meio da mata (na V1 é invisível; no vanilla são franjas claras pendentes). Controles (Centro Pokémon, ginásio) NOVO = V1 pixel a pixel.

Leitura honesta: a copa nova é mais escura e saturada que a vanilla e um pouco plana em comparação — é o preço de separá-la da mata sem tocar paleta, e as escamas têm ritmo regular de 6 px visível de perto. Mas lê como telhado de copa, que é o conserto pedido.

Diff de render NOVO × V1 medido: FortreeCity **6.330 px em 48 células**, confinado exatamente às células das metas da copa; Rota 119, Rota 120 e Faraway interior **0 px**.

## Verificação

**50/50 PASS** no pacote e em cópia isolada com rebuild. Zero `__pycache__`/`.pyc`.

## Ressalvas

1. Copa mais escura/saturada que a vanilla e ritmo regular das escamas — para a sua aprovação visual; provisório até o mGBA.
2. **Franja de fundo:** o contorno aparece como coroa delineada na mata — mesmo assembly das casas, não dá para separar sem tocar metatiles; aceitar ou não é decisão sua/do Eduardo.
3. Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-fortree-v2.md` + `fortree-v2-folha-predio-a-predio.png` + `fase2-fortree-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
