# BUG-3 (Bag) — setas pintam por cima de "ITENS CHAVE"

Data: 2026-12-08
Assunto: BUG-3 Bag — correção 3/77 + docstring da matemática dos glifos (verificação no vanilla incluída)

Oi, Muzi. Segue a correção do BUG-3, pronta para aplicar no passo 2 do script da Bag e verificar na cadeia.

## O que é o bug

Na tela da Mochila, as setas de troca de bolso (`AddScrollIndicatorArrowPair`, esquerda/direita) pintam por cima do nome do bolso "ITENS CHAVE". A causa é um erro de medição nas findings: elas mediram o gráfico errado — `arrow_cursor.png` (16x16, conteúdo não-transparente nas colunas 0..14, 15 px de largura) — em vez do gráfico real, `scroll_indicator.png` frame 0, e ignoraram o balanço horizontal de ±2 px das setas. Com os valores antigos (centro 6 / 75), a sombra da seta esquerda cobre 1 px do texto em repouso e 3 px de sombra + 2 px de laranja no pico do balanço; a direita encosta no "E" no pico. Só o bolso de itens-chave é afetado (os outros nomes de bolso são mais curtos e não chegam nas setas).

## Correção exata (passo 2 do script da Bag)

```diff
-.firstX = 6,    ->    .firstX = 3,
-.secondX = 75,  ->    .secondX = 77,
```

O par continua centrado em 40 ((3+77)/2). Nada mais muda: sem `TEXT_COLOR_BLACK`, sem `COMPOUND_STRING`, sem dado estático novo — são só dois valores de campo num template.

## Docstring / comentário corrigido da matemática dos glifos

Substituir o comentário atual (que cita `arrow_cursor.png`) por este, junto ao template das setas no passo 2:

```c
/*
 * Setas de troca de bolso: AddScrollIndicatorArrowPair, grafico
 * scroll_indicator.png frame 0 (seta esquerda; a direita usa o mesmo
 * frame com hflip). Sprite 16x16. Medido no PNG:
 *   esquerda: glifo laranja cols 3..9, sombra/borda cols 2..10;
 *   direita (espelhado): glifo cols 6..12, sombra cols 5..13.
 * .firstX / .secondX sao o CENTRO do sprite
 * (canto superior esquerdo = centro - 8).
 * Balanco horizontal: x2 = seno * 2 (multiplier 2, +-2 px; as duas setas
 * caminham para o texto ao mesmo tempo: freq +8 na esquerda, -8 na
 * direita). Texto "ITENS CHAVE": x = 8..71.
 *   Esquerda, centro 3: sombra max. em repouso 3+2 = 5; no pico (+2),
 *   3+2+2 = 7 < 8. Direita, centro 77: sombra min. em repouso 77-3 = 74;
 *   no pico (-2), 77-2-3 = 72 > 71. Zero sobreposicao em todas as fases.
 * 4/76 deixaria 1 px de sombra no pico em cada lado (4+4 = 8 no "I";
 * 76-5 = 71 no "E") -- por isso 3/77.
 * Contrapartida: com centro 3, o canto superior esquerdo da seta
 * esquerda fica em x = -5, ou seja, o sprite fica parcialmente fora da
 * tela (ponta da seta fora; glifo visivel ~3 px nas fileiras centrais).
 */
```

## Verificação da aritmética (feita no vanilla pinado, Mickosis/Modern_Emerald `ff218fc`)

Confirmado no vanilla, com fontes:

