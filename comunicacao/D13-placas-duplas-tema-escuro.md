# D13 — Placas de duplas: redesenhar no tema escuro ou manter a arte antiga?

**Origem:** caça da 1.7, pergunta 13 (achado B-22). **Versão:** 1.7/1.8 (lotes).
**Fontes:** `RELATORIO.md` §B-22; `scripts/apply_lote1_l2_healthbox_18.py` (docstring "O que este script NAO instala"); alvo `graphics/battle_interface/healthbox_doubles_*.png`, `healthbox_safari.png`.

## (a) Pergunta

As placas de batalha em duplas (e Safari) são redesenhadas no tema escuro como as de simples, ou mantêm a arte antiga com a paleta nova?

## (b) Contexto e evidência

- As placas de simples ganharam arte nova (tema escuro, canto L2 de 27 px). As de duplas/Safari **não foram redesenhadas**: `healthbox_doubles_opponent/player.png` e `healthbox_safari.png` não estão no script do lote 1/L2.
- Com a paleta nova, a arte clara antiga vira placa escura de **moldura verde** e canto antigo de 34 px (o script da estrela confirma: "As placas de duplas nao foram redesenhadas pela L2 e mantem o canto antigo").
- O texto continua legível (15,59:1, segundo o docstring do L2), mas o visual fica inconsistente com as placas de simples.
- Correção de leitura: o recado do Muzi ("duplas ainda no estilo claro antigo") está impreciso — a arte é antiga, mas a paleta já as escurece.
- A estrela em duplas funciona sobre essa arte (tiles 16/17 medidos; 1 px da estrela sobre a reentrância da borda esquerda do oponente duplas, admitido no script como irrelevante).
- Reprodução: qualquer batalha em duplas (ex.: duplas no início do jogo / Torre de Batalha) e comparar a placa com a de uma batalha simples; Safari Zone para a placa do Safari.

## (c) Opções

**A. Redesenhar as placas de duplas/Safari no tema escuro (como as de simples).**
- Prós: visual consistente em todos os tipos de batalha; fecha o trabalho do lote 1/L2.
- Contras: arte nova (3 arquivos: doubles opponent, doubles player, safari) + integração + teste em duplas e Safari; a estrela em duplas precisa ser re-medida sobre a arte nova.
- Custo: [ESTIMATIVA] médio (arte + integração + teste).

**B. Manter a arte antiga com a paleta nova (moldura verde).**
- Prós: zero trabalho; texto legível (15,59:1).
- Contras: inconsistência visual permanente entre simples e duplas; moldura verde que não existe nas placas de simples.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — redesenhar. A inconsistência é visível em toda batalha em duplas, que é metade do jogo competitivo (e toda a Torre de duplas). É trabalho de arte, não de motor — o mesmo fluxo do lote 1/L2.

## (e) Se ficar como está

Duplas e Safari continuam com placa escura de moldura verde e canto antigo de 34 px, enquanto as simples usam o tema escuro novo de 27 px.
