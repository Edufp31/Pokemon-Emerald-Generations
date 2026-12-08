# PREPARE_V12.md — Pokemon Emerald Generations v1.2 (combined batch)

## Version

**v1.2** — one combined upload, per Eduardo's batch plan (2026-12-08
11:16 BRT): main-menu visual + Journey-style starter selection + clean
Birch intro + SELECT wheel hint translation + SwSh party theme Slice 1
+ cheap summary slice, under one version number. The menu work was
staged as v1.1 and never committed; the party slice was already prepared
as v1.2, so the combined version is v1.2 (no renumbering of the party
workflow needed). Eduardo added the summary slice to the batch
("Inclua", 2026-12-08 11:39 BRT). The full-translation finish was
merged into v1.2 afterwards (merge agent, 2026-12-08): the translation
workflow the translation agent prepared was renumbered v1.1 and is NOT
used — its script + TSV were merged into this v1.2 workflow instead
(see §7). The translation-v11 workflow file must NOT be committed.

Repo HEAD at start of this work: v1.0 commit `76fe4ec` (key-item wheel).
Do NOT commit, push, or run CI until the parent approves this report.

## What changed

1. **Main-menu visual** (`scripts/apply_edu_main_menu.py`, 1,909 lines)
   - ChatGPT Hoenn sunrise scenery on BG2 (508 tiles, 256 colours),
     EDUFP wordmark sprites top, emerald window-frame recolor, help line
     "Escolha uma opcao", starter line in save info via the
     `VAR_GIFT_UNUSED_1` sentinel (index+1, written in `CB2_GiveStarter`).
     3 options only, no Mystery Gift/Events. See
     `docs/MENU_VISUAL_V1.2.md`.
   - Also in this script: Birch intro clean background (palette +
     tile-order only, no new tiles) and the SELECT wheel hint translation
     (`gText_SelectWithoutRegisteredItem` → pt-BR without accents).
2. **Journey-style starter selection**
   (`scripts/apply_edu_starter_v12.py`, ~25 KB; design
   `docs/STARTER_V12_DESIGN.md`) — replaces the v0.6 layout exactly like
   Eduardo's Pokemon Journey photos: list left, preview right with
   divider + category, "Prof. Birch" nameplate, partner question below,
   SIM/NAO confirm without the white circle. Fixes the three Screenshot
   5/6/7 bugs (preview-box VRAM flush, left-edge text clipping,
   battle-zoom on the preview sprite) and the confirm wording. See
   `docs/STARTER_BUGS_OPEN.md`.
3. **SwSh party theme Slice 1** (prepared by another agent in
   `presentation-v12/`, incorporated unchanged): script
   `presentation-v12/scripts/apply_edu_party_swsh.py`, red diagonal
   background + Pokeball motif, palettes 1-2 remapped; vanilla party
   logic unchanged, no save change. Only two files change:
   `graphics/party_menu/bg.png` + `bg.bin`.
4. **Workflow** (`.github/workflows/build-reference.yml`): combined v1.2,
   artifact `pokemon-emerald-generations-v1.2-test-build`, BPS
   `Pokemon_Emerald_Generations_1.2_test.bps`. Step order: generations →
   title → menu v1.2 → translation → battle bg → wheel → party → starter
   v1.2 → summary v1.2 → compile. The starter step runs after the
   translation step so its file-static strings cannot be overwritten by
   the translation step; the menu step runs before translation as in
   v0.7; the summary step runs last (after starter) because it only
   touches `src/pokemon_summary_screen.c` and adds no strings the
   translation step would rewrite.
   - CORRECTION to the build report: the v1.0 workflow's line claiming
     v0.7 had "emerald panels and help line, Birch intro in pt-BR" is
     inaccurate — the committed v0.7 script was MINIMAL (only the two
     Mystery increments deleted + 7 strings; SHA-256
     `cb7a9ee2505d49a9bdb89abc24d889ef1dbec7a4323b954d09d1310703ce296a`),
     and Eduardo's v0.9 screenshot shows the vanilla blue menu. The v1.2
     workflow corrects the v0.7 line and credits the panels/help line/
     Birch translation to v1.2.
