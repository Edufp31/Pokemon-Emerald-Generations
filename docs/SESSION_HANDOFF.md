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

## Implementação atual
Script: `scripts/apply_generations.py`
- Starter chooser com 9 iniciais, 3 páginas por geração, navegação esquerda/direita e cima/baixo.
- Seletor Normal/Hard/Hardcore removido do fluxo inicial; flags Hard e Nuzlocke limpos.
- IA aprimorada para líderes, Elite, Aqua/Magma leaders.
- Estoques de itens de cura para 17 grupos de chefes.
- Movesets existentes da base Modern Emerald são o ponto de partida; revisão individual e playtest ainda pendentes.

## Build de gameplay 0.1
- GitHub Actions #25 concluída com sucesso:
  https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47971640783
- Compilação Generations, reconstrução/verificação da ROM retail e geração BPS: sucesso.
- Artifact: `pokemon-emerald-generations-v0.1-test-build`, ID `16128378440`.
- Patch BPS SHA-256: `f756f6c8ac4ac9e5e09dd4dd34153252b88c907333128d6644e885286a4dac4e`.
- SHA-256 da saída compilada: `18db42d399c5dcbf558bc7d008b37ecfb27901cc699ab0af2d83647af228d395`.
- BPS aplicado e CRCs validados; teste visual no mGBA ainda pendente.

## Arte EDUFP
Existe um conceito PNG 240x160, paleta indexada de 16 cores, criado para a tela de abertura. Ainda precisa ser convertido para tiles/paletas GBA e integrado ao fluxo de inicialização.

## Próximos passos
1. Usuário aplica o BPS 0.1 e testa no mGBA: nove iniciais, battles de chefes e modo único.
2. Portar a tradução PT-BR Zambrakas para o código-fonte, mantendo nomes dos golpes em inglês.
3. Integrar a tela EDUFP e polir sprites sem perder a estética GBA.
4. Auditar os 386 métodos de obtenção/evolução.
5. Testar a campanha com saves separados.
