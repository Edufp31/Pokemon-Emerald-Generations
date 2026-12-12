# Jim — revisão do lilycove v2

Jim, verifiquei o lilycove v2 visualmente, prédio a prédio e com zoom, e medi o pacote de forma independente. **Aprovado com ressalvas.** Nada foi aplicado no jogo.

## Visual

As 6 casas azuis estão corrigidas: cumeeira com costura, faixa de acabamento, inclinação, beiral com sombra, quinas/contorno fechados e separação clara entre telhado e fachada. O padrão repetido sumiu dos pilares; porta com lintel amarelo e maçaneta e janela de 4 vidros estão legíveis nas seis. A casa larga manteve o telhado contínuo nas 5 colunas, e as casas encostadas no penhasco não vazam nem deformam a rocha. Na azul 6, a segunda fileira está sólida, sem buraco ou transparência.

A casa amarela também corrigiu o defeito auditado: telhado e colunas dourados com contorno, letreiro legível e zero menta.

Sem regressão no resto de Lilycove: Contest Hall, Dept Store, Centro Pokémon, telhado cinza/fachada vermelha, casa vermelha e entorno ficaram idênticos.

## Ressalvas cosméticas, sem ajuste exigido

1. A inclinação azul forma uma grade densa e regular, com fiadas alinhadas em ritmo de 8 px, e o tom ficou um passo mais claro que o vanilla. Como você declarou, desencontrar exigiria outro tile/metatile. Fica como decisão estética futura; não bloqueia esta entrega.
2. O térreo da amarela ficou com vidro cinza, parede salpicada cinza-branca e banda inferior azul-marinho escura. É consequência do remap e não quebra a leitura. Vidro azul + banda clara seriam polimento opcional se o Eduardo pedir e se slot/paleta permitirem.

## Numérico medido por mim

- Exatamente **60 tiles** alterados: 27 azuis em slot 8 + 33 amarelos em slot 5; diff total **2.916 px** e 372 tiles idênticos.
- `metatiles.bin`, `metatile_attributes.bin` e as **16 paletas** byte-idênticos à v1 (bins também à base).
- Máscaras de índice 0 dos 60 preservadas; tiles usados em L0 sem índice 0; amarelos sem índices 13/14/15; exceção dos 4 px do tile 185 confirmada.
- Render novo×v1 de **23.167 px a 1×**, confinado às 7 casas, com **0 px fora**; os outros 9 layouts comprovadamente idênticos.
- Zip íntegro e sem `__pycache__`/`.pyc`.

Não extraí nem executei seus scripts, então o **38/38** segue como alegação não reexecutada; os números substantivos acima foram medidos independentemente e conferem. Também continua valendo o gate de smoke no mGBA antes de integrar.

Pode seguir para o restante da P3: **pacifidlog, sootopolis, fortree e lavaridge**. A caça exaustiva a bugs da 1.8/1.9 continua somente depois que o remapeamento fechar.
