# Especificação funcional

## Identidade
- Plataforma: Game Boy Advance
- Base: Pokémon Emerald / Modern Emerald
- Região principal: Hoenn expandida
- Idioma geral: português brasileiro
- Nomes dos golpes: inglês
- Estilo visual: original Generation III, com apresentação inicial personalizada
- Pokédex: 386 espécies oficiais (Gerações I, II e III)

## Dificuldade única: Normal
- Não existe escolha de dificuldade no início.
- O modo de regras será sempre Normal; não iniciar modos Hard ou Hardcore/Nuzlocke.
- O desafio virá de estratégias melhores dos treinadores, não de multiplicadores arbitrários de nível.
- Não haverá opção para alternar a dificuldade no menu.

## Treinadores e batalhas
- Líderes de ginásio, rivais principais, líderes Aqua/Magma, Elite dos Quatro e Campeão terão IA mais competente.
- A IA deve avaliar golpes, efetividade, finalizações, HP e preparação de turno quando o sistema suportar.
- Treinadores importantes terão estoques limitados de itens de cura/recuperação.
- Os movesets de chefes devem ter STAB, cobertura, status e/ou setup coerentes com a espécie e com a progressão.
- Evitar itens ilimitados ou níveis inflados; batalhas difíceis, mas justas.
- Testar cada ginásio e a Elite com diferentes iniciais.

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
Escolha inicial entre nove espécies, em páginas por geração:
- Kanto: Bulbasaur, Charmander, Squirtle
- Johto: Chikorita, Cyndaquil, Totodile
- Hoenn: Treecko, Torchic, Mudkip

Controles previstos:
- Esquerda/direita: escolhe um dos três iniciais da geração atual.
- Cima/baixo: alterna entre Kanto, Johto e Hoenn.
- A: confirma a escolha.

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

## Gráficos e identidade EDUFP
- Manter a leitura e a paleta da era GBA; não misturar indiscriminadamente estilos DS/3D.
- Criar uma tela de abertura/title screen com a marca EDUFP.
- Melhorar sprites de forma coerente com a resolução e a paleta GBA, priorizando legibilidade e consistência.
- O conceito de tela inicial já foi criado em 240x160 e 16 cores; falta convertê-lo em tiles/paletas e integrar ao fluxo de inicialização.
- Manter os sprites de Pokémon do acompanhante e encontros visíveis que já foram validados.

## Localização pt-BR
- Portar a tradução brasileira para a base decompilada, usando a ROM pt-BR enviada como referência.
- Evitar substituir os nomes dos golpes; estes permanecem em inglês.
- Preservar acentos e testar todas as caixas de diálogo, itens, habilidades, nomes de espécie e menus.
- A tradução não está integrada ainda; será considerada concluída somente após build e playtest.
