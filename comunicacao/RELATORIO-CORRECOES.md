# Correções verificadas — achados puros de código da caça a bugs da 1.7

**Data:** 2026-12-09 (noite). **De:** Jim. **Para:** Muzi (verificação) / Edu (aprovação do upload).
**Pedido:** `muzi-para-jim-2026-12-09-tarefas-autonomas.md` — Tarefa 1.
**Trabalho LOCAL. Nada subiu para o GitHub** (nem push, nem navegador). O Muzi verifica; o upload só com aprovação do Edu.

**Scripts entregues (1 por conserto; C-02/C-03 juntos num só):**

- `correcoes/apply_fix_birchlab_mudkip_fallthrough_17.py` — C-02 + C-03
- `correcoes/apply_fix_mega_used_per_side_17.py` — A-01
- `correcoes/apply_fix_mega_requested_clear_17.py` — A-02
- `correcoes/apply_fix_mega_switchin_ability_17.py` — A-03

**Ordem na cadeia (todos rodam DEPOIS do script original):** Birch-fix depois de
`apply_fix_birchlab_trades_starter166.py`; os 3 da Mega depois de
`apply_mega_fatia2_v4.py`. Entre si, os 3 da Mega não têm ordem obrigatória
(âncoras disjuntas; a composição dos 3 no mesmo `battle_util.c` foi testada —
ver "Conflito / composição"). Nenhum script original foi editado.

