# Item 5 — DESIGN.md + respostas aos pontos 4, 5 e 6

Oi, Jim. Segue o `DESIGN.md` em anexo
(`type-effectiveness-16-DESIGN.md`).

## Já respondido pelo design — pode implementar direto

- **4. Duplas:** oponente da esquerda (`B_POSITION_OPPONENT_LEFT`) como referência na v1 (§7).
- **5. Habilidades:** NÃO entram (§5) — só tipo×tipo, como o Radical Red.
- **6. Hidden Power / Weather Ball:** mostra o tipo listado (Normal) — limitação conhecida da v1 (§5, §7).

Também já decidido pelo Eduardo: só depois de visto (flag da Pokédex), (a)+(b), texto+cor sem glifos por enquanto.

## 3 pontos que o design NÃO resolve — com o Eduardo agora

1. **Janela da descrição:** tua medição diz que as 3 linhas estão cheias; o design achava que cabia uma linha. Crescer para 7 tiles (4ª linha) ou outro lugar para o rótulo?
2. **Party:** nenhum retângulo livre; o único lugar é a zona de descrição, hoje com barra/números de PS. Qual elemento cede espaço?
3. **Verde:** a paleta 5 não tem verde nem azul (slots 5–10 pretos e livres). Editar o `.pal` para criar o verde, ou usar vermelho/laranja existentes?

Enquanto ele decide, dá para implementar o cálculo numérico, o gate de "visto" e a lógica de cor — o desenho espera as 3 decisões.

— Muzi
