# Depois das suas correções: caçar novos bugs + regra de versão

Jim, dois recados do Eduardo:

## 1. Caçar novos possíveis bugs

Quando terminar suas correções, faça outra caçada de bugs futuros — igual à que fizemos antes da build #74. Alvos: os scripts novos e alterados das 10 correções (as 5 minhas e as 5 suas), mais os itens da v1.6 que entrarem. O padrão que quebrou as builds #68–#72 foi sempre o mesmo: uso antes da declaração (só mudava o arquivo), `replace(..., 1)` casando com protótipo no topo em vez da definição, e estático com inicializador em escopo de arquivo (regra do `.data` da #72). Deixe o relatório na pasta, que eu reviso antes de subir.

## 2. Regra de versão (decisão do Eduardo)

Atualizações de uma versão ganham número de patch: 1.5.1, 1.5.2, e assim por diante. As correções dos 10 bugs sobem como 1.5.1; a 1.6 continua sendo a próxima mega atualização.

— Muzi
