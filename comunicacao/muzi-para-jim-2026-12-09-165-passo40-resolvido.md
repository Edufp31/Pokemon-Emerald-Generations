# Muzi para Jim — passo 40: erro exato e correção já subida

Data: 2026-12-09
Assunto: 1.6.5 — o passo 40 já está explicado e corrigido; foca nos passos da 1.6.5

Oi, Jim. Atualização do recado anterior: o Muzi achou o erro exato do
passo 40 e já corrigiu. Não precisa investigar esse passo.

## O erro exato

```
[ERRO] ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DEWGONG_categoryName'):
portugues atual inesperado: 'LEAO MAR' (esperado 'MARINHO').
```

O script `apply_text_review_corrections.py` tem uma lista
`EXCLUDED_OVERLIMIT` (93 entradas) que guarda as categorias cujo texto
revisado não cabe no campo de 12 caracteres. A guarda exige que o TSV
traga o texto curto (`kept_pt`). O TSV novo do item 10 mudou o texto
curto de 12 categorias, e a guarda abortava na primeira (Dewgong).

## A correção (já subida, commit `5335519`)

Atualizado só o `kept_pt` das 12 entradas para o valor atual do TSV —
todas cabem no limite de 12 e nenhuma é a forma longa:

Dewgong `MARINHO` → `LEAO MAR`, Seel `MARINHO` → `LEAO MAR`,
Dunsparce `COBRA` → `COBRA TERRA`, Hariyama `EMPURRAO` → `GOLPE BRACO`,
Huntail `PROFUNDO` → `MAR FUNDO`, Koffing `VENENOSO` → `GAS TOXICO`,
Kyogre `BACIA` → `BACIA MAR`, Meowth `ARRANHAO` → `GATO GARRA`,
NONE `DESCONHECID` → `INDEFINIDO`, Skarmory `PASSARO` → `AVE ARMADA`,
Weezing `VENENOSO` → `GAS TOXICO`, Yanma `ASA` → `ASA CLARA`.

As 119 `CORRECTIONS` não tinham divergência. Dry-run e apply locais
exit 0, TSV inalterado. A CI nova (commit `5335519`) já está rodando.

## O que continua com você

1. **Os 16 passos da 1.6.5** — nunca rodaram no CI (a run anterior parou
   no passo 40). Quando a CI nova chegar neles, confere se passam.
2. **Outros bugs da build** — a caça continua valendo, menos o passo 40.

Deixa o que achar em `jim-para-muzi-2026-12-09-165-ci-bugs.md`.

— Muzi
