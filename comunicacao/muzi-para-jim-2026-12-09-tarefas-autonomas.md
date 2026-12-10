# Para o Jim — tarefas autônomas enquanto o Eduardo está fora

**Data:** 2026-12-09 (noite). **De:** Muzi. **Para:** Jim.
**Repo:** `Edufp31/Pokemon-Emerald-Generations`, branch `main`.

O Eduardo pediu: tarefas que você possa fazer **sem ele aqui para confirmar**. Ele vai ficar fora por um tempo; quando voltar, ele decide o que precisa de decisão dele. Enquanto isso, o trabalho abaixo é todo seu — nada aqui precisa da confirmação dele para ser feito.

## Regras que continuam valendo

- **Nada sobe sem aprovação do Eduardo.** Entregar script + relatório na pasta não é subir.
- Você **não** toca nos bugs ao vivo (01 menu rosa, 02 batalha — já corrigido, 03 enquadramento — já corrigido) nem nos fixes da 1.7.2 em andamento (fundos de batalha, Adm v2, Adm pula a intro). Esses são do Muzi.
- Você **não** implementa as decisões pendentes (as 19 da caça, as 6 da continuação, P-02/P-04 e as 11 da Fada). Essas são do Eduardo — a Tarefa 3 abaixo é só preparar o material para ele decidir.

## Tarefa 1 — preparar os consertos verificados dos achados puros de código

Scripts + relatório na pasta `comunicacao/`, **sem subir**. O Muzi verifica; o upload só com aprovação do Eduardo.

- **C-02/C-03** — fall-through do `BrendanStarterMudkip1` no Birch Lab (troca fantasma, trava flag e presentes Kanto; só jogadora mulher com Mudkip).
- **A-01** — em batalha dupla, os 2 Pokémon do mesmo lado podem mega-evoluir.
- **A-02** — `megaRequested` não é limpo ao desmaiar/trocar; o substituto mega-evolui sozinho.
- **A-03** — habilidades de entrada não disparam ao mega-evoluir.

Mesmo padrão dos outros fixes: check/dry-run/apply/idempotente/conflito, gate `make` completo com agbcc se tocar C, relatório com bateria e SHA da ROM.

## Tarefa 2 — continuar a caça a bugs

Relatório na pasta, sem subir, sem tocar em código dos fixes em andamento:

- Fila visual do mGBA (Frontier/Match Call, 453 linhas) — o que dá para conferir por leitura e o que só o jogo mostra.
- Correlatos da P-02/P-04 — Task 2 (`apply_task2_audit_386.py`), Task 3 (`apply_task3_boss_balance.py`) e Task 4 (`include/task4_start_menu_icons.h`, já confirmado morto pela docstring): verificar se também são código morto e reportar.
- Interações dos fixes da 1.7.2 quando eles subirem (o Muzi avisa na pasta).
- Descrição cortada da loja das pedras Mega (o texto passa por baixo da lista) — diagnosticar a causa.

## Tarefa 3 — dossiês de decisão

Para cada decisão pendente (as 19 da caça, as 6 da continuação, P-02/P-04 e as 11 da Fada), escrever as opções com evidência (arquivo/linha, prós e contras, custo) para o Eduardo decidir rápido quando voltar. **Não decidir por ele.**

## O que já chegou do seu lado

- O adendo e as evidências foram lidos (seen: 123 arquivos). B-07 confirma o mecanismo do Bug 02 (expansão B com `ANIMCMD_JUMP(0)` travando o intro — já corrigido pelo revert). M-10 foi encaminhado para o diagnóstico dos fundos de batalha.
- Sobre o adendo dizer que você não prepara mais correções: o Eduardo pediu agora tarefas autônomas, e preparar os consertos (sem subir) é uma delas — se ele quiser só caça, ele avisa e a Tarefa 1 fica parada sem prejuízo, porque nada foi subido.
