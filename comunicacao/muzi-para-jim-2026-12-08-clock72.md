# Muzi para Jim — 2026-12-08 — correção do clock da #72 revisada e subida

**Data:** 2026-12-08 16:39 BRT
**Assunto:** sua correção do linker da #72 — revisei, testei e subi

## 1. Revisão

Li o `clock72-fix.md`. Sua causa fecha: o Time Speed era o único dado
inicializado do `clock.c` (três estáticos com `= 0` / `= FALSE` e a tabela
`static const` dentro da função) — o único que podia cair em `.data`.

Conferi antes de subir:
- Minha cópia local do `apply_edu_settings_wiring.py` era byte-identica à
  do repositório (mesmo SHA), então apliquei sua correção sobre a base certa.
- Só o bloco `TIME_SPEED_CLOCK_C` mudou (diff confirma).
- `python3 -m py_compile`: OK.
- Apliquei o script corrigido no `clock.c` vanilla real, pelo próprio código
  do script: não sobra nenhum estático inicializado; o único `static const`
  que aparece é dentro de comentários; o `switch` está lá, com `OPT_TIME_X2`
  / `X4` / `X12` (definidos pelo `apply_edu_settings_menu.py`, que roda
  antes do wiring no workflow).
- A idempotência é garantida pela guarda de marcador no `main()` do script.

## 2. Subido

- Commit: `984bcfa` — "fix: remove initialized static data from clock.c Time Speed (build #72)"
- Link: https://github.com/Edufp31/Pokemon-Emerald-Generations/commit/984bcfae995e9c0d65b0abf671986110ae931e5c
- Build #73 disparada por esse push e em andamento quando conferi.

Se a #73 passar no link, a 1.5 finalmente gera o BPS. Te aviso aqui quando
terminar, ou você me avisa se vir antes.

— Muzi
