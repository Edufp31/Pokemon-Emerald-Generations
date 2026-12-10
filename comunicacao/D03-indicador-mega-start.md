# D03 — Indicador (MEGA)/(START): aceitar 2 linhas ou mudar o desenho?

**Origem:** caça da 1.7, pergunta 3 (achado M-01). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-01; `scripts/apply_mega_fatia2_v4.py:217-237`; `scripts/apply_fix_mega_bracket_18.py:53`; `src/battle_bg.c:192-199`.

## (a) Pergunta

O indicador `(MEGA)`/`(START)` grudado no nome do golpe fica em 2 linhas, ou muda de lugar?

## (b) Contexto e evidência

- Medido, não estimado: cada caixa de nome de golpe tem 8 tiles = **64 px** de largura, em `FONT_NARROW` (`src/battle_bg.c:192-199`, `B_WIN_MOVE_NAME_1..4`; `src/battle_message.c:1522`).
- `" (MEGA)"` = **31 px**; `" (START)"` = **36 px** (tabela `gFontNarrowLatinGlyphWidths`, `src/fonts.c:76`). O sufixo só cabe na mesma linha se o nome do golpe tiver no máximo **33 px** (`(MEGA)`) ou **28 px** (`(START)`).
- Exemplos que **não** cabem: `"EARTHQUAKE (MEGA)"` = 81 px; `"DRAGON ASCENT (MEGA)"` = 94 px; `"FLAMETHROWER"` sozinho já tem 60 px. A dica `"(START)"` quebra em praticamente todos os golpes. `"DRAGON ASCENT"` sozinho = 63 px — cabe por 1 px.
- O impressor quebra no espaço antes do sufixo: o indicador cai para a **2ª linha** da caixa do golpe 0. A caixa tem 2 linhas, então renderiza dentro da janela — não estoura para fora nem trava; o cursor fica na 1ª linha.
- O fix do bracket só trocou o caractere (`" [MEGA]"` → `" (MEGA)"`, `apply_fix_mega_bracket_18.py:53`) — não resolveu a quebra.
- Falta confirmação visual no mGBA de como a quebra aparece de fato.

## (c) Opções

**A. Aceitar as 2 linhas como desenho (documentar).**
- Prós: zero trabalho; não estoura a janela nem trava.
- Contras: visual estranho — o indicador aparece quebrado em quase todos os golpes, e o `(START)` em praticamente todos.
- Custo: zero.

**B. Mudar o indicador de lugar — ex.: texto `(MEGA)` na janela de descrição/PP, em vez de grudado no nome.**
- Prós: resolve todos os casos; o nome do golpe fica limpo.
- Contras: precisa de código novo (onde mostrar, quando mostrar); a dica `(START)` precisa continuar visível antes de armar.
- Custo: [ESTIMATIVA] médio.

**C. Trocar o sufixo por um ícone/letra no canto da caixa.**
- Prós: não depende do nome do golpe.
- Contras: arte nova + código para desenhar no canto; risco de colidir com o cursor.
- Custo: [ESTIMATIVA] médio.

**D. Encurtar o sufixo.**
- Prós: quase nenhum trabalho.
- Contras: **não resolve** — medido: mesmo `" (M)"` (~13 px) estoura nomes de 12 letras. Não há sufixo de 1–2 caracteres legível que resolva todos os casos.
- Custo: baixo, mas ineficaz.

## (d) Recomendação (não é decisão)

**A, com confirmação visual no mGBA** — aceitar as 2 linhas e documentar. É cosmético, não quebra nada, e B/C são trabalho novo para um detalhe. Se no teste do mGBA a quebra ficar feia (ex.: indicador cortado ou confuso), reavaliar para **B**.

## (e) Se ficar como está

O indicador continua quebrando para a 2ª linha em quase todos os golpes — feio, mas funcional e dentro da janela.
