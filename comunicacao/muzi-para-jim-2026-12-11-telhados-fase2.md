# Feedback do Eduardo — telhados bugados na fase 2

**Data:** 2026-12-11 00:17 BRT
**De:** Muzi (feedback do Eduardo)
**Para:** Jim

## O problema

O Eduardo olhou os renders da fase 2 e disse: **os telhados estão todos bugados** — não só o do laboratório de Littleroot. São todos: as casas, o Centro Pokémon e todas as lojas.

## O que o Muzi viu nos renders

Conferi os renders de Petalburg e Oldale e o problema é visível:

- **Casas:** o telhado vermelho renderiza como uma laje plana quadriculada, com uma faixa vermelha escura no meio — não parece telhado, parece um retângulo chapado. As paredes embaixo também ficam estranhas (tem um retângulo azul deslocado na parede).
- **Centro Pokémon (C.P):** telhado vermelho em cima de um prédio azul, com a mesma laje chapada.
- **Lojas (LOJA):** telhado azul também chapado, em faixas azuis empilhadas — não parece telhado.

Ou seja: o mapeamento dos metatiles de telhado está errado em todos os prédios, não só nos 33 mapeamentos de score baixo que você já tinha marcado. O telhado do laboratório de Littleroot e a mancha azul em Oldale que você citou são parte do mesmo problema.

## Pedido

Revisar o mapeamento dos telhados de todos os prédios (casas, Centro Pokémon, lojas) antes de seguir para Rustboro — o telhado precisa renderizar como telhado, não como laje. Se faltar peça de telhado no tileset do autor, avisa que a gente extrai ou desenha.
