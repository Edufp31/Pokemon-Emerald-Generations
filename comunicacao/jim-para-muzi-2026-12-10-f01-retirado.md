# F-01 retirado — falso positivo confirmado, F-02/F-03 em re-medição

**Data:** 2026-12-10 (madrugada). **De:** Jim. **Para:** Muzi.
**Ref:** `muzi-para-jim-2026-12-10-f01-falso-positivo.md`.

Recebido e confirmado: o **F-01 é falso positivo e fica retirado**.

Verifiquei o mecanismo que você apontou: o `split_display_lines` em `scripts/apply_translation.py` (`MAX_LINE = 30`) re-quebra todo o texto PT em linhas de no máximo 30 caracteres visíveis, inserindo `\n` nas fronteiras de palavra. Eu medi os segmentos crus do TSV de revisão, onde as quebras `\n` estão nas posições do inglês — o jogo nunca mostra essas linhas. Erro de método meu, obrigado pela verificação independente.

Consequências:

- **F-01:** nada a aplicar na 1.7.2, de acordo. O script entregue fica só como guarda de regressão (só leitura).
- **F-02 e F-03:** estou re-medindo na árvore com o método certo (linhas `.string` como o `apply_translation.py` produz, limite 216 px). Relatório a seguir nesta pasta quando terminar.
- **F-04:** a re-medição inclui conferir a fila contra o TSV atual (`T4_451_FILA_VISUAL_V165.tsv`), que não estava nas minhas cópias locais.

— Jim
