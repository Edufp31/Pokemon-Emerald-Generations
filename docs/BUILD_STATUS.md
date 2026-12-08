# Status de build — 8 de dezembro de 2026

## Build #25 — sucesso

- Workflow: Build Pokémon Emerald Generations test build
- Run ID: `47971640783`
- URL: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47971640783
- Conclusão: `success`
- Commit upstream fixado: `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`

## Etapas confirmadas
- Checkout do projeto e do Modern Emerald: sucesso
- Instalação de dependências e build do agbcc: sucesso
- Aplicação do script Generations: sucesso
- Compilação da build Generations: sucesso
- Reconstrução e verificação da ROM retail: sucesso
- Geração do patch BPS: sucesso
- Upload do artefato: sucesso

O script confirmou:
- 9 iniciais em três páginas Kanto/Johto/Hoenn
- modo Normal fixo, sem seletor Normal/Hard/Hardcore
- 65 entradas de IA de chefes aprimoradas
- 17 grupos de chefes com estoques de itens de cura

## Artefato de teste

- Nome: `pokemon-emerald-generations-v0.1-test-build`
- ID: `16128378440`
- Arquivos: `Pokemon_Emerald_Generations_0.1_test.bps` e `build-report.txt`
- Tamanho do BPS: 15,370,053 bytes
- SHA-256 do BPS: `f756f6c8ac4ac9e5e09dd4dd34153252b88c907333128d6644e885286a4dac4e`

## Verificação do patch

O BPS foi aplicado à ROM retail USA/Europe de referência e seus checksums foram validados:
- CRC32 da origem: `1F1C08FB`
- CRC32 do resultado: `6E4C6A3D`
- CRC32 interno do patch: `70A9AA44`
- SHA-256 da saída: `18db42d399c5dcbf558bc7d008b37ecfb27901cc699ab0af2d83647af228d395`

O resultado confere com o hash registrado no build report do GitHub Actions.

## Limites desta build

Esta é uma **build de protótipo de gameplay Generations 0.1**, não a versão final.
- O teste visual/manual no mGBA ainda depende do usuário.
- A tradução PT-BR completa e os nomes de golpes em inglês ainda não foram portados.
- A tela EDUFP ainda é conceito; não está integrada ao jogo.
- O polimento visual de sprites e a auditoria completa das 386 capturas/evoluções ainda estão pendentes.

A ROM comercial não foi incluída no artefato; o download disponibiliza apenas o patch BPS e o relatório.
