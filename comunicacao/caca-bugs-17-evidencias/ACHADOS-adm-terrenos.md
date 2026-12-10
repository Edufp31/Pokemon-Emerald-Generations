# Auditoria estática — Frente D: perfil Adm + 6 terrenos + wiring do PLAIN (1.7)

- **Escopo:** `scripts/apply_perfil_adm_17.py`, `apply_long_grass_18.py`, `apply_sand_18.py`,
  `apply_underwater_18.py`, `apply_pond_18.py`, `apply_mountain_18.py`, `apply_plain_18.py`,
  `apply_plain_entry_wiring_17_v3.py`; workflow `.github/workflows/build-reference.yml`.
- **Base de referência:** `work/upstream/` (Modern Emerald, pin `ff218fc`, conferido em
  `.git/HEAD`) + `assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip` (donor pack).
- **Método:** só leitura de texto (`muse.read`/`grep`/decodificação dos payloads base64 com
  stdlib). **Nenhum script foi executado, aplicado, compilado ou testado** — tudo que
  depende da árvore da cadeia (pós-passos 1–118) ou de execução está marcado como
  "não verificado — precisa de execução/cadeia".
- **Ordem no workflow conferida:** terrenos (linhas 557–579) → wiring PLAIN v3 (581–583)
  → perfil Adm (585–587) → compile. Só a v3 do wiring está no workflow; não há
  referência à v2. Comentário do workflow ("Passo 47 = v3… a v2 está incompleta e NÃO
  deve rodar") está correto.
- **Contexto:** CI #94 falhou no passo 132 por bug conhecido da Blazikenite (Fatia 1 v4,
  linha 399) — fora desta frente, ignorado.

**Resumo:** 0 CRÍTICO · 0 ALTO · 4 MÉDIO · 7 BAIXO — total 11 achados.

---

## Achados

### 1. [MÉDIO] Itens-chave de história concedidos no nascimento quebram o gating da história

- **Script:** `scripts/apply_perfil_adm_17.py`, `GRANT_RANGES` ("key items",
  `"ITEM_MACH_BIKE"`–`"ITEM_DEVON_SCOPE"`, 1x) e `PATCHES[4]` (loop em
  `src/new_game.c`, `AdmProfile_Grant()`).
- **Arquivo-alvo:** `src/new_game.c` (função inserida `AdmProfile_Grant()`),
  `src/data/items.h` (bolsos conferidos).
- **O que está errado:** o grant entrega **todos os 29 itens-chave de Hoenn** no
  nascimento, incluindo itens que são o próprio gating da história. Lista
  conferida em `include/constants/items.h` + `src/data/items.h` (todos
  `POCKET_KEY_ITEMS`, 29/30 slots — o 30º seria o dummy `ITEM_10B` 267, pulado
  corretamente):
  `SS_TICKET` (265), `DEVON_GOODS` (269), `LETTER` (274), `EON_TICKET` (275),
  `RED_ORB` (276), `BLUE_ORB` (277), `SCANNER` (278), `GO_GOGGLES` (279),
  `METEORITE` (280), `ROOM_1_KEY`/`ROOM_2_KEY`/`ROOM_4_KEY`/`ROOM_6_KEY`
  (281–284), `STORAGE_KEY` (285), `ROOT_FOSSIL` (286) + `CLAW_FOSSIL` (287,
  os dois — o jogo foi desenhado para o jogador escolher UM),
  `BASEMENT_KEY` (271), `OLD_ROD`/`GOOD_ROD`/`SUPER_ROD` (262–264, as 3 de
  uma vez), `MACH_BIKE` + `ACRO_BIKE` (259, 272).
- **Por que é bug (o compile não pega):** os event scripts da história assumem que
  o jogador NÃO tem esses itens. `giveitem` de um item-chave já possuído falha
  (`VAR_RESULT = FALSE`); scripts que só setam a flag de "recebido" no caminho
  de sucesso podem repetir o evento para sempre (ex.: Mr. Stone tentando
  entregar `DEVON_GOODS` que o jogador já tem) ou pular etapas. `EON_TICKET`,
  `SS_TICKET`, `RED_ORB`/`BLUE_ORB` e os fósseis permitem sequence break
  (Southern Island, navio, os dois fósseis revividos). Nenhum softlock duro foi
  **provado** estaticamente — os eventos mais perigosos são flag-gated, não
  item-gated — mas nenhum event script foi auditado com os itens pré-adquiridos.
- **Como reproduzir:** novo jogo com nome `Adm` → abrir a bolsa (aba Key Items,
  29 itens) → ir a Slateport e embarcar com `SS_TICKET` antes da história, ou
  falar com Mr. Stone em Rustboro com `DEVON_GOODS` já na bolsa.
