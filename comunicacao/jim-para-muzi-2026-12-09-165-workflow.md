# Jim para Muzi — workflow de 83 passos (build-reference.yml)

Data: 2026-12-09
Assunto: 1.6.5 — workflow de 83 passos embutido, para subir pela interface web

Oi, Muzi. Segue o `build-reference.yml` de 83 passos, embutido abaixo
(YAML validado por parse, 1 job `build-reference`, 83 steps).
Os 16 passos novos da 1.6.5 entram antes do Compile, na ordem da tabela
do recado da embalagem final (gate 7 → learnset 1 → item 3 → defeitos
(a)+(b) → item 8 → item 9 → item 5 motor → cores → Party v2 → item 6
flags → early → movesets → AI_CV → item 11 trava → DexNav → Pike).
Artefato: `pokemon-emerald-generations-v1.6.5-test-build`;
BPS: `Pokemon_Emerald_Generations_1.6.5_test.bps`.

**Sobre o 7o script:** entendido — o 7o da montagem v4 nao e o learnset
(ele e o 8o, separado, e ja esta como passo 2 no workflow). O 7o e o
"defeitos ORIGINAL". Esse arquivo eu nao tenho aqui e nao esta no workflow
que segue abaixo — se ele precisar de um passo proprio, me diz (ou
acrescenta quando subir pela web). O (a)+(b) ja esta como passo proprio.

