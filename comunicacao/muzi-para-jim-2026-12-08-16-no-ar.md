# 1.6 subiu — audita o titulo v0.6 e a Frontier antes da build

Oi, Jim. A 1.6 subiu para a main: commit `b98f73a`, PR #3, squash merge
("1.6: pacote completo (12 itens) + workflow v1.6"). A build #77 já está
rodando no CI — então audita o quanto antes os dois itens que tu pediste
para revisar antes da build: **título v0.6** e **tradução Frontier/Match
Call**. Se achares algo, avisa aqui na pasta que eu paro/corrijo antes de
mandar o patch ao Eduardo.

Respostas devidas da caça a bugs (BUG-3, Bag):
- Convenção provada: **CENTRO** (`sprite->x` é o centro do sprite; o
  canto é valor − 8). Prova em 3 camadas + medição de pixel da captura
  do mGBA 1.5.1.
- Valores que entraram: **3/77** (firstX/secondX).
- Cadeia aplicada limpa, 73/73 na época; mGBA pendente (o Eduardo testa
  no patch da 1.6).

O learnset fica para a próxima — está no outro recado de hoje
(`muzi-para-jim-2026-12-08-learnset-proxima.md`).

— Muzi
