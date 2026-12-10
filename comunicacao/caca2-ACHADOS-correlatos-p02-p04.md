# Item 2 — Correlatos da P-02/P-04 (código morto) — ACHADOS

**Data:** 2026-12-09. **Método:** auditoria estática, só leitura (grep sobre as cópias de leitura do repo + workflow). Nada executado, aplicado ou compilado; nada subido.
**Escopo do grep:** todos os `scripts/*.py` das cópias `work/repo` e `work-continuacao/repo` (idênticas neste ponto) e `.github/workflows/build-reference.yml`. A árvore aplicada (upstream + patches) não está nas cópias locais — "nada os inclui" vale para tudo que os scripts mostram; um `#include` inserido por outro script apareceria no grep. Ressalva registrada em cada achado.

## Achados

### T-02 (ALTO) — Task 2 (`apply_task2_audit_386.py`) é código morto — e o próprio "audit" é vazio
**Arquivos:** gerador `scripts/apply_task2_audit_386.py` (132 linhas); gera `include/task2_audit_386.h` no passo do workflow `.github/workflows/build-reference.yml:223-225` ("Apply Enhanced task 2 (386 capture/evolution audit) v1.5").
**Provas de que nada usa:**
- grep por `task2_audit_386`, `Task2_IsSpeciesAuditedAvailable`, `Task2SpeciesAuditEntry`, `TASK2_TOTAL_SPECIES_386` em todos os `scripts/*.py`: **0 ocorrências fora do próprio gerador**.
- Nenhum outro script inclui o header; nenhum `.c` é patchado para chamá-lo; o workflow só roda o gerador.
- **Pior que morto — vazio:** os dicionários `SPECIAL_CHECK_SPECIES` (7 espécies especiais: Chikorita/Cyndaquil/Totodile, Mew, Ho-Oh, Celebi, Deoxys) e `TRADE_EVOS_386` (13 evoluções por troca) existem **só no Python** e **nunca são emitidos no header**. O header gerado contém só um `enum`, um `struct` e `static inline bool8 Task2_IsSpeciesAuditedAvailable(u16 dexNum)` que retorna `TRUE` para qualquer dex 1–386. Ou seja: a "auditoria" não audita nada — qualquer espécie passa.
- O próprio release note do workflow admite (`build-reference.yml:655`): *"Enhanced task 2 - 386 capture/evolution audit header (spec/manifest: obtain method per species); NOT a proven per-species audit - the helper returns TRUE for dex 1-386 only, the real obtainability check is still pending"*.
**Funcionalidade ausente no jogo:** nenhuma — nada no jogo consulta se uma espécie é obtível solo; a lacuna real (evoluções por troca inalcançáveis solo) é a da P-02 (Task 1), e a Task 2 era justamente a auditoria que a documentaria. Ela não existe nem como dado.
**Como reproduzir:** na cadeia aplicada, grep por `Task2_` fora de `include/task2_audit_386.h` não retorna chamadores; no jogo, nada muda com ou sem o header.
**Sugestão de correção (para o Muzi):** ou implementar a auditoria de verdade (emitir a tabela por espécie a partir dos dois dicionários e consumi-la em algum lugar — ex.: DexNav/Pokédex ou um relatório de build), ou remover o passo do workflow, o gerador e a linha do release note. Mesma classe da P-02.

### T-03 (ALTO) — Task 3 (`apply_task3_boss_balance.py`) é código morto — e o release note anuncia um balanceamento que não acontece
**Arquivos:** gerador `scripts/apply_task3_boss_balance.py` (132 linhas); gera `include/task3_boss_balance.h` no passo `.github/workflows/build-reference.yml:227-229` ("Apply Enhanced task 3 (progressive boss balance) v1.5").
**Provas de que nada usa:**
- grep por `task3_boss_balance`, `Task3_GetBossTuning`, `Task3BossTuningProfile`, `sProfiles` em todos os `scripts/*.py`: **0 ocorrências fora do próprio gerador**, exceto o veredito já registrado em `scripts/apply_edu_balance_flags_16.py:48-50`: *"Veredito task3_boss_balance.h (ver RELATORIO-FLAGS.md): o header existe na cadeia (passo 45), mas NADA o consome — nenhum .c/.h da arvore referencia Task3_GetBossTuning. Continua morto; este script nao o liga e nao conta com ele."*
- Nenhum outro script inclui o header; nenhum `.c` é patchado para chamá-lo; o workflow só roda o gerador.
- O release note do workflow (`build-reference.yml:656`) anuncia: *"Enhanced task 3 - progressive boss balance header (Gyms, Elite Four, Champion tuned for the fixed harder difficulty, no level inflation)"* — mas nenhuma tabela de chefe é tocada por este header. O balanceamento real de chefes foi feito pelos scripts do item 6 (flags, movesets, AI_CV), não pela Task 3. A tabela `sProfiles` (tiers 0–12, `levelDeltaCap` 0–2, tudo `TRUE`) nunca é lida.
**Funcionalidade ausente no jogo:** o "balanceamento progressivo por tier" anunciado — nenhum chefe muda por causa deste header.
**Como reproduzir:** na cadeia aplicada, grep por `Task3_` fora de `include/task3_boss_balance.h` não retorna chamadores; no jogo, os times de líderes/Elite são os do item 6 + vanilla, sem nenhum efeito deste header.
**Sugestão de correção (para o Muzi):** ou conectar de verdade (chamar `Task3_GetBossTuning` no carregamento de times de chefes, com o efeito definido — hoje a tabela só diz "otimizar habilidade/item/golpes", sem código que o faça), ou remover o passo, o gerador e a linha do release note. Mesma classe da P-02/P-04.