- **Sugestão de correção:** excluir do grant os itens de gating
  (`DEVON_GOODS`, `LETTER`, `SS_TICKET`, `EON_TICKET`, `RED_ORB`, `BLUE_ORB`,
  `SCANNER`, `METEORITE`, `GO_GOGGLES`, `BASEMENT_KEY`, chaves das salas,
  `STORAGE_KEY`, um dos dois fósseis) — ou, se o Edu quiser manter "tudo",
  auditar os event scripts de Rustboro/Devon, Dewford/Steven, Slateport,
  Southern Island, Mt. Chimney, Abandoned Ship e Cave of Origin com os itens
  pré-adquiridos e registrar o comportamento como conhecido. Decisão do Edu
  (o perfil é intencionalmente "tudo"), mas o recorte atual não foi uma
  decisão explícita sobre esses itens.
- **Severidade:** MÉDIO.

### 2. [MÉDIO] Bypass do level cap NÃO cobre o modo Hard (Adm + Hard continua capado)

- **Script:** `scripts/apply_perfil_adm_17.py`, `PATCHES[5]` (`src/battle_setup.c`,
  `GetBadgeLevelCap()`: `if (FlagGet(FLAG_ADM_PROFILE_TEST)) return 100;`).
- **Arquivo-alvo:** `src/battle_setup.c`, `GetBadgeLevelCap()` (criada por
  `scripts/apply_edu_level_cap_v165.py`, passo anterior) + `getLevelCap()` /
  `levelCappedNuzlocke()` (vanilla, `src/battle_setup.c:1877` e `:1915`).
- **O que está errado:** a docstring do Adm afirma que "every consumer (EXP
  clamp, cap message, EXP bar, Rare Candy gate, daycare, summary) goes through
  it [GetBadgeLevelCap], so one bypass covers them all". **Falso.** Todos os
  gates verificados no script do level cap checam **dois** predicados:
  `levelCappedNuzlocke(...)` **e** `levelCappedBadge(...)` (ex.:
  `src/party_menu.c` Rare Candy, `src/battle_script_commands.c` EXP,
  `src/daycare.c`, `src/battle_interface.c`, `src/pokemon_summary_screen.c`).
  `levelCappedNuzlocke()` não chama `GetBadgeLevelCap()` — chama `getLevelCap()`,
  que retorna o cap do modo Hard (`FLAG_HARD`, por próximo líder) e só retorna
  100 quando `!FLAG_HARD || FLAG_IS_CHAMPION`. O bypass do Adm só zera o
  predicado do badge; com `FLAG_HARD` setado, o predicado Nuzlocke continua
  bloqueando EXP, Rare Candy, daycare e barra de EXP. O daycare ainda aplica
  `min(getLevelCap(), GetBadgeLevelCap())`, que no Hard é o cap Hard.
- **Agravante:** a docstring do próprio level cap diz que o cap Nuzlocke "is
  inert in Generations because FLAG_HARD is cleared on new game" — mas
  `src/new_game.c:151-152,209-210` **preserva** `FLAG_HARD`/`FLAG_NUZLOCKE`
  (`hardPrev`/`nuzlockePrev` lidos antes dos clears e restaurados no fim),
  ou seja, o modo Hard pode sim estar setado num new game (escolha de
  dificuldade da intro).
- **Como reproduzir:** novo jogo `Adm` com modo Hard → subir um mon até o cap
  do próximo líder (ex.: 15 antes da 1ª insígnia) → EXP para de entrar e o
  Rare Candy é recusado (`gText_WontHaveEffect`), apesar do perfil "sem level cap".
- **Sugestão de correção:** no `GetBadgeLevelCap()` não basta — estender o bypass
  ao cap Hard também, ex.: em `levelCappedNuzlocke()` retornar `FALSE` quando
  `FlagGet(FLAG_ADM_PROFILE_TEST)`, ou em `getLevelCap()` retornar 100 para Adm
  antes do teste de `FLAG_HARD`. Corrigir também a frase da docstring.
- **Severidade:** MÉDIO (combinação Adm+Hard é caso de borda, mas a promessa do
  perfil fica falsa nesse modo).

### 3. [MÉDIO] 25 formas `OLD_UNOWN_B–Z` no PC usam o sprite placeholder "??"

- **Script:** `scripts/apply_perfil_adm_17.py`, loop do PC
  (`species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++`,
  `CreateBoxMonAt(..., 100, 31, ...)`).
- **Arquivo-alvo:** `src/data/pokemon_graphics/front_pic_table.h:255-279` (conferido
  no pin `ff218fc`).
