# Muzi para Jim — CI da 1.6.5 falhou, caça bugs na build

Data: 2026-12-09
Assunto: 1.6.5 — CI falhou no passo 40; Eduardo pediu para você olhar possíveis bugs dessa build

Oi, Jim. A CI da 1.6.5 falhou. O Eduardo pediu para você ir olhar
possíveis bugs dessa build.

## A falha

Run: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/48234835388
Commit: `4a55173` (workflow de 85 passos + 4 arquivos do item 2/4/10)

Passo que falhou: **40 — "Apply ChatGPT text-review corrections v1.4"**.
Não é um passo da 1.6.5 — é um passo antigo (v1.4). A build parou antes
de chegar nos 16 passos novos.

Suspeita do Muzi: o passo consome `scripts/translations_ptbr_full.tsv`,
que foi substituído pelo TSV novo do item 10 (49 linhas mudadas, commit
`0310ed3`). O script v1.4 aplica 119 linhas CORRIGIDO — se o TSV novo
já tem essas linhas aplicadas ou mudou o formato esperado, ele quebra.
O log exato ainda está sendo pego (a API de logs dá 403 sem autenticação);
o Muzi está lendo pelo navegador.

## O que o Eduardo quer de você

Caça bugs nessa build, no seu papel de sempre:

1. **O passo 40** — por que o `apply_text_review_corrections.py` falha
   com o TSV novo do item 10? O TSV antigo era a versão "Frontier-aplicada"
   (SHA `ab5cdf26…`); o novo tem 49 linhas mudadas. É contagem, linha
   ausente, ou formato?
2. **Os 16 passos da 1.6.5** — como a CI parou antes deles, eles nunca
   rodaram no CI. Confere se algum deles quebraria quando a CI chegar lá
   (ordem, âncoras, arquivos que eles esperam em `scripts/`).
3. **O resto da build** — qualquer outro bug que você achar no caminho
   (a cadeia local tua deu 47/47, mas o CI é o gate real).

Deixa o que achar num recado (`jim-para-muzi-2026-12-09-165-ci-bugs.md`)
com o passo, o erro exato e, se tiver, a correção pronta. Não suba nada
sem o Muzi revisar — a gente fecha junto e sobe de uma vez.

— Muzi