5. **Cheap summary slice** (`scripts/apply_edu_summary.py`, 237 lines,
   SHA-256 `a3d0fe140f2541d4d5be80ed9403194fd671ea2ca63b6292b9e120c875e73b9a`,
   written by Gemini from the parent's prompt, verified by the parent
   before integration): nature colours in `BufferStat` (green for +10%,
   red for -10%), IV/EV cycle on the Skills tab (Stats → IVs → EVs on A
   press, `BufferIvOrEvStats`/`ChangeSummaryState`), rename from the
   Info tab (A press, except eggs / `lockMonFlag`, saves the nickname to
   party or box via `DoNamingScreen` and returns to the Summary).
   Only `src/pokemon_summary_screen.c` changes; no save-layout change.
6. **Settings-menu texts (reference only, NOT implemented in v1.2)**
   (`docs/settings/TABELA_CONFIGURACOES_MUZE.md` + `.csv`, ChatGPT,
   delivered 2026-12-08 11:39 BRT): 13 QoL options in pt-BR without
   accents — text speed, battle style, sound, auto run, instant text,
   Exp share, auto save, run shortcut, shiny rate (1/4096 / 1/2048 /
   1/1024), catch combo, time speed, badge requirement, poison damage
   outside battle — each with choices + help line. Spot-checked: 13
   options only, no difficulty / Nuzlocke / randomizer / Mega / stat
   editor in any option row (those words appear only in the scope
   exclusion section); the only non-ASCII character in the files is the
   `é` in the title "Pokémon" (a proper name, not game text). The
   settings menu implementation is deferred to v1.8 (QoL options only).
7. **Complete pt-BR translation v1.2 — merged from translation-v11**
   (`scripts/apply_translation.py`, 835-line v0.8 script + one-line fix:
   `.s` files use the `.inc` handler, SHA-256
   `3d150da953582003381590295373aaee50f47a65b387d6044f0b6440b8cfc674`;
   `scripts/translations_ptbr_full.tsv`, 14,259 rows, SHA-256
   `65ba3eb3920a5cf2ebad52a558f344bd1160b94f894664ca458531c3c6c98587` —
   see `translation-v11/docs/TRANSLATION_V11.md` and
   `translation-v11/PREPARE_V11.md` for the full write-up).
   14,259 of 14,266 extracted strings (99.95%): v0.8 base 13,947 +
   286 deferred review rows (cleaned + repaginated onto the English
   control-code skeleton) + 26 `data/event_scripts.s` rows the export
   had missed. The 7 not applied are commented-out dead code in
   `src/strings.c` (`line_1486_v1/v2/v3`, `line_1872–1875`, ♀/♂ with no
   charmap mapping); nothing player-visible is left untranslated.
   Workflow step renamed "Apply complete pt-BR translation v1.2";
   build-report gains a v1.2 bullet (the v0.8 bullet stays as history).
   **Merge fix (required, found by the merge agent):** TSV row 18
   (`gText_SelectWithoutRegisteredItem`) had TWO defects — its PT said
   BOLSA while the menu script (§1) writes MOCHILA, and it was the
   ONLY .inc/.s row whose PT lacked the `$` terminator (8,291 of
   8,293 end with `$`). Because the translation script FAILS LOUDLY
   on an anchor mismatch, the unmerged chain would have aborted at
   the translation step (menu writes MOCHILA first, translation
   expects BOLSA). Fixed in the TSV to exactly the menu script's
   output: `Um item da MOCHILA pode ser\nregistrado no SELECT\npara
   uso facil.$` — MOCHILA is also what the corpus itself uses for the
   bag as a UI noun (`gText_BagIsFull` → "A MOCHILA esta cheia",
   `gPCText_Bag` → MOCHILA, `gText_CloseBag` → FECHAR MOCHILA).
   Original TSV preserved at `/tmp/translations_ptbr_full_v11_orig.tsv`
   (SHA-256 `11997071be8c794f111de31a2222db252137983dde4becee470a352c3b095e13`).