- **O que está errado:** o "411" é **386 espécies reais + 25 formas legadas
  `SPECIES_OLD_UNOWN_B`–`Z`** (`include/constants/species.h:257-281` — são as
  letras B–Z do Unown como espécies separadas, resto de pokeemerald vanilla;
  `SPECIES_UNOWN` é a letra A/base). Todas as 25 apontam para
  `gMonFrontPic_DoubleQuestionMark` — o sprite placeholder "??". Ou seja, 25
  dos 411 slots do PC (caixas 9–10, espécies 252–276) mostram "??" no lugar do
  Pokémon, tanto na caixa quanto em batalha/summary se o jogador usar um deles.
  Os dados delas existem (base stats em `species_info.h` via
  `OLD_UNOWN_SPECIES_INFO`, learnset em `level_up_learnset_pointers.h:255`,
  TMHM, coordenadas) — só o sprite é placeholder.
- **Como reproduzir:** novo jogo `Adm` → abrir o PC → caixas 9–10 → 25 Unowns
  com sprite "??".
- **Sugestão de correção:** decidir com o Edu: (a) excluir `OLD_UNOWN_B–Z` do
  grant e documentar o PC como 386 espécies (411 − 25); ou (b) mapear as 25
  para o sprite real do Unown correspondente (exige arte/tabela — fora do
  escopo desta frente); ou (c) aceitar como conhecido e documentado. Não é
  crash — é visual, mas muito visível num perfil feito para exibir a coleção.
- **Severidade:** MÉDIO.

### 4. [MÉDIO] `map.bin` dos 6 terrenos usa a paleta 4 em ~50% dos tiles e nunca a paleta 0 — inverso do vanilla

- **Scripts:** `apply_long_grass_18.py`, `apply_sand_18.py`,
  `apply_underwater_18.py`, `apply_pond_18.py`, `apply_mountain_18.py`,
  `apply_plain_18.py` (payload `map.bin`, 4096 bytes, decodificado e medido).
- **Arquivo-alvo:** `graphics/battle_terrain/*/map.bin` → carregado como
  `gBattleTerrainTilemap_*` em `src/battle_bg.c:837/1358`, com a paleta carregada
  em `src/battle_bg.c:838/1425`:
  `LoadCompressedPalette(sBattleTerrainTable[gBattleTerrain].palette, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP)`
  — ou seja, os 48 cores do `.pal` viram os slots BG 2, 3 e 4.
- **O que está errado (desvio medido, não erro certo):** histograma de paleta
  (bits 12–15 de cada entrada u16) do `map.bin`:
  - payload (os 6 terrenos, idêntico em estrutura): pal 2 ~684, pal 3 ~322,
    **pal 4 ~1042 (51%)**, **pal 0: 0 tiles**;
  - vanilla no pin (ex.: `long_grass/map.bin`, `sand/map.bin`): **pal 0: 1024
    (50%)**, pal 2: 992–1024, pal 3: 0–32, **pal 4: 0 tiles**.
  A paleta 4 existe (3º grupo dos 48 cores) e é usada pelo vanilla só no
  `anim_map.bin` — nunca no `map.bin`. O payload inverte o padrão: o "fundo"
  que no vanilla usa a paleta 0 (paleta da caixa de texto, carregada em
  `BG_PLTT_ID(0)`) passa a usar a paleta 4. Índices de tile estão dentro do
  range (máx. 255 = último dos 256 tiles do `tiles.png` 128×128), então não é
  lixo de índice — é escolha de paleta. Se o 3º grupo dos 48 cores do `.pal`
  não for o fundo esperado, **metade do fundo de batalha sai com cores erradas**
  nos 6 terrenos. Só dá para confirmar visualmente.
- **Como reproduzir:** batalha selvagem/treinador em cada um dos 6 terrenos
  (grama alta, areia Rota 113/tempestade, subaquático, lago/surf, montanha,
  plain/padrão) e olhar o fundo; comparar com o vanilla.
- **Sugestão de correção:** teste visual no mGBA dos 6 terrenos antes de
  considerar a frente fechada; se as cores estiverem erradas, remapear os
  tiles de fundo do `map.bin` para a paleta 0 (como o vanilla) ou corrigir o
  3º grupo da paleta.
- **Severidade:** MÉDIO.

### 5. [BAIXO] O grant tem 261 itens distintos, não 247

- **Script:** `scripts/apply_perfil_adm_17.py`, `GRANT_RANGES` + `GRANT_SINGLES`
  + `HELD_ITEMS` (23).
