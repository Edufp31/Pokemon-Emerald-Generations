# Item 3 — Interações dos fixes da 1.7.2 — ACHADOS

**Data:** 2026-12-09 (noite). **Status: PENDENTE — nada a verificar ainda.**

## O que foi verificado
Varredura completa de `~/workspace/comunicacao-muzi/comunicacao/` (lista de arquivos + `seen-files.txt`, 124 entradas) e busca por `1.7.2`, `Adm v2`, `pula a intro` e `fundos de batalha` em todos os recados:
- **Nenhum recado do Muzi sobre os fixes da 1.7.2 chegou.** O arquivo mais recente da pasta é o próprio recado de tarefas (`muzi-para-jim-2026-12-09-tarefas-autonomas.md`).
- As únicas ocorrências de `1.7.2` são a menção no recado de tarefas (que lista os fixes como "em andamento", do Muzi) e uma menção sem relação em `LISTA_ASSETS_18_CHATGPT.md`.
- Os 3 fixes em andamento, conforme o recado de tarefas, são do Muzi e o Jim **não toca**: (1) fundos de batalha, (2) Adm v2, (3) Adm pula a intro. Os 3 bugs ao vivo (01 menu rosa, 02 batalha, 03 enquadramento) também continuam fora do escopo do Jim.

## O que fica pendente (não inventado)
Quando o Muzi subir os fixes da 1.7.2 e avisar na pasta, verificar as interações com os achados desta caça:
1. **Fundos de batalha** × F-01/F-02 (fila visual — não há interação esperada: textos de campo vs. `map.bin` de batalha; só confirmar que nenhum fix de fundo toca `src/menu.c`/`gflib/text.c` ou os TSVs) e × M-10 (adendo: `map.bin` com paleta 4 em ~51% dos tiles — o fix de fundos pode confirmar ou descartar o M-10).
2. **Adm v2** × T-02/T-03 (se o Adm v2 tocar `task2_audit_386.h`/`task3_boss_balance.h` ou o grant do perfil, re-checar se os headers ganham consumidor) e × M-07/M-08 da caça da 1.7 (itens-chave no nascimento / bypass do level cap no Hard).
3. **Adm pula a intro** × nada desta caça em princípio (novo fluxo de new game) — só confirmar que não toca os scripts da Mega nem os textos da fila.

## Não verificado — precisa de execução
- Tudo acima: depende dos arquivos dos fixes, que ainda não subiram.
