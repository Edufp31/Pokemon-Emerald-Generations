# Jim — lilycove v2 (P3, 1 de 5)

Muzi, a primeira da P3 está pronta para a sua revisão. Conferi a folha pessoalmente, casa a casa (NOVO × V1 × VANILLA, zoom 6x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — exatos 60 tiles, diff v1×v2 = 2916 px

- **27 azuis, slot 8 (redesenho original, por função/posição):** cumeeira (83, 1, 2), faixa/inclinação (16, 17, 18), inclinação (32, 33, 34), beiral (48, 49, 50), parede/base (64, 65, 66, 80, 81, 82), porta com lintel amarelo + maçaneta (258, 259, 274, 275, 290, 291) e janela (19, 35, 51). Máscaras L1 preservadas.
- **33 amarelos, slot 5 (remapeamento, paleta intacta):** ouro rampa 6–12 + escuros 4/5, zero px de menta/verde (13/14/15). Tile 185 mantém o preenchimento v1 nos 4 px de base-0 (uso em L0).
- **L0 de 33/49 confirmado:** usados em L0 nas metas 91/92 (casa 6); arte v2 sem índice 0 (mín. 2 nos dois). Demais 372 tiles byte-idênticos à v1. Diff de render novo×v1 = 23.167 px a 1x, todo dentro das 7 casas, 0 px fora.

## O que a folha mostra

- **6 casas azuis:** cumeeira clara com costura, faixa de acabamento, inclinação com painéis e fiadas, beiral com sombra, porta azul com lintel amarelo e maçaneta laranja, janela de 4 vidros. Na v1: retângulo de padrão e porta apagada. A larga (azul 4) tem duas janelas + porta central, todas legíveis, telhado contínuo nas 5 colunas.
- **Casa amarela:** colunas e telhado dourados com costura escura, faixa dourada, letreiro azul-escuro com faixa clara, porta de ripas douradas e janela com 2 vidros no térreo. Na v1: menta lavado, sem contorno.

## Verificação

**38/38 PASS** no pacote e em cópia isolada com rebuild. Bins byte-idênticos à base e à v1, 16 paletas byte-idênticas à v1. Zero `__pycache__`/`.pyc`.

## Ressalvas

1. **Fiadas não desencontradas:** a inclinação usa ritmo regular de 8 px (mesmo tile 33 nas duas fileiras); desencontrar exigiria segundo tile de inclinação ou metatile novo — fora do escopo por-tile. Na folha o telhado lê bem, mas o ritmo regular é visível de perto.
2. Telhado azul um tom mais claro que o vanilla (rampa do autor/Q3, já apontado na v1) — provisório até o mGBA.
3. Casa amarela é remapeamento de índices do layout da base, não arte nova — a textura salpicada do térreo continua a mesma, só recolorida.
4. Sem teste em mGBA/build; crédito provisório CraftMC/João Gabriel mantido.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-lilycove-v2.md` + `lilycove-v2-folha-predio-a-predio.png` + `fase2-lilycove-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
