# Status de build — 8 de dezembro de 2026

## Resultado: sucesso

GitHub Actions:
- Workflow: `Build Emerald reference baseline`
- Execução manual: #6
- Run ID: `47965826938`
- Job: `Compile pinned Modern Emerald reference`
- Conclusão: `success`
- Link: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47965826938

## Etapas confirmadas
- Checkout dos metadados do projeto: sucesso
- Checkout do upstream Modern Emerald fixado: sucesso
- Instalação das dependências de compilação: sucesso
- Build do agbcc: sucesso
- Build do Modern Emerald de referência: sucesso
- Reconstrução da ROM retail vanilla: sucesso
- Verificação de `rom.sha1`: sucesso
- Geração e upload do relatório: sucesso

## Hashes verificados
Base retail reconstruída:
- SHA-1 esperado: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- SHA-1 obtido: `f3ae088181bf583e55daf962a92bb46f4f1d07b7`
- Resultado: correspondência exata

Saída Modern Emerald de referência:
- Tamanho: 16,777,216 bytes
- SHA-256: `7c142b31038dd6a2e35469343708896a2a1070527168404ced1e6c5908f892e6`

Artefato do workflow:
- Nome: `emerald-reference-build-report`
- ID: `16125717666`
- Conteúdo: relatório de texto; nenhuma ROM comercial ou ROM compilada foi publicada como artefato.

## Interpretação
A compilação de referência foi bem-sucedida. Isso confirma que o pipeline, a toolchain e o build do código Modern Emerald fixado funcionam no GitHub Actions.

**Ainda não é uma build personalizada de Pokémon Emerald: Generations.** Nenhuma das features exclusivas do projeto (nove iniciais, evoluções alternativas, nomes dos golpes em inglês, balanceamento difícil, obtenção integral dos 386) foi implementada no código da ROM ainda. O workflow atual é um smoke test da base de referência e não publica ROM nem patch.

## Próximo marco
- Decidir e fixar a base-fonte final.
- Integrar apenas os componentes necessários do follower e dos encontros visíveis.
- Portar a localização pt-BR sem sobrescrever os nomes de golpes em inglês.
- Implementar e testar os sistemas próprios de Generations.
- Gerar um patch BPS contra a ROM retail compatível e disponibilizar para teste.
