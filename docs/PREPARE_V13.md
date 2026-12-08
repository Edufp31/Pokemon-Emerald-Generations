# PREPARE v1.3 — Combined batch (preparation only, NOT committed)

Repo HEAD at preparation time: v1.2 + Pillow fix, commit `1573995`.
Nothing in this folder has been committed, pushed, or run in CI.
Full ARM build and mGBA visual test were NOT verified locally — CI is build proof.

## What v1.3 contains (5 items)

1. **SwSh message boxes** (Gemini) — `scripts/apply_edu_swsh_message_boxes.py`.
   Rounded white box, thin blue border, black text, safe pt-BR width, bottom
   option-help box. Helpers only (`src/text_window.c`, `src/field_message_box.c`);
   plugged into no menu yet (plug-in to the L/R-tab settings menu is later work).
2. **Icon Start menu** (Gemini + ChatGPT texts) — `scripts/apply_edu_start_menu.py`.
   32x32 icons (max 16 colours) in a grid with pt-BR labels below; same 8 options
   in the same order (POKEDEX, POKEMON, BOLSA, POKENAV, TREINADOR, SALVAR, OPCOES,
   SAIR), follower support. Vanilla logic unchanged.
   Texts: `docs/TEXTO_MENU_INICIAL_ICONES_MUZE.csv` / `.md` (reference only).
3. **SwSh Bag** (Gemini, 3 slices, in order slice1 → slice2 → assets → `make`) —
   `scripts/apply_edu_bag_swsh_slice1.py`, `..._slice2.py`, `..._assets.py`.
   Tabs on top + 19x12 list, styled description panel below, item icons, generated
   240x160 background (`graphics/bag/swsh_menu.png` / `.bin` / `swsh_menu_male.pal` /
   `swsh_menu_female.pal`; `gbagfx` converts them to `.lz` at `make`).
   The v1.0 SELECT wheel keeps working (per-direction icons preserved — see fix below).
4. **Full SwSh Party menu** (Gemini) — `scripts/apply_swsh_party_menu.py`
   (run as `python3 apply_swsh_party_menu.py --repo <root>`).
   List left / big preview sprite right over a procedural Pokeball backdrop,
   HP + held item in the right panel; 22 blocks in `src/party_menu.c`.
   **REPLACES the v1.2 Slice 1 red-diagonal theme**: the v1.3 workflow drops the
   Slice 1 step (`apply_edu_party_swsh.py`) and the Pillow install step with it
   (no remaining step needs Pillow — verified: no PIL import in any v1.3 script;
   the Bag assets script is stdlib-only).
   Texts: `docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md`
   (reference only; the PC half of that file is for later, PC is NOT in v1.3).
