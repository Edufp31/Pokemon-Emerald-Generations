# ROMs de referência

O projeto recebeu duas ROMs de referência. Nenhuma delas deve ser sobrescrita ou adicionada ao GitHub.

## Base limpa — Pokémon Emerald (USA, Europe)

**Resultado: correspondência exata com o registro de dump retail USA/Europe consultado.**

- Nome do arquivo: `Pokemon - Emerald Version (USA, Europe).gba`
- Tamanho: 16,777,216 bytes (16 MiB)
- Game code: `BPEE`
- Maker code: `01`
- Revisão no cabeçalho: `0`
- Header checksum armazenado/calculado: `0x72` / `0x72` (válido)
- CRC32: `1f1c08fb`
- MD5: `605b89b67018abcea91e693a4dd25be3`
- SHA-1: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- SHA-256: `a9dec84dfe7f62ab2220bafaef7479da0929d066ece16a6885f6226db19085af`

Os hashes CRC32, MD5, SHA-1 e SHA-256 coincidem com registros públicos de referência para **Pokémon - Emerald Version (USA, Europe)**. Isso confirma que o arquivo enviado corresponde à base esperada para muitos projetos de Emerald decompilado.

Fontes de conferência:
- https://gbhwdb.gekkio.fi/cartridges/AGB-BPEE-0/fexcollects-1.html
- https://data.spludlow.co.uk/no-intro/no-intro/Nintendo%20-%20Game%20Boy%20Advance/Pokemon%20-%20Emerald%20Version%20%28USA%2C%20Europe%29

## ROM localizada em português brasileiro — referência de localização

- Nome do arquivo: `Pokemon - Emerald (BR) (Zambrakas) (www.romsportugues.com).gba`
- Tamanho: 16,777,216 bytes (16 MiB)
- Game code: `BPEE`
- Header checksum armazenado/calculado: `0x72` / `0x72` (válido)
- CRC32: `BD826A51`
- MD5: `5f91214a7b563c858a94920796817d83`
- SHA-1: `18a2b0acdba046c71b8677bb58c9ee7d36f7a91f`
- SHA-256: `801dbb13523385676d129c837165806f12dcac04080a2272b994613831d385d9`

Os hashes CRC32 e SHA-1 coincidem com o registro público da tradução PT-BR de Pokémon Emerald por Zambrakas (2013). Isso identifica com precisão a versão enviada como referência de localização. Será usada somente para investigar e portar os textos/gráficos; não vamos aplicar essa ROM por cima da compilação Modern Emerald, pois os endereços e a estrutura da base decompilada podem ser diferentes.

## Regras de manuseio

- Manter as duas ROMs originais intactas.
- Não fazer commit nem upload das ROMs no GitHub.
- Usar a ROM USA/Europe para identificar a revisão retail esperada pelo build.
- Usar a ROM brasileira como referência de tradução.
- Não aplicar patches de ROM limpa diretamente sobre a ROM traduzida.
- Distribuir somente patches e código original do projeto, nunca a ROM comercial.

## Próxima verificação

A base retail foi identificada por hash. Agora é necessário compilar o código-fonte escolhido e validar que a saída é compatível com essa base e com o pipeline de patches. A compatibilidade da tradução brasileira será tratada separadamente.