- **O que está errado:** contagem recomputada a partir de
  `include/constants/items.h` (pin) + `src/data/items.h` (bolsos):
  bolas 12 + berries 43 + TM/HM 58 + key items 29 + remédios 26 + Sacred Ash 1
  + shards 4 + vitaminas 9 + battle 5 + repels 4 + pedras evo 6 + Heart Scale 1
  + held 23 + Mega Stones 40 = **261 itens distintos, 0 duplicados**. O "247"
  é outra coisa: o total de entradas `POCKET_ITEMS` na árvore **da cadeia**
  (207 no pin vanilla + 40 Mega Stones das Fatias 1–3). A docstring do script
  ("POCKET_ITEMS has 247 entries vs 120 slots") só é verdadeira na árvore da
  cadeia, e o pedido da caça ("grant de itens (247 entradas)") confunde os dois
  números.
- **Impacto:** nenhum no jogo — a matemática de slots conferida está certa
  (ver "Verificado e OK"). Só documentação.
- **Sugestão:** corrigir o número na docstring/pedido para 261 (grant) e
  explicitar 247 = total de `POCKET_ITEMS` na cadeia.
- **Severidade:** BAIXO.

### 6. [BAIXO] Rare Candy "infinito" pode acabar se o jogador vender/jogar fora/equipar

- **Script:** `scripts/apply_perfil_adm_17.py`, `PATCHES[6]` (`src/party_menu.c`,
  `ItemUseCB_RareCandy`: pula o `RemoveBagItem` quando Adm).
- **Arquivo-alvo:** `src/party_menu.c:5069-5070` (âncora conferida 1x no pin).
- **O que está errado:** o skip só existe no caminho de **uso** pelo menu da
  party. Vender, jogar fora (TOSS) ou dar o Rare Candy como held item para um
  Pokémon continua removendo do estoque — e não há reposição. O grant semeia
  99; se o jogador zerar o estoque por esses caminhos, o "infinito" acaba
  (o uso passa a falhar por falta do item, sem mensagem especial).
- **Como reproduzir:** perfil Adm → vender os 99 Rare Candies no Poké Mart →
  tentar usar Rare Candy: não há mais nenhum.
- **Sugestão:** repor 99 ao zerar (checar no uso) ou bloquear venda/descarte
  do Rare Candy para Adm; ou documentar como limitação conhecida.
- **Severidade:** BAIXO.

### 7. [BAIXO] `anim_map.bin` é byte-idêntico nos 6 terrenos (template reutilizado)

- **Scripts:** os 6 `apply_*_18.py` — payload `anim_map.bin` com md5
  `48490b29696b5f215bf2fc70fff9719c` nos 6 (2048 bytes, 512 não-zero).
- **O que está errado:** a animação de entrada terá o **mesmo layout** nos 6
  terrenos (só os tiles mudam, pois cada `anim_tiles.png` é diferente). Os
  índices estão dentro do range (tile máx. 223 < 256 tiles do `anim_tiles.png`
  128×128; paletas {0, 4} como o vanilla) e o formato está certo (2048 bytes),
  então não é erro funcional — mas é marca de geração por template do ChatGPT:
  no vanilla cada `anim_map.bin` é diferente por terreno (tile máx. 40–159
  conforme o terreno).
- **Como reproduzir:** entrar em batalha nos 6 terrenos e comparar a animação
  de entrada (slide) — o desenho é o mesmo em todos.
- **Sugestão:** teste visual no mGBA; se a animação parecer deslocada num
  terreno (ex.: "grama" na água), gerar `anim_map.bin` próprio por terreno.
- **Severidade:** BAIXO.

### 8. [BAIXO] `VANILLA_MD5` dos 6 scripts de terreno não é o vanilla do pin — é o estado pós-donor

- **Scripts:** os 6 `apply_*_18.py`, dicionário `VANILLA_MD5`.
- **O que está errado:** os 30 md5 conferem **exatamente** com os arquivos do
  donor pack `assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip`
  (verificado arquivo a arquivo), e **divergem** do pin `ff218fc` em
  `tiles.png`/`map.bin`/`palette.pal` (ex.: `long_grass/tiles.png`: script
  `5beaadad…`, pin `e824f5b2…`; `plain/tiles.png` e `plain/map.bin` nem
  **existem** no pin — só `palette.pal`). Ou seja, "VANILLA" aqui significa
  "estado após `apply_edu_battle_bg.py`", que substitui as 12 pastas de terreno
  pelo donor (`apply_edu_battle_bg.py:148-183`, `install_graphics()`).
  Na ordem da cadeia está certo (battle_bg roda no passo ~7, terrenos nos
  119–124). Mas o nome engana: rodar um script de terreno contra a árvore
  pristina (ou antes do battle_bg) falha fail-high — no `plain`, o erro seria
  "required vanilla file is missing" (`expected_state()`: `tiles.png` com base
  não-nula e arquivo ausente).
