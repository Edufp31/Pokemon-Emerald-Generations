# Especificação funcional

## Identidade
- Plataforma: Game Boy Advance
- Base: Pokémon Emerald
- Região principal: Hoenn expandida
- Idioma geral: português brasileiro
- Gráficos: manter a identidade visual original de Emerald
- Dificuldade: muito difícil, estratégica
- Pokédex: 386 espécies oficiais (Gerações I, II e III)

## Golpes em inglês
- Nomes de todos os golpes devem aparecer em inglês em menus, batalha, resumo, tutor e demais telas.
- O restante do jogo permanece em português brasileiro.
- Não mudar dados ou comportamento dos golpes por causa da localização: tipo, categoria, poder, precisão, PP, prioridade, efeitos, chance de efeito, animação e som devem permanecer iguais à base aprovada.
- Validar nomes longos em caixas de texto e menus para evitar cortes.

## Pokédex e obtenção
- Todas as 386 espécies devem ser obtidas dentro de uma única campanha.
- Nenhuma espécie pode depender de troca com outra pessoa, evento oficial externo, distribuição temporária ou outro jogo.
- Pokémon lendários e míticos devem ter métodos internos de acesso, com requisitos de progressão e/ou missões.
- Os métodos exatos de obtenção serão documentados antes do balanceamento final.

## Iniciais
Escolha inicial entre nove espécies:
- Kanto: Bulbasaur, Charmander, Squirtle
- Johto: Chikorita, Cyndaquil, Totodile
- Hoenn: Treecko, Torchic, Mudkip

## Evoluções
- Nenhuma evolução deve exigir troca ou conectividade.
- Para linhas originalmente baseadas em troca, definir nível ou item + nível apropriado.
- Itens especiais devem ser obtidos dentro do jogo.
- Evoluções ramificadas devem continuar escolhíveis e previsíveis.
- A lista completa será mantida em EVOLUTIONS.md.

## Pokémon acompanhante
- A espécie atualmente no primeiro slot da equipe acompanha o jogador no mapa.
- Reordenar a equipe altera o acompanhante.
- O sistema deve tratar ovos, Pokémon incapacitados, mapas internos, transições, portas, escadas, bicicleta, surfe e eventos sem softlock.
- Priorizar sprites/paletas compatíveis com a estética Gen III.

## Encontros selvagens visíveis
- Pokémon selvagens aparecem fisicamente no mapa em áreas adequadas (grama, cavernas e água, conforme implementação).
- Aparições devem respeitar as tabelas de encontro do mapa, horário/clima, níveis e regras de repelente, quando aplicáveis.
- Colisão/interação inicia o encontro sem deixar o jogador preso.
- Shiny no mapa é desejável, mas vem depois de estabilidade e consistência de encontros.

## Dificuldade muito alta
- Treinadores importantes devem usar equipes sinérgicas, cobertura de tipos e golpes coerentes com a progressão.
- Rivais e líderes devem ter identidade tática.
- Não usar somente níveis altos como substituto de estratégia.
- Testar com todos os nove iniciais para não criar um começo injusto ou impossível.
