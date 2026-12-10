# D12 — PC com 25 Unowns "??": excluir OLD_UNOWN_B–Z do grant ou aceitar os placeholders?

**Origem:** caça da 1.7, pergunta 12 (achado M-09). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-09; `scripts/apply_perfil_adm_17.py` (loop do PC); alvos `src/data/pokemon_graphics/front_pic_table.h:255-279`, `include/constants/species.h:257-281`.

## (a) Pergunta

Os 25 `OLD_UNOWN_B–Z` saem do PC do Adm (PC com 386), ou os sprites placeholder "??" ficam?

## (b) Contexto e evidência

- O loop do PC (`species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++`, `CreateBoxMonAt(..., 100, 31, ...)`) entrega 411 mons.
- O "411" é **386 espécies reais + 25 formas legadas `SPECIES_OLD_UNOWN_B`–`Z`** (`include/constants/species.h:257-281` — letras B–Z do Unown como espécies separadas, resto de pokeemerald vanilla; `SPECIES_UNOWN` é a letra A/base).
- Todas as 25 apontam para `gMonFrontPic_DoubleQuestionMark` — o sprite placeholder "??" (`src/data/pokemon_graphics/front_pic_table.h:255-279`, conferido no pin `ff218fc`). Ou seja, 25 dos 411 slots do PC (caixas 9–10, espécies 252–276) mostram "??" no lugar do Pokémon, tanto na caixa quanto em batalha/summary se o jogador usar um deles.
- Os dados delas existem (base stats em `species_info.h` via `OLD_UNOWN_SPECIES_INFO`, learnset em `level_up_learnset_pointers.h:255`, TMHM, coordenadas) — só o sprite é placeholder.
- Não é crash — é visual, mas muito visível num perfil feito para exibir a coleção.
- Reprodução: novo jogo `Adm` → abrir o PC → caixas 9–10 → 25 Unowns com sprite "??".

## (c) Opções

**A. Excluir `OLD_UNOWN_B–Z` do grant e documentar o PC como 386 espécies (411 − 25).**
- Prós: some o "??" do PC; conserto mínimo (só o loop do grant); número honesto.
- Contras: o PC do Adm deixa de ter "tudo" (25 slots a menos, todos placeholders).
- Custo: [ESTIMATIVA] baixo.

**B. Mapear as 25 para o sprite real do Unown correspondente.**
- Prós: PC completo e visual correto.
- Contras: exige arte/tabela — fora do escopo da frente; 25 entradas de sprite para espécies legadas que não aparecem em jogo normal.
- Custo: [ESTIMATIVA] médio-alto.

**C. Aceitar como conhecido e documentado.**
- Prós: zero trabalho.
- Contras: 25 "??" bem visíveis no perfil feito para exibir a coleção; quem testa acha que é bug de sprite.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — excluir do grant e documentar o PC como 386. As 25 são restos do vanilla que não aparecem em jogo normal; não vale arte nova para elas, e "??" no perfil de exibição é pior do que 25 slots a menos.

## (e) Se ficar como está

O PC do Adm mostra 25 Unowns "??" nas caixas 9–10 — e qualquer um deles usado em batalha/summary também aparece como "??".