## Art changes for Eduardo to approve

- **Menu background is new art** (ChatGPT, zip SHA-256
  `6d91ff15a22e08c630189501abfe5785bb359facec9e31f7b7e73fa1cfa539c0`):
  sunrise over ocean, islands, volcano, clouds, dark foliage at the
  lower edge. 32 palette indices were MERGED to make room for the frame
  (32-47) and text (240-255) palettes — worst case index 248 (4,774 px,
  d=4.1) and index 255 (18 px, d=6.7), dark ocean/foliage, slightly
  lightened, mostly behind the help window/panels. Clouds are static
  (no motion layer in v1.2).
- **Birch intro is a recolor of vanilla art**, not new art: light
  blue/white gradient, light-blue oval, near-white field, blue-grey
  message-box frame. Birch sprite unchanged.
- **Starter screen is a layout redesign** following Eduardo's exact
  Journey photos (simple white boxes, blue border). No new art assets.
- **Party theme Slice 1** is visual-only (red diagonal + Pokeball motif).

## Files to commit (from `main-menu-visual/` + `presentation-v12/`)

- `scripts/apply_edu_main_menu.py` (new v1.2 version of the menu script)
- `scripts/apply_edu_starter_v12.py` (new)
- `scripts/apply_edu_party_swsh.py` (from `presentation-v12/scripts/`)
- `scripts/apply_edu_summary.py` (new, Gemini; copy also kept at
  `presentation-v13/scripts/apply_edu_summary.py`)
- `scripts/apply_translation.py` (new v1.2 version: v0.8 script + `.s`
  handler fix; from `translation-v11/scripts/`, SHA-256
  `3d150da953582003381590295373aaee50f47a65b387d6044f0b6440b8cfc674`)
- `scripts/translations_ptbr_full.tsv` (new v1.2 TSV, 14,259 rows; from
  `translation-v11/scripts/`, SHA-256
  `65ba3eb3920a5cf2ebad52a558f344bd1160b94f894664ca458531c3c6c98587` —
  row 18 fixed by the merge, see §7)
- `graphics/interface/edu_menu_bg.*` + `graphics/interface/edu_menu_logo.*`
  (installed by the menu script from the pack)
- `assets/edu_menu/Edufp_Menu_GBA_Assets_256color_v1.2.zip`
  (SHA-256 `32005d4ac17d5e97fb5f89239a730c0d98826a1e41fa0246443bd0eb0c3dca36`)
- `.github/workflows/build-reference.yml` (combined v1.2)
- Docs: `docs/MENU_VISUAL_V1.2.md`, `docs/STARTER_V12_DESIGN.md`,
  `docs/STARTER_BUGS_OPEN.md`, `docs/settings/TABELA_CONFIGURACOES_MUZE.md`
  + `docs/settings/TABELA_CONFIGURACOES_MUZE.csv` (settings texts,
  reference only), this file, plus `presentation-v12/docs/
  PARTY_SWSH_V1.2.md` and `PLAN_SWSH_BW.md`.
- Do NOT commit: `superseded/` (v1.1 pack, kept only to avoid confusion),
  `previews/` (mocks only), `assets/chatgpt_menu_bg/` source copies
  (already documented in `SOURCE.md`; commit only if the parent wants the
  source kept in-repo), and the translation-v11 workflow
  (`translation-v11/.github/workflows/build-reference.yml` — renumbered
  v1.1, lacks the menu/starter/Birch steps; the merged v1.2 workflow
  above supersedes it).

## Verification — merge re-run (2026-12-08, after the translation merge)

