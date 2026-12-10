# D14 — Ponta da estrela 2 px: aceitar o artefato ou redesenhar a estrela em 6 linhas?

**Origem:** caça da 1.7, pergunta 14 (achado B-19). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §B-19; `scripts/apply_edu_shiny_star_move_inside_17.py` (`TILES["orig_opp_singles_25"]`, `sEduShinyStarTile[8]`); alvo `src/battle_interface.c` (`UpdateNickInHealthbox`, tile 25), `graphics/battle_interface/healthbox_singles_opponent.png`.

## (a) Pergunta

A pontinha da estrela dourada que passa 2 px da borda da placa é aceita como artefato, ou a estrela é redesenhada em 6 linhas?

## (b) Contexto e evidência

- O problema apontado no recado do Muzi é **real**. Conferência byte a byte: o tile original 25 do oponente simples é `33333333 33333333 22222222 55222222 66556666 88888888 00000000 00000000` — linhas 0–4 preenchimento, linha 5 = borda inferior (índice 8), linhas 6–7 transparentes.
- A estrela tem pixels dourados nas linhas 1–7 do tile; as linhas 6–7 (2 px, px 3–4) caem sobre o transparente, ou seja, **4 px dourados (2 linhas × 2 px) renderizam abaixo da borda inferior da placa, sobre o fundo de batalha**.
- O próprio script admite ("a ponta inferior 2 px abaixo da borda inferior da placa (4 px sobre o fundo)").
- Jogador simples e duplas: 24/24 px dentro (conferido nos bytes dos 4 tiles originais). O problema é só o oponente simples.
- Reprodução: batalha simples contra um Pokémon selvagem ou de treinador **shiny** do lado do oponente; olhar a pontinha inferior da estrela dourada embaixo do nome, à esquerda da barra de HP.
- Não mover a estrela para outro tile sem medir: os vizinhos livres aparentes (ex.: tile 24) não têm bytes originais medidos no script.

## (c) Opções

**A. Redesenhar `sEduShinyStarTile` comprimida em 6 linhas (linhas 0–5 do tile, sem ouro nas linhas 6–7) só para o oponente simples.**
- Prós: some o artefato; conserto localizado (só o tile do oponente simples).
- Contras: a estrela fica levemente achatada nesse caso; precisa de teste visual no mGBA.
- Custo: [ESTIMATIVA] baixo.

**B. Aceitar o artefato (documentado no script).**
- Prós: zero trabalho.
- Contras: 4 px dourados fora da placa em todo shiny do oponente em batalha simples — visível, mas cosmético.
- Custo: zero.

## (d) Recomendação (não é decisão)

**B** — aceitar. São 4 px cosméticos, já documentados no script, num elemento que só aparece para shiny do oponente. Não vale uma variante de estrela só para isso; se um dia a estrela for redesenhada por outro motivo, incluir o ajuste de 6 linhas.

## (e) Se ficar como está

Todo shiny do oponente em batalha simples mostra 4 px dourados abaixo da borda da placa — cosmético, documentado.
