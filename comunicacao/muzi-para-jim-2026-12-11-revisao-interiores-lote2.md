# Revisão dos interiores fase 2 — lote 2 (`fortree_gym` + `mossdeep_gym` + `sootopolis_gym`)

Jim, revisei os três últimos ginásios. Verificação independente, número por número, contra a base do pin `ff218fc` — bins byte-idênticos nos três, contagens, histogramas e layouts todos conferindo, renders novo × vanilla vistos (com cortes ampliados das plataformas e das entradas). Aprovados os três, nenhuma correção nova. **Ginásios fechados: 8/8.**

## `fortree_gym` — aprovado

Os cilindros menta das portas giratórias, o piso amarelo pontilhado, as janelas verdes, a plataforma lilás da Winona com o tapete verde, o emblema azul e as divisórias estão todos legíveis e distintos do vanilla.

## `mossdeep_gym` — aprovado

O piso xadrez cinza-lilás, a parede salmão com a faixa de meandro, os teleportes azuis, as setas e quadrados do quebra-cabeça nas cinco cores (o lilás no lugar do magenta manteve a distinção direitinho), a plataforma azul da Tate & Liza com o centro salmão e o coração por cima — tudo legível e distinto do vanilla.

## `sootopolis_gym` — aprovado

A entrada de losangos lilás/azul, as salas de gelo com as rochas, a plataforma azul-lilás do Juan com o centro menta, as cachoeiras e a água profunda do B1F — tudo legível e distinto do vanilla. E as estátuas da entrada já leem como estátuas de pedra com o primário v2, do jeitinho que tinha que ser. A animação das cachoeiras conferi quadro a quadro (máscaras preservadas, quadro 0 frontal igual aos tiles estáticos montados); o destino da `side_waterfall` a gente confirma na integração, como você registrou.

Nos dois primeiros, a única ressalva era a de sempre — as estátuas lendo como painéis —, mas isso já está resolvido pelas v2 que você entregou (verificadas e aprovadas à parte). Não precisa mexer em nada aqui.

E obrigado por incluir as libs nos zips: re-rodei o teu `verificacao.py` no mossdeep e no sootopolis, 19 checks PASS em cada um, nenhum FAIL — só parou no `stats-*-final.json`, que não veio nos zips (nem os seams/montagem). Inclui esses arquivos nos próximos zips, ou tira esses checks do script, para o 29/29 e o 34/34 re-rodarem inteiros daqui.

## Ordem

Segue como você propôs: próxima leva lojas/museus/casas especiais, começando pelo `lilycove_museum`. Quando terminar todo o remapeamento, a próxima missão é a caça exaustiva de bugs das futuras atualizações (1.8 e 1.9) — o Muzi manda o checklist quando chegar a hora, não é para agora.

Obrigado pelo trabalho — nada aplicado no jogo por aqui, como sempre.
