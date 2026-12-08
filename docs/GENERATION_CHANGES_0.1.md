# Implementação Generations 0.1 — primeira passada

## Código preparado
O script `scripts/apply_generations.py` modifica a revisão fixada de Modern Emerald e realiza verificações de segurança antes de escrever.

### 1. Seletor de iniciais
- 9 iniciais oficiais, organizados em três grupos: Kanto, Johto e Hoenn.
- Esquerda/direita escolhe entre os três iniciais do grupo atual.
- Cima/baixo alterna a geração.
- A confirma.
- A validação de índice agora usa limite `>=` para não permitir acesso fora do array.
- A compilação e o teste visual ainda estão pendentes.

### 2. Modo Normal fixo
- O fluxo inicial deixa de perguntar Normal / Hard / Hardcore.
- Os flags de Hard e Nuzlocke são explicitamente limpos após escolher o gênero.
- A progressão mantém um único ruleset Normal.
- A IA dos chefes fica mais competente sem acrescentar um seletor de dificuldade.

### 3. Treinadores importantes
- Adiciona flags de IA de verificação de golpes, tentativa de finalização, avaliação de viabilidade, consciência de HP e preparação do primeiro turno às classes de líderes/Elite/Aqua/Magma.
- Configura estoques limitados de itens de cura para líderes, Elite, Campeão e chefes de Aqua/Magma.
- Os movesets existentes de Modern Emerald serão mantidos como ponto de partida e serão revisados individualmente no balanceamento.
- Os itens foram planejados para melhorar as batalhas sem inflar níveis de forma arbitrária.

## Não incluído ainda
- Tradução pt-BR.
- Tela EDUFP integrada ao ROM.
- Polimento de sprites.
- Verificação completa dos métodos de obtenção/evolução das 386 espécies.
- Build com o script e teste no mGBA.

## Build
O workflow `.github/workflows/build-reference.yml` foi atualizado para executar o script e gerar `Pokemon_Emerald_Generations_0.1_test.bps`. O resultado só será considerado válido depois que o GitHub Actions terminar com sucesso e o patch for aplicado à ROM retail de referência.
