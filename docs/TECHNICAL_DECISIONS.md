# Decisões técnicas e referências

## Candidato de referência: Modern Emerald
Repositório público consultado: https://github.com/Mickosis/Modern_Emerald

O README do projeto declara:
- Pokémon acompanhantes para as 386 espécies da Geração I–III, incluindo shiny.
- Overworld Wild Encounters em grama alta, cavernas e água.
- Comportamentos de Pokémon selvagens que podem avançar, fugir ou observar.
- Baseado em Pokémon Emerald Legacy.
- Utiliza contribuições de múltiplos autores/projetos.

Isso torna o projeto uma referência técnica promissora para as duas mecânicas de exploração solicitadas. **Ainda não significa que o código tenha sido integrado ou que seja compatível com a tradução brasileira enviada.**

## Build upstream consultada
O README descreve compilação com:
```bash
make -f make_tools.mk -j$(nproc)
make -j$(nproc)
```
O workflow upstream menciona Ubuntu 22.04, `gcc-arm-none-eabi`, `binutils-arm-none-eabi`, `libpng-dev`, ferramentas host e agbcc. A build automatizada também depende de uma base retail compatível para gerar patch.

## Estratégia de integração
1. Fixar um commit/tag de upstream para reprodutibilidade.
2. Conferir licença e atribuições de cada componente.
3. Auditar dependências dos sistemas follower e Overworld Wild Encounters.
4. Decidir se Modern Emerald será a base ou somente referência; não misturar forks sem comparar alterações.
5. Preservar a localização brasileira e os nomes de golpes em inglês.
6. Adicionar nossos próprios dados, tabelas e scripts de progressão em commits isolados.

## Limites atuais
O GitHub foi conectado e este repositório privado está acessível para leitura e escrita. O código-fonte upstream ainda não foi importado para este repositório. Nenhuma compilação de ROM personalizada foi executada.


## ROM retail e alinhamento da base
A ROM USA/Europe enviada pelo usuário tem SHA-1 `f3ae088181bf583e55daf962a92bb46f4f1d07b7`. O arquivo `rom.sha1` no repositório Modern Emerald usa exatamente esse mesmo SHA-1 para `pokeemerald.gba`. Isso estabelece alinhamento entre a ROM enviada e a base retail que o processo de build upstream espera.

## Reprodutibilidade
- Repositório de referência: `Mickosis/Modern_Emerald`
- Commit fixado: `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`
- Workflow local: `.github/workflows/build-reference.yml`
- O workflow compila o upstream de referência, reconstrói a base vanilla a partir do commit histórico indicado pelo upstream e confere `rom.sha1`.
- O workflow envia somente um relatório de build como artefato; não envia ROM completa nem armazena ROM comercial no repositório.
- Este é um smoke test da base técnica, ainda não a build customizada Generations.
