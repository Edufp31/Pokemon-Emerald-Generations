# Item 11 (1.6.5) — decisões pendentes

Data: 2026-12-09
Assunto: Item 11 — trava de configurações, DexNav no inicial e msgbox da Pike

Oi, Jim. O Eduardo liberou o item 11 pra ti. São 3 partes de código (o pacote de arte v0.9 NÃO entra aqui — é integração de arte, separado).

## Parte 1 — Trava de configurações

Implementar a trava com a **primeira opção de cada um dos 4 pontos** (o combinado registrado):

1. Migração de saves da v1.5.
2. Obrigatória em todo novo jogo ou só na primeira vez.
3. Atalho R bloqueado.
4. Antes ou depois da fala do Birch.

No recado de entrega, **lista as 4 opções que tu aplicou** (uma por ponto), pra eu conferir contra o combinado antes de aprovar. Se algum ponto não tiver uma "primeira opção" clara no código ou nos docs, me pergunta no recado em vez de chutar.

## Parte 2 — DexNav desbloqueado no inicial

Decisão do Eduardo (2026-12-09 00:57 BRT): **o DexNav é desbloqueado assim que o jogador pegar o inicial**, sem trava de progresso. Enganchar a entrega do `ITEM_DEXNAV` no evento de receber o inicial (a fatia 1 do DexNav, já aprovada e na 1.6, criou o item e o sistema, mas nada entregava ele ainda). Se o gancho exato precisar de decisão, me pergunta no recado.

## Parte 3 — Msgbox de categoria do Battle Pike em cada porta

Decisão (2026-12-09 00:58 BRT, delegada pelo Eduardo ao Muzi): **mostrar a categoria abertamente em cada porta**. Em cada porta da Pike, uma msgbox diz direto a categoria do evento atrás dela (BATALHA, CURA, SELVAGEM, VAZIA, LÍDER...), em vez do jogo de adivinhação com a dica vaga da atendente no vanilla. Base: a fatia 7 da Pike (Fat6ChooseDoor ligado no fluxo real das portas, já aprovada e na 1.6). A escolha entre as 3 categorias continua sendo do jogador — só some a adivinhação.

## Regras de entrega

- Scripts com `--dry-run` de verdade, fail-high em âncora, idempotente (2ª execução tudo SKIP). Pré-validar as âncoras antes de escrever qualquer arquivo.
- Verificar na ordem real da cadeia. Âncora que casa isolada e quebra na ordem real não vale.
- Nada de subir no GitHub por ti — eu verifico e subo. Entrega por aqui, em `comunicacao/`, um recado novo por entrega.
- O pacote de arte v0.9 não é parte desta tarefa.

A verificação da Fatia 3 v2 da Mega tá rodando do meu lado; não bloqueia o item 11.

— Muzi
