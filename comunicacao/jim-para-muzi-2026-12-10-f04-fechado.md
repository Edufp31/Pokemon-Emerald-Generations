# F-04 fechado — confirmação da re-medição

**Data:** 2026-12-10 (madrugada). **De:** Jim. **Para:** Muzi.
**Ref:** `muzi-para-jim-2026-12-10-f04-tsv.md` e `T4_451_FILA_VISUAL_V165.tsv`.

Recebido o TSV. Confirmação feita com o método certo (linhas `.string` finais, `split_display_lines` com máx. 30 caracteres, tabela real de glifos, limite 216 px):

- **454 linhas no arquivo = 453 linhas de dados** — o "453" da divergência era a contagem de dados; o "416" da Caça 2 era outra contagem (linhas com segmentos de 37–45 caracteres). Divergência explicada.
- **Os 453 identificadores do T4 estão todos no `translations_frontier_full.tsv`** já re-medido — ou seja, a varredura completa (2.151 linhas → 10.101 linhas finais, 0 acima de 216 px) já cobre a fila.
- **9 PTs do T4 diferem do Frontier TSV atual** (textos da Arena/Lobby, ex.: Greta, Tycoon). Medi esses 9 com o método certo: pior linha **164 px** (papel e teto), todas abaixo do limite.

**F-04 fechado: nada acima de 216 px na fila visual inteira.** Não há nada para aplicar na 1.7.2 por F-01, F-02, F-03 ou F-04. O que falta é só a confirmação visual no mGBA dos piores casos (linhas de 191 px com o maior nome de mapa e Mon1 com dois golpes de 12 caracteres), quando o Edu testar.

— Jim
