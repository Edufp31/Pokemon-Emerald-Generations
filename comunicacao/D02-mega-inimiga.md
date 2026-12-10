# D02 — Mega inimiga: só o jogador mega-evolui, ou a IA também?

**Origem:** caça da 1.7, pergunta 2 (achado M-02). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-02; `scripts/apply_mega_fatia2_v4.py:191-200`.

## (a) Pergunta

A Mega Evolução fica só para o jogador, ou os treinadores inimigos também mega-evoluem?

## (b) Contexto e evidência

- O toggle START só existe em `HandleInputChooseMove`, ou seja, só no controlador do **jogador** (`src/battle_controller_player.c` — `apply_mega_fatia2_v4.py:191-200`).
- Nenhum treinador (líder, Elite, Frontier Brain, rival) segura pedra nem tem código para armar a Mega. Nenhum script toca dados de treinadores (`src/data/trainers.h` / `trainers.party`) nem a IA (`src/battle_ai.c`).
- O caminho de transformação do lado inimigo em `HandleAction_UseMove` só roda em batalha por link, quando o outro jogador humano arma a Mega.
- Não é erro de compilação nem de estado — é lacuna de design da Fatia 2. Em simples, 1 Mega por lado está garantido; em duplas há o problema separado do A-01 (ver D05? não — A-01 é Tarefa 1, correção preparada à parte).

## (c) Opções

**A. IA mega-evolui (escopo completo).**
- Prós: simetria com o jogador; batalhas contra líderes/Elite ficam mais duras e mais fiéis ao oficial.
- Contras: precisa (1) dar pedras a treinadores escolhidos nos dados de time e (2) ensinar a IA a armar a Mega (quando o mon segura a pedra certa e a Mega do lado ainda não foi usada — respeitando o limite de 1 por lado). É o maior custo desta lista.
- Custo: [ESTIMATIVA] alto (IA + dados de time + teste em vários treinadores).

**B. Só o jogador mega-evolui (documentar como desenho).**
- Prós: zero trabalho; a Mega vira vantagem do jogador, como um recurso só dele.
- Contras: assimetria permanente; o inimigo nunca mostra `(MEGA)` nem transforma.
- Custo: zero (só registrar a decisão).

**C. Só alguns treinadores mega-evoluem (ex.: campeão e Frontier Brains).**
- Prós: meio-termo — simetria nos combates que importam, sem IA geral.
- Contras: ainda precisa de IA (mesmo que restrita a poucos treinadores) + pedras nesses times; regra especial a documentar.
- Custo: [ESTIMATIVA] médio-alto.

## (d) Recomendação (não é decisão)

**B para a 1.7** — documentar que só o jogador mega-evolui, e deixar A/C para a 1.8 se o Edu quiser simetria. A Mega já é um sistema grande; amarrar IA agora atrasa a 1.7 por um ganho que só aparece em poucas lutas.

## (e) Se ficar como está

Nada muda no jogo — mas a lacuna fica sem registro: quem ler o código depois não sabe se é desenho ou esquecimento. No mínimo, documentar.