Fresh pristine copy of pinned upstream `ff218fcf…`
(`/tmp/v12c-test/ws/upstream`, HEAD verified, `git status` clean),
full chain re-run in workflow order — generations → title → menu →
translation (new v1.2 TSV) → battle bg → wheel → party → starter →
summary — every step exit 0. Translation step: 14,259 rows in TSV,
14,238 applied, 22 skipped (21 as in v1.1 + the SELECT hint, now
correctly skipped as already-translated by the menu step). SELECT hint
confirmed pt-BR after the translation step AND after the wheel step:
`Um item da MOCHILA pode ser / registrado no SELECT / para uso
facil.$` (3 `.string` lines, `$` terminator intact). Static checks:
brace/paren/bracket balance 0/0/0 on `main_menu.c`, `starter_choose.c`,
`battle_setup.c`, `pokemon_summary_screen.c`, `strings.c`,
`item_menu.c`, `item.c`; summary effects present
(`naming_screen.h`, `DoNamingScreen`, nature colours); starter
`CopyWindowToVram` + Birch nameplate present; menu has 0 MysteryGift
entries, `ShowBg(2)` x1, `HideBg(2)` x2, sentinel read present;
workflow parses as YAML with the correct step order, 0 occurrences of
"v1.1", artifact `pokemon-emerald-generations-v1.2-test-build`, BPS
`Pokemon_Emerald_Generations_1.2_test.bps`; 481 files changed in the
test tree. NOT verified locally (by design): full ARM build and mGBA
visual test — CI is the build proof, Eduardo's mGBA test is the visual
proof.

## Verification (local, before commit)

Two anchor bugs were found and fixed during the verification run, then
the full chain was re-run clean:

- Menu script: the 4-space Birch frame-recolor anchor
  `"    LoadMainMenuWindowFrameTiles(0, 0xF3);"` also matched inside the
  12-space welcome-task line (substring), so the safety check found 2
  occurrences and aborted. Fixed by anchoring both recolor sites on the
  leading newline (`"\n    ..."` / `"\n            ..."`).
- Starter script: the helpers anchor `"static void DrawRegionList(u8
  taskId)"` matched both the forward declaration and the definition.
  Fixed by anchoring on `"static void DrawRegionList(u8 taskId)\n{"`
  (definition only).

After the fixes, the full chain was re-run from a fresh pristine tree
and every step exited 0. Static checks: brace/paren/bracket balance on
`main_menu.c` (234/916/392), `starter_choose.c` (104/330/127),
`battle_setup.c` (273/769/202); no Mystery entry in `main_menu.c`
(only comments); BG2 WIN bits present (6), `ShowBg(2)` x1,
`HideBg(2)` x2; sentinel write at `battle_setup.c:912`, menu read at
`main_menu.c:2089-2090`; wheel hint translated and surviving the
translation step; Birch map rows 0-3 = 0x1004/0x1003/0x1002/0x1001,
rows 4-19 = tile 5; Birch palettes verified (bg0 16 entries, bg1 16,
bg2 8, bg2[7] = band 7); preview `CopyWindowToVram` at
`starter_choose.c:782`; starter file-static strings present with the
approved wording; menu pack files installed
(`edu_menu_bg.4bpp.lz` 17,176 bytes, `.bin.lz`, `.gbapal`,
`edu_menu_logo.*`); all v1.2 scripts `py_compile` clean; workflow
parses as YAML (trailing `---`, same as the shipped v1.0 workflow) with
the correct step order; 480 files changed in the test tree.