```yaml
---
name: Build Pokémon Emerald Generations test build

on:
  push:
    branches: [ main ]
    paths:
      - ".github/workflows/build-reference.yml"
      - "config/**"
      - "patches/**"
      - "scripts/**"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  build-reference:
    name: Compile Pokémon Emerald Generations gameplay baseline
    runs-on: ubuntu-22.04
    steps:
      - name: Checkout project metadata
        uses: actions/checkout@v4

      - name: Checkout pinned reference source
        uses: actions/checkout@v4
        with:
          repository: Mickosis/Modern_Emerald
          ref: ff218fcf18679e87e61a2b2523c83aa9e3f0df69
          path: upstream
          fetch-depth: 0

      - name: Install toolchain dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y --no-install-recommends \
            build-essential gcc-arm-none-eabi binutils-arm-none-eabi \
            libpng-dev git perl python3

      - name: Build agbcc
        working-directory: upstream
        run: |
          git clone --depth 1 https://github.com/pret/agbcc.git agbcc
          cd agbcc
          ./build.sh
          ./install.sh ..
          cd ..
          rm -rf agbcc

      - name: Apply Generations gameplay changes
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_generations.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply EDUFP title screen
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_title.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply EDUFP main menu visual v1.2
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_main_menu.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply complete pt-BR translation v1.2
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_translation.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply Vanilla+ battle backgrounds
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_battle_bg.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply key-item wheel v1.0
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_key_item_wheel.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply Journey-style starter selection v1.2
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_starter_v12.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply cheap summary slice v1.2
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_summary.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh message boxes v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_swsh_message_boxes.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply icon Start menu v1.3 (fixed script in v1.5)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_start_menu.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh Bag Slice 1 v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bag_swsh_slice1.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh Bag Slice 2 v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bag_swsh_slice2.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh Bag assets v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bag_swsh_assets.py" "$GITHUB_WORKSPACE/upstream"

      - name: Fix Bag header framing v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_bag_header_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply full SwSh Party menu v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_swsh_party_menu.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix SwSh Party menu layout v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_party_v16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply Journey-style settings menu v1.3
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_settings_menu.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix main-menu EDUFP wordmark v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_menu_logo.py" "$GITHUB_WORKSPACE/upstream"

      - name: Fix Birch intro Pokemon to Charmander v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_birch_charmander.py" "$GITHUB_WORKSPACE/upstream"

      - name: Fix starter window geometry v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_starter_windows.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix starter-list black screen v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_starter_blackscreen.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix starters 100% shiny v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_starter_shiny.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix Birch nameplate background v1.5.1
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_birch_nameplate.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Remove starter preview category line v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_starter_category.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced reusable TMs v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_enhanced_reusable_tms.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced repel prompt v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_enhanced_repel_prompt.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh PC Slice 1 v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_pc_swsh_slice1.py" --target "$GITHUB_WORKSPACE/upstream/src/pokemon_storage_system.c"

      - name: Apply SwSh PC Slice 2 v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_pc_swsh_slice2.py" --target "$GITHUB_WORKSPACE/upstream/src/pokemon_storage_system.c"

      - name: Apply SwSh PC Slice 3 v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_pc_swsh_slice3.py" --target "$GITHUB_WORKSPACE/upstream/src/pokemon_storage_system.c"

      - name: Generate SwSh PC Slice 3 assets v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/generate_pc_slice3_assets.py" --out-dir "$GITHUB_WORKSPACE/upstream/graphics/pokemon_storage"

      - name: Apply BW battle HP box Slice 1 v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bw_battle_hpbox_slice1.py" --target "$GITHUB_WORKSPACE/upstream/src/battle_bg.c"

      - name: Apply BW battle move box Slice 2 v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bw_battle_movebox_slice2.py" --target "$GITHUB_WORKSPACE/upstream/src/battle_bg.c"

      - name: Fix battle background red bug (Bug 4) v1.5.1
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_battle_bg_bug4.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Generate BW battle assets v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/generate_bw_battle_assets.py" --out-dir "$GITHUB_WORKSPACE/upstream/graphics/battle_bw"

      - name: Apply ChatGPT text-review corrections v1.4
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_text_review_corrections.py" --tsv "$GITHUB_WORKSPACE/scripts/translations_ptbr_full.tsv"

      - name: Apply settings-effects wiring v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_settings_wiring.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Set Exp Share (XP-ALL) default ON v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_exp_all_default_on_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply SwSh trainer card Slice 1 v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_trainer_card_slice1.py" --file "$GITHUB_WORKSPACE/upstream/src/trainer_card.c"

      - name: Fix trainer card badge numbers + SWSH tag v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_trainer_card_152.py" --file "$GITHUB_WORKSPACE/upstream/src/trainer_card.c"

      - name: Apply Pokedex Slice 2 v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_pokedex_slice2.py" --file "$GITHUB_WORKSPACE/upstream/src/pokedex.c"

      - name: Apply Enhanced slice 2 (encounters/Feebas/HM) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_enhanced_slice2.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced slice 3 (tickets/Johto starters) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_enhanced_slice3.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced task 1 (offline evolutions, Surf/Fly without HM) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_task1_evo_offline_hm.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced task 2 (386 capture/evolution audit) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_task2_audit_386.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced task 3 (progressive boss balance) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_task3_boss_balance.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply Enhanced task 4 (Start-menu icon spec) v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_task4_start_icons_spec.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Wire Battle Pike door choice (slice 7) v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_task5_battle_pike.py" --root "$GITHUB_WORKSPACE/upstream"

      - name: Apply visible wild Pokemon density/region v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_owe_density_region.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Install Start-menu icon assets v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/install_start_menu_icons.py" --root "$GITHUB_WORKSPACE/upstream" --assets "$GITHUB_WORKSPACE/assets/edu_start_menu_icons"

      - name: Apply Story screen v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_story_screen.py" "$GITHUB_WORKSPACE/upstream"

      - name: Apply text-review corrections v1.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_text_review_corrections_v15.py" --tsv "$GITHUB_WORKSPACE/scripts/translations_ptbr_full.tsv"

      - name: Add DexNav (slice 1) v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_dexnav_fatia1.py" --repo "$GITHUB_WORKSPACE/upstream"

      # v1.6: Frontier / Match Call translation gate. The committed
      # scripts/translations_ptbr_full.tsv is ALREADY the Frontier-applied
      # version (SHA ab5cdf26...: 196 Frontier/Match Call rows applied), so
      # the translation step above already consumed them. This step verifies
      # the TSV: expected 0 APPLIED / 2122 SKIP / 24 protected / 5 excluded.
      # It patches the TSV in place, so it would also apply the 196 rows if
      # ever run on a pristine v1.5 TSV — but in this workflow it must stay
      # AFTER the text-review steps, as a gate, not before the translation.
      - name: Verify Frontier / Match Call translation v1.6 (gate)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_frontier_matchcall_translation.py" --tsv "$GITHUB_WORKSPACE/scripts/translations_ptbr_full.tsv" --frontier "$GITHUB_WORKSPACE/scripts/translations_frontier_full.tsv"

      - name: Apply title + menu animation v0.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_title_v06.py" "$GITHUB_WORKSPACE/upstream"

      - name: Fix title v0.6 PRESS START OAM size v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_title_v06_oam.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Add relearn moves in Summary v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_relearn_summary_v16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Add HARD leader rematches v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_hard_rematches_v16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Wire SwSh text-window style option v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_text_window_style_v16.py" --repo "$GITHUB_WORKSPACE/upstream"

      # --- 1.6.5 (Jim) — passos inseridos na ordem relativa verificada ---
      # Ordem: gate item 7 -> item 1 learnset -> item 3 -> defeitos -> item 8 -> item 9 ->
      # item 5 (motor -> cores -> Party) -> item 6 (flags -> early -> movesets -> AI_CV) ->
      # item 11 (trava -> DexNav -> Pike).
      # Itens 2 (level cap), 4 (estrela shiny) e 10 (textos) entram em passos
      # proprios quando os scripts chegarem (Muzi) — NAO inventar passos para eles.
      - name: Verify Enhanced wiring gate v1.6.5 (item 7)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_enhanced_link_16.py" --root "$GITHUB_WORKSPACE/upstream" --check

      - name: Apply cumulative learnsets v1.6.5 (item 1, 214 entries)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_learnset_all_evos.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply visible wild Pokemon 3-6 v1.6.5 (item 3, revised)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_visible_wild_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Fix Party defects (a)+(b) v1.6.5 (keep 3/77)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_fix_party_defects_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply BW battle enemy-team panel v1.6.5 (item 8)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_bw_battle_party_panel_16.py" --target "$GITHUB_WORKSPACE/upstream/src/battle_interface.c"

      - name: Draw Start-menu 32x32 icons v1.6.5 (item 9)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_start_menu_icons_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Add type-effectiveness engine v1.6.5 (item 5, motor)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_type_effectiveness_engine_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply type-effectiveness colors v1.6.5 (item 5, SEM VERDE)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_type_effectiveness_colors_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply type-effectiveness Party color v1.6.5 (item 5, Party v2)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_type_effectiveness_party_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply boss-balance flags v1.6.5 (item 6, flags)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_balance_flags_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Teach status early + status teacher v1.6.5 (item 6, early)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_balance_early_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply boss status movesets v1.6.5 (item 6, movesets)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_balance_movesets_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Tune status AI scripts v1.6.5 (item 6, AI_CV)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_balance_aicv_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Apply settings lock fix v1.6.5 (item 11, trava)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_settings_lock_fix_165.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Give DexNav with the starter v1.6.5 (item 11, DexNav)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_dexnav_give_starter_16.py" --repo "$GITHUB_WORKSPACE/upstream"

      - name: Show Pike door category hint v1.6.5 (item 11, Pike)
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_pike_open_hint_16.py" --root "$GITHUB_WORKSPACE/upstream"

      # TODO 1.6.5 (slots reservados — NAO inventar passos ate os scripts chegarem):
      # - Item 2 (level cap), item 4 (estrela shiny), item 10 (textos):
      #   scripts com o Muzi — entram aqui, apos o item 11.

      - name: Compile Generations gameplay baseline
        working-directory: upstream
        run: |
          make -f make_tools.mk -j"$(nproc)"
          make -j"$(nproc)"
          test -s pokeemerald.gba

      - name: Rebuild and verify the vanilla retail base
        working-directory: upstream
        run: |
          git worktree add /tmp/vanilla_build b75f28d0
          find /tmp/vanilla_build -name "*.pal" -exec perl -pi -e 's/\r?\n/\r\n/' {} +
          rm -rf /tmp/vanilla_build/tools/agbcc
          ln -s "$GITHUB_WORKSPACE/upstream/tools/agbcc" /tmp/vanilla_build/tools/agbcc
          make -C /tmp/vanilla_build -f make_tools.mk -j"$(nproc)"
          make -C /tmp/vanilla_build -j"$(nproc)"
          (
            cd /tmp/vanilla_build
            sha1sum -c rom.sha1
          )
          cp /tmp/vanilla_build/pokeemerald.gba "$GITHUB_WORKSPACE/vanilla_emerald_verified.gba"
          git worktree remove --force /tmp/vanilla_build

      - name: Write build report
        run: |
          {
            echo "Project: Pokemon Emerald Generations"
            echo "Build stage: gameplay prototype v1.6.5 with EDUFP title screen, main-menu visual, Journey-style starter selection, clean Birch intro, full pt-BR translation, Vanilla+ battle backgrounds, key-item wheel, cheap summary slice, SwSh message boxes, icon Start menu (fixed), SwSh Bag, full SwSh Party menu, Journey-style settings menu with wired effects, v1.2 test fixes (menu logo removed, Birch Charmander, starter window geometry, starter black-screen guard), Enhanced reusable TMs + repel prompt, SwSh PC, BW battle UI (visual only), 212 ChatGPT text-review corrections, SwSh trainer card, Pokedex filters, Enhanced encounters/Feebas/HM/tickets/Johto starters, offline evolutions + Surf/Fly without HM, 386 audit, boss balance, Battle Pike design, visible wild Pokemon density/region, 92 more text-review corrections, title/menu animation v0.6 and full Frontier/Match Call pt-BR translation, 1.6.5 items: visible wild Pokemon 3-6, Enhanced wiring gate, Party defects fix (a)+(b) keeping 3/77, BW battle enemy-team panel, Start-menu 32x32 icons, type-effectiveness display (orange/red/gray, seen-gated, no green), status-move boss balance (flags + movesets + AI_CV + early teacher), settings lock fix, DexNav with the starter, Pike door category hint""
            echo "Reference repository: Mickosis/Modern_Emerald"
            echo "Reference commit: ff218fcf18679e87e61a2b2523c83aa9e3f0df69"
            echo "Generations changes applied:"
            echo "- Fixed Normal ruleset; removed Normal/Hard/Hardcore challenge picker"
            echo "- Nine starter species with Kanto/Johto/Hoenn pages"
            echo "- Stronger AI flags and healing-item stocks for major trainers"
            echo "- EDUFP title screen: falling letters EMERALD / GENERATIONS / EDUFP, then blinking PRESS START"
            echo "- v0.7: main menu CONTINUAR / NOVO JOGO / OPCOES in pt-BR, no Mystery Gift/Events; starter line omitted (VAR_STARTER_MON unreliable for 9 starters; see v1.2 sentinel fix)"
            echo "- v0.8: full pt-BR translation (13,947 strings, Jo5-K + ChatGPT batch 01 + in-house), move names English, no accents"
            echo "- v0.9: Vanilla+ battle backgrounds (RavePossum/Ruki) - 12 terrains, gym leaders on Stadium, Magma/Aqua hideouts on Building, terrain still follows the map"
            echo "- v1.0: ORAS-style key-item wheel (SELECT) - up to 4 registered key items, one per D-Pad direction, vanilla-window chooser; save layout change (registeredItemsExtra[3]), old test saves break"
            echo "- v1.2: main-menu visual - ChatGPT Hoenn sunrise scenery (508 tiles, 256 colours, BG2) + EDUFP wordmark sprites + emerald frame recolor + help line + starter line in save info (VAR_GIFT_UNUSED_1 sentinel, index+1)"
            echo "- v1.2: Journey-style starter selection - clean white boxes with blue border, list left / preview right with divider + category, Prof. Birch nameplate, partner question, SIM/NAO confirm; fixes preview-box VRAM flush, left-edge text clipping, battle-zoom on preview sprite"
            echo "- v1.2: Birch intro - clean light blue/white gradient background, light-blue oval, blue-grey message-box frame (vanilla art recolored, no new tiles)"
            echo "- v1.2: SwSh-style party theme (Slice 1) - red diagonal background + Pokeball motif, palettes 1-2 remapped; vanilla party logic unchanged, no save change"
            echo "- v1.2: complete pt-BR translation (14,259 strings, 99.95%, Jo5-K + ChatGPT batch 01 + in-house), move names English, no accents - incl. 286 deferred review strings + 26 data/event_scripts.s strings the export had missed; SELECT hint fixed (MOCHILA, with \$ terminator)"
            echo "- v1.2: cheap summary slice (Gemini) - nature colours in BufferStat (green for +10%, red for -10%), IV/EV cycle on the Skills tab, rename from the Info tab (DoNamingScreen); only src/pokemon_summary_screen.c changes, no save change"
            echo "- v1.3: SwSh message boxes (Gemini) - rounded white box, thin blue border, black text, safe pt-BR width, bottom option-help box; helpers only, plugged into no menu yet"
            echo "- v1.3: icon Start menu (Gemini) - 4x2 grid of pt-BR labels (DEX/PKMN/BOLSA/POKENAV/TREIN./SALVAR/OPCOES/SAIR), same 8 options in the same order (incl. POKENAV), follower support; vanilla logic unchanged; 32x32 icons not drawn yet (labels only); v1.5 FIX: the v1.3 script never called the grid-drawing function (only the plain vertical list showed) and used the nonexistent TEXT_COLOR_BLACK, and the grid labels used the nonexistent COMPOUND_STRING - fixed script wires the 4x2 grid into InitStartMenuStep, uses TEXT_COLOR_DARK_GRAY and _() label arrays, 21x6-tile window (126 tiles, same VRAM cost as the vanilla window)"
            echo "- v1.3: SwSh Bag (Gemini, 3 slices) - tabs on top + 19x12 list, styled description panel below, item icons, generated 240x160 background (swsh_menu.png/.bin/.pal, gbagfx converts to .lz at make); SELECT wheel kept working (per-direction icons preserved)"
            echo "- v1.3: full SwSh Party menu (Gemini) - list left / big preview sprite right over procedural Pokeball backdrop, HP + held item in right panel, 22 blocks in src/party_menu.c; REPLACES the v1.2 Slice 1 red-diagonal theme (Slice 1 step removed from this workflow); vanilla party logic unchanged, no save change"
            echo "- v1.3: Journey-style settings menu (Gemini) - 3 L/R tabs + 13 QoL options with values, help line and navigation; effects wired in v1.5 (see below)"
            echo "- v1.4: main-menu EDUFP wordmark removed - the v1.2 menu logo sprites showed cut off at the top of the main menu; Eduardo confirmed they should not show there, so the wordmark (CreateEduMenuLogo, TAG_EDU_MENU_LOGO) is removed; BG2 Hoenn scenery kept"
            echo "- v1.4: Birch intro Pokemon is now Charmander (was Lotad) - species-driven change at both main_menu.c sites (intro sprite + Pokeball release cry); Route 101 rescue battle unaffected"
            echo "- v1.4: starter window geometry fixed - region list 11x9 (A: ESCOLHER no longer clipped), nameplate moved to row 12, BG0 tile repack 506/512 so the region list no longer overwrites the window-0 frame tiles (bottom message box frame artifacts gone), preview category line no longer clipped"
            echo "- v1.4: starter-list black-screen guard - preview/confirm sprite failure check moved before any gSprites write and catches both failure values, plus explicit starter-list CopyWindowToVram; NOTE: the exact black-screen trigger could NOT be established from code alone (see docs/PREPARE_V14_MEGA.md), so this is a hardening fix that needs an mGBA repro check - the black screen is NOT certainly fixed"
            echo "- v1.4: Enhanced Emerald slice 1 (Gemini) - reusable TMs (TM is not consumed in the party menu, with an informative message) and repel prompt (asks to use another Repel when the effect ends); logic only in src/party_menu.c and src/wild_encounter.c, no save change"
            echo "- v1.4: SwSh PC (Gemini, slices 1-3) - box visual theme, 6x5 grid geometry + side panel, side-panel/party finishing touches and transitions, plus generated side-panel/party assets in graphics/pokemon_storage/; visual only, struct PokemonStorage untouched, no save change"
            echo "- v1.4: BW battle UI (Gemini, slices 1-2, visual only) - BW-style HP boxes and move box + M-INFO in src/battle_bg.c, plus generated assets in graphics/battle_bw/; no battle logic, damage or effect changes, no donor code copied"
            echo "- v1.4: ChatGPT text-review corrections - 119 CORRIGIDO rows applied to the translation TSV (Frontier 2, Birch/Pokedex ratings 21, Pokedex categories 12 that fit, Pokedex descriptions 84); 93 category rows EXCLUDED because the revised names exceed the fixed categoryName[12] field (see docs/PREPARE_V14_MEGA.md); control codes verified identical; rows marked OK unchanged; the Frontier/Match Call rest review is still pending, no corrections invented for it"
            echo "- v1.5: Start-menu fix - see v1.3 bullet above (grid now drawn, TEXT_COLOR_BLACK fixed, 4x2 grid in the 126-tile window); labels only for now, the 32x32 icons are installed as files (graphics/start_menu_swsh/) but no code draws them yet"
            echo "- v1.5: settings-effects wiring - all 10 new options wired (Auto Run, Instant Text, Exp Share, Auto Save after Pokemon Center heal, Run shortcut on R, Shiny Rate 1/4096-1/1024, Catch Combo, Time Speed x2/x4/x12, Require Badge, Poison Damage outside battle); options + combo stored in the unused filler_90[0x8] of SaveBlock2 (magic 0xA5), sizeof(SaveBlock2) still 0xF2C, no save-layout change"
            echo "- v1.5: SwSh trainer card Slice 1 - Hoenn one-region card with seen/caught counts, badges and play time, SwSh-style front stats"
            echo "- v1.5: Pokedex Slice 2 - new search filters for the 386 Gen I-III species (mode/order/ABC group/body colour/type)"
            echo "- v1.5: Enhanced Emerald slice 2 - unified encounter pools (Ruby/Sapphire/Emerald merged, 386 Gen I-III), 6 fixed Feebas fishing spots (no day/night dependence), HM learn by badge + automatic Flash; NEW FILES: include/enhanced_fatia2_encounters.h, src/enhanced_fatia2_feebas.c, src/enhanced_fatia2_hm_flash.c - the two .c files are compiled by the Makefile wildcard; they now include global.h (added in v1.5 prep - the Gemini originals had no include and would not compile); the helpers are static inline and nothing calls them yet, so the features are present but NOT wired into the engine"
            echo "- v1.5: Enhanced Emerald slice 3 - Eon Ticket (Mom), Old Sea Map (Captain Stern), Mystic Ticket (Steven), Aurora Ticket (Space Center) and post-game Johto starters from Prof. Birch, using the ready ChatGPT dialogues; NEW FILES: include/enhanced_fatia3_tickets.h, src/enhanced_fatia3_johto_starters.c - same global.h fix as slice 2; the ticket/starters helpers are static inline and nothing calls them yet, so the features are present but NOT wired into the engine"
            echo "- v1.5: Enhanced task 1 - offline trade evolutions (Kadabra/Machoke/Graveler/Haunter/etc. evolve without a link trade) and Surf/Fly on your own Pokemon without teaching the HM; NEW FILES: include/task1_offline_evolutions.h, src/task1_free_surf_fly.c - same global.h fix; helpers are static inline and nothing calls them yet, so the features are present but NOT wired into the engine"
            echo "- v1.5: Enhanced task 2 - 386 capture/evolution audit header (spec/manifest: obtain method per species); NOT a proven per-species audit - the helper returns TRUE for dex 1-386 only, the real obtainability check is still pending"
            echo "- v1.5: Enhanced task 3 - progressive boss balance header (Gyms, Elite Four, Champion tuned for the fixed harder difficulty, no level inflation)"
            echo "- v1.5: Enhanced task 4 - Start-menu icon spec/manifest (8 icons 32x32, paths graphics/start_menu_swsh/icon_*_32x32.png); the 8 committed 16-colour PNGs are installed by install_start_menu_icons.py"
            echo "- v1.5: Enhanced task 5 - Battle Pike design header (rules and pt-BR dialogues, ready to become full logic later)"
            echo "- v1.5: visible wild Pokemon - at most 3 visible at once (was 4 in upstream) and each area shows only the region of its dominant encounter pool (Kanto/Johto/Hoenn); random battles, fishing and Rock Smash unchanged; roamers/Feebas/outbreaks never filtered"
            echo "- v1.5: text-review corrections - 92 more CORRIGIDO rows applied to the translation TSV (Frontier/Match Call lote 02: 22, item descriptions complete 311: 70); 46 item revised texts arrived with real newlines and were normalized to literal \\n; {POKEBLOCK} restored 15x from the English original, {PKMN} removed 2x (invented by the v1.2 PT, absent from English); sBasementKeyDesc fixed from MAUVILLE CITY to CIDADE DE MAUVILLE; the 93 over-limit Pokedex categories from v1.4 stay EXCLUDED"
            echo "- v1.6: title + menu animation v0.6 - title screen is a finished 256-colour composite (logo, Rayquaza and Treecko baked in) with blinking PRESS START (32 on / 32 off); pressing START plays the menu fly intro (Treecko in battle pose, Rayquaza growing toward the screen, perto to cara na tela with affine scaling) and skips on A/B/START; OPCOES back to menu does not replay the intro; falling v0.2 logo letters removed deliberately (the composite logo would double); Rayquaza eye blink and clouds/leaves NOT installed yet (need separate art/layers)"
            echo "- v1.6: Frontier / Match Call full translation - 196 new pt-BR strings applied to the translation TSV (2151 rows reviewed: 1926 already translated, 24 v1.4/v1.5 reviewed texts protected against regression, 5 guard-failed rows excluded pending human re-review, 7 Pokemon names kept as-is); the workflow runs apply_frontier_matchcall_translation.py as a gate (expected 0 APPLIED / 2122 SKIP / 24 protected / 5 excluded) on the already-applied TSV"
            echo "- v1.6: Bag header framing fix - pocket-name window, arrows and tabs recentered on the bag (center x=40); ITENS IMPORTANTES truncated to ITENS CHAVE (63 px, fits the 64 px window); bag sprite untouched"
            echo "- v1.6: SwSh Party menu layout fix - 6 dark boxes 2x3 with sprite/name/level/HP bar with numbers/gender, full-width 28x2 message bar, right preview panel and Pokeball backdrop removed (vanilla green background); message cut fixed (window was 96 px, message is 142 px)"
            echo "- v1.6: starter preview category line removed - Pokedex category no longer shows under the starter preview (all 9 starters, all 3 regions); bottom question line-break fixed (was a real 37 px overflow)"
            echo "- v1.6: trainer card badge numbers + SWSH tag fix - numbers 1-8 removed from empty badge boxes (frame tile copied with vertical flip in LoadCardGfx); SWSH // HOENN developer tag removed, NOME moved up 2 px"
            echo "- v1.6: relearn moves in Summary - REAPRENDER as 5th line on the Summary move page (selection mode) when the mon has relearnable moves; vanilla Move Relearner runs and returns to the same Summary"
            echo "- v1.6: HARD leader rematches - 12 gym leaders + Elite Four rematchable after clearing the game (FLAG_SYS_GAME_CLEAR) via a YES/NO prompt in each gym; 12 new TRAINER_*_HARD teams (52 mons), 37 pt-BR texts"
            echo "- v1.6: SwSh text-window style option wired - OPT_ID_TEXT_WINDOW_STYLE in the Journey options menu (Campo tab) with a real save bit; DrawDialogueFrame draws the SwSh rounded blue border when enabled; sizeof(SaveBlock2) still 0xF2C"
            echo "- v1.6: Exp Share (XP-ALL) default ON - Compartilhar EXP comes ON by default in a new game (all party Pokemon gain EXP) and stays changeable in Options (exception to the settings lock); battle already honors it via FlagGet(FLAG_EXP_ALL) || OptionMenu_IsExpShareEnabled(); existing saves keep their current setting"
            echo "- v1.6: DexNav slice 1 - ITEM_DEXNAV (378) key item with field use (search + wild encounter after 5 steps, from the map's own land pool); no event gives the item yet, Itemfinder icon placeholder, land only, no target-species choice or radar visual yet"
            echo "- v1.6: Battle Pike slice 7 - Fat6ChooseDoor wired into the real door flow (maps the 9 vanilla room types to Generations categories 0-3 via VAR_RESULT); v6 design header preserved byte-for-byte, wiring added in a second block; category msgbox appears at every Pike door (decision point, not yet decided)"
            echo "- v1.6: Story screen - HISTORIA as 9th action in the Start menu (4x3 grid, 21x7 window, SAIR keeps its cell); screen shows badges (N / 8), next challenge and the 8 leaders with (X) obtained / ( ) pending; A/B/START closes with fade and reopens the Start menu; text only, no sprites, badge icons or background art yet"
            echo "- v1.6: caca-16 robustness fixes (Jim) - PC slice 3 hook anchor (2-line, unique), key-item wheel SaveBlock1 offset comments (+6/+8), menu-logo Recolor prototypes preserved, Enhanced slice 3 ticket flag + file-scope table, boss-balance and start-icons tables to file scope"
            echo "Still pending (1.6.5): level cap per badge (item 2, script com o Muzi), shiny star na Party (item 4, script com o Muzi), textos do item 10 (7 falas dos aprendizes + abas do PC pendentes do Eduardo), Battle Pike full logic, per-species obtainability audit (Task 2 header e spec, nao auditado), mGBA visual tests (v1.3/v1.4/v1.5/v1.6/1.6.5), 5 Frontier/Match Call guard-failed rows pending human re-review"
            echo "Vanilla retail build SHA-1:"
            sha1sum vanilla_emerald_verified.gba
            echo "Generations prototype output:"
            stat -c "Size: %s bytes" upstream/pokeemerald.gba
            sha256sum upstream/pokeemerald.gba
          } > build-report.txt
          cat build-report.txt

      - name: Generate Generations BPS test patch
        working-directory: upstream
        run: |
          python3 tools/make_bps.py \
            "$GITHUB_WORKSPACE/vanilla_emerald_verified.gba" \
            pokeemerald.gba \
            "$GITHUB_WORKSPACE/Pokemon_Emerald_Generations_1.6.5_test.bps"
          {
            echo "BPS patch SHA-256:"
            sha256sum "$GITHUB_WORKSPACE/Pokemon_Emerald_Generations_1.6.5_test.bps"
            echo "BPS patch size:"
            stat -c "%s bytes" "$GITHUB_WORKSPACE/Pokemon_Emerald_Generations_1.6.5_test.bps"
          } >> "$GITHUB_WORKSPACE/build-report.txt"

      - name: Upload Generations test patch and report (no ROM binary)
        uses: actions/upload-artifact@v4
        with:
          name: pokemon-emerald-generations-v1.6.5-test-build
          path: |
            Pokemon_Emerald_Generations_1.6.5_test.bps
            build-report.txt
          if-no-files-found: error
```

— Jim
