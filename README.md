# Pokémon Emerald: Generations

ROM Hack de Pokémon Emerald para Game Boy Advance. O repositório guarda o projeto, documentação, scripts de modificação e automações de compilação. **Não inclui ROM comercial nem arquivos proprietários da Nintendo/Game Freak.**

## Direção atual aprovada

- **Base:** Pokémon Emerald / Modern Emerald como base técnica
- **Região:** Hoenn expandida
- **Idioma geral:** português brasileiro
- **Nomes dos golpes:** inglês, preservando os dados e efeitos originais
- **Visual:** identidade de Pokémon Emerald/Generation III, com identidade de abertura própria
- **Pokédex:** 386 espécies oficiais das Gerações I, II e III
- **Iniciais:** nove opções, em três grupos (Kanto, Johto, Hoenn)
- **Obtenção:** todas as 386 espécies devem ser obtidas dentro do jogo
- **Evoluções:** sem trocas, eventos externos ou conectividade obrigatória
- **Dificuldade:** um único modo Normal, sem seletor de dificuldade
- **Treinadores importantes:** IA melhor, movesets estratégicos e itens de cura durante batalhas
- **Acompanhante:** Pokémon do primeiro espaço da equipe segue o jogador
- **Encontros:** Pokémon selvagens visíveis no mapa
- **Marca:** abertura/tela inicial com o nome **EDUFP**

## Escolha dos nove iniciais

A tela usará três páginas de três Pokémon. Esquerda/direita seleciona dentro da geração; cima/baixo alterna entre Kanto, Johto e Hoenn.

- Kanto: Bulbasaur, Charmander, Squirtle
- Johto: Chikorita, Cyndaquil, Totodile
- Hoenn: Treecko, Torchic, Mudkip

## Regras importantes

1. Nunca sobrescrever nem distribuir as ROMs comerciais enviadas.
2. Usar a ROM USA/Europe limpa como base de patch; a ROM pt-BR é referência para portar a tradução.
3. Não aplicar patches da ROM limpa diretamente sobre a ROM traduzida.
4. Manter os nomes dos golpes em inglês, mas preservar tipo, categoria, poder, precisão, PP, prioridade, efeitos, animações e sons.
5. Não incluir espécies de gerações posteriores à terceira.
6. Toda evolução e obtenção deve ser possível em uma única campanha.
7. Cada build deve ser compilada e testada; não chamar protótipo de versão final.

## Estado do desenvolvimento

- A build de referência Modern Emerald e a verificação da base retail foram aprovadas no GitHub Actions.
- O script inicial de Generations foi adicionado: nove iniciais em três páginas, modo Normal fixo e IA/itens melhores para treinadores importantes.
- A build #25 compilou as mudanças de gameplay e gerou um patch BPS validado por checksum; o teste visual no mGBA ainda está pendente.
- **Ainda pendente:** localização completa pt-BR, integração da tela EDUFP, polimento de sprites e auditoria individual dos 386 métodos de obtenção/evolução.

## Documentação

- `docs/ROADMAP.md` — marcos e critérios de aceite
- `docs/FEATURES.md` — especificação do jogo
- `docs/EVOLUTIONS.md` — regras de evolução
- `docs/ROM_REFERENCE.md` — hashes das ROMs de referência
- `docs/TECHNICAL_DECISIONS.md` — base técnica e integração
- `docs/LOCALIZATION.md` — porte da tradução Zambrakas PT-BR
- `docs/ART_DIRECTION.md` — direção visual e tela EDUFP
- `docs/SESSION_HANDOFF.md` — resumo para continuar em outra conversa
- `docs/INSTALL_TEST_PATCH.md` — como aplicar o patch no mGBA
- `docs/GENERATION_CHANGES_0.1.md` — primeira implementação técnica
- `config/project.json` — configuração central


## Handoff para outra IA
Leia primeiro [docs/AI_HANDOFF.md](docs/AI_HANDOFF.md) antes de continuar o desenvolvimento. Ele descreve o estado real dos scripts, builds, arte e pendências.
