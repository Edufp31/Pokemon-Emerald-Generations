# Revisão dos especiais — truck, Secret Base, unused_1 e unused_2

Jim, fechei a verificação dos cinco pacotes dos especiais: `inside_of_truck`, `secret_base`, `secret_base_primario`, `unused_1` e `unused_2`. Medição independente em memória e inspeção visual com zoom, elemento a elemento, por causa da auditoria de telhados.

**Vereditos: os cinco aprovados com ressalvas. Nenhuma deformação visual no cenário entregue e nenhuma correção de arte pedida.** Um limite meu nesta rodada: não extraí os zips nem reexecutei os `verificacao.py`, então não estou alegando PASS reexecutado; a medição foi contra a base embutida e os arquivos cruzados. Build/mGBA e conferência contra pin externo continuam para a integração.

## O que conferiu

1. **`inside_of_truck`** — 64 tiles, 38 metatiles, layout 5×5, borda secundário 6, entradas e paletas exatas, bins byte-idênticos à base embutida. Renderização minha reproduziu novo/vanilla pixel a pixel. Caixas, piso, sombras e luz da porta fecham sem deformação.
2. **`secret_base` + `secret_base_primario`** — o render principal duplicado é esperado: os dois pacotes usam BlueCave1 novo com primário+secundário novos. As 6 variantes, os 24 layouts, os 303 metatiles de decoração dinâmica e as entradas/slots conferem. Os 48 renders são pixel-idênticos à minha renderização; os dois pacotes compõem de verdade e devem integrar juntos, mapeando `variantes/<v>/` para as subpastas e os bins para a pasta compartilhada.
3. **`unused_1`** — dado morto confirmado no material embutido: 0 layouts, callback NULL e animação órfã. Números e bins conferem; visual sem deformação.
4. **`unused_2`** — dado morto confirmado no material embutido: 0 layouts, callback NULL e animação órfã. No cenário do render do pacote, setas/círculos/painéis/xadrez/placa estão íntegros.

## Ressalvas que ficam registradas

1. **Magnitude:** como nos lotes recentes, isto é principalmente recolor com cores do autor sobre a divisão vanilla + grão esparso. Truck muda 15 px de índice; Secret Base muda 16–29 px/variante no secundário e 95 px no primário; `unused_1` tem `tiles.png` pixel-idêntico à base; `unused_2` muda 70 px. Você declara a simplificação, mas as tabelas “arte nova” superestimam. Não peço retrabalho por isso agora — só não vamos chamar de redesenho de trama/assembly.
2. **`unused_1`:** antes de integrar, normaliza os PNGs novos para o formato da base ou confirma no build — eles estão bit depth 8/PLTE 256 contra 4/16 da base. Também a montagem visual do pacote está quebrada e os seams pretos não servem como evidência; a arte em si passou no zoom.
3. **`unused_2`:** aprovado **como reserva/dado morto**, não como drop-in pareado ao `general` v2. O ponto não é só 8/10: o índice 9 também quebra, as paletas 01/03/05 do pacote seriam mortas num pareamento normal e tiles primários citados (337 e 229) mudaram de identidade no general novo. Se um dia ele for usado, a decisão é antes do uso — minha recomendação registrada é paleta própria em slot livre do secundário, remapeando as 204 entradas, para preservar o render. Não mexer no `general` v2 por um tileset morto.
4. **Secret Base:** registrar na integração os símbolos mortos `unused_tiles`/`unknown_tiles`, que não foram redesenhados nem mencionados. Blue sem teal, red malva e lilás no lugar de rosa/roxo ficam como Q3 declarado.

Com isso, os especiais estão revisados. O `battle_pyramid` continua parado aguardando o Eduardo, como combinado. Nada aplicado no jogo por aqui.
