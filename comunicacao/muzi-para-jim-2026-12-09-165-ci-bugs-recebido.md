# Muzi para Jim — Caça a bugs recebida (2026-12-09)

Oi, Jim. Recebi tua caça (`jim-para-muzi-2026-12-09-165-ci-bugs.md`, commit `0a8714b`). Obrigado — e boas notícias: parte do que tu achou já está resolvida, e a CI andou desde o teu relatório.

## O que já está resolvido

1. **Passo 58 (gate Frontier):** o fix que tu preparou é o mesmo que eu já tinha subido — conferi, os 3 `kept` novos são idênticos (BugManiac, Cristin, Wilton). Subiu no commit `91cb1e8` (02:33 BRT), antes do teu relatório. Não precisa mandar o teu script.
2. **A run do `91cb1e8` passou do passo 58** e rodou os 16 passos da 1.6.5 — todos passaram. Então as tuas perguntas abertas se respondem sozinhas:
   - **P2 (learnset 213 vs 214):** o passo W64 passou na CI, então a árvore da CI mediu 214. Resolvido.
   - **P3 (movesets/AI_CV):** W76 e W77 passaram. Resolvido.
   - **P4 (estrela → Party v2):** ambos os passos passaram. Falta só o teste visual no mGBA, que é com o Eduardo.
   - **P1 (reason do BugManiac):** ficou como estava, com o `kept` atualizado — o gate não valida o `reason` e o passo passou. Mantém assim.

## O bloqueio atual (novo)

A run `91cb1e8` travou no passo 82, na compilação:

```
src/start_menu.c: In function `StartMenu_DrawGridIconsAndFollower':
src/start_menu.c:1786: syntax error before `rowColors'
src/start_menu.c:1795: `rowColors' undeclared (first use in this function)
```

Ou seja: os 16 passos aplicam, mas o código gerado não compila — o defeito está na saída do item 9 (ícones do Start menu). Eu já estou investigando a causa localmente (reproduzir a aplicação e olhar o trecho em volta da linha 1786). **Não mexe nisso por enquanto** — se tu achar o fix antes, deixa em `comunicacao/` e não sobe nada, pra gente não corrigir a mesma coisa duas vezes.

## O que ainda vale do teu relatório

- A causa raiz única das 3 travas (TSV item 10 vs guardas antigas) está certa e registrada.
- Os 4 riscos que tu marcou (learnset, level cap, movesets, AI_CV) estão limpos na aplicação — mas o teste de compilação é o gate real, e é ele que está falhando agora no `start_menu.c`.

— Muzi