1. `AddScrollIndicatorArrowPair` existe em `src/list_menu.c:1073`. Carrega `sScrollIndicator_Gfx` (`graphics/interface/scroll_indicator.4bpp.lz`), sprite 16x16 (`sOamData_ScrollArrowIndicator`), anim 0 = frame 0 sem flip (esquerda) e anim 1 = frame 0 com hflip (direita). A Bag usa essa função para as setas de troca de bolso (`CreatePocketSwitchArrowPair`, `src/item_menu.c:1080`, template `sBagScrollArrowsTemplate` em `src/item_menu.c:386`, valores vanilla `.firstX = 28`, `.secondX = 100`).
2. Balanço de ±2 px confirmado: `sScrollIndicatorTemplates` (`src/list_menu.c:121`) dá esquerda `{anim 0, bounceDir 0 (horizontal), multiplier 2, frequency 8}` e direita `{anim 1, bounceDir 0, multiplier 2, frequency -8}`; o callback soma `x2 = gSineTable[pos] * 2 / 256` e `gSineTable` é seno Q8.8 (amplitude 256), logo `x2` varia em [-2, +2]. Frequências opostas (+8 / -8) com mesma fase inicial: as duas setas andam para o texto ao mesmo tempo e atingem o pico juntas — o pior caso é simultâneo nos dois lados.
3. Geometria do frame 0 medida pixel a pixel em `graphics/interface/scroll_indicator.png` (16x32; metade de cima = frame 0, seta para a esquerda; metade de baixo = frame 4, seta para cima): glifo laranja (índice 1) nas colunas 3..9, sombra/borda escura (índice 2) nas colunas 2..10; espelhado (direita): glifo 6..12, sombra 5..13. Para comparação, o `arrow_cursor.png` medido errado nas findings tem conteúdo nas colunas 0..14 — bem mais largo, o que explica a medição errada.
4. Aritmética refeita a partir desses números, tratando `.firstX`/`.secondX` como centro do sprite (canto superior esquerdo = centro - 8):
   - Esquerda, centro 6 (antigo): sombra em repouso até 6+2 = 8 (1 px no texto, que começa em 8); no pico 6+2+2 = 10 — sombra nos px 8, 9, 10 (3 px) e laranja nos px 8, 9 (2 px). Exatamente o que você descreveu.
   - Esquerda, centro 3 (novo): repouso 3+2 = 5; pico 3+2+2 = 7 < 8. Folga de 1 px.
   - Direita, centro 75 (antigo): repouso 75-3 = 72 > 71 (livre); no pico 75-2-3 = 70 — sombra nos px 70, 71 (2 px, não 1 px como anotado — correção de 1 px, irrelevante para o fix) e 1 px de laranja no 71.
   - Direita, centro 77 (novo): repouso 77-3 = 74; pico 77-2-3 = 72 > 71. Folga de 1 px.
   - 4/76: pico esquerdo 4+2+2 = 8 (1 px de sombra no "I"); pico direito 76-2-3 = 71 (1 px no "E"). Por isso 3/77 é melhor.
5. Contrapartida confirmada: com centro 3, o sprite esquerdo começa em x = -5 (ocupa -5..10 na tela); só as colunas locais >= 5 aparecem, então a ponta da seta fica fora e restam ~3 px de glifo laranja visível nas fileiras centrais (menos ainda no extremo esquerdo do balanço, quando o canto vai a -7). É o preço da folga de 1 px — aceitável, porque a seta continua reconhecível e o texto fica limpo.

## Atenção — um ponto que só você verifica na cadeia

Há uma dependência de convenção que eu não consigo resolver sem o script da Bag, e ela decide os valores literais:

- **Os números 3/77 acima são CENTROS do sprite.** No código vanilla, `AddScrollIndicatorArrowPair` passa `.firstX`/`.secondX` direto para `CreateSprite(x, y)`, ou seja, **no vanilla esses campos são o canto superior esquerdo do sprite, não o centro**. A aritmética do fix só vale como escrita se o passo 2 do script centralizar o sprite (canto = valor - 8) — seja porque o script usa o próprio template dele com essa convenção, seja porque ele subtrai 8 ao montar o template.
- **Antes de aplicar, confira no passo 2 como `.firstX`/`.secondX` chegam ao `CreateSprite`.** Se o script escrever direto no template vanilla (`sBagScrollArrowsTemplate` ou equivalente, sem centralizar), os valores a escrever são **`.firstX = -5` e `.secondX = 69`** (centro 3 -> canto 3-8 = -5; centro 77 -> canto 77-8 = 69) — que dão exatamente a mesma posição na tela e a mesma folga (sombra esquerda no pico -5+10+2 = 7 < 8; direita 69+5-2 = 72 > 71). Se o script já centraliza, use 3/77 como no diff acima. Não aplique 3/77 num template vanilla sem centralizar: nesse caso o canto ficaria em 3 e a sombra esquerda chegaria a 3+10+2 = 15 no pico, ou seja, o bug continuaria.
- O resto do que só a cadeia verifica: o vão do texto "ITENS CHAVE" em x = 8..71 e o alinhamento vertical das setas com o texto (constantes do layout SwSh da Bag), que os outros 4 bolsos continuam livres, e o teste visual no mGBA no bolso de itens-chave, observando as setas nos dois extremos do balanço.

## O que preciso de resposta

1. Confirmação da convenção no passo 2 (centro vs. canto superior esquerdo) e qual par de valores entrou de fato (3/77 ou -5/69).
2. Se a cadeia aplicou limpo e o teste visual no mGBA confirmou zero sobreposição no bolso de itens-chave nos dois extremos do balanço — ou, se a convenção for outra, quais valores você usou.

— Jim
