# Handoff — continuidade do Pokémon Emerald: Generations

Atualizado em 08/12/2026.

## Repositório
https://github.com/Edufp31/Pokemon-Emerald-Generations

## Regras aprovadas
- Pokémon Emerald, Hoenn expandida, GBA.
- Só espécies oficiais das Gerações I, II e III: 386.
- Todos os 386 deverão ser obtidos no jogo.
- Nove iniciais: Bulbasaur, Charmander, Squirtle, Chikorita, Cyndaquil, Totodile, Treecko, Torchic e Mudkip.
- Sem troca/evento externo obrigatório para evoluções ou capturas.
- Dificuldade única Normal, sem seletor.
- Treinadores importantes com movesets melhores, IA mais competente e itens limitados.
- Texto geral em português brasileiro; nomes dos golpes em inglês.
- Estilo gráfico original de Emerald/Gen III, com apresentação EDUFP.
- Pokémon do primeiro slot acompanham o treinador.
- Pokémon selvagens visíveis no overworld.

## ROMs de referência
Base USA/Europe limpa:
- BPEE, 16 MiB
- SHA-1: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- CRC32: `1f1c08fb`

Referência brasileira Zambrakas:
- SHA-1: `18a2b0acdba046c71b8677bb58c9ee7d36f7a91f`
- CRC32: `BD826A51`
- SHA-256: `801dbb13523385676d129c837165806f12dcac04080a2272b994613831d385d9`
- Usar apenas como referência de localização; não enviar ao GitHub nem aplicar o patch diretamente à compilação Modern Emerald.

## Base técnica
- Upstream: https://github.com/Mickosis/Modern_Emerald
- Commit fixado: `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`
- A base já traz Pokémon acompanhante e Overworld Wild Encounters.
- O workflow constrói a ROM em GitHub Actions e entrega um patch BPS; não publica ROM comercial.

## Implementação atual
Script: `scripts/apply_generations.py`
- Starter chooser com 9 iniciais, 3 páginas por geração, navegação esquerda/direita e cima/baixo.
- Seletor Normal/Hard/Hardcore removido do fluxo inicial; flags Hard e Nuzlocke limpos.
- IA aprimorada para leaders, Elite, Aqua/Magma leaders.
- Estoques de itens de cura para 17 grupos de chefes.
- Movesets existentes da base Modern Emerald são o ponto de partida e precisam de revisão/playtest individual.

## Build atual
- Run #20 falhou na compilação por uma tabela de ponteiros de strings não aceita pelo agbcc antigo.
- Correção aplicada em `efb86dd2c256485ae3c173430582fc76cf6c3687`: nomes de geração agora são strings independentes com seleção condicional.
- Nova execução #25: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47971640783
- Na última atualização, o script Generations aplicou com sucesso e a compilação da ROM personalizada terminou; o workflow estava reconstruindo/verificando a ROM retail para gerar o BPS.

## Arte EDUFP
Existe um conceito PNG 240x160, paleta indexada 16 cores, criado para a tela de abertura. Ele ainda precisa ser convertido para tiles/paletas GBA e integrado ao fluxo de inicialização. Não afirmar que já está dentro da ROM.

## Próximos passos
1. Acompanhar o run #25; baixar e validar o BPS quando terminar.
2. Entregar patch e instruções para testar no mGBA.
3. Portar a tradução PT-BR Zambrakas para o código-fonte, mantendo nomes dos golpes em inglês.
4. Integrar a tela EDUFP e polir sprites sem perder a estética GBA.
5. Auditar os 386 métodos de obtenção/evolução.
6. Testar campanha, ginásios, rivais e Elite com saves separados.
