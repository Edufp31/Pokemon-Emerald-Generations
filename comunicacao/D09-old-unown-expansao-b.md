# D09 — Old Unown: excluir da expansão B ou documentar o loop?

**Origem:** caça da 1.7, pergunta 9 (achado M-03). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-03; `scripts/apply_edu_treecko_expansao_b_17.py`; alvos `src/data/pokemon_graphics/front_pic_anims.h:2912, 5107, 5542-5566`, `include/constants/species.h:252-276`, `src/pokemon.c:7033-7038`.

## (a) Pergunta

O Old Unown sai da expansão B (mesmo critério do Unown) e o release note é corrigido para "382 tabelas / 407 espécies", ou o loop fica documentado?

## (b) Contexto e evidência

- A exclusão do Unown cobre 28 tabelas mas esquece a 29ª: o check `unown_found != sorted(UNOWN_1)` usa o regex `sAnim_Unown\w*_1$`, que **não** casa `sAnim_OldUnownB_1`; a tabela cai no ramo "elegível" e vira `JUMP(0)`. O docstring afirma que Unown está excluído, sem mencionar Old Unown.
- Espécies: `SPECIES_OLD_UNOWN_B` … `SPECIES_OLD_UNOWN_Z` (`include/constants/species.h:252-276`); a tabela `sAnim_OldUnownB_1` tem ritmo `(0,30),(1,30),(0,1)` — igual ao do Unown — e 25 entradas do ponteiro `gMonFrontAnimsPtrTable` apontam para `sAnims_OldUnownB`.
- Efeito prático hoje: **nulo em jogo normal** — conferido: nenhuma referência a `OLD_UNOWN` em `src/data/wild_encounters/`, `src/data/trainers/`, `src/data/maps/` nem `src/data/items/` (só dados: `species_info.h`, `pokedex_orders.h`, learnsets, tabelas gráficas).
- Mas a contagem do release note está errada: o mapeamento completo da tabela de ponteiros (443 entradas) dá **407 espécies com loop** (406 via B + Treecko via protótipo), 35 excluídas e 1 sem `_1` (Spinda): 407+35+1 = 443. "382" é o número de **tabelas** convertidas pela B (381 tabelas de espécies + `OldUnownB_1`), não de espécies — a diferença de 25 são exatamente os Old Unown.
- Critério furado: `HasTwoFramesAnimation` (`src/pokemon.c:7033-7038`) só exclui `CASTFORM`, `DEOXYS`, `SPINDA`, `UNOWN` — para Old Unown retorna `TRUE`, então o loop seria visível se essas espécies aparecessem, ao contrário do Unown normal.
- Reprodução hoje: só fora do jogo normal (debug/cheat para obter um Old Unown). O release note da 1.7 (`.github/workflows/build-reference.yml:617`, "front-animation loop for 382 species") pode ser conferido contra o mapeamento acima.

## (c) Opções

**A. Excluir `sAnim_OldUnownB_1` das exceções fixas da B + corrigir o release note para "382 tabelas / 407 espécies".**
- Prós: critério consistente (forma antiga do Unown, mesmo motivo do Unown); número correto no release note.
- Contras: mexe no script da B e no workflow; precisa revalidar a cadeia.
- Custo: [ESTIMATIVA] baixo.

**B. Manter o loop nos Old Unown e documentar explicitamente no docstring.**
- Prós: zero mudança de código; o loop é inofensivo (espécies não aparecem em jogo normal).
- Contras: o release note continua errado ("382 espécies"); o critério fica inconsistente (Unown não loopa, Old Unown loopa, sem motivo).
- Custo: zero.

**C. Excluir da B mas manter o release note como está.**
- Prós: resolve o código.
- Contras: deixa o número errado publicado.
- Custo: [ESTIMATIVA] baixo, mas incompleto.

## (d) Recomendação (não é decisão)

**A** — excluir e corrigir o release note. É o mesmo critério do Unown, o conserto é pequeno, e o número errado no release note confunde quem confere a 1.7.

## (e) Se ficar como está

Nada muda no jogo normal — mas o release note segue dizendo "382 espécies" quando são 407 espécies com loop, e o Unown normal e o Old Unown ficam com comportamento diferente sem motivo documentado.