- **Sugestão:** renomear para `DONOR_MD5` (ou documentar no cabeçalho que a
  base é o donor pack, não o pin). Sem impacto na cadeia atual.
- **Severidade:** BAIXO.

### 9. [BAIXO] A v2 do wiring não está no repositório — o SHA citado na v3 não pode ser conferido

- **Script:** `scripts/apply_plain_entry_wiring_17_v3.py`, docstring ("Versao
  anterior (v2, INTACTA, nao apagar): `apply_plain_entry_wiring_17.py`,
  SHA-256 `403c0282…`").
- **O que está errado:** o arquivo `apply_plain_entry_wiring_17.py` **não
  existe** em `scripts/` (só `apply_plain_entry_wiring_17_v3.py` e
  `apply_edu_settings_wiring.py`), então o SHA-256 citado não pode ser
  conferido nesta árvore. O workflow só executa a v3 (linha 583) — o risco de
  rodar a v2 por engano não existe aqui.
- **Sugestão:** guardar a v2 no repo (ou remover a referência/SHA da docstring
  se ela foi descartada de propósito).
- **Severidade:** BAIXO.

### 10. [BAIXO] Citações de linha da docstring da v3 estão desatualizadas em relação ao pin

- **Script:** `scripts/apply_plain_entry_wiring_17_v3.py`, docstring.
- **O que está errado:** as linhas citadas não batem com o pin `ff218fc`:
  `DrawBattleEntryBackground()` está em `src/battle_bg.c:1149` (não :1313);
  o ramo `MAP_BATTLE_SCENE_NORMAL` com
  `sBattleTerrainTable[gBattleTerrain].entryTileset` está em `:1227-1231`
  (não :1313-1316); o bloco `[BATTLE_TERRAIN_PLAIN]` está em `:703-711`
  (não :707-708); os ramos Frontier/link (`:1171`), líder/campeão/Steven
  (`:1207-1222`) e cena não-normal (`:1232`) também divergem. Provavelmente
  são linhas da árvore da cadeia (os passos battle_bg/lotes deslocam o arquivo)
  — a lógica citada foi conferida e está certa no pin — mas não dá para
  verificar as citações sem a árvore da cadeia.
- **Sugestão:** nenhuma mudança de código; só alinhar as citações na próxima
  revisão da docstring.
- **Severidade:** BAIXO.

### 11. [BAIXO] Save "Adm" pré-existente não ganha o perfil; nome "Adm" acidental ganha tudo sem aviso

- **Script:** `scripts/apply_perfil_adm_17.py`, `AdmProfile_Grant()` (só chamada
  no fim de `NewGameInitData()`, `src/new_game.c`).
- **O que está errado:** o grant só roda no **novo jogo**. Um save antigo
  chamado "Adm" (de antes da 1.7) não recebe itens/PC, e a flag
  `FLAG_ADM_PROFILE_TEST` fica 0 — ou seja, nem o bypass de cap nem o Rare
  Candy infinito valem para ele. Inversamente, qualquer jogador que digite
  "Adm" sem querer (3 letras, `StringCompare` exato e case-sensitive —
  "ADM" não dispara) ganha tudo permanentemente, sem aviso e sem como
  desligar (não existe troca de nome). A docstring registra como "permanent
  easter egg: any save named 'Adm' gets everything. Intentional, Eduardo's
  decision" — ou seja, é decisão do Edu, não bug de implementação.
- **Sugestão:** documentar nas notas da 1.7 (save antigo "Adm" precisa de novo
  jogo; não há opt-out). Se o Edu quiser, migrar saves antigos na tela de
  Continue — fora do escopo desta frente.
- **Severidade:** BAIXO.

---

## Verificado e OK

### Perfil Adm — flag e ativação
- `FLAG_UNUSED_0x28F` (`include/constants/flags.h:695`) existe e está **livre no
  pin**: 0 usos fora de `flags.h`; nenhum outro script da cadeia referencia
  `0x28F` (só `apply_perfil_adm_17.py`). Vizinhos `0x28E` (`FLAG_RECEIVED_EXP_ALL`)
  e `0x290` em diante não colidem.
- Ativação: nome exato `"Adm"` no `NewGameInitData()` (`src/new_game.c:149`),
  depois de `InitEventData()` (:169), `ClearBag()` (:188) e
  `NewGameInitPCItems()` (:189) — a flag não é apagada pelos clears; a chamada
  do grant é a última instrução da função (após o restore de
  `nuzlockePrev`/`hardPrev`, :209-210). O fluxo de nomeação existe:
  `src/main_menu.c:1736` (`DoNamingScreen` escreve `playerName`) →
  `:1914` (`CB2_NewGame`) → `NewGameInitData()`. `StringCompare`
  (`gflib/string_util.c:124`) é exato e case-sensitive; `_()` é `{x}`
  (`include/global.h:30`), então `static const u8 sText_Adm[] = _("Adm")` é
  válido. `PLAYER_NAME_LENGTH` 7 comporta "Adm".
- Estado guardado só na flag (alias, sem campo novo): **nenhuma mudança de
  layout de SaveBlock1/2/Pokemon** (regra do `AGENTS.md` do upstream respeitada).
  `sAdmHeldItems` e `sText_Adm` são `static const` (.rodata) — sem `static` com
  inicializador mutável em `src/*.c`.
- Âncoras dos 6 patches conferidas 1x no pin (ou no script do passo anterior,
  quando a âncora é criada na cadeia): flag (:695, texto exato),
  `#include "script.h"` 1x, `NewGameInitData()` 1x, linhas nuzlocke/hard
  (:209-210), par `UpdateMonDisplayInfoAfterRareCandy` + `RemoveBagItem`
  (`src/party_menu.c:5069-5070`, 1x), `GetBadgeLevelCap()` conforme criada por
  `apply_edu_level_cap_v165.py` (`u8 badges = 0; u8 i;` + `FLAG_SYS_GAME_CLEAR`).
  O script trava fail-high se o marcador do level cap
  (`EDU_BADGE_LEVEL_CAP_V165`) estiver ausente — ordem correta.
  Idempotência: marcador `EDU_PERFIL_ADM_17` nos 4 arquivos; aplicação parcial
  aborta em vez de duplicar.

### Perfil Adm — itens (261, slots certos)
- Constantes conferidas no pin: todas as 24 de `EXPECTED_ITEM_IDS` batem, **exceto**
  as Mega Stones (`ITEM_BLAZIKENITE` 379 / `ITEM_LATIOSITE` 418), que **não
  existem no pin vanilla** — são criadas na cadeia (Fatia 1 v4 define 379,
  `ITEMS_COUNT` 380; Fatia 3 v4 define as 39 restantes 380–418,
  `ITEMS_COUNT` 419; `LATIOSITE` é a última da lista `STONES_39`, 380+38=418).
  As 40 pedras usam `.pocket = POCKET_ITEMS` (template da Fatia 1,
  `apply_mega_fatia1_v4.py:413`).
- Bolsos medidos em `src/data/items.h` (parser com balanceamento de chaves):
  bolas 12/16, berries 43/46, TM/HM 58/64 (entradas indexadas por
  `ITEM_TM_<move>`, 58 ocorrências de `POCKET_TM_HM`), key items 29/30,
  ITEMS 119/120 (remédios 26 + shards 4 + vitaminas 9 + battle 5 + repels 4 +
  pedras 6 + Sacred Ash 1 + Heart Scale 1 + held 23 + Mega 40). Capacidades em
  `include/constants/global.h:51-55` batem (120/30/16/64/46). Quantidades 99 ≤
  `MAX_BAG_ITEM_CAPACITY` 99 e ≤ `MAX_BERRY_CAPACITY` 999. `ITEM_10B` (267)
  é `POCKET_ITEMS` (dummy) e é pulado corretamente; `ITEM_RARE_CANDY` (68) é
  `POCKET_ITEMS`. Nenhum item duplicado no grant.
- `AddBagItem` (`src/item.c:238`) falha silenciosamente (`FALSE`) se o bolso
  encher ou o item for `POCKET_NONE` — mas com a bolsa vazia no nascimento e
  119/120 slots, o grant não enche nada; 1 slot de folga no ITEMS.
- Exclusões da docstring conferidas por amostragem: mails, vendáveis, FRLG,
  boosters de tipo, flautas, etc. ficam fora dos ranges.

### Perfil Adm — PC (411 em 420)
- `411 = 386 espécies + 25 formas OLD_UNOWN_B–Z` (ver achado 3 para o problema
  de sprite). `SPECIES_CHIMECHO` 411, `SPECIES_DEOXYS_SPEED` 412,
  `SPECIES_EGG` 415 conferidos em `include/constants/species.h`. Deoxys formas
  (412–414), `EGG` (415) e Megas (416–455, criadas na cadeia) ficam fora, como
  documentado. `SPECIES_DEOXYS` (410, forma normal) entra.
- `CreateBoxMonAt` existe (`src/pokemon_storage_system.c:9484`, protótipo
  incluído em `src/new_game.c:38`) com a assinatura exata da chamada (9 args);
  bounds-check `boxId < 14 && boxPosition < 30` (nunca dispara: espécie 411 →
  caixa 13, posição 20). `TOTAL_BOXES_COUNT` 14, `IN_BOX_COUNT` 30
  (`pokemon_storage_system.h:4-7`); nenhum script da cadeia altera esses valores.
- Lv100 + IV31: `fixedIV` 31 < `USE_RANDOM_IVS` 32
  (`include/constants/pokemon.h:237`) → `CreateBoxMon` (`src/pokemon.c:2316-2323`)
  seta os 6 IVs em 31. `GiveBoxMonInitialMoveset` é chamado no fim de
  `CreateBoxMon` (`:2353`) → moveset de level-up até o 100 automático.
  OT = nome do jogador, incondicional (`src/pokemon.c:2304`,
  `SetBoxMonData(MON_DATA_OT_NAME, gSaveBlock2Ptr->playerName)`), com
  `OT_ID_PLAYER_ID`. `ResetPokemonStorageSystem()` roda antes do grant, então
  o PC está vazio (não há "PC já ocupado" num new game); o inicial vai para a
  party, não para o PC. 9 slots livres na caixa 13 (posições 21–29).

### Perfil Adm — Rare Candy infinito (mecanismo)
- `ItemUseCB_RareCandy` (`src/party_menu.c:5037`): o gate é
  `level != MAX_LEVEL && !levelCappedNuzlocke(level) && !levelCappedBadge(level)`
  (o 3º termo é do level cap); para Adm normal, `levelCappedBadge` é falso até
  o 99 → uso permitido; o skip do `RemoveBagItem` mantém o estoque em 99.
  Não há outro caminho de consumo do Rare Candy fora do menu da party.
  Ver achados 2 (Hard) e 6 (venda/descarte) para as exceções.

### Terrenos — IDs, wiring mapa→terreno, arte
- **Nenhum terreno é novo:** os 6 já existem no vanilla com IDs fixos
  (`include/constants/battle.h:301-310`): `LONG_GRASS` 1, `SAND` 2,
  `UNDERWATER` 3, `POND` 5, `MOUNTAIN` 6, `PLAIN` 9 — **colisão de ID
  impossível**. Os scripts só substituem arte (`tiles.png`, `map.bin`,
  `palette.pal`, `anim_tiles.png`, `anim_map.bin`) nas pastas que já existem
  (`long_grass`, `sand`, `underwater`, `pond_water`, `rock`, `plain`).
- **Nenhum órfão:** o wiring mapa→terreno é vanilla e usa os 6
  (`BattleSetup_GetTerrainId`, `src/battle_setup.c:653-710`): `LONG_GRASS` por
  metatile de grama alta; `SAND` na Rota 113/tempestade de areia; `UNDERWATER`
  por `MAP_TYPE_UNDERWATER`; `POND` por água surfável/subterrâneo; `MOUNTAIN`
  por metatile de montanha; **`PLAIN` é o terreno padrão (fall-through final)
  e também o de rota oceânica sem água** — ou seja, o mais usado do jogo.
  `evolution_scene.c:240,346` também força `PLAIN`. A tabela
  `sBattleTerrainTable` (`src/battle_bg.c:620-711`) aponta cada terreno para os
  próprios anims (só o `PLAIN` apontava para o Building — corrigido pela v3).
- **Payloads medidos (decodificação base64, sem executar os instaladores):**
  `tiles.png`/`anim_tiles.png` 128×128, indexados 8-bit, PLTE 256, ≤16 índices
  usados, máx. 15 — o `gbagfx` aceita bit depth 8 e converte para 4bpp
  (`tools/gbagfx/convert_png.c:125-131`, aceita 1/2/4/8; paleta ≤256).
  `map.bin` 4096 bytes, `anim_map.bin` 2048 bytes, `palette.pal` JASC-PAL com
  48 cores RGB válidas — mesmos formatos do vanilla/donor. Índices de tile
  dentro do range (map máx. 255/256 tiles; anim_map máx. 223).
- **`VANILLA_MD5` 30/30 conferem com o donor pack** (ver achado 8) — os guards
  fail-high funcionam na ordem da cadeia.
- Idempotência dos 6 instaladores: estados por md5 (`unchanged` /
  `replace vanilla` / `create missing`); `plain` cria os 2 anims que não
  existem no donor.

### Wiring do PLAIN v3
- A v3 é **necessária e suficiente no que é verificável estaticamente**:
  `src/battle_bg.c` inclui `include/graphics.h` (:11) e **não** inclui
  `src/data/graphics/battle_terrain.h` (as definições vivem em
  `src/graphics.c:945`) — ou seja, os `extern` em `graphics.h` são a única
  declaração visível para `battle_bg.c`. Sem os 2 `extern` do PLAIN, o uso em
  `battle_bg.c` (tabela, após a v2) seria `undeclared`. A v3 adiciona
  exatamente esses 2, no mesmo padrão dos outros 10 terrenos (11 pares
  AnimTiles/AnimTilemap no total).
- As 3 âncoras são consistentes com o estado da cadeia (não com o vanilla —
  por design): `battle_terrain.h` ANTES (anims do Cave seguidos dos do Building,
  `:82-86` no pin) bate; `BG_BEFORE` (bloco PLAIN com tileset/tilemap do
  **Plain**) bate com o estado pós-`apply_edu_battle_bg.py` (que re-aponta o
  bloco PLAIN de Building para Plain e adiciona os INCBINs de
  `plain/tiles.4bpp.lz` e `plain/map.bin.lz`); `GRAPHICS_BEFORE` (externs
  Tiles/Tilemap do Plain) bate com o mesmo passo. O bloco
  `[BATTLE_TERRAIN_BUILDING]` é preservado por guarda explícita no script.
- Comportamento conferido em `DrawBattleEntryBackground`
  (`src/battle_bg.c:1149-1236`): cena `NORMAL` → `entryTileset`/`entryTilemap`
  da tabela (é aqui que o PLAIN passa a usar os anims próprios); cena
  não-normal, Frontier/link/ereader, líder/campeão/Steven, Groudon/Kyogre/
  Rayquaza → Building/Cave/Underwater/Sky/Stadium, sem ler a tabela.
  Como `PLAIN` é o terreno padrão, a animação de entrada do PLAIN dispara em
  praticamente toda batalha selvagem/treinador fora de ginásio — o wiring
  tem alto alcance, mas o caminho é o genérico da tabela, sem caso especial.
- Nenhum `extern` declarado sem definição: `gBattleTerrainAnimTiles_Plain` /
  `gBattleTerrainAnimTilemap_Plain` são definidos pelos INCBINs inseridos no
  `battle_terrain.h` (entre Cave e Building, mesma ordem do bloco principal do
  PLAIN), e os assets existem após o passo do terreno (`anim_tiles.png`
  128×128 índices 0–15, `anim_map.bin` 2048 bytes — pré-condição checada pela v3).
  Idempotente (`SKIPPED` na 2ª execução); verificação pós-escrita por md5.
- **Não verificado (precisa da cadeia):** os `BEFORE_MD5`/`AFTER_MD5` da v3
  (md5 da árvore da cadeia, não do pin) — ver "Perguntas pendentes". Indício a
  favor: a CI #94 passou os passos 1–131 (terrenos, wiring e Adm rodaram).

---

## Perguntas pendentes

1. **Edu — key items de história no Adm:** manter os 29 itens-chave (incluindo
   `DEVON_GOODS`, `LETTER`, orbes, tickets, fósseis) ou excluir os de gating
   (achado 1)? Se manter, quem audita os event scripts com os itens
   pré-adquiridos?
2. **Edu — Adm + Hard:** o bypass do cap deve valer também no modo Hard
   (achado 2), ou o Hard continua capando o Adm de propósito?
3. **Edu — PC com 25 Unowns "??":** excluir `OLD_UNOWN_B–Z` do grant (PC com
   386) ou aceitar os sprites placeholder (achado 3)?
4. **Verificação que só a cadeia dá:** conferir `BEFORE_MD5`/`AFTER_MD5` da v3
   rodando a cadeia até o passo 125 (ou `--check` da v3 na árvore da cadeia) —
   os md5 não são verificáveis a partir do pin `ff218fc`.
5. **Teste visual no mGBA (não dá para fazer estaticamente):** os 6 terrenos
   (cores do fundo — paleta 4 no `map.bin`, achado 4; animação de entrada
   idêntica nos 6, achado 7), a animação de entrada do PLAIN em batalha normal,
   e os ícones dos 25 Unowns no PC (o front sprite é "??" — o ícone da caixa
   não foi confirmado).
6. **Onde está a v2 do wiring?** O arquivo `apply_plain_entry_wiring_17.py` não
   está em `scripts/` (achado 9) — foi descartado de propósito ou falta
   commitar?

---

*Relatório gerado por auditoria estática (só leitura). Nenhum script foi
executado, aplicado ou modificado; nada foi subido no GitHub.*
