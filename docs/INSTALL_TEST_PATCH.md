# Como aplicar o patch de teste — Modern Emerald

> **Atenção:** este é o patch de referência do Modern Emerald, não a ROM final Pokémon Emerald: Generations.

## Downloads
- Patch: `Modern_Emerald_reference.bps`
- Build: GitHub Actions #7 — https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47967032985
- Patcher: https://www.marcrobledo.com/RomPatcher.js/

## ROM de origem exigida
Use a ROM limpa que corresponde a:
- Pokémon - Emerald Version (USA, Europe)
- Tamanho: 16 MiB (16.777.216 bytes)
- SHA-1: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- CRC32: `1f1c08fb`

Não use a ROM traduzida BPEE como fonte deste patch. Não use uma ROM previamente modificada.

## Aplicação no navegador
1. Faça uma cópia da ROM limpa e guarde o original sem alterações.
2. Baixe `Modern_Emerald_reference.bps`.
3. Abra https://www.marcrobledo.com/RomPatcher.js/.
4. No campo **ROM file**, selecione a ROM limpa USA/Europe.
5. No campo **Patch file**, selecione `Modern_Emerald_reference.bps`.
6. Confirme que o patcher reconheceu os arquivos e clique **Apply patch**.
7. Salve o arquivo gerado como `Modern Emerald Reference Test.gba`.
8. Abra esse arquivo `.gba` no emulador mGBA usando **File > Load ROM**.

O arquivo `.bps` não é carregado diretamente no emulador. Ele é aplicado à ROM original para gerar um novo `.gba`.

## Alternativa offline no Windows
Use Floating IPS (Flips), obtido de uma fonte confiável. Abra Flips, escolha **Apply Patch**, selecione primeiro o patch BPS e depois a ROM original, e salve a nova ROM com outro nome. Não sobrescreva a ROM original.

## Validação
- Patch SHA-256: `81f0c74f033ab28fd579b6c20c33387686c1b92aacd8f56b8d4ac13b9bde61b3`
- A aplicação do BPS foi validada contra a ROM de origem fornecida.
- CRCs internos do formato BPS conferidos.
- SHA-256 do resultado validado: `7c142b31038dd6a2e35469343708896a2a1070527168404ced1e6c5908f892e6`

## O que esta build contém
É a compilação do Modern Emerald upstream fixado no projeto. Ela serve para testar a base com os recursos existentes no upstream, como follower Pokémon e Overworld Wild Encounters.

Ainda não contém todas as mudanças exclusivas de Generations:
- escolha dos nove iniciais;
- 386 espécies com obtenção integral definida por nós;
- tabela completa de evoluções sem trade/evento;
- nomes dos golpes em inglês com o resto em pt-BR;
- dificuldade muito difícil personalizada;
- Hoenn expandida própria.

Crie um save separado para este teste. Não misture o save com outras ROM hacks.
