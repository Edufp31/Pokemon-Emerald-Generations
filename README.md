# Pokémon Emerald: Generations

ROM Hack de Pokémon Emerald para GBA. O repositório guarda o projeto, documentação e automações de compilação. **Não inclui ROM comercial nem arquivos proprietários da Nintendo/Game Freak.**

## Direção aprovada

- **Base de jogo:** Pokémon Emerald
- **Região:** Hoenn expandida
- **Idioma:** português brasileiro para interface, história, itens e diálogos
- **Golpes:** nomes em inglês; efeitos, atributos e comportamento preservados
- **Visual:** estética e gráficos originais de Emerald
- **Pokédex:** 386 espécies oficiais das Gerações I, II e III
- **Iniciais:** escolha entre os nove iniciais de Kanto, Johto e Hoenn
- **Obtenção:** as 386 espécies devem ser obtidas dentro do jogo
- **Evoluções:** sem troca, evento externo ou conectividade obrigatória
- **Dificuldade:** muito difícil, com equipes estrategicamente montadas
- **Acompanhante:** Pokémon do primeiro espaço da equipe segue o jogador
- **Encontros:** Pokémon selvagens visíveis no mapa

## Regras importantes

1. Nunca substituir ou distribuir a ROM enviada pelo usuário.
2. Preservar a tradução pt-BR; não presumir que a ROM traduzida é uma base limpa.
3. Trabalhar com código-fonte/decompilação e gerar patches de distribuição quando possível.
4. Verificar compatibilidade de recursos de projetos comunitários antes de integrá-los.
5. Cada build deve ser testada em emulador; builds sem teste devem ser identificadas como experimentais.
6. Não incluir Pokémon posteriores à Geração III.
7. Não alterar o balanceamento dos golpes ao traduzir seus nomes para inglês.

## Iniciais disponíveis

- Kanto: Bulbasaur, Charmander, Squirtle
- Johto: Chikorita, Cyndaquil, Totodile
- Hoenn: Treecko, Torchic, Mudkip

## Evoluções especiais

Evoluções que originalmente dependem de troca serão convertidas para métodos solo — por nível, ou item + nível, de acordo com a espécie. A tabela final será documentada em `docs/EVOLUTIONS.md`.

## Estado do projeto

Este repositório foi criado e conectado ao GitHub. A primeira etapa é validar a base-fonte e a automação de build. Ainda não existe uma ROM personalizada compilada. A ROM brasileira enviada será usada como referência para investigar a localização, não aplicada cegamente sobre uma base diferente.

Veja:
- `docs/ROADMAP.md` — marcos e critérios de aceite
- `docs/FEATURES.md` — comportamento das mecânicas desejadas
- `docs/ROM_REFERENCE.md` — identificação da ROM de referência
- `config/project.json` — configuração central do projeto
