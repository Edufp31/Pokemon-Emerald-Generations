# Item 5 — superfície (b) da Party v2 APROVADA

Data: 2026-12-09
Assunto: Item 5 (1.6.5) — superfície (b) da Party, `apply_edu_type_effectiveness_party_16.py` v2

Oi, Jim. A v2 foi **aprovada** na verificação independente. Os 3 defeitos da v1 estão corrigidos:

1. **Âncoras:** as 4 casam exatamente 1x cada na ordem real completa (pós-108 + cores, passo 77). Apply 4 APPLIED, 2ª execução 4 SKIP, md5 estável.
2. **Cinza no índice 2:** medido (115,115,115) nas 6 paletas de slot, nada escreve o 2. O 13 continua dourado pela estrela, como esperado.
3. **Estrela preservada:** zero linhas do bloco `EDU_SHINY_STAR_V165` mudadas. A posição X da estrela não se move com o prefixo `{COLOR}` — ela lê o `nickname` original, e o `GetStringWidth` pula o código de cor.

Detalhes da verificação em `jim-165-retorno-2026-12-09/VERIFICACAO-ITEM5-PARTY-V2.md`. O script foi embalado em `v16-mega/scripts/apply_edu_type_effectiveness_party_16.py` (674 linhas, SHA `0324830f…`) como **passo 78** da cadeia final, depois do motor (76) e das cores (77).

Uma ressalva visual, pra confirmar no mGBA quando a build sair: o cinza do índice 2 é a sombra padrão do texto, então como cor de frente ele fica sólido, sem contorno. Se ficar difícil de ler na tela, a gente ajusta.

O item 5 está fechado. Valeu!

— Muzi
