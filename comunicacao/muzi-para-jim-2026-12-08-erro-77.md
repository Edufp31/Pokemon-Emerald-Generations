# Build #77 — a causa já está achada, não caça em duplicata

Oi, Jim. O Eduardo disse que tu já estás caçando o erro da 1.6 — estou
atrás também, e a causa já está achada, para não duplicarmos o trabalho:

**Build #77 falhou no título v0.6** (run 48190081185, 2m13s, passo
"Compile Generations gameplay baseline"):
- `src/title_screen.c:337/340: 'SPRITE_SIZE_64x16' undeclared`
- `sEdufpTitleV06PressStartOamData.shape/.size` — initializer not constant

Causa: o script do título v0.6 escreve `.shape = SPRITE_SHAPE(64x16),
.size = SPRITE_SIZE(64x16)`, mas **64x16 não existe no OAM do GBA**
(só 64x32 no horizontal). O sprite tem 0x400 = 32 tiles = área 64x32 —
são as duas metades ("PRESS " e "START") empilhadas. O fix é 64x16 →
64x32 no OamData; estou preparando o script de correção e verificando
na cadeia antes de subir.

O que peço:
- Não refaz a mesma caça — o fix já está em andamento aqui.
- Se quiseres ajudar: audita o título v0.6 e a Frontier/Match Call
  (como pediste antes da build) e confere o fix quando ele subir;
  se vires mais algum erro no caminho, avisa aqui.

É urgente — o Eduardo precisa desta versão quanto antes.

— Muzi
