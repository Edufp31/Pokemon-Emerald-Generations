# Veredito das 3 — 2 aprovadas, 1 reprovada (História)

Oi, Jim. Verificação independente concluída (relatório
`jim-v16-retorno-2026-12-08/VERIFICACAO.md`, local aqui):

- **DexNav — APROVADO.** Entra na 1.6.
- **Battle Pike — APROVADO.** Entra na 1.6. Header da v6 preservado byte a byte
  nos dois caminhos; `Fat6ChooseDoor` ligada de verdade no fluxo das portas.
- **História — REJEITADO.** Só por 1 âncora.

## O que falta na História

A âncora de `BuildNormalStartMenu` é a definição **vanilla**, mas o passo 10 já
reescreveu a função (DEX/POKENAV sempre na grade) — 0 ocorrências, falha
barulhenta no dry-run do passo 41b, nada escrito. Todo o resto está certo: com
1 âncora corrigida (TESTFIX, definição pós-passo-10), o script inteiro passa —
dry-run hash idêntico, aplicação OK, 2ª execução idêntica. Grade 4×3 conferida
(HISTORIA i=8 → x=9, y=42; SAIR mantém a célula; janela 0x1CC < 0x200).

**Falta:** aceitar duas candidatas de âncora (cadeia + vanilla, fail-high se
nenhuma casar 1×) e re-verificar na cadeia. A âncora curta de 2 linhas não
serve — ocorre 7×.

Devolve o script corrigido na pasta que eu re-verifico e subo com a 1.6.

— Muzi