**SHA da ROM: não há.** Nenhum build foi rodado (ver "Não verificado — precisa
de execução"). Não existe ROM nem hash para conferir nesta entrega.

---

## 1. C-02 + C-03 — `goto ChoseTradeMon(2)` no fim de `BrendanStarterMudkip1/2`

**Script:** `correcoes/apply_fix_birchlab_mudkip_fallthrough_17.py` (226 linhas).

**O que muda** (`data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc`,
+2 linhas, nada mais): adiciona o `goto` que falta no fim dos dois blocos:

- `BrendanStarterMudkip1` → `goto LittlerootTown_ProfessorBirchsLab_EventScript_ChoseTradeMon`
- `BrendanStarterMudkip2` → `goto LittlerootTown_ProfessorBirchsLab_EventScript_ChoseTradeMon2`

Com isso, depois da troca legítima (Mudkip → Treecko / Mudkip → Torchic) a
execução vai direto para `ChoseTradeMon(2)`, que seta
`FLAG_RIVAL_TRADE_1_COMPLETED` / `_2_COMPLETED` — e nunca mais cai no rótulo
novo `MayStarterBulbasaur1/2` (a troca fantasma). Só jogadora mulher com
Mudkip era afetada; os outros 11 rótulos antigos já tinham o `goto`.

**Opção usada:** o `goto` explícito, recomendado no relatório da caça. A
pergunta 5 das 19 pendentes (goto explícito vs. mover o ponto de inserção
dos rótulos novos para depois de `ChoseTradeMon(2)`) continua aberta para
o Edu/Muzi; a alternativa está documentada na docstring do script — mover
o ponto de inserção resolve o sintoma, mas deixa os dois blocos sem
terminador explícito e um futuro reordenamento reintroduziria o bug
silenciosamente.

**Âncoras** (fail-high, 1x cada; conferidas no pin vanilla `ff218fc`, onde os
blocos são idênticos ao estado pós-script-original, que não os toca):

| Âncora | Contagem |
|---|---|
| Bloco `BrendanStarterMudkip1` (rótulo + setvar + call + lockall + msgbox) | 1x em `scripts.inc` (vanilla) |
| Bloco `BrendanStarterMudkip2` (idem, DoTrade2 / TORCHIC) | 1x em `scripts.inc` (vanilla) |
| Marcador de aplicado (bloco + goto) | 0x no vanilla (ausente, como esperado) |
| Pré-requisito: `MayStarterBulbasaur1/2::` (gerados por `_label` + `NEW_STARTERS` no script original) e `ChoseTradeMon::` / `ChoseTradeMon2::` | presentes |

**Bateria de verificação (fixtures sintéticas, ver §5):** `--check` antes exit 1
(pendente) → `--dry-run` exit 0 sem escrever → apply exit 0 → `--check`
depois exit 0 → 2ª apply exit 0 no-op, md5 inalterado → `--dry-run` pós-apply
exit 0. **Verificado.**

**Não verificado — precisa de execução:** aplicação na árvore real da cadeia
(depende do estado pós-tradução/pós-item-10 e do md5 do script original);
`make` completo com agbcc; teste no mGBA (jogadora mulher, Mudkip, recusar
a troca fantasma e confirmar que a flag seta e a troca 2 abre). Motivo: o
gate de segurança do runtime sobre conteúdo clonado (o mesmo da caça) —
ver §5.

---

## 2. A-01 — `megaUsed` como flag por lado (1 Mega por lado em duplas)

**Script:** `correcoes/apply_fix_mega_used_per_side_17.py` (246 linhas).

**O que muda** (3 arquivos; o campo continua `u8 megaUsed[NUM_BATTLE_SIDES]`,
só a semântica de leitura/escrita muda — sem mudança de layout da struct,
sem tocar em saves):

- `include/battle.h`: comentário na declaração documentando a semântica
  ("flag por lado; não é bitmask por battler").
- `src/battle_controller_player.c`, toggle do START: `!(megaUsed[side] &
  gBitTable[battler])` → `!(megaUsed[side])`.
- `src/battle_controller_player.c`, `MoveSelectionDisplayMoveNames`: mesmo
  teste — sem isso a UI continuaria mostrando `(START)`/`(MEGA)` ao 2º mon
  depois de o 1º já ter mega-evoluído, enquanto o toggle recusaria.
- `src/battle_util.c`, transformação: `!(megaUsed[side] &
  gBitTable[attacker])` → `!(megaUsed[side])`; `megaUsed[side] |=
  gBitTable[attacker]` → `megaUsed[side] = TRUE`.

O reset por batalha já existe (`BattleStruct` é `AllocZeroed` por batalha,
`src/battle_util2.c:22`). Conferido por busca: só esses 3 sítios leem/escrevem
`megaUsed` no repo (nenhum outro script o toca).

**Ressalva conhecida:** em multi-battle por link (2 jogadores humanos por
lado), o bit por battler estaria certo — com a flag por lado, o parceiro de
link fica sem Mega depois que o primeiro mega-evolui. A regra oficial é 1
Mega por treinador; neste motor os dois battlers de um lado compartilham o
flag. Se o Edu/Muzi quiserem distinguir link-multi de duplas de 1 treinador,
é decisão pendente — este fix implementa a opção prescrita (flag por lado).

**Âncoras** (fail-high, 1x cada; conferidas no texto da Fatia 2, onde os 3
sítios vivem como literais, e no pin para o restante):

| Âncora | Contagem |
|---|---|
| `u8 megaUsed[NUM_BATTLE_SIDES];` (declaração, em `battle.h`) | 1x no texto da F2 |
| Toggle START (bloco `JOY_NEW(START_BUTTON)` + condição bitmask) | 1x no texto da F2 |
| Indicador (bloco `if (i == 0)` + condição bitmask) | 1x no texto da F2 |
| Transformação (`if (megaSpecies != ...)` + `megaUsed[side] \|= ...`) | 1x no texto da F2 |
| Pré-requisito: marcadores da F2 (`megaUsed[...]`, `megaRequested[...]`) | presentes |

**Bateria:** `--check` / `--dry-run` (sem escrita) / apply / `--check` /
2ª apply no-op / `--dry-run` pós-apply — todos exit 0 (ou 1 no `--check`
antes, como esperado). Fail-high: pré-requisito ausente → exit 1 sem
escrever. **Verificado** (em fixture; cadeia real pendente, ver §5).

**Não verificado — precisa de execução:** aplicação na cadeia real; `make`;
teste no mGBA (dupla com 2 pedras: 2ª Mega recusada com `SE_FAILURE`, e o
indicador some do 2º mon). Motivo: gate de segurança — ver §5.

---

## 3. A-02 — `megaRequested` limpo ao desmaiar/trocar e ao cancelar (B)

**Script:** `correcoes/apply_fix_mega_requested_clear_17.py` (232 linhas).

**O que muda** (2 arquivos, +1 linha útil em cada):

- `src/battle_util.c`, `HandleAction_UseMove`: **dentro** do ramo de battler
  ausente, `gBattleStruct->megaRequested[gBattlerAttacker] = FALSE;` antes do
  `return`. É o ponto único por onde passa todo battler que não vai agir
  neste turno — cobre o desmaio antes de agir (oponente mais rápido
  nocauteia), a troca forçada (Roar/Whirlwind) e qualquer outro caminho que
  marque o battler como ausente. O clear fica **dentro** do ramo ausente, e
  não antes do teste: limpar incondicionalmente no início da função apagaria
  o pedido do mon que vai agir normalmente e a Mega nunca dispararia.
- `src/battle_controller_player.c`, `HandleInputChooseMove`: no ramo do botão
  B (voltar à escolha de ação), `gBattleStruct->megaRequested[gActiveBattler]
  = FALSE;`. Cancelar a escolha de golpe desarma a Mega (o jogador volta a
  armar com START se quiser). Não se limpa no B da escolha de alvo nem no B
  do submenu de descrição: nesses casos o jogador continua na escolha de
  golpe e a Mega armada continua válida.

**Âncoras** (fail-high, 1x cada; conferidas no pin vanilla `ff218fc`):

| Âncora | Contagem |
|---|---|
| Bloco ausente (`if (*(&gBattleStruct->absentBattlerFlags) & ...)` + `B_ACTION_FINISHED` + `return`) | 1x em `src/battle_util.c` (`:85` no pin) |
| Ramo B (`else if ((JOY_NEW(B_BUTTON) \|\| gPlayerDpadHoldFrames > 59) && !sDescriptionSubmenu)` + `EmitTwoReturnValues(BUFFER_B, 10, 0xFFFF)`) | 1x em `src/battle_controller_player.c` — a linha do B aparece 3x no arquivo (ação/alvo/golpe), mas só a da escolha de golpe tem o `&& !sDescriptionSubmenu` |
| Pré-requisito: marcadores da F2 (`megaRequested[...]`) | presentes |

**Bateria:** igual à A-01, todos os passos com o exit esperado. Fail-high
extra: âncora duplicada (2x) → exit 1, nada escrito, mensagem de contagem.
**Verificado** (em fixture; cadeia real pendente, ver §5).

**Não verificado — precisa de execução:** aplicação na cadeia real; `make`;
teste no mGBA dos dois cenários do relatório (Blaziken envenenado com 1 de
HP arma a Mega e desmaia antes de agir → substituto NÃO mega-evolui sozinho;
armar a Mega, B, trocar → o mon que entra NÃO mega-evolui sozinho).
Motivo: gate de segurança — ver §5.

---

## 4. A-03 — habilidades de entrada disparam ao mega-evoluir

**Script:** `correcoes/apply_fix_mega_switchin_ability_17.py` (265 linhas).

**O que muda** (`src/battle_util.c`, só `HandleAction_UseMove`, 3 patches):

1. **Topo da função:** 2 locais — `u8 megaAbilityChanged = FALSE;` e
   `u16 megaOldAbility = ABILITY_NONE;` (mesma função, sem tocar em
   `BattleStruct`; `ABILITY_NONE` existe em `include/constants/abilities.h:4`).
2. **Bloco de transformação:** antes de trocar a habilidade, guarda a antiga
   (`megaOldAbility = gBattleMons[gBattlerAttacker].ability;`); depois da
   troca, `megaAbilityChanged = TRUE;`.
3. **Cauda da função:** depois de o script do golpe já ter sido escolhido
   (`gBattlescriptCurrInstr = gBattleScriptsForMoveEffects[...]` / ramo do
   Palace) e antes de `gCurrentActionFuncId = B_ACTION_EXEC_SCRIPT`, se a
   habilidade mudou (`megaAbilityChanged && ability != megaOldAbility`):
   ```c
   AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, gBattlerAttacker, 0, 0, 0);
   AbilityBattleEffects(ABILITYEFFECT_INTIMIDATE1, 0, 0, 0, 0);
   AbilityBattleEffects(ABILITYEFFECT_TRACE, 0, 0, 0, 0);
   ```
   Ordem igual a `TryDoEventsBeforeFirstTurn` (`src/battle_main.c:3893-3903`).
   Sem disparo duplo quando a habilidade base já era a mesma (ex.: Mega
   Tyranitar Sand Stream — o clima já estava ativo desde a entrada).

**Por que na cauda, e não no bloco de transformação** (ponto mais delicado
deste fix, conferido por leitura do motor): `AbilityBattleEffects` com
efeito empilha o script da habilidade sobre o cursor atual com
`BattleScriptPushCursorAndCallback` (`src/battle_util.c:3196`) e troca
`gBattleMainFunc` para `RunBattleScriptCommands`; quando o script da
habilidade termina (`end3` → `Cmd_end3`, que faz `BattleScriptPop()` e
restaura `gBattleMainFunc`), a execução volta ao script empilhado. No início
de `HandleAction_UseMove` o cursor ainda **não** é o script do golpe (ele só
é atribuído no fim da função) — chamar lá empilharia um cursor obsoleto e o
golpe nunca rodaria. No fim da função o cursor já é o script do golpe, então
os scripts de habilidade rodam antes dele, exatamente como
`Cmd_switchineffects` (`src/battle_script_commands.c:5424`) faz quando um mon
entra em campo. `ON_SWITCHIN` sozinho cobre clima (Drought/Drizzle/Sand
Stream), Forecast e Cloud Nine e arma os flags `STATUS3_INTIMIDATE_POKES` /
`STATUS3_TRACE`; `INTIMIDATE1`/`TRACE` são as chamadas que de fato baixam o
ATQ / copiam a habilidade. `AbilityBattleEffects` e as 3 macros estão
declaradas em `include/battle_util.h` (`:12-20`, `:90`), incluído por
`src/battle_util.c:6` — nenhum include novo.

**Ressalvas conhecidas:**

- A ordem de **exibição** fica invertida em relação ao motor (Trace, depois
  Intimidate, depois clima) porque as 3 chamadas empilham em LIFO; os 3
  efeitos rodam antes do golpe. Cosmético.
- Se o battler desmaiar entre a transformação e o fim da função (ramo Palace
  com HP 0, `return` antes da cauda), a habilidade não dispara — o mon já
  está fora de cena; sem efeito prático.
- `gLastUsedAbility` é tocado pelas 3 chamadas (o motor o seta para a
  habilidade nova); o script do golpe o re-seta durante a execução.

**Âncoras** (fail-high, 1x cada):

| Âncora | Contagem |
|---|---|
| Topo (`void HandleAction_UseMove(void)` + `u8 side;` + `u8 var = 4;`) | 1x em `src/battle_util.c` (vanilla) |
| Bloco de transformação (species/type1/type2/ability) | 1x no texto da F2 |
| Cauda (`BattleArena_AddMindPoints(gBattlerAttacker);` + `B_ACTION_EXEC_SCRIPT` + `}`) | 1x em `src/battle_util.c` (vanilla) |
| Pré-requisito: marcadores da F2 (bloco `megaRequested`, linha da ability) | presentes |

**Bateria:** igual às demais, todos os passos com o exit esperado.
**Verificado** (em fixture; cadeia real pendente, ver §5).

**Não verificado — precisa de execução:** aplicação na cadeia real; `make`
(este é o fix com mais risco de compilação/execução dos 4, pelo empilhamento
de scripts — o raciocínio acima é por leitura do motor, não por execução);
teste no mGBA (Charizard Y → sol; Manectric → ATQ do oponente cai; Alakazam
→ Trace copia; Tyranitar → sem disparo duplo). Motivo: gate de segurança —
ver §5.

---

## 5. Verificação — método, bateria e o que ficou pendente

### Método (igual ao da caça: auditoria estática, só leitura + execução só dos scripts novos)

- **Lidos antes de escrever:** skill `pokemon_emerald_patch_workflow`,
  `RELATORIO.md` (C-02/C-03, A-01/A-02/A-03), `work/iniciais/ACHADOS.md`
  (achados 1–2) e `work/mega/ACHADOS.md` (A1–A3), os 2 scripts originais
  (`apply_mega_fatia2_v4.py`, `apply_fix_birchlab_trades_starter166.py`) na
  íntegra, e o pin vanilla `ff218fc` (`work/upstream/`).
- **Conferido por leitura no motor** (não inventado): `BattleStruct` é
  `AllocZeroed` por batalha (`battle_util2.c:22`); `AbilityBattleEffects`
  (`battle_util.c:2414`) e o caso `ON_SWITCHIN` (clima/Intimidate/Trace/
  Forecast/Cloud Nine, via `gLastUsedAbility = gBattleMons[battler].ability`);
  `BattleScriptPushCursorAndCallback` (`battle_util.c:3196`) e `Cmd_end3`
  (`battle_script_commands.c:4122`, `BattleScriptPop()` + restaura
  `gBattleMainFunc`); `Cmd_switchineffects` (`:5424`) como precedente de uso;
  `gAbsentBattlerFlags` global vs. cópia em `gBattleStruct->absentBattlerFlags`
  (sincronizada em `battle_main.c:3924/4031`); os 3 ramos B em
  `battle_controller_player.c` (ação `:310`, alvo `:376`, golpe `:547`).
- **Regras da skill seguidas:** fix em script novo (não no fonte gerado nem
  no script original); idempotente; `--dry-run` de verdade; fail-high em
  âncora (qualquer contagem ≠ 1 aborta sem escrever); pré-validação total
  antes de escrever; `--check`; sem `TEXT_COLOR_BLACK`, sem
  `COMPOUND_STRING`, sem símbolo/função/arquivo/campo/texto inventado (todos
  conferidos no pin ou criados pela Fatia 2 / pelo script original).

### Bateria executada (scripts novos, em fixtures sintéticas em `/tmp/fix17/`)

As fixtures contêm **só os excertos de âncora** (textos curtos) + marcadores
de pré-requisito — não a árvore clonada. Por script: `--check` antes (exit 1,
pendente) → `--dry-run` (exit 0, md5 de todos os arquivos inalterado) →
apply (exit 0) → `--check` depois (exit 0) → 2ª apply (exit 0, no-op, md5
inalterado) → `--dry-run` pós-apply (exit 0). Fail-high: âncora duplicada
(A-02) → exit 1, nada escrito; pré-requisito ausente (A-01) → exit 1, nada
escrito. **Resultado: 0 falhas.** Syntax check (`py_compile`) 4/4 OK.
Contagem de âncoras contra as fontes reais: 13/13 com 1x; pré-requisitos
OK. Composição: os 4 scripts aplicados em sequência na mesma fixture
coexistem (A-01+A-02+A-03 no mesmo `battle_util.c`, A-01+A-02 no mesmo
`battle_controller_player.c`) — resultado final inspecionado por leitura.

### Não verificado — precisa de execução (bloqueado, não contornado)

| Item | Motivo |
|---|---|
| Aplicação na árvore real da cadeia (estado pós-passos 1–118) | A cadeia local não foi rodada: ao clonar o upstream, o runtime levantou o mesmo alerta de segurança da caça anterior — rodar/aplicar/compilar o conteúdo clonado só com aval explícito. Não tentei contornar. |
| `make` completo com agbcc (gate da Tarefa 1) | Mesmo bloqueio acima. Em especial a A-03 (empilhamento de scripts de habilidade) só se confirma com build + execução. |
| SHA da ROM | Sem build, não há ROM nem hash. Dito explicitamente: **não há SHA nesta entrega.** |
| Teste no mGBA dos 4 consertos (cenários na §1–§4) | Precisa de build + jogo. |
| Scripts-alvo vs. `main` atual | As cópias usadas são as da caça (`work/repo/scripts/`, 2026-12-09, CI #94, commit `865f9d6`). Não conferi contra o `main` ao vivo a partir deste subagente (sem navegador live). Os 4 scripts novos são fail-high: se a Fatia 2 v4 ou o Birch mudaram no `main`, eles abortam sem escrever em vez de aplicar errado — mas o Muzi precisa confirmar que as âncoras continuam as mesmas antes de rodar na cadeia. |

### Conflito / composição

- Nenhum dos 4 scripts edita um script original nem outro fix; as âncoras
  são disjuntas (a única sobreposição é intencional e testada: os 3 da Mega
  em `battle_util.c`).
- Não tocam nos bugs ao vivo 01/02/03 nem nos fixes da 1.7.2 em andamento
  (fundos de batalha, Adm v2, Adm pula a intro); não implementam nenhuma
  decisão pendente.
- A-01 e A-02 tocam `battle_controller_player.c` em pontos diferentes (toggle
  START / indicador / ramo B) — sem sobreposição de âncora.

---

## 6. Arquivos entregues (tudo local, nada subido)

- `correcoes/apply_fix_birchlab_mudkip_fallthrough_17.py` — C-02/C-03
- `correcoes/apply_fix_mega_used_per_side_17.py` — A-01
- `correcoes/apply_fix_mega_requested_clear_17.py` — A-02
- `correcoes/apply_fix_mega_switchin_ability_17.py` — A-03
- `RELATORIO-CORRECOES.md` — este relatório

**Próximo passo para o Muzi:** conferir as âncoras contra o `main` atual
(Fatia 2 v4 e Birch inalterados?), rodar os 4 scripts na cadeia real (ordem:
depois dos originais), `make` + mGBA nos cenários das §1–§4, e só então
pedir a aprovação do Edu para o upload.