5. **Journey-style settings menu** (Gemini) — `scripts/apply_edu_settings_menu.py`
   (run as `python3 apply_edu_settings_menu.py --repo <root>`).
   3 L/R tabs + 13 QoL options with values, help line and navigation.
   **MENU ONLY — HONEST CAVEAT: the effects of the 10 new options are NOT wired
   into the engine yet.** Field/battle/clock/save wiring is a later step, via the
   getters in `include/option_menu.h` and mapping `sExtraOptions` in
   `Options_LoadToTask` / `Options_SaveFromTask` to SaveBlock2 or reserved
   flags/vars (Gemini's note). Do NOT claim the options do anything yet.
   The ChatGPT complete-texts doc (`docs/SCRIPT_COMPLETO_...md`) is reference only.

NOT in v1.3: PC (Gemini still working, no script delivered), BW battle UI,
Enhanced Emerald implementation, title polish, settings-effects wiring.

## Blocking conflict found and fixed during preparation

Bag Slice 1 as delivered by Gemini anchored on the VANILLA registered-icon block
in `BagMenu_ItemPrintCallback` (`sRegisteredSelect_Gfx`, x=96). The v1.0 key-item
wheel had already replaced exactly that block with per-direction icons
(`RegisteredItemIndex` / `sRegisteredDir_Gfx`) and deleted the
`sRegisteredSelect_Gfx` definition. Unfixed, the chain would have failed CI at
the Bag Slice 1 step (anchor found 0 times), and even if it had applied, the
build would have failed to compile (undefined symbol).
Fix (only in the v13-prepare copy, original in `gemini-bolsa/` untouched):
`scripts/apply_edu_bag_swsh_slice1.py` — old and new `BagMenu_ItemPrintCallback`
else-branches now use the post-wheel code, keeping the wheel logic and moving
the icon x from 96 to 128 for the wider list. New SHA-256 below.
First attempt at the fix failed in the chain (comment text mismatch: the wheel's
comment has no " v1.0" suffix); corrected and the full chain then passed.

## Verification (local, fresh pristine upstream ff218fcf…)

Test tree: `/tmp/v13-test/ws` (ephemeral; pristine copy from
`title-fix-256color/build-test/upstream`, NOT from `/tmp/v12c-test/ws`, which
carries a standing execution-risk notice and was not used at all).
Committed title script resolved via the GitHub connector: HEAD `1573995`
`scripts/apply_edu_title.py` is SHA-256
`b68f6bff6c4c9ca91f93099eb0b0251d7485d07aae52640818f82d9e58580cef`
(the v0.5 version in `title-v05/`); that copy was used in the chain.
All other v1.2 inputs were hash-verified against the recorded committed hashes
(generations `bed52c2d…`, battle-bg `7428d939…`, wheel `2b9ceb09…`,
translation script `3d150da9…`, TSV `65ba3eb3…`, menu script `fa43de75…`,
starter `f8c34003…`, summary `a3d0fe14…`, menu pack `32005d4a…`,
title pack v0.5 `037a70a8…`).

Full chain in workflow order, every step exit 0:
generations → title v0.5 → main menu → translation → battle bg → wheel →
party Slice 1 → starter → summary → message boxes → start menu →
bag slice1 (FIXED) → bag slice2 → bag assets → full party → settings menu.
Chain log: `/tmp/v13-test/chain.log` (ephemeral).
Second chain, exactly matching the delivered v1.3 workflow (Slice 1 step
dropped, as the workflow does): all 15 steps exit 0 as well, markers intact
(party defs x1, bag `swsh_menu` x4, `RegisteredItemIndex` x6).
Log: `/tmp/v13-test/chain_noslice1.log` (ephemeral).

Static checks on the final tree, all passed:
- Brace/paren/bracket balance 0/0/0 on all 14 touched files
  (`text_window.c`, `field_message_box.c`, `start_menu.c` + header,
  `item_menu.c` + header, `graphics.c`, `party_menu.c`,
  `option_menu.c` + header, `main_menu.c`, `starter_choose.c`,
  `pokemon_summary_screen.c`, `strings.c`).
- Wheel logic preserved: `RegisteredItemIndex` x6, `sRegisteredDir_Gfx` x2,
  `sRegisteredSelect_Gfx` x0 in `src/item_menu.c`.
- Each SwSh block exactly once: message-box marker x1, start-menu grid x1,
  bag slice1 marker x1, bag slice2 marker x2 (START+END), party defs x1,
  settings marker `JOURNEY_OPTION_MENU_V1` x1.
- SELECT hint still pt-BR (`MOCHILA`) in `data/event_scripts.s`.
- Bag assets generated: `graphics/bag/swsh_menu.png`, `.bin`,
  `swsh_menu_male.pal`, `swsh_menu_female.pal`; `src/graphics.c` points at
  `swsh_menu` (x4 references).
- Second run of all 7 v1.3 scripts on the final tree: exit 0, all
  IGNORED/SKIP, marker counts unchanged (no duplication).
- 507 files differ vs pristine upstream (v1.2 had 481; +26 are v1.3 source
  changes, generated Bag assets, and script reports under `build/`).
- Workflow parses as YAML (`safe_load_all`, 2 documents like the v1.2 file):
  24 steps in the order above (v1.2 chain minus Pillow/Slice 1, plus 7 v1.3
  steps, then compile / vanilla rebuild / build-report / BPS / upload).

Not verified locally by design: full ARM build and mGBA visual test.
CI is build proof; Eduardo's mGBA test is visual proof.

## Commit file list

Scripts (all under `scripts/` in the repo):
- `scripts/apply_edu_swsh_message_boxes.py` — 241 lines,
  SHA-256 `bb0ba22862f76eb9449baef01b58c8a4e6c457610ff98b871f5d914486c4cd4f`
- `scripts/apply_edu_start_menu.py` — 207 lines,
  SHA-256 `ae996335074a9e1f0a2d489029a1715aa672aefbd0ba98ed1eaf5191d3e7191d`
- `scripts/apply_edu_bag_swsh_slice1.py` — 466 lines, **FIXED for wheel**,
  SHA-256 `32edd0b5f1ed1659f7c082c4785517d5f031d2725a7fdda16a34d926deeee88f`
- `scripts/apply_edu_bag_swsh_slice2.py` — 540 lines,
  SHA-256 `66410635d3b9ca0e03e2667bfa31651bd549626d3ea46324b5f1a6c89606da31`
- `scripts/apply_edu_bag_swsh_assets.py` — 357 lines,
  SHA-256 `faec1753e66233ee30b3291f54afb067a10b1fdc1819aa44217a8aa6d3906b47`
- `scripts/apply_swsh_party_menu.py` — 1233 lines,
  SHA-256 `0bbb15ceaa8a1b3be1ae88b1ea7f2f070642da82588298f6dae25f87d6e01785`
- `scripts/apply_edu_settings_menu.py` — 1020 lines,
  SHA-256 `883ceff983c558ea277f0852a59e16571346f88a97622f9f0a45d191f251a07e`

Workflow:
- `.github/workflows/build-reference.yml` — v1.3, artifact
  `pokemon-emerald-generations-v1.3-test-build`, BPS
  `Pokemon_Emerald_Generations_1.3_test.bps`,
  SHA-256 `c0d7cf4b1027cf926975f4433d35111d69db5a924aa55192ffb65a95be45e97f`

Docs (under `docs/` in the repo; texts are reference only, no code):
- `docs/TEXTO_MENU_INICIAL_ICONES_MUZE.csv` — 9 lines incl. header, 8 options
  (PokeNav between BOLSA and TREINADOR),
  SHA-256 `cf6ca9f5da21f5e87a2d6d1dc8776b1b3d36cb76c4d7bd3202eb71a582ce876b`
- `docs/TEXTO_MENU_INICIAL_ICONES_MUZE.md`,
  SHA-256 `09397b07f4aacb8307f7fd9ef4bd72171cbf703966b1478364962f455827f312`
- `docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md`,
  SHA-256 `3d6ee692cd95fc7fdb2f82caa4ae3a7f387a6f30a948b5a30155c04ef495b641`
- `docs/SCRIPT_COMPLETO_TEXTOS_BOLSA_RESUMO_POKEDEX_CONFIGURACOES_TUTORIAIS.md`,
  SHA-256 `e6c7a0bbbd4fea28cc212545d1edbd4b0fb08501df4fc8ba6d3c7cc6409350aa`
- `docs/PREPARE_V13.md` (this file)

Do NOT commit: the original unfixed `gemini-bolsa/apply_edu_bag_swsh_slice1.py`
(SHA `df654b64…`), build-test trees, `/tmp/v13-test`, `chain.log`, PREPARE files
of other versions, the Battle/trainer-card texts doc (BW battle / trainer card
are future work), or the Enhanced Emerald docs (item 7, after presentation).

## Suggested commit message

`feat: v1.3 combined — SwSh message boxes, icon Start menu, SwSh Bag, full SwSh Party menu, Journey settings menu (menu only)`

## Notes for the browser commit

- Direct commit on `main`, no PR. Push triggers CI automatically; if not,
  trigger `workflow_dispatch` on `main`.
- Monitor to completion. Download artifact
  `pokemon-emerald-generations-v1.3-test-build`, read `build-report.txt`,
  hash the BPS directly, compare with the report, extract to a v1.3 test-build
  folder, and deliver BPS + build-report to Eduardo.
- Delivery checklist: fresh save; message boxes rounded/blue-border;
  Start menu icons grid (8 options incl. PokeNav); Bag tabs + list + description
  panel + background, SELECT wheel still working; Party list left / big preview
  right / Pokeball backdrop; settings menu 3 tabs + 13 options (menu only —
  say plainly the 10 new options have no effect yet).
- If CI fails, report the failing step/log plainly, preserve the failure, fix
  within authorized scope, and do not claim completion.
