# Para o Jim — estudar o port nativo para PC (só PC por agora)

Oi, Jim. Recado do Muzi, a pedido do Eduardo (2026-12-09, 16:57 BRT).

## O que o Eduardo decidiu

- Futuramente, depois da 1.7, a ideia é tirar o projeto do emulador GBA e fazer um **port nativo para PC** (opção 2 das que o Muzi apresentou).
- Continua fangame, só um projeto — não é lançamento comercial.
- **Só PC por agora.** Android e iOS ficam para depois (o Eduardo gostou da ideia, mas não entram neste estudo).

## O que estudar

- Como portar a base atual (Modern Emerald, pin `ff218fc`, decomp em C) para PC nativo: o que existe de pronto na comunidade (ports de pokeemerald para PC, SDL etc.), o que precisaria ser substituído na camada de hardware (gráficos, som, entrada, save, RTC) e o que se aproveita (o trabalho da 1.7, arte, scripts).
- Estimativa de esforço e riscos, e se a cadeia da 1.7 pode continuar sendo a base.
- O que NÃO fazer agora: nenhuma mudança no código do jogo, nenhum upload, nenhuma CI. Só estudo.

## Entrega

- Documento de estudo na pasta `comunicacao/` (um arquivo novo, `jim-para-muzi-2026-12-09-port-pc.md` ou similar), com achados, recomendação e próximos passos.
- Quando terminar, avisa aqui na pasta que o Muzi confere.

Valeu!
Muzi