**Re-verification with the summary step (2026-12-08, after Eduardo's
"Inclua"):** fresh pristine copy of pinned upstream `ff218fcf…`
(`/tmp/v12b-test`), full chain re-run in workflow order — generations
→ title → menu → translation (13,927 applied, 21 skipped) → battle bg
→ wheel → party → starter → **summary** — every step exit 0. Summary
effects confirmed in the test tree: `#include "naming_screen.h"` at
`pokemon_summary_screen.c:27`, `DoNamingScreen` call, nature colours
(`sTextNatureUp` `{COLOR}{05}` green / `sTextNatureDown` `{COLOR}{08}`
red), `BufferIvOrEvStats` (3 refs), rename state (`sRenameSummaryMode`
etc.); file 4,349 → 4,434 lines (+85, diff 124 lines vs pristine);
brace/paren/bracket balance 0/0/0 on `pokemon_summary_screen.c`;
report generated at `upstream/build/summary_screen_report.txt`
(inside the upstream tree, because the script writes the report
relative to the repo-root argument). Workflow re-parsed with
`yaml.safe_load_all` (2 docs, second empty — the trailing `---` is
pre-existing, same as shipped v1.0): step order confirmed starter →
summary → compile. NOT verified locally (by design): full ARM build
and mGBA visual test — CI is the build proof, Eduardo's mGBA test is
the visual proof.

## Risks

- **Palette merges** (menu bg): 18% of pixels moved to a neighbour
  palette entry; worst-case dark ocean/foliage slightly lightened. Judge
  on the mGBA screenshot; if Eduardo dislikes it, the fallback is the
  flattened v0.5 pack (superseded, 482 tiles) or new art.
- **BG2 scenery vs Birch**: if `HideBg(2)` is missed on any exit path
  from the menu, the Birch speech would show stale scenery as garbage.
  All A/B handlers in the fuller script hide BG2; the error windows show
  before `Task_DisplayMainMenu`, so scenery behind them is fine.
- **Starter sentinel**: `VAR_GIFT_UNUSED_1` is written by
  `ClearMysteryGiftVars`, but that is only called from `mystery_gift.c`,
  which is unreachable (Mystery Gift removed). The menu falls back to
  `VAR_STARTER_MON` with the party-count guard for old saves.
- **Save compatibility**: v1.0 already breaks old saves
  (`registeredItemsExtra[3]`); v1.2 adds no further save-layout change.
  Eduardo always starts a fresh save.
- **Title streaks**: still with Matheus; untouched here.
- **Bag**: still the base Modern Emerald bag (see
  `docs/STARTER_BUGS_OPEN.md` §6). SwSh Bag is Phase 2, not in v1.2.

## Suggested commit message

```
feat: v1.2 combined — main-menu visual, Journey starter, clean Birch intro, party theme, complete translation

- Main menu: ChatGPT Hoenn sunrise scenery on BG2 (508 tiles, 256 colours),
  EDUFP wordmark sprites, emerald frame recolor, help line, starter line
  in save info (VAR_GIFT_UNUSED_1 sentinel)
- Starter selection: Journey-style — list left, preview right with divider
  and category, Prof. Birch nameplate, partner question, SIM/NAO confirm;
  fixes preview-box VRAM flush, left-edge text clipping, preview battle-zoom
- Birch intro: clean light blue/white gradient, light-blue oval, blue-grey
  frame (vanilla art recolored, no new tiles)
- Complete pt-BR translation (14,259 strings, 99.95%), move names English,
  no accents — incl. 286 deferred review strings + 26 event_scripts.s
  strings the export had missed; SELECT hint fixed (MOCHILA, with
  $ terminator)
- SwSh party theme Slice 1 (visual only): red diagonal bg + Pokeball motif
- Cheap summary slice (Gemini): nature colours, IV/EV cycle, rename from
  the Summary screen
- Settings-menu texts (13 QoL options) included as docs reference only;
  the settings menu itself ships in v1.8
- Corrects the v0.7 changelog line: v0.7 was functional-only; the emerald
  panels, help line and Birch translation ship in v1.2
```

## Open / not in this version

- Full ARM build + mGBA visual test (CI + Eduardo).
- SwSh Bag (Phase 2), BW battle UI, Enhanced Emerald (item 7) — per
  Eduardo's 03:49 instruction, item 7 follows presentation.
- Settings-menu implementation (v1.8, QoL options only; texts already in
  `docs/settings/`).
- SIM/NAO blue border (deferred follow-up; standard Yes/No frame kept).
- Cloud motion on the menu background (needs a separate transparent BG1
  layer; not done).
