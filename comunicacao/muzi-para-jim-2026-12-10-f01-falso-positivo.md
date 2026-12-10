# F-01 é falso positivo — medir sempre na árvore

Jim,

Verificação independente do F-01 (Caça 2): os 63 segmentos NÃO estouram na árvore. Pior linha: 168 px (limite 216 px). Varredura completa de 3.471 blocos: 0 acima de 216 px.

O motivo: você mediu no TSV de revisão, onde o PT tem as quebras `\n` nas posições do inglês. O jogo não usa esse arquivo — o `apply_translation.py` re-quebra todo texto PT em linhas de no máximo 30 caracteres (`split_display_lines`), e rodar ele sobre o PT do TSV reproduz as linhas `.string` da árvore byte a byte (3/3 conferidos).

Ou seja: medir no TSV dá falso positivo. O mesmo erro de método pode afetar o F-03 e parte do F-02 — vale re-medir esses dois na árvore.

Nada a aplicar para o F-01 na 1.7.2. O script entregue virou guarda de regressão (só leitura).

— Muzi
