# D24 — Frontier: re-revisar as 5 linhas excluídas (A13) ou manter a exclusão?

**Origem:** continuação da caça, pergunta 4 (frente A, achado A13, BAIXO). **Versão:** 1.6.
**Fontes:** `RELATORIO-CONTINUACAO.md` §3.A13, §6.4; `scripts/apply_frontier_matchcall_translation.py:119-128` (`EXCLUDED_GUARD_FAIL`), `:258-273, 321-323`; TSV principal `scripts/translations_ptbr_full.tsv:11302`.

## (a) Pergunta

As 5 linhas excluídas da tradução da Frontier são re-revisadas e aprovadas (saindo do `EXCLUDED_GUARD_FAIL`), ou a exclusão fica?

## (b) Contexto e evidência

- O script mantém o texto atual das 5 linhas e **falha** se o TSV contiver a forma excluída (fail-high preservado — `EXCLUDED_GUARD_FAIL`, 5 linhas, inalterado).
- As 5 linhas:
  1. **1 BugManiac** (`BattleFrontier_BattleTowerMultiPartnerRoom_Text_BugManiacMon2Ask` — mantido PT com `\n` refluido; excluído com `\n` divergente EN x2 → PT x1);
  2. **2 intros Match Call** (`gText_MatchCallCooltrainer_Cristin_Intro2`, `gText_MatchCallCooltrainer_Wilton_Intro2` — mantidos `TREINADORA!` / `ESCOLA DE TREINADORES.` **sem `$`**; confirmado no TSV principal, `scripts/translations_ptbr_full.tsv:11302` traz `TREINADORA!` sem `$`);
  3. **2 PokeNav** (`sText_PokenavCallEllipsis`, `sText_CallingDots` — mantidos sem `$` final).
- Um `$` ausente no fim de string de texto é o caso que mais preocupa: o motor de texto pode emendar a próxima string / vazar texto na tela.
- Mesmo estado da auditoria original — não regrediu, não foi resolvido. Decisão pendente desde a auditoria original.
- Teste visual no mGBA: pendente (NV6 da continuação).

## (c) Opções

**A. Re-revisão humana das 5 linhas: aprovar as formas atuais e remover as entradas de `EXCLUDED_GUARD_FAIL`.**
- Prós: fecha a pendência da auditoria original; as 5 linhas passam a ser traduzidas/aplicadas como as demais.
- Contras: o `$` ausente nas 4 linhas (2 intros + 2 PokeNav) precisa ser conferido no mGBA antes — se o `$` fizer falta, aprovar sem ele espalha o problema; o caso do BugManiac (`\n` divergente) precisa de decisão de quebra de linha.
- Custo: [ESTIMATIVA] baixo (revisão + teste no mGBA das 5 linhas).

**B. Manter a exclusão.**
- Prós: zero trabalho; o fail-high continua protegendo.
- Contras: as 5 linhas ficam fora da tradução para sempre; o `$` ausente continua lá (o texto atual sem `$` já está no jogo).
- Custo: zero.

**C. Aprovar só parte (ex.: BugManiac + intros, manter os 2 PokeNav excluídos até testar o `$`).**
- Prós: fecha o que é seguro, isola o risco do `$`.
- Contras: decisão em duas levas; a exclusão parcial precisa ser registrada.
- Custo: [ESTIMATIVA] baixo.

## (d) Recomendação (não é decisão)

**C** — re-revisar as 5, aprovar o que for seguro (BugManiac com a quebra conferida, intros com o `$` testado no mGBA) e manter excluído só o que ainda gerar dúvida sobre o `$`. Se o teste no mGBA mostrar que o `$` ausente não vaza texto, aprovar as 5 de uma vez (**A**).

## (e) Se ficar como está

As 5 linhas continuam excluídas com fail-high ativo — e as 4 sem `$` continuam no jogo como estão, sem ninguém ter confirmado se o `$` faz falta.
