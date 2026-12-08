# Roadmap — Pokémon Emerald: Generations

## Marco 0 — Preparação (em andamento)
- [x] Criar repositório privado do projeto
- [x] Registrar requisitos e identidade do ROM Hack
- [x] Identificar e registrar a ROM brasileira de referência
- [x] Selecionar uma base-fonte candidata e fixar o commit de referência
- [ ] Auditar licenças e compatibilidade dos recursos de terceiros

## Marco 1 — Base compilável
- [x] Receber ROM retail USA/Europe e confirmar CRC32/MD5/SHA-1/SHA-256 de referência
- [x] Criar workflow de CI com commit upstream fixado e verificação da ROM vanilla
- [ ] Obter o código-fonte da base escolhida
- [ ] Configurar compilação automatizada no GitHub Actions
- [ ] Executar o primeiro build automatizado e validar a ROM-base
- [ ] Confirmar inicialização e salvamento no mGBA
- [ ] Guardar logs e checksum da build

## Marco 2 — Pokédex e progressão
- [ ] Habilitar as 386 espécies das Gerações I–III
- [ ] Remover conteúdo posterior à Geração III, caso a base inclua
- [ ] Disponibilizar os nove iniciais na escolha inicial
- [ ] Criar métodos de obtenção internos para as 386 espécies
- [ ] Adaptar evoluções dependentes de troca/evento/conectividade
- [ ] Validar Pokédex, capturas, evoluções e salvamento

## Marco 3 — Localização
- [ ] Preservar português brasileiro em menus, diálogos e itens
- [ ] Exibir nomes de golpes em inglês
- [ ] Preservar efeitos, tipos, potência, precisão, PP e animações dos golpes
- [ ] Testar acentuação e largura das caixas de texto

## Marco 4 — Exploração
- [ ] Pokémon do primeiro slot seguindo o jogador
- [ ] Pokémon selvagens visíveis em áreas compatíveis
- [ ] Comportamentos de aproximação/fuga/observação, se suportados
- [ ] Validar transições, portas, cavernas, água, bicicleta e surfe

## Marco 5 — Dificuldade
- [ ] Equipes de treinadores reconstruídas com funções e cobertura
- [ ] Rivais com progressão coerente
- [ ] Líderes, Equipe Aqua/Magma, Elite e Campeão ajustados
- [ ] Testar a campanha com diferentes iniciais
- [ ] Evitar dificuldade baseada apenas em níveis inflados

## Marco 6 — Distribuição
- [ ] Regressão completa de estabilidade
- [ ] Testar em mGBA
- [ ] Gerar patch BPS/UPS a partir de uma ROM-base compatível
- [ ] Publicar notas de versão, hashes e instruções de aplicação

**Status:** nenhuma ROM personalizada foi compilada ainda. Cada marco será marcado como concluído somente após evidência de build/teste.
