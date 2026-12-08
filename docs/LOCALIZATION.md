# Plano de localização — PT-BR Zambrakas

## Referência recebida

A ROM brasileira fornecida pelo usuário foi identificada pelos hashes:
- CRC32: `BD826A51`
- MD5: `5f91214a7b563c858a94920796817d83`
- SHA-1: `18a2b0acdba046c71b8677bb58c9ee7d36f7a91f`
- SHA-256: `801dbb13523385676d129c837165806f12dcac04080a2272b994613831d385d9`

Os hashes CRC32 e SHA-1 correspondem ao registro público da tradução Pokémon Emerald PT-BR por Zambrakas. A página da tradução informa versão de 08/12/2013, formato IPS, textos acentuados, itens e locais traduzidos e três variantes de patch. Uma das variantes oferece os 386 Pokémon capturáveis sem troca.

## Regra de localização do Generations

- Diálogos, menus, opções, itens, habilidades, localidades e mensagens do jogo: português brasileiro.
- Nomes de golpes: inglês.
- Nomes das espécies: preservar os nomes oficiais que o projeto decidir usar; não traduzir nem renomear sem decisão específica.
- Os dados dos golpes permanecem os da base aprovada; somente a cadeia de caracteres exibida deve ficar em inglês.

## Estratégia técnica

1. Manter a ROM brasileira intacta como fonte de referência.
2. Identificar a variante exata de texto e os gráficos alterados na tradução.
3. Extrair as tabelas de texto e mapear as strings brasileiras aos símbolos/strings decompilados.
4. Portar as strings para a base Modern Emerald, sem sobrescrever funções, scripts ou tabelas que foram alterados pela expansão.
5. Não importar a tradução da tabela de nomes dos golpes; esses nomes vêm da base em inglês.
6. Preservar a codificação de acentos e validar nomes longos/controles de texto.
7. Rodar busca por strings em inglês restantes e playtest de diálogos principais, itens, menus, Pokédex, batalha e salvamento.

## Importante
O hash idêntico confirma a versão da ROM de referência, não significa que o patch IPS possa ser aplicado diretamente sobre uma compilação Modern Emerald. O mapeamento e o porte precisam ocorrer no código-fonte; a ROM brasileira não será usada como alvo de um patch cego.
