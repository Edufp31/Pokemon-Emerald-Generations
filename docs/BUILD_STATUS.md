# Status de build — 8 de dezembro de 2026

## Build #7 — sucesso

- Workflow: Build Emerald reference + test patch
- Run ID: `47967032985`
- URL: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47967032985
- Conclusão: success
- Etapas: checkout, dependências, agbcc, compilação do Modern Emerald, reconstrução/verificação da ROM retail, geração BPS e upload do artefato — todas concluídas.

## Artefato gerado

- Nome do artefato: `modern-emerald-reference-test-patch`
- ID: `16126481186`
- Inclui `Modern_Emerald_reference.bps` e `build-report.txt`
- SHA-256 do BPS: `81f0c74f033ab28fd579b6c20c33387686c1b92aacd8f56b8d4ac13b9bde61b3`
- Tamanho: 15,367,994 bytes

O BPS foi aplicado e validado contra a ROM retail USA/Europe fornecida. Os checksums BPS conferiram e o resultado produziu SHA-256 `7c142b31038dd6a2e35469343708896a2a1070527168404ced1e6c5908f892e6`, igual à saída compilada Modern Emerald da execução #7.

## Base retail verificada

- SHA-1: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- CRC32: `1f1c08fb`
- Tamanho: 16 MiB

## Interpretação

Essa é uma **build de referência Modern Emerald**, não a ROM final Pokémon Emerald: Generations. Ainda não foram implementadas todas as regras próprias do projeto, incluindo os nove iniciais selecionáveis, todas as espécies obteníveis conforme nossa distribuição, tabela completa de evoluções sem trade/evento, nomes dos golpes em inglês com restante pt-BR e balanceamento muito difícil próprio.

## Próxima etapa

Importar/auditar a base-fonte fixada e começar alterações isoladas em branch do projeto Generations; manter o upstream devidamente creditado e verificar a compatibilidade da tradução brasileira. Depois gerar nova build e patch BPS próprios.
