# D26 — Task 1 (P-02): conectar as evoluções offline + Surf/Fly sem HM de verdade, ou remover?

**Origem:** adendo à continuação, achado P-02 (ALTO). **Versão:** 1.6.5 (prefixo).
**Fontes:** `RELATORIO-CONTINUACAO-ADENDO.md` §3 P-02; `scripts/apply_task1_evo_offline_hm.py` (gera `include/task1_offline_evolutions.h` e `src/task1_free_surf_fly.c`).

## (a) Pergunta

A Task 1 (evoluções offline + Surf/Fly sem HM) é conectada de verdade no jogo, ou os scripts e o anúncio são removidos?

## (b) Contexto e evidência

- `scripts/apply_task1_evo_offline_hm.py` gera `include/task1_offline_evolutions.h` e `src/task1_free_surf_fly.c`, mas **nenhum `.c` inclui os headers e nada chama `Task1_*`** — a funcionalidade anunciada no relatório de build ("offline evolutions, Surf/Fly without HM", 1.5) **não existe no jogo**: as 13 espécies de troca (KADABRA, MACHOKE, GRAVELER, HAUNTER, POLIWHIRL, SLOWPOKE, ONIX, RHYDON, SEADRA, SCYTHER, PORYGON, CLAMPERL + 1) continuam inalcançáveis solo. Mesma classe do achado C-01 da 1.7 (Dragon Ascent sem tutor).
- Sub-detalhes medidos (contra `src/data/pokemon/tmhm_learnsets.h` do pin):
  - lista Surf do script com **74 espécies vs 102 do vanilla** — faltam 28 (AGGRON, AZURILL, DRAGONAIR, DRAGONITE, DRATINI, FURRET, GYARADOS, HARIYAMA, KANGASKHAN, LATIAS, LATIOS, LICKITUNG, LINOONE, LOTAD, LUGIA, MAKUHITA, MEW, MILTANK, NIDOKING, NIDOQUEEN, RAYQUAZA, RHYDON, SENTRET, SNEASEL, SNORLAX, TAUROS, TYRANITAR, ZIGZAGOON);
  - lista Fly com **38 vs 44** — faltam 10 (BEAUTIFLY, FLYGON, GOLBAT, GYARADOS, MASQUERAIN, MURKROW, SWABLU, TOGETIC, VIBRAVA, ZUBAT) e inclui 4 que **não** aprendem Fly no vanilla (CLAYDOL, LUNATONE, NINJASK, SOLROCK);
  - `RHYDON` está em `Task1_IsTradeEvolutionSpecies` (linha 49) mas `GetOfflineTradeEvolutionTarget` (linha 78) devolve `SPECIES_NONE` para ele — contradição interna;
  - `Task1_CanEvolveOffline` (linha 104) exige level ≥ 30 — arbitrário, sem justificativa documentada.
- Correlatos no mesmo padrão (verificar junto — Tarefa 2, outra entrega): Task 2 (`apply_task2_audit_386.py`), Task 3 (`apply_task3_boss_balance.py`) e Task 4 (`include/task4_start_menu_icons.h`, morto — confirmado pela docstring de `apply_edu_start_menu_icons_16.py:6,64,149`).
- Reprodução: na cadeia aplicada, grep por `Task1_` fora do próprio gerador não retorna chamadores; no jogo, tentar evoluir Kadabra sem troca não funciona e Surf/Fly continuam exigindo HM.
- Correção é do Muzi (decisão do Edu, 21:26 — o Jim não prepara mais correções).

## (c) Opções

**A. Conectar de verdade (com as listas corrigidas).**
- Prós: a funcionalidade anunciada passa a existir; 13 espécies ficam alcançáveis solo; Surf/Fly sem HM funcionam.
- Contras: precisa incluir os headers e chamar `Task1_CanEvolveOffline` no fluxo de evolução e `Task1_*` no uso de Surf/Fly em campo, **com as listas corrigidas contra o vanilla** (Surf 102, Fly 44, sem os 4 errados), corrigir o caso RHYDON e documentar (ou remover) o level ≥ 30. É o maior trabalho desta lista.
- Custo: [ESTIMATIVA] alto (wiring + listas + teste em jogo das 13 evoluções e dos 2 HMs).

**B. Remover os 4 scripts geradores e o anúncio do relatório de build.**
- Prós: some o código morto e a promessa falsa; zero risco de wiring errado.
- Contras: a funcionalidade anunciada na 1.5 deixa de existir oficialmente — é um recuo público; as 13 espécies continuam inalcançáveis solo.
- Custo: [ESTIMATIVA] baixo (remoção + ajuste do relatório).

**C. Conectar só parte (ex.: só evoluções offline, ou só Surf/Fly).**
- Prós: entrega metade do anunciado com metade do trabalho.
- Contras: a outra metade continua morta; o anúncio precisa ser corrigido do mesmo jeito.
- Custo: [ESTIMATIVA] médio.

## (d) Recomendação (não é decisão)

**A** — conectar de verdade, com as listas corrigidas. A funcionalidade foi anunciada na 1.5 e é um dos atrativos do projeto (jogar solo sem trocas); remover seria admitir que o anúncio era falso. Mas A só vale com as listas corrigidas contra o vanilla — conectar as listas erradas atuais trocaria código morto por bug vivo (28 espécies sem Surf, 4 com Fly que não deveriam ter).

## (e) Se ficar como está

O anúncio continua falso: as 13 espécies de troca continuam inalcançáveis solo e Surf/Fly continuam exigindo HM — com código morto no repo dizendo o contrário.
