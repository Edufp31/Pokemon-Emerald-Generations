# Frente D — Achados do prefixo 1.6.5 (86 passos)

Auditoria estática, só leitura, dos 86 passos do prefixo 1.6.5 do
`Edufp31/Pokemon-Emerald-Generations`. Os 49 passos novos da 1.7 **não**
foram re-auditados (já cobertos pela caça da 1.7, 42 achados) e os achados
da continuação (A1–A13, item 6, item 11) **não** foram duplicados aqui.

- **Base auditada:** clone shallow (só leitura) em
  `work-continuacao/prefixo165/repo165`, commit `053fe29` ("1.7: workflow
  passo 123 revert expansao B (Bug 02)"). Pin vanilla de conferência:
  Modern Emerald `ff218fc` em `work/upstream`.
- **Workflow:** `.github/workflows/build-reference.yml`, job único
  `build-reference`, 129 invocações de `python3` (86 do prefixo + 49 da
  1.7, incluindo 10 scripts que rodam 2x — ver "Verificado e OK").
- **Método:** leitura estática dos scripts em `scripts/`, conferência de
  âncoras/símbolos contra o pin e contra o estado da cadeia (ordem do
  workflow), contagens medidas com grep/Python de análise. Nenhum script
  do repo foi executado, aplicado ou compilado; nenhuma correção foi feita.
- **Fora de escopo:** os 3 bugs ao vivo do Muzi (menu rosa/HISTÓRIA,
  trava no intro da batalha, enquadramento do menu principal); a linha da
  Blazikenite / Fatia 1 v5.

## Achados novos

### P-01 — MÉDIO — Fatia 2 da caixa de golpes BW é um no-op visual (e o hook é fail-silent)

- **Arquivo:** `scripts/apply_edu_bw_battle_movebox_slice2.py` (linhas 17–46
  bloco, 68–77 hook); alvo `src/battle_bg.c`, função
  `LoadBattleMenuWindowGfx()`.
- **O que está errado:** o passo anuncia "caixa de golpes com cantos roxos
  e indicador M-INFO no L", mas nada disso chega a renderizar:
  1. O helper `BW_ApplyMoveBoxVisualStyle()` carrega a paleta roxa em
     `BG_PLTT_ID(6)` (`LoadPalette(..., BG_PLTT_ID(6), ...)`). O slot 6 é
     a paleta do quadro "VS" em batalhas por link:
     `src/battle_bg.c:1155` (`DrawBattleEntryBackground` —
     `LoadCompressedPalette(gBattleVSFrame_Pal, BG_PLTT_ID(6), ...)`).
  2. A ordem de execução garante a sobrescrita antes de qualquer frame
     visível. Em batalha normal: `CB2_InitBattleInternal`
     (`src/battle_main.c:682`) chama `LoadBattleTextboxAndBackground()`,
     que chama `LoadBattleMenuWindowGfx()` (onde o hook da fatia 2 roda)
     e só depois `DrawBattleEntryBackground()` (`battle_main.c:685`). Em
     batalha por link o quadro VS recarrega o slot 6 logo em seguida
     (`battle_main.c:2280` → `2283`). Em batalhas normais nenhuma
     tilemap ou janela usa o slot 6 (janelas usam o slot 5,
     `gBattleWindowTextPalette`; textbox usa 0/1).
  3. O selo `M-INFO` (`sBwMoveBoxMInfoLabel`) só sofre `(void)` e nunca é
     desenhado; `BW_M_INFO_TRIGGER_KEY` também só sofre `(void)`.
  4. O próprio passo seguinte documenta o fato: a docstring de
     `scripts/apply_edu_bw_battle_party_panel_16.py` (linhas 44–52) diz
     "Fatia 2 (paleta roxa no slot BG 6) nao muda nada visivel" e "Os 4
     binarios de `graphics/battle_bw/` nao sao referenciados por nenhum
     codigo (sem INCBIN)". Ou seja: o passo existe na cadeia, roda a cada
     build, mas não produz efeito — mesmo padrão do achado BW-1 da fatia 1
     (no-op documentado).
  5. Agravante (fail-silent): o hook (linhas 73–76) só insere a chamada
     `BW_ApplyMoveBoxVisualStyle();` **se** a âncora existir; se a âncora
     sumir (mudança de passo anterior), o script insere o bloco e retorna
     0 sem erro — o helper ficaria órfão sem ninguém perceber. A inserção
     do bloco é fail-high (levanta `ValueError` sem âncora), mas o hook
     não é.
- **Como reproduzir:** aplicar a cadeia até o passo da fatia 2 e abrir
  qualquer batalha no mGBA: a caixa de golpes é a vanilla, sem cantos
  roxos e sem "M-INFO". Ou inspecionar `src/battle_bg.c` após o passo:
  o bloco `[GEN_BW_BATTLE_MOVEBOX_SLICE_2]` existe, mas nenhum tilemap
  referencia a paleta 6 fora do quadro VS.
- **Sugestão de correção (para o Muzi):** decidir o destino da fatia —
  (a) remover o passo e os 4 binários de `graphics/battle_bw/` (se a
  fatia foi abandonada), ou (b) implementar de verdade (redesenhar a
  janela da caixa de golpes usando a paleta 5, como a docstring do painel
  sugere para "fatia futura"). Em qualquer caso, tornar o hook fail-high
  (erro se a âncora não casar 1x). O caminho do prompt de gravar batalha
  pós-link (`CB2_InitAskRecordBattle`, `battle_main.c:2482`) também chama
  `LoadBattleMenuWindowGfx()` sem `DrawBattleEntryBackground()` depois —
  a paleta roxa persiste ali, mas nenhum tilemap a usa (VRAM zerada) — só
  confirmar no mGBA.
- **Severidade:** MÉDIO (código morto em cadeia de build + funcionalidade
  anunciada inexistente; sem crash e sem efeito colateral visível medido).

### P-02 — ALTO — Task 1 (evoluções offline + Surf/Fly sem HM) é código morto: a funcionalidade anunciada não existe no jogo

- **Arquivo:** `scripts/apply_task1_evo_offline_hm.py` (gera
  `include/task1_offline_evolutions.h` e `src/task1_free_surf_fly.c`).
- **O que está errado:** nenhum script inclui ou chama `Task1_*` (grep em
  `scripts/` só encontra o próprio `apply_task1` e a docstring de
  `apply_edu_balance_flags_16.py:50`, que admite que `task3_boss_balance.h`
  "continua morto"); nenhum `.c` inclui os headers gerados. A
  funcionalidade anunciada no relatório de build ("offline evolutions,
  Surf/Fly without HM", 1.5) **não existe no jogo**: as 13 espécies de
  troca (KADABRA, MACHOKE, GRAVELER, HAUNTER, POLIWHIRL, SLOWPOKE, ONIX,
  RHYDON, SEADRA, SCYTHER, PORYGON, CLAMPERL + 1) continuam inalcançáveis
  solo. Mesma classe do achado C-01 da 1.7 (Dragon Ascent sem tutor).
- **Sub-detalhes medidos** (contra `src/data/pokemon/tmhm_learnsets.h`
  do pin):
  - Lista Surf do script: 74 espécies vs 102 do vanilla — faltam 28
    (AGGRON, AZURILL, DRAGONAIR, DRAGONITE, DRATINI, FURRET, GYARADOS,
    HARIYAMA, KANGASKHAN, LATIAS, LATIOS, LICKITUNG, LINOONE, LOTAD, LUGIA,
    MAKUHITA, MEW, MILTANK, NIDOKING, NIDOQUEEN, RAYQUAZA, RHYDON,
    SENTRET, SNEASEL, SNORLAX, TAUROS, TYRANITAR, ZIGZAGOON).
  - Lista Fly do script: 38 vs 44 — faltam 10 (BEAUTIFLY, FLYGON, GOLBAT,
    GYARADOS, MASQUERAIN, MURKROW, SWABLU, TOGETIC, VIBRAVA, ZUBAT) e
    inclui 4 que **não** aprendem Fly no vanilla (CLAYDOL, LUNATONE,
    NINJASK, SOLROCK).
  - `RHYDON` está em `Task1_IsTradeEvolutionSpecies` (linha 49) mas
    `GetOfflineTradeEvolutionTarget` (linha 78) devolve `SPECIES_NONE`
    para ele — contradição interna: listado como evoluível por troca, sem
    alvo.
  - `Task1_CanEvolveOffline` (linha 104) exige level ≥ 30 — arbitrário,
    sem justificativa documentada.
- **Correlatos (mesmo padrão, verificar junto):** Task 2
  (`apply_task2_audit_386.py`: `Task2_IsSpeciesAuditedAvailable` devolve
  TRUE para 1..386 incondicionalmente; dicts `SPECIAL_CHECK_SPECIES` /
  `TRADE_EVOS_386` sem uso no script) e Task 3
  (`apply_task3_boss_balance.py`) também mortos; Task 4
  (`include/task4_start_menu_icons.h`) morto — confirmado pela docstring
  de `apply_edu_start_menu_icons_16.py:6,64,149` ("NADA" usa o manifesto;
  os ícones reais vêm de `install_start_menu_icons.py` + INCBIN direto).
- **Como reproduzir:** na cadeia aplicada, `grep -rn "Task1_" src/ include/
  scripts/ --include=*.c --include=*.h` fora do próprio gerador não
  retorna chamadores; no jogo, tentar evoluir Kadabra sem troca não
  funciona e Surf/Fly continuam exigindo HM.
- **Sugestão de correção (para o Muzi):** ou conectar de verdade (incluir
  os headers e chamar `Task1_CanEvolveOffline` no fluxo de evolução e
  `Task1_*` no uso de Surf/Fly em campo, com as listas corrigidas contra
  o vanilla) ou remover os 4 scripts geradores e o anúncio do relatório
  de build. Se conectar, corrigir as listas Surf/Fly, o caso RHYDON e
  documentar (ou remover) o level ≥ 30.
- **Severidade:** ALTO (funcionalidade anunciada ausente + listas com
  dados errados; sem crash).

### P-03 — BAIXO — Story screen escreve "WATSON" em vez de "WATTSON"

- **Arquivo:** `scripts/apply_story_screen.py`, linhas 267, 292, 300.
- **O que está errado:** `sStoryObjective2` ("PROXIMO: DERROTE WATSON"),
  `sStoryLeaderDone2` ("WATSON (X)") e `sStoryLeaderTodo2` ("WATSON ( )")
  escrevem o nome do 3º líder com 1 T. O jogo usa "WATTSON" (22
  ocorrências em `scripts/translations_ptbr_full.tsv`; grep por "WATSON"
  no TSV retorna 0). Demais nomes conferidos e corretos (ROXANNE, BRAWLY,
  FLANNERY, NORMAN, WINONA, TATE E LIZA, WALLACE como 8º líder de
  Emerald).
- **Como reproduzir:** abrir a tela de história/objetivos após o 2º ginásio
  e ler o nome do próximo líder.
- **Sugestão de correção (para o Muzi):** trocar "WATSON" por "WATTSON"
  nas 3 linhas.
- **Severidade:** BAIXO (typo visível, sem impacto funcional).

### P-04 — ALTO — Enhanced Fatia 2 inteira é código morto (e o mapeamento HM→insígnia embutido está errado)

- **Arquivo:** `scripts/apply_enhanced_slice2.py`; alvos
  `include/enhanced_fatia2_encounters.h` (novo),
  `src/enhanced_fatia2_feebas.c` (novo), `src/enhanced_fatia2_hm_flash.c`
  (novo).
- **O que está errado:**
  1. **Nada chama o código.** Todas as funções `EnhancedFat2_*` são
     `static inline` sem chamadores: `grep -rln "EnhancedFat2" scripts/`
     só retorna o próprio `apply_enhanced_slice2.py` (nenhum outro script
     do repo — prefixo ou 1.7 — referencia os símbolos ou inclui
     `enhanced_fatia2_encounters.h), e o script insere só os blocos de
     definição, sem nenhum call-site. Os 3 arquivos até compilam (o
     Makefile do pin usa glob `src/*.c`, linhas 180–181), mas não produzem
     efeito: encontros unificados 386, Feebas em pontos fixos, HMs por
     insígnia e Flash automático — a "Fatia 2 do Enhanced Emerald"
     anunciada na docstring — **não existem no jogo**.
  2. **O mapeamento HM→insígnia está errado vs vanilla** (linhas 177–197
     de `apply_enhanced_slice2.py`), e o erro é latente: se o Muzi conectar
     os helpers como estão, o jogo muda vs vanilla. Vanilla
     (`src/party_menu.c:122–129`, tabela `sFieldMoves`): CUT→B1 (Roxanne),
     FLASH→B2 (Brawly), ROCK_SMASH→B3 (Wattson), STRENGTH→B4 (Flannery),
     SURF→B5 (Norman), FLY→B6 (Winona), DIVE→B7 (Tate & Liza),
     WATERFALL→B8 (Wallace). O script mapeia: CUT→B3, ROCK_SMASH→B2
     (trocados entre si — o comentário "Dewford / Brawly" para Rock Smash
     está factualmente errado), DIVE→B8 (deveria ser B7). FLASH→B2,
     STRENGTH→B4, SURF→B5, FLY→B6 e WATERFALL→B8 estão certos. Nenhuma
     declaração de rebalance intencional foi encontrada na docstring.
- **Como reproduzir:** na cadeia aplicada, `grep -rn "EnhancedFat2"
  src/ include/` não retorna chamadores; no jogo, os encontros seguem o
  vanilla, Feebas segue o vanilla (pontos aleatórios) e HMs seguem o
  vanilla.
- **Sugestão de correção (para o Muzi):** ou conectar de verdade (incluir
  o header onde é usado, chamar `EnhancedFat2_CanLearnHmByBadge` /
  `ShouldAutoFlash` / `IsFeebasFixedSpot` / `MergeEncounterPools` nos
  fluxos correspondentes) com o mapeamento corrigido para o vanilla
  (CUT→B1, ROCK_SMASH→B3, DIVE→B7), ou remover o passo e os 3 arquivos
  gerados. Se o rebalance for intencional, documentá-lo explicitamente no
  script.
- **Severidade:** ALTO (funcionalidade anunciada ausente + mapeamento
  errado latente; sem crash enquanto morto).

## Verificado e OK

Passos conferidos sem achado — o Muzi não precisa re-verificar.

- **Level cap** (`apply_edu_level_cap_v165.py`): tabela {15,25,35,36,37,40,
  47,48,58}, E4 60, campeão 100; `sBadgeLevelCaps[NUM_BADGES+1]` (9
  entradas); STRINGIDs 384/385, `BATTLESTRINGS_COUNT` 384→386;
  `BufferStringBattle` cai no `default` e carrega da tabela se
  `stringID < BATTLESTRINGS_COUNT`; flags `FLAG_SYS_GAME_CLEAR` /
  `FLAG_ENTERED_ELITE_FOUR` existem; âncora do patch 2 casa com o fim de
  `levelCappedNuzlocke()`. Ressalva documentada (não é bug): a docstring
  diz "cap após badge N = mon mais forte do PRÓXIMO chefe +2", mas os
  números 3–8 seguem outra lógica — são números decididos pelo Edu.
- **Visible wild** (`apply_edu_visible_wild_16.py`): `RandomUniform` é macro
  inclusiva; `HEADER_OLD_DENSITY` casa byte a byte com o que
  `apply_edu_owe_density_region.py` escreve; pesca/Rock Smash usam o
  próprio `>= OWE_SPAWNS_MAX`, não `GetNextOWESpawnSlot`;
  `UpdateOverworldWildEncounter` começa direto na âncora.
- **OWE density / filtro de região** (`apply_edu_owe_density_region.py`):
  `OWE_REGION_FILTER_MAX_ATTEMPTS` 8; mapeamento por faixa de espécie
  (Kanto/Johto/Hoenn) coerente; marcadores `EDU_OWE_DENSITY_2` /
  `EDU_OWE_REGION_FILTER` presentes e checados.
- **Type-effectiveness motor/cores/Party** (`apply_edu_type_effectiveness_
  engine_16.py`, `..._colors_16.py`, `..._party_16.py`): loop do motor
  idêntico ao `GetTypeEffectivenessPoints` do Dome
  (`src/battle_dome.c:2797`, inclusive skip de `TYPE_FORESIGHT` e guarda
  `type1 != type2`), com tipos atuais de `gBattleMons`; sem overflow
  (`u8`, máx. 80); tokens conferidos em `gflib/characters.h` e
  `graphics/battle_interface/text.pal` (JASC): WHITE=0x1 → vermelho,
  LIGHT_GRAY=0x3 → laranja, GREEN=0x6 → preto, RED=0x4 → marrom;
  DYNAMIC_COLOR_2=0xB=11 → cinza (131,131,131). Party v2 usa índice 14
  (vermelho), 2 (cinza), 13 (dourado da estrela) — sem conflito.
- **Estrela shiny v165** (`apply_edu_shiny_star_v165.py`): `data[6]` =
  `hMain_Battler` (mesmo padrão em `battle_interface.c:860,1189,1953`);
  âncora do hook casa com o `UpdateNickInHealthbox` do pin; índice de
  paleta 13 livre no pin; `BlitBitmapToWindow` existe em
  `gflib/window.h`. (Geometria já coberta pela caça da 1.7, B-19.)
- **Settings menu / wiring / exp-all** (`apply_edu_settings_menu.py`,
  `apply_edu_settings_wiring.py`, `apply_edu_exp_all_default_on_16.py`):
  reuso do `filler_90[0x8]` de SaveBlock2 soma exatamente 8 bytes
  (magic 1 + packed[3] 3 + `catchComboSpecies` u16 2 + count 1 + chosen 1),
  alinhamento OK (0x94, 2 bytes); pack/unpack simétricos, validação
  (magic, spare bits, valores máximos); thresholds de shiny 16/32/64
  (1/4096, 1/2048, 1/1024) + combo até +32; `odds` do catch combo é `u32`
  (sem overflow); todos os acessores `OptionMenu_*` definidos no
  settings_menu (2 ocorrências cada), exceto `AreExtraOptionsLocked` /
  `BeginNewGameChoice` definidos pelo wiring; exp-all só força EXP_SHARE
  ON com `sNewGameChoiceActive` e o isenta do lock. (O comentário do pin
  `sizeof=0xF2C` para SaveBlock2 já é o achado A6 — não duplicado.)
- **TMs reutilizáveis** (`apply_enhanced_reusable_tms.py`): remove o
  `RemoveBagItem` por completo (HMs nunca eram consumidos no vanilla);
  ramo de mensagem coerente; âncora com `count == 1`.
- **Prompt de Repel** (`apply_enhanced_repel_prompt.py`): todos os símbolos
  existem no pin (`VAR_REPEL_LAST_USED` 0x404E, `DespawnAllOverworldWild
  Encounters`, `WILD_CHECK_REPEL`, `DisplayItemMessageOnField`, etc.);
  `EWRAM_DATA static u16 sRepelPromptItemId = ITEM_NONE` (0) → `.bss`,
  seguro; a redefinição de `WILD_CHECK_REPEL` tem valor idêntico.
- **DexNav fatia 1** (`apply_dexnav_fatia1.py`): `ITEM_DEXNAV` 378,
  `ITEMS_COUNT` 379, consistente com a Fatia 1 v4 da Mega (Blazikenite 379,
  COUNT 380); símbolos existem; `sDexNavStepsLeft` sem inicializador →
  `.bss`. (Além do A8, aplicação não-atômica, já reportado.)
- **Enhanced link gate** (`apply_edu_enhanced_link_16.py`): 41 checagens
  estruturais contadas (EON 4, OLD_SEA_MAP 6, MYSTIC 4, AURORA 5, JOHTO 14,
  USE 8) — bate com a docstring.
- **BW HP box fatia 1**: no-op documentado; lógica do hook OK.
- **BW party panel** (`apply_edu_bw_battle_party_panel_16.py`): marcadores
  `GEN_BW_BATTLE_PARTY_PANEL_16`, idempotente (2ª execução = SKIP),
  fail-high em âncora; docstring documenta corretamente os limites
  (fatia 2 sem efeito, binários sem INCBIN).
- **PC slice 1**: âncora `TARGET_ANCHOR` casa primeiro com o protótipo
  (linha 834) — a inserção antes do protótipo ainda compila;
  `CALL_ANCHOR` único (linha 3858); paleta 3 aplicada depois do load
  vanilla (3853).
- **PC slice 2**: âncoras com `count == 1`, aplicação atômica em memória;
  geometria da grade conferida (cursor com offset -12 não verificado
  visualmente — ver "Não verificado").
- **Start menu** (`apply_edu_start_menu.py`): declarações antecipadas de
  `StartMenu_MoveGridCursor` / `StartMenu_IsGridActionLocked` inseridas
  antes dos usos; `sStartMenuCursorPos` já existe no pin
  (`src/start_menu.c:83`, `EWRAM_DATA static u8 ... = 0`); guarda contra
  `TEXT_COLOR_BLACK` e `COMPOUND_STRING(` correta (checa o padrão com
  parêntese para não casar com o próprio comentário); `FLAG_HARD` /
  `FLAG_NUZLOCKE` existem no pin (0x4F9/0x4FA).
- **Fix starter shiny** (`apply_edu_fix_starter_shiny.py`): a docstring
  analisa corretamente a interação com o wiring (limiar 16/32/64;
  `GET_SHINY_VALUE(0, 0) = 0` < limiar sempre) — o shiny forçado vale em
  qualquer ordem de aplicação dos scripts. `SHINY_ODDS` 8 existe no pin.
- **Learnset de todas as evoluções** (`apply_learnset_all_evos.py`):
  contagens auto-verificadas pelo script e conferidas no pin: 184
  relações, 414 tabelas, 4900 entradas vanilla (4901 ocorrências da string
  menos 1 definição de macro), EXPECTED_ADDS 214 (com transitividade, com
  Volt Tackle @50), 175 sem transitividade, skips 1889/1824; Sceptile 21
  → 26, Blaziken 17 → 23, Grovyle 15 → 21; teto 32; a 21ª entrada do
  Sceptile vanilla (Detect @54) é de fato inalcançável hoje porque
  `GetLevelUpMovesBySpecies` (`src/pokemon.c`) corta em
  `MAX_LEVEL_UP_MOVES` (20). A divergência do briefing (219) está
  documentada e reconciliada na docstring (186 do medidor + 28 das 9
  relações multi-linha de Eevee/Tyrogue = 214) e segue em aberto com o
  Muzi — não é achado novo. Observação: o registro "213 entradas" que
  circula nas notas do projeto diverge do script e do workflow (214);
  o repo é auto-consistente em 214.
- **Guardas de TSV** (`apply_text_review_corrections.py`,
  `apply_text_review_corrections_v15.py`): as listas `EXCLUDED_OVERLIMIT`
  são idênticas nas duas versões (93 linhas); os 93 valores `kept` estão
  todos presentes no TSV atual; o item 10 (`SUBSTITUTIONS`, 228 linhas)
  não toca nenhuma das 93 linhas excluídas (interseção 0) e exclui
  explicitamente as 12 categorias da Pokedex. Nenhuma guarda desatualizada
  restante no prefixo.
- **Tradução** (`apply_translation.py`): sempre retorna 0 — já coberto
  pelo achado A4 (não duplicado).
- **Idempotência / dupla execução no workflow:** 10 scripts rodam 2x no
  mesmo job e na mesma árvore (1.6.5 e depois "1.7:"): `start_menu_icons_
  16`, `settings_lock_fix_165`, `pike_open_hint_16`, `fix_title_v06_oam`,
  `fix_owe_approach_softlock_165`, `dexnav_give_starter_16`, `bw_battle_
  party_panel_16`, `balance_flags_16`, `balance_early_16`,
  `balance_aicv_16`. Todos têm SKIP por marcador na 2ª execução
  (settings_lock ainda falha barulhento em aplicação parcial) — e a build
  #89 verde confirma empiricamente. Os demais scripts do prefixo usam
  `replace_exact` fail-high (2ª execução falha em vez de corromper) ou
  upsert por marcadores — nenhum caso de re-aplicação silenciosa
  encontrado.
- **Ordem do workflow conferida:** bag slice1 → slice2 → assets;
  settings_menu → wiring; HP box slice1 → movebox slice2 → generate BW
  assets; text_review v1.4 → v15; install icons → start_menu_icons_16;
  generations → title → main_menu → translation. Nenhuma inversão
  encontrada.
- **Pokedex slice 2** (`apply_edu_pokedex_slice2.py`): constantes
  `DEX_FILTER_*` / `GEN3_DEX_MAX_SPECIES_COUNT` definidas no próprio
  bloco inserido; `LETTER_IN_RANGE_UPPER/LOWER` e `NATIONAL_DEX_COUNT`
  existem no pin; upsert idempotente.
- **Save:** nenhum outro script do prefixo mexe em `SaveBlock1` /
  `SaveBlock2` além dos já cobertos (settings menu/wiring — deltas
  conferidos; A6 já cobre as 3 docstrings com 0xF2C). Nenhuma docstring
  nova com número errado encontrada.
- **Nomes inventados:** nenhum `TEXT_COLOR_BLACK` / `COMPOUND_STRING` ou
  símbolo inventado encontrado nos scripts do prefixo além dos casos
  acima (o start_menu já se protege dos dois com guarda explícita).
- **`.data` / `static` com inicializador:** nenhum `static` com
  inicializador não-zero em escopo de arquivo nos `.c` inseridos pelo
  prefixo (verificado nos scripts de settings, repel, DexNav, BW e
  party); o padrão do prefixo é `static const` (flash) ou `.bss`.

## Não verificado — precisa de execução

- **Teste visual no mGBA** de todos os visuais do prefixo (caixa de
  golpes BW — P-01; grade do PC com cursor offset -12; painel BW da
  Party; ícones do Start menu; título v0.6; menu principal).
- **Confirmação no mGBA de P-02 e P-04:** que as evoluções offline / Surf
  sem HM / encontros unificados / Feebas fixo / HMs por insígnia de fato
  não funcionam no jogo (o estático prova a ausência de chamadores, mas
  só o jogo confirma a ausência do comportamento).
- **Tela de gravar batalha pós-link** (`CB2_InitAskRecordBattle`):
  confirmar que a paleta roxa do slot 6 (P-01) não tinge nada visível.
- **Re-rodagem da cadeia 01–108** para idempotência real (2ª execução de
  cada script no mesmo estado) — o estático prova o mecanismo (marcador
  ou fail-high), não o comportamento.
- **Contagens atuais do gate da Frontier** (NV1 já registrado na
  continuação) e **os 7 falas dos aprendizes / abas do PC do item 10**
  (pendentes do Edu) — fora do escopo estático desta frente.
- **Geometria fina** (posições de pixels/tiles) de título, menu principal,
  Party e PC — só se prova no mGBA.
