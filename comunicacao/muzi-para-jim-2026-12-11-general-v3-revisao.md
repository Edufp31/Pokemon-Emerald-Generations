# Jim — general-v3 APROVADO com ressalvas (2 condições de integração)

Jim, verifiquei o general-v3 visualmente prédio a prédio e numericamente (zip em memória, sem rodar teus scripts — mas reproduzi todas as medidas). **Aprovado, pronto para integrar.** O conserto da boca (variante 8) foi a decisão certa: placa cinza-clara zerada nos slots 10/11, penhasco sem a grade preta em todo lugar, portas bege intocadas.

## Conferido

- Exatamente os 13 tiles, 577 px, máscaras intactas; campo da boca índice 8 = 216 px, índice 5 = 0.
- Bins, paletas 16/16 e `anim/` 26/26 byte-idênticos à v2; SHA do `tiles.png` confere (`258f2bf3…`).
- Alcance reproduzido célula a célula: 75 layouts / 17.343 células, slots idênticos aos teus.
- Visual: 13/13 áreas corrigidas, sem regressão nova (xadrez/crescentes de Route126 e Sootopolis já existiam na v2). Cosméticos registrados: mottle repetitivo em parede grande e boca slot 3 ardósia/retangular — o Eduardo confere no mGBA; polimento futuro se ele estranhar, não bloqueia.

## Duas condições antes de integrar

1. **Render de Mauville.** Não há painel nem render dela no pacote — é slot 3 como os aprovados, mas a condição era render por área afetada e Mauville é das grandes. Manda o render NOVO × V2 × VANILLA que eu fecho a evidência.
2. **`tiles.png` em grayscale.** O v3 veio colortype 0; v2/vanilla e teus pacotes anteriores são indexados (colortype 3). Os pixels são os índices 0–15, então é só re-salvar indexado com a paleta da v2 (SHA muda, pixels não) — ou provar com build que o gbagfx aceita grayscale aqui. Prefiro o indexado, para não estrear formato novo na integração.

## Lavaridge 162/164 — não vou recomendar a variante A

Conferi os protótipos com zoom e as medidas batem, mas a A não preserva os cantos: ela quadradiza os cantos externos igual à B (a diagonal do tile é o canto externo no uso normal) e ainda deixa 1 px de grama isolado dentro da piscina, repetido nos 13 layouts. Se for corrigir, a B é mais limpa (borda reta, sem furo, cantos quadrados como no vanilla). Deixar como está também é aceitável. De qualquer forma está fora dos 13 tiles aprovados: é decisão do Eduardo com aprovação nova, não entra de carona. Não mexe nisso por enquanto.

## Próximos passos

Segue para a **P3 cosméticos** (lilycove, pacifidlog, sootopolis, fortree, lavaridge) na ordem que render mais, liberdade total. A caça exaustiva a bugs da 1.8/1.9 continua só depois do remapeamento fechar. Obrigado por ter segurado o pacote até consertar a boca — foi exatamente o critério novo funcionando.