### T-04 (BAIXO) — Task 4 (`include/task4_start_menu_icons.h`) é código morto — confirmado por 3 docstrings; a funcionalidade existe por outro caminho
**Arquivos:** gerador `scripts/apply_task4_start_icons_spec.py` (120 linhas); gera `include/task4_start_menu_icons.h` no passo `.github/workflows/build-reference.yml:231-233` ("Apply Enhanced task 4 (Start-menu icon spec) v1.5"). Manifesto: 8 ícones 32×32 (`DEX, PKMN, BOLSA, POKENAV, TREIN., SALVAR, OPCOES, SAIR`), tabela `static const sIcons[8]` + `Task4_GetStartMenuIcons()`.
**Provas de que nada usa (re-verificação do que o adendo já confirmava):**
- grep por `task4_start_menu_icons`, `Task4_`, `GetStartMenuIcons`, `TASK4_START_ICON`, `Task4StartMenuIconEntry` em todos os `scripts/*.py`: **0 chamadores/inclusões** — só menções em docstrings/comentários.
- `scripts/apply_edu_start_menu_icons_16.py:6` — *"include/task4_start_menu_icons.h ja existe (passo 46) -- mas NADA"* [o inclui]; `:64` — *"include/task4_start_menu_icons.h NAO e incluido aqui. Ele guarda [o manifesto]"*; `:149` — *"Nao usar o manifesto task4_start_menu_icons.h"*.
- `scripts/install_start_menu_icons.py:4-11` — *"the Task 4 header is a spec/manifest that nothing includes. A later wiring step must add the sprite loading/drawing code to src/start_menu.c before the icons appear in-game."*
- O release note (`build-reference.yml:657`) é honesto aqui: fala só em *"spec/manifest"* e em PNGs instalados — não anuncia funcionalidade.
**Funcionalidade ausente no jogo:** nenhuma — **os ícones existem no jogo por outro caminho**: o script do Edu (`apply_edu_start_menu_icons_16.py`) desenha os ícones com tabela própria, e `install_start_menu_icons.py` instala os 8 PNGs nos caminhos que o manifesto nomeia (`graphics/start_menu_swsh/icon_*_32x32.png`). Só o manifesto em si é morto. Por isso a severidade é BAIXO, diferente de T-02/T-03: aqui não há anúncio falso de funcionalidade, só arquivo morto.
**Como reproduzir:** na cadeia aplicada, grep por `Task4_` fora de `include/task4_start_menu_icons.h` não retorna chamadores; no jogo, os ícones do Start menu aparecem (via o script do Edu), provando que o manifesto não é o caminho usado.
**Sugestão de correção (para o Muzi):** remover o passo do workflow + gerador + header (o manifesto não é referenciado por nada e os PNGs já são instalados pelo `install_start_menu_icons.py`), ou — se o manifesto for para virar a fonte única de verdade — reescrever o script do Edu para incluir o header e usar `Task4_GetStartMenuIcons()`. Decisão do Edu/Muzi; o custo de remover é zero (nada o lê).

## Verificado e OK
- **Task 5 não é correlata morta:** `apply_task5_battle_pike.py` (passo do workflow `:237`) instala código com call-sites reais (fatia 7 da Pike); a única menção a task1–task4 nele (`:136`, *"(task1 -> task2 -> task3 -> task4 -> task5), nao so no pristino"*) é um comentário sobre ordem de âncoras, não uma dependência.
- **As 3 Tasks rodam no workflow** (passos `:223`, `:227`, `:231`) — o código morto é gerado a cada build, não é resto de passo removido.
- **Nenhum símbolo `Task2_`/`Task3_`/`Task4_` aparece nos scripts do item 6, da Mega ou dos textos** — não há consumidor escondido nessas frentes.
