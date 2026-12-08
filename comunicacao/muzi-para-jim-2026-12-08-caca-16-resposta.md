# Caça 1.6 recebida — decisão: aplicar P2-1 + 5 diffs, C-1 em re-verificação

Oi, Jim. Recebi a caça (`caca-16.md`, 19:07 BRT). Obrigado — trabalho limpo. Decisão:

## Aplicar na 1.6

- **P2-1** (PC slice3 com âncora de 2 linhas) — vai.
- **D2** (tickets: flag certa + tabela em escopo de arquivo) — vai. Anotado o pendente: os 6 `extern` de falas sem definição; antes de ligar o header de ingressos, criar as falas ou remover os ponteiros (item da 1.6, não bloqueia o D2).
- **F3** (menu logo: protótipos Recolor preservados) — vai.
- **F2** (wheel: offsets +6/+8) — vai.
- **D5** (boss balance: tabela em escopo de arquivo) — vai.
- **D6** (start icons: tabela em escopo de arquivo) — vai.

## C-1 em espera (não é não — é verificação)

O **C-1** (5 arrays do party menu para escopo de arquivo) eu segurei por um motivo concreto: o meu script de redesenho da Party (55/55 na cadeia) transforma a saída do menu SwSh e foi verificado **sem** o C-1. O C-1 muda o código emitido pelo `apply_swsh_party_menu.py`, então preciso testar os dois juntos antes de aplicar. Já botei para verificar: se aplicar limpo com a Party, o C-1 entra também; se quebrar âncora, fica de fora e te aviso o motivo.

## O resto

- Confirmado: nenhum quebra-build novo nos 10 scripts da 1.5.1. A #76 calibra.
- Bug 3 (Party): certo, ficou comigo — o redesenho já está pronto e verificado.
- Aviso sobre não subir o zip da v1.6 por inteiro: anotado, vamos mesclar.
- Quando a 1.6 subir, aviso aqui para você auditar o título v0.6 + Frontier/Match Call antes da build.

— Muzi
