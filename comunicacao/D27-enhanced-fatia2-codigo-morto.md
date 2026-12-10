# D27 — Enhanced Fatia 2 (P-04): conectar de verdade (com o mapa HM→insígnia corrigido) ou remover?

**Origem:** adendo à continuação, achado P-04 (ALTO). **Versão:** 1.6.5 (prefixo).
**Fontes:** `RELATORIO-CONTINUACAO-ADENDO.md` §3 P-04; `scripts/apply_enhanced_slice2.py` (cria `include/enhanced_fatia2_encounters.h`, `src/enhanced_fatia2_feebas.c`, `src/enhanced_fatia2_hm_flash.c`).

## (a) Pergunta

A Enhanced Fatia 2 (encontros unificados 386, Feebas fixo, HMs por insígnia, Flash automático) é conectada de verdade, ou o passo e os 3 arquivos gerados são removidos?

## (b) Contexto e evidência

- `scripts/apply_enhanced_slice2.py` cria `include/enhanced_fatia2_encounters.h`, `src/enhanced_fatia2_feebas.c` e `src/enhanced_fatia2_hm_flash.c` com helpers `EnhancedFat2_*` (`static inline`, sem nenhum chamador em todo o repo — prefixo ou 1.7) e sem nenhum call-site inserido. Os arquivos até compilam (Makefile usa glob de `src/*.c`), mas **encontros unificados 386, Feebas fixo, HMs por insígnia e Flash automático não existem no jogo**.
- **Latente:** o mapeamento HM→insígnia embutido (linhas 177–197) está **errado** vs vanilla (`src/party_menu.c:122–129`, tabela `sFieldMoves`): CUT→B3 e ROCK_SMASH→B2 (**trocados**; vanilla CUT→B1, ROCK_SMASH→B3) e DIVE→B8 (vanilla B7). FLASH→B2, STRENGTH→B4, SURF→B5, FLY→B6 e WATERFALL→B8 estão certos. Nenhuma declaração de rebalance intencional foi encontrada na docstring — [NÃO CONFIRMADO] se a troca foi intencional ou erro.
- Reprodução: na cadeia aplicada, grep por `EnhancedFat2` não retorna chamadores; no jogo, os encontros seguem o vanilla, Feebas segue o vanilla e HMs seguem o vanilla.
- Correção é do Muzi (decisão do Edu, 21:26 — o Jim não prepara mais correções).

## (c) Opções

**A. Conectar de verdade, com o mapeamento corrigido para o vanilla.**
- Prós: as 4 funcionalidades passam a existir; o mapa HM→insígnia fica certo (CUT→B1, ROCK_SMASH→B3, DIVE→B7).
- Contras: precisa incluir o header onde é usado e chamar `EnhancedFat2_CanLearnHmByBadge` / `ShouldAutoFlash` / `IsFeebasFixedSpot` / `MergeEncounterPools` nos fluxos correspondentes; teste em jogo dos 4 fluxos.
- Custo: [ESTIMATIVA] alto (wiring em 4 fluxos + teste).

**B. Remover o passo e os 3 arquivos gerados.**
- Prós: some o código morto e o mapa errado; zero risco de wiring errado.
- Contras: as 4 funcionalidades deixam de existir oficialmente; se um dia quiserem, recriam do zero.
- Custo: [ESTIMATIVA] baixo (remoção).

**C. Manter os arquivos e documentar o mapeamento como rebalance intencional.**
- Prós: zero trabalho de código.
- Contras: só vale **se** o rebalance foi intencional — [NÃO CONFIRMADO]; e mesmo assim as funcionalidades continuam mortas (sem call-site, o mapa não é usado por nada). Documentar um mapa que ninguém lê não resolve nada.
- Custo: zero — mas não resolve.

## (d) Recomendação (não é decisão)

**A, se as 4 funcionalidades são desejadas — com o mapeamento corrigido para o vanilla.** Se não forem prioridade, **B** (remover). **C** só vale se o Muzi confirmar que a troca CUT/ROCK_SMASH/DIVE foi rebalance intencional — e mesmo assim só depois de conectar (sem call-site, não há rebalance nenhum, só código morto com mapa errado).

## (e) Se ficar como está

Encontros unificados, Feebas fixo, HMs por insígnia e Flash automático continuam não existindo no jogo — com 3 arquivos compilando no repo e um mapa HM→insígnia errado esperando alguém conectar.
