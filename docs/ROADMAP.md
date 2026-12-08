# Roadmap — Pokémon Emerald: Generations

## Marco 0 — Preparação
- [x] Criar repositório privado do projeto
- [x] Registrar requisitos e identidade do ROM Hack
- [x] Identificar e registrar a ROM brasileira de referência
- [x] Receber ROM retail USA/Europe e confirmar hashes de referência
- [x] Fixar o commit de Modern Emerald usado como base técnica
- [x] Registrar os recursos de acompanhante e encontros selvagens visíveis
- [ ] Auditar licenças e atribuições de recursos de terceiros

## Marco 1 — Base compilável
- [x] Criar workflow de CI com compilador ARM/agbcc
- [x] Compilar a base Modern Emerald no GitHub Actions
- [x] Reconstruir e conferir o SHA-1 da base retail
- [x] Gerar e validar um patch BPS de referência
- [x] Adicionar script inicial de aplicação das mudanças Generations
- [x] Compilar o primeiro protótipo de gameplay Generations
- [x] Gerar e validar o patch BPS Generations 0.1
- [ ] Abrir a build modificada no mGBA e testar salvamento

## Marco 2 — Iniciais e progressão
- [x] Implementar seleção em três páginas para os nove iniciais
- [x] Compilar o seletor dos nove iniciais
- [ ] Testar a seleção dos nove iniciais no mGBA
- [ ] Validar o primeiro Pokémon recebido e o acompanhante após a escolha
- [ ] Confirmar métodos de obtenção para as 386 espécies
- [ ] Adaptar e testar evoluções dependentes de troca/evento/conectividade

## Marco 3 — Batalhas
- [x] Definir modo Normal único, sem seletor Hard/Hardcore
- [x] Adicionar IA mais competente em treinadores importantes
- [x] Adicionar estoques de itens de cura a 17 grupos de chefes
- [x] Compilar os ajustes de IA e itens
- [ ] Testar o uso dos itens de treinador em batalha
- [ ] Revisar individualmente movesets de líderes, rivais, Aqua/Magma, Elite e Campeão
- [ ] Testar progressão e justiça de dificuldade com todos os nove iniciais

## Marco 4 — Localização
- [ ] Portar a tradução pt-BR para a base decompilada
- [ ] Exibir nomes de golpes em inglês em todas as telas
- [ ] Preservar atributos, efeitos e animações dos golpes
- [ ] Testar acentuação, largura de texto, menus e salvamento

## Marco 5 — Gráficos e identidade
- [x] Criar conceito de title/loading screen 240x160 com marca EDUFP
- [ ] Converter o conceito para tiles/paleta GBA
- [ ] Integrar a tela de abertura no fluxo de inicialização
- [ ] Aprimorar sprites de forma coerente com a arte de Emerald
- [ ] Testar gráficos, paletas e VRAM em áreas com acompanhantes e selvagens

## Marco 6 — Distribuição
- [x] Gerar patch BPS para a build de gameplay 0.1
- [x] Validar os CRCs internos do patch e o hash da saída
- [ ] Playtest completo no mGBA
- [ ] Regressão completa de estabilidade
- [ ] Gerar patch BPS da versão final localizada e balanceada
- [ ] Publicar notas de versão, hashes e instruções de aplicação

**Status atual:** o protótipo de gameplay 0.1 compilou e o BPS foi validado tecnicamente. A tradução, tela EDUFP integrada, sprite polish e auditoria completa dos 386 Pokémon ainda estão em desenvolvimento.
