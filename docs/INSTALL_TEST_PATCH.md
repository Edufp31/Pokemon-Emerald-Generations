# Aplicar o patch de teste — Pokémon Emerald: Generations 0.1

> Esta build é um protótipo de gameplay do Generations, ainda sem a localização completa e a tela EDUFP integrada.

## Downloads
- Arquivo do patch: `Pokemon_Emerald_Generations_0.1_test.bps`
- Build GitHub Actions: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/workflows/build-reference.yml
- Patcher no navegador: https://www.marcrobledo.com/RomPatcher.js/

## ROM de origem exigida
Use a ROM limpa Pokémon Emerald (USA, Europe), 16 MiB, BPEE:
- SHA-1: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- CRC32: `1f1c08fb`

Não use a ROM brasileira Zambrakas como fonte deste patch. Ela é referência para o futuro porte da tradução PT-BR.

## Aplicação
1. Guarde uma cópia intacta da ROM USA/Europe.
2. Baixe o artefato `pokemon-emerald-generations-v0.1-test-build` na execução do GitHub Actions.
3. Extraia o ZIP e localize `Pokemon_Emerald_Generations_0.1_test.bps`.
4. Abra https://www.marcrobledo.com/RomPatcher.js/.
5. No campo **ROM file/Source**, selecione a ROM USA/Europe limpa.
6. No campo **Patch file**, selecione o BPS acima.
7. Clique em **Apply patch** e salve o resultado como `Pokemon_Emerald_Generations_0.1_test.gba`.
8. No mGBA, use **Arquivo > Carregar ROM** e selecione o novo `.gba`.

O emulador abre o arquivo `.gba`, não o `.bps`. Nunca aplique este patch à ROM brasileira ou a uma ROM previamente modificada.

## Conteúdo previsto nesta build
- Nove iniciais, em páginas Kanto/Johto/Hoenn.
- Um único modo Normal; o seletor Normal/Hard/Hardcore foi removido do início.
- IA mais competente e itens de cura para treinadores importantes.
- Pokémon acompanhante e encontros selvagens visíveis da base Modern Emerald.

## Ainda pendente
- Tradução completa PT-BR com nomes dos golpes em inglês.
- Tela de abertura/title screen EDUFP integrada ao jogo.
- Polimento visual de sprites.
- Auditoria final dos 386 métodos de captura e evolução.

Crie um save novo e separado para esta build. Não reutilize saves de outras ROM hacks.
