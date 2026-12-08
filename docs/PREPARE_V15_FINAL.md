# PREPARE v1.5 FINAL — COMBINED UPLOAD (v1.4 + v1.5, preparation only, NOT committed)

**Status:** package assembled and integrity-verified. **Nothing committed, pushed, or run in CI.**

**Eduardo's decision (2026-12-08):** upload v1.5 directly — it is v1.4 plus
additions. No separate v1.4 commit. This package is the combined upload: all
v1.4 files + all v1.5 files in one batch, committed on top of the v1.3 fix
commit `73f1719` (already on `main`, verified: repo HEAD =
`73f1719a941020ace261ec93c3e46f7fe3290b74`).

**Base:** pinned Modern Emerald `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`.
**Sources:** `v14-mega/` (29-step v1.4 chain) + `v15-mega/` (51-step workflow
= full v1.4 chain + 13 v1.5 steps). This folder, `v15-final/`, is the merged
upload package.

Project rules kept: pt-BR without accents, move names English, Gen I–III only
(386 species), fixed difficulty, GBA 240x160, max 256 colours per background,
never commit commercial ROMs, BPS only.

## What v1.5 contains (v1.4 contents + v1.5 additions)

### v1.4 contents (5 items)

1. **Bug fixes for Eduardo's v1.2 mGBA test** (4 scripts): menu EDUFP wordmark
   removed, Birch intro Pokemon Lotad → Charmander, starter window geometry
   repack, starter-list black-screen guard.
2. **Enhanced Emerald slice 1**: reusable TMs (`src/party_menu.c`) + repel
   prompt (`src/wild_encounter.c`). Logic only, no save change.
3. **PC SwSh slices 1–3**: box visual theme, 6x5 grid + side panel, finishing
   touches/transitions, + generated assets in `graphics/pokemon_storage/`.
   Visual only; `struct PokemonStorage` untouched, no save change.
4. **BW battle UI, visual only** (slices 1–2): BW-style HP boxes and move box
   + M-INFO in `src/battle_bg.c`, + generated assets in `graphics/battle_bw/`.
   No battle logic, damage or effect changes; no donor code copied.
5. **ChatGPT text-review corrections**: 119 CORRIGIDO rows in the translation
   TSV (Frontier 2, Birch/Pokedex ratings 21, Pokedex categories 12 that fit,
   Pokedex descriptions 84). 93 category rows EXCLUDED (revised names exceed
   the fixed `categoryName[12]` field) — see `PREPARE_V14_MEGA.md` appendix.

### v1.5 additions (8 items)

6. **Start-menu fix** — REPLACES the v1.3 script `scripts/apply_edu_start_menu.py`
   with the fixed version (SHA `0752bc1f…`, synced from the v1.3 run #62
   audit: the v1.3 script never called the grid-drawing function and used the
   nonexistent `TEXT_COLOR_BLACK` and `COMPOUND_STRING`, and
   `StartMenu_MoveGridCursor` was called before its definition). The audited script
   wires the 4x2 grid into `InitStartMenuStep`, uses `TEXT_COLOR_DARK_GRAY`
   and `_()` label arrays, 21x6-tile window (126 tiles, same VRAM cost as
   vanilla), plus a forward declaration of `StartMenu_MoveGridCursor`.
   Labels only for now. NOTE: this copy is NEWER than the script in the repo
   at `73f1719` (SHA `65b2201c…`, which lacks the run #62 forward declaration
   and guard fix) — it must be uploaded, either as a v1.3 fix commit first
   or as part of this v1.5 batch. The Bag Slice 2 forward-declaration fix
   (script SHA `d5560353…`) is NOT carried here; it comes from the v1.3
   commit, so v1.5 must be committed on top of that v1.3 fix.
7. **Settings-effects wiring** — all 10 new options wired (Auto Run, Instant
   Text, Exp Share, Auto Save after Pokemon Center heal, Run shortcut on R,
   Shiny Rate 1/4096–1/1024, Catch Combo, Time Speed x2/x4/x12, Require Badge,
   Poison Damage outside battle). Stored in the unused `filler_90[0x8]` of
   `SaveBlock2` (magic `0xA5`); `sizeof(SaveBlock2)` stays `0xF2C`, no
   save-layout change.
8. **SwSh trainer card Slice 1 + Pokedex Slice 2** — Hoenn one-region card
   (seen/caught, badges, play time) and new Pokedex search filters for the 386.
9. **Enhanced Emerald slice 2 + slice 3** — unified encounter pools, 6 fixed
   Feebas fishing spots, HM learn by badge + automatic Flash; Eon Ticket
   (Mom), Old Sea Map (Stern), Mystic Ticket (Steven), Aurora Ticket (Space
   Center), post-game Johto starters from Prof. Birch. Present but NOT wired
   into the engine yet (see caveats).
10. **Enhanced tasks 1–5** — offline trade evolutions + Surf/Fly without HM
    (task 1); 386 capture/evolution audit header (task 2, spec only);
    progressive boss balance (task 3); Start-menu icon spec/manifest (task 4);
    Battle Pike design (task 5, design only).
11. **Visible wild Pokemon** — at most 3 visible at once (was 4 in upstream)
    and each area shows only the region of its dominant encounter pool
    (Kanto/Johto/Hoenn). Random battles, fishing and Rock Smash unchanged;
    roamers/Feebas/outbreaks never filtered.
12. **Start-menu icons** — 8 committed 16-colour 32x32 PNGs, installed by
    `install_start_menu_icons.py` to `graphics/start_menu_swsh/` at exactly
    the paths the Task 4 manifest names. Files only, no drawing code yet.
13. **Text-review corrections** — 92 more CORRIGIDO rows (Frontier/Match Call
    lote 02: 22; item descriptions complete 311: 70). The 93 over-limit
    Pokedex-category rows from v1.4 stay EXCLUDED.

NOT in v1.5: title/menu animation (art ready, assembly in progress by another
worker), message-box plug-in to a menu, Frontier/Match Call rest review (now
with Gemini, pending).

## Step order in the workflow (and why)

51 steps in `.github/workflows/build-reference.yml` = 4 setup (checkout x2,
toolchain, agbcc build) + 42 script steps + 5 build/report/upload (compile,
vanilla rebuild, build report, BPS, upload artifact). The 42 script steps:
full v1.4 chain first (29 steps: generations → title → menu → translation →
battle bg → wheel → starter → summary → message boxes → **start menu (FIXED
script)** → Bag 1/2/assets → party → settings menu → 4 bug fixes → TMs →
repel → PC 1/2/3/assets → BW hpbox/movebox/assets → v1.4 text-review gate),
then the 13 v1.5 steps (`settings wiring → trainer card → pokedex →
enhanced slice2 → enhanced slice3 → tasks 1-5 → selvagens (visible wild
Pokemon) → icons install → v1.5 text-review gate`). The ordering rationale
is in `v15-mega/docs/PREPARE_V15_MEGA.md` and is unchanged here.

- **The Start-menu fix is NOT a separate step.** It replaces the committed
  `scripts/apply_edu_start_menu.py`, so the existing step 10 applies the
  fixed script.
- **Text-review gates run last in each half.** The corrections take effect
  through the *committed* TSV, not through the gate step alone: the TSV
  committed in `scripts/` was already generated by the corrections scripts,
  and the translation step earlier in the same workflow consumes it. The CI
  corrections steps therefore re-run the scripts as verification gates
  (expect: v1.4 gate 0 APPLIED / 119 SKIPPED / 93 excluded verified; v1.5
  gate 0 APPLIED / 92 SKIPPED / 93 excluded verified).
- **No Pillow install step**: no v1.4 or v1.5 script imports PIL (the icon
  installer reads PNG dimensions with `struct`, not Pillow).

## Merge notes (v14-mega + v15-mega → v15-final)

- **Only one filename overlap:** `scripts/translations_ptbr_full.tsv` exists
  in both. Kept the NEWER v15 copy (SHA `156d698a…`, 14,259 rows, 92 v1.5
  corrections included). The v14 copy (SHA `4621c405…`) is superseded and is
  NOT uploaded. No other filename exists in both folders.
- **No other conflicts.** The 14 v1.4 scripts and the 14 v1.5 scripts are
  disjoint sets. `__pycache__` (present in `v14-mega/scripts/`) was excluded.
- **13 of the 15 v1.3 scripts are NOT in this package** — they are already in the
  repo on `main` at `73f1719` and do not need re-uploading. The workflow
  needs them, and they resolve from the repo: `apply_generations.py`,
  `apply_edu_title.py`, `apply_edu_main_menu.py`, `apply_translation.py`,
  `apply_edu_battle_bg.py`, `apply_edu_key_item_wheel.py`,
  `apply_edu_starter_v12.py`, `apply_edu_summary.py`,
  `apply_edu_bag_swsh_slice1.py`,
  `apply_edu_bag_swsh_slice2.py`, `apply_edu_bag_swsh_assets.py`,
  `apply_swsh_party_menu.py`, `apply_edu_settings_menu.py`. (Two v1.3
  scripts ARE in this package as fixed copies: `apply_edu_start_menu.py`
  and, since 2026-12-08 (CI run #64, D7), `apply_edu_swsh_message_boxes.py`
  SHA `431f6600…` — the repo copy at `73f1719` calls
  `AddTextPrinterParameterized4` in `src/text_window.c` without including
  `menu.h`, which is exactly what failed run #64; the fixed copy uses
  template-based `AddTextPrinter`. It must be uploaded, either as a v1.3
  fix commit first or as part of this v1.5 batch — do NOT upload it twice.)
  Verified 2026-12-08: every script the workflow references (42) resolves
  to either this package (29) or the repo at `73f1719` (13); none missing.
  The repo copies were hash-compared against the copies used in the earlier
  verified chain runs: all 16 comparable repo scripts MATCH byte-for-byte
  (the repo TSV differs, as expected — it is the pre-correction v1.3 TSV,
  SHA `65ba3eb3…`).
- **Assets layout note:** this package keeps the verification-tree layout:
  `assets/edu_title/Edufp_Title_GBA_Assets_256color.zip` (older title pack)
  and `assets/edu_fp_title/Edufp_Title_GBA_Assets_256color_v0.4.zip` (the
  pack the title script actually reads). In the repo both zips live under
  `assets/edu_fp_title/`; the `edu_title/` folder exists only in the local
  verification trees. Only the 8 icon PNGs are NEW assets — the 5 zips are
  already in the repo, byte-identical (verified by SHA-256 against the repo
  clone at `73f1719`); re-uploading them is a no-op.
- **Workflow file** is the v15-mega workflow, SHA `b7cbe171…`, unchanged.

## Verification

### BLOCKED: fresh-tree full-chain re-run (read this first)

A fresh clone of pinned upstream `ff218fcf…` was fetched to
`/tmp/upstream-fresh` (HEAD verified `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`,
`git status` clean), but the runtime flagged that clone's content with an
execution-risk check: running the chain scripts against it, and running git
commands inside it, was blocked for this session. **The full 42-step chain
was therefore NOT re-run on a fresh pristine tree in this session.** The
clone was left untouched in `/tmp/upstream-fresh` (not processed further).

What closes this gap (needs explicit approval): process the fresh upstream
clone and run the 42 script steps in workflow order with the assembled
files — i.e. build `ws/{scripts,assets,upstream}` from `v15-final/` plus
the 13 v1.3 scripts from the repo, and run the `v15-mega/build-test/chain.sh`
step list against it. Until that runs (or CI runs), the evidence below is
the verification — it is strong but not a fresh-tree re-run.

UPDATE 2026-12-08 (D7): the 42-step chain WAS re-run from a fresh pristine
upstream in `v15-mega/build-test/` (upstream re-extracted via `git archive`,
hash `4e02c06e…`, fixed message-boxes script in `ws/scripts/`): **ALL 42
STEPS EXIT 0**, gates unchanged (v1.4: 0/119/93; v1.5: 0/92/93). The
assembled `v15-final/scripts/apply_edu_swsh_message_boxes.py` is
byte-identical (`cmp`) to the chain copy. This closes the chain part of
the gap above; what remains un-re-run on a fresh tree is only the
byte-identity check of the OTHER 29 assembled scripts against a fresh
chain run (they were verified byte-identical against the earlier chain run
before the D7 sync, and none of them changed since).

### What WAS verified in this session (2026-12-08)

1. **Byte-identity with the files that passed the full chain.** Every one
   of the 30 assembled scripts and all 13 assembled assets is byte-identical
   (`cmp`) to the files used in the `v15-mega` full-chain run, whose log
   (`v15-mega/build-test/chain.log`) records **ALL 42 STEPS EXIT 0** in
   workflow order on a fresh pristine upstream `ff218fcf…`, with gates
   v1.4: 0 APPLIED / 119 SKIPPED / 93 excluded verified, and v1.5:
   0 APPLIED / 92 SKIPPED / 93 excluded verified. Translation step consumed
   the v1.5 TSV without field-limit errors.
2. **Workflow file:** parses as YAML (2 documents, 2nd empty — pre-existing
   quirk, CI ran v1.4 with it), **51 steps**, artifact
   `pokemon-emerald-generations-v1.5-test-build`, BPS
   `Pokemon_Emerald_Generations_1.5_test.bps`. All 42 referenced scripts
   resolve (29 in this package + 13 already in repo, see merge notes).
3. **Second runs of the assembled files, all exit 0, all SKIP/UNCHANGED.**
   All 27 v1.4+v1.5 scripts were re-run from the assembled `v15-final/`
   copies against the prior patched tree
   (`v15-mega/build-test/ws/upstream`, the tree the full chain produced):
   steps 16–28 (v1.4) and 29–42 (v1.4 gate + v1.5) — every step exit 0,
   outputs SKIP / UNCHANGED / "ja aplicado" / "Nenhuma alteracao". 159
   touched files re-hashed before/after: **all byte-identical** (7 files for
   the v1.5 half, 152 files incl. all PC/BW generated binaries for the v1.4
   half). `git status` count in that tree unchanged: 523 before and after.
   (Two scripts rewrite only their own `build/*_report.txt` timestamp files,
   as already noted in `PREPARE_V15_MEGA.md`.)
4. **Forbidden strings in the prior patched tree:** `COMPOUND_STRING` = 1
   occurrence, inside a C comment (`src/start_menu.c:1414`, the script's own
   note that it does not exist); `TEXT_COLOR_BLACK` = 0. The assembled
   scripts contain those strings only inside the start-menu script's own
   docstring/comments/guard code — its guard verifies the emitted C block
   contains neither.
5. **Save layout (prior patched tree, `git diff` vs pristine `ff218fcf…`):**
   `include/save.h`, `src/save.c`, `include/pokemon_storage_system.h`:
   **zero diff**. `include/global.h`: only the `filler_90[0x8]` → named
   fields rename (1 + 3 + 2 + 1 + 1 = 8 bytes, next field still at `0x98`,
   struct comment still `sizeof=0xF2C`) plus the already-declared v1.0 wheel
   break in SaveBlock1 (`registeredItemsExtra`). No new save-layout change
   beyond the declared v1.0 wheel break.
6. **Icons verified by decoding the PNG pixel data:** all 8 are 32x32,
   exactly **16 colours actually used**, palette index 0 transparent
   (`tRNS[0]=0`). (The PLTE chunk declares 256 entries but only 16 are
   used — that is the "16 colours" claim, verified, not just the header.)
7. **TSV:** 14,259 rows. v1.4 gate and v1.5 gate outputs as in (1) above.
8. **Key SHAs confirmed:** start-menu script `0752bc1f…` (run #62 fwd decl;
   supersedes `65b2201c…`), workflow
   `b7cbe171…`, v1.5 TSV `156d698a…`, all matching the values recorded in
   `PREPARE_V15_MEGA.md` / `PREPARE_V13_AUDIT.md`.

### Honest caveats (carried from v1.4 / v1.5 preparation)

- **Full ARM build and mGBA visual test were NOT verified locally** — CI is
  build proof; Eduardo's mGBA test is visual proof. The generated `.c`
  files' compile-ability rests on the `#include "global.h"` fix plus
  identifier grep, not on a real agbcc compile.
- **Bug 4 (starter-list black screen) is still NOT certainly fixed**
  (hardening fix only, needs an mGBA repro check).
- **Slice 2 / slice 3 / task 1 features are NOT wired into the engine:**
  encounters/Feebas/HM/tickets/Johto starters/offline evolutions/
  Surf-Fly-without-HM exist as uncalled helpers in v1.5.
- **Task 2 "audit" is a spec, not a proven audit**: its helper returns TRUE
  for dex 1–386 only. The real per-species obtainability audit is still
  pending.
- **Icons are files only**: no drawing code, they do not show in-game in v1.5.
- **Settings wiring's Time Speed is the riskiest option** (per its own doc):
  logic reviewed, no in-game test; with Normal it only marks the base and
  returns (safe fallback).
- A second FULL `chain.sh` run is not idempotent — step 01
  `apply_generations.py` fails its safety check on an already-patched tree
  (pre-existing); idempotency was verified per script, as in (3) above.

## Files to commit (repo paths) + SHA-256

Suggested commit message (direct commit on `main`, no PR):
`feat: v1.5 mega update (v1.4 + v1.5 combined) — v1.2 test fixes, Enhanced TMs + repel, SwSh PC, BW battle UI, 119 text corrections, Start-menu fix, message-boxes fix (run #64), settings wiring, trainer card, Pokedex, Enhanced slices 2-3 + tasks 1-5, visible wild Pokemon, Start icons, 92 text corrections`

### Scripts — v1.4 batch (14 files, from `v14-mega/scripts/`)

| Repo path | SHA-256 |
|---|---|
| `scripts/apply_edu_fix_menu_logo.py` | `4fa247b183585226340e193a500a7aaeec11665d0485d92fae288289ce6d3915` |
| `scripts/apply_edu_fix_birch_charmander.py` | `76d8cc6b5174071e51daa6f80d835b7609689b6a1debddae4a2566b66e90151e` |
| `scripts/apply_edu_fix_starter_windows.py` | `4df3364f7d52b9bd063c5b2bc1c82110bab3ffe2fda309b6aafdae3944b60c8e` |
| `scripts/apply_edu_fix_starter_blackscreen.py` | `289208aabc4d78d503caf86b4a05908436094a95a8936c3f8e360ef00799fa3b` |
| `scripts/apply_enhanced_reusable_tms.py` | `876df5b03410e41a20ebb97d452b6b497ec9388eb3611fc1145f2ec8e71527c0` |
| `scripts/apply_enhanced_repel_prompt.py` | `2c661688c3869de3685370560534d47cd699eca5e73b0df54630a97748b5be95` |
| `scripts/apply_edu_pc_swsh_slice1.py` | `8285f2ff4223c6530a20bba987c0a32e0631fd108c5007e596b4980f519f4282` |
| `scripts/apply_edu_pc_swsh_slice2.py` | `6e71fd74357ba1d08732d890ce7acf54dd3c9322cca7dbbed86237f636beb98c` |
| `scripts/apply_edu_pc_swsh_slice3.py` | `43cf576a6344119d468b4e2ed095a2b1c1e612ac0e0b0355ec8feec00c3b07cd` |
| `scripts/generate_pc_slice3_assets.py` | `db0cf65369d8f967a6d24bad786a4a4c8b7b73a6d23cb0754c5a6a940bfc7196` |
| `scripts/apply_edu_bw_battle_hpbox_slice1.py` | `fab73871f9b816cae7696529c868df88b4afbac3fe08e8315b4e0bed69fcf630` |
| `scripts/apply_edu_bw_battle_movebox_slice2.py` | `2128fabd200d769534c2e84c1605c15469468e1bcabf4b42027059e9e850e869` |
| `scripts/generate_bw_battle_assets.py` | `2ae9f4ee657a165d34652f70cbd8130c5528ec44f988d1ee625675398d3c337e` |
| `scripts/apply_text_review_corrections.py` | `f82d84969653bcc2f458a1614f4541fd446f06a618d12198f4a39c14852e4885` |

### Scripts — v1.5 batch (14 files, from `v15-mega/scripts/`)

| Repo path | SHA-256 |
|---|---|
| `scripts/apply_edu_start_menu.py` (REPLACED, fixed, audit-synced; run #62 fwd decl + guard fix — NEWER than repo copy at `73f1719`) | `0752bc1ff3698795...` |
| `scripts/apply_edu_swsh_message_boxes.py` (REPLACED, fixed, audit-synced; run #64 D7 AddTextPrinter template fix — NEWER than repo copy at `73f1719`, which calls AddTextPrinterParameterized4 without menu.h) | `431f66006661cf3be7e680815b550d0ebdd8fd54abd8ec11cfe6b176a2828fae` |
| `scripts/apply_edu_settings_wiring.py` | `08106ce9197e4302bcf5e905c809c514df8d76601bc2b95a55842dbf87340601` |
| `scripts/apply_edu_trainer_card_slice1.py` | `07abf02c4e2f09ac13f72af706a6874e60af92629b45e02018bc45b6fffb21cf` |
| `scripts/apply_edu_pokedex_slice2.py` | `7778d76a94dd26d068ec3679c83ff35a5c6f1d8ec58df312b49a0c8bf6b92b39` |
| `scripts/apply_enhanced_slice2.py` (patched, `#include "global.h"` fix) | `03b119e855ef42de1198247b766feb0203ee31a19f3b850621952b592cc6c955` |
| `scripts/apply_enhanced_slice3.py` (patched, `#include "global.h"` fix) | `c3cb7ca8aaae94b24493674487a5012e6c979f406229607a495b211374a6b0b9` |
| `scripts/apply_task1_evo_offline_hm.py` (patched, `#include "global.h"` fix) | `146ca529cd15b52fa05c14df52a6b6e1d5dba2e506cdff8a9a98c114171efee0` |
| `scripts/apply_task2_audit_386.py` | `c6abcdd34dd77c34207e090bef94c5ebeeb4e991ec652a3fddc538d1a8246394` |
| `scripts/apply_task3_boss_balance.py` | `92c6bb08817872d5ff56a1dd15ff988e5944199af60d06529c61eda071c77d39` |
| `scripts/apply_task4_start_icons_spec.py` | `eb23e84f51f014d2e07b53ab082aa9449853b2d2e9a87b36af7bbf868c2b0455` |
| `scripts/apply_task5_battle_pike.py` | `a499f6684fdf371f7b96f9ef54f16eeef41d88469df02c33b2ef62e654142779` |
| `scripts/apply_edu_owe_density_region.py` | `51f0241e388ada666a67b16507f898c8ee086643449144027da7ec6a656edae9` |
| `scripts/install_start_menu_icons.py` | `f5cae5595a3e9fa8dd81d6399e5045996b89d42c80f067342194993f5ac4d364` |
| `scripts/apply_text_review_corrections_v15.py` | `3a99d600b563158a82b0aa3ae75bb90c746c5020f264d97b5751ed177f9cef50` |
| `scripts/translations_ptbr_full.tsv` (REPLACED, v1.5 copy, 14,259 rows, 92 v1.5 corrections included) | `156d698a64037f5170455716d779fbb98cb16518889b40cd520e4de151082cb4` |

### Assets (13 files)

Only the 8 icon PNGs are NEW. The 5 zips are already in the repo at
`73f1719`, byte-identical — listed here for completeness, re-upload is a no-op.

| Repo path | SHA-256 | New? |
|---|---|---|
| `assets/edu_start_menu_icons/icone_dex.png` | `bf3c9934168a482eec883d0314b0c715a55253baa1f9fb1968c70467385b52bc` | YES |
| `assets/edu_start_menu_icons/icone_pkmn.png` | `7be747deb9b650271e7f4ddfbcc21065a315eeac9e8949fe159976cb1c2d1d36` | YES |
| `assets/edu_start_menu_icons/icone_bolsa.png` | `51bcc41212c57f08ba8f360accf1c289e714480aff7d5589de3bb5cf17d09dab` | YES |
| `assets/edu_start_menu_icons/icone_pokenav.png` | `5cf40f50b32de570f2c000a71f8cb49d35897df7d376d53682ee01bc034ab0f0` | YES |
| `assets/edu_start_menu_icons/icone_trein.png` | `c5a302e264545588c77f915d0f7dd9c782294705b6480153af8462372960e294` | YES |
| `assets/edu_start_menu_icons/icone_salvar.png` | `43f70b3d4f690d764d5c55e01787bd84bcae678cbeb20bc02768424d3f3b277b` | YES |
| `assets/edu_start_menu_icons/icone_opcoes.png` | `4cf241129f68c19fd5a6e6ed6cd1d24c8e0540c69c3141396c37e698eae720eb` | YES |
| `assets/edu_start_menu_icons/icone_sair.png` | `53bd79bcd63bf11278d4b7d639c6a73db17757069f602bda2b1b1ae2a4fc5292` | YES |
| `assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip` | `e43e9059b8d6775679d027f660630e8fe7718ab98e6fefcd33d8e754af04111b` | no (in repo) |
| `assets/edu_fp_title/Edufp_Title_GBA_Assets_256color_v0.4.zip` | `037a70a8639e9ffa477c8fab761fc044aa65f2c84c49a72169cb7a2e470e7d2f` | no (in repo) |
| `assets/edu_key_item_wheel/KeyItemWheel_DirectionIcons.zip` | `be3d54a896b3f4f86125c89e1adcd71bcccd1aff2539af2e2da9f4526fac2e3f` | no (in repo) |
| `assets/edu_menu/Edufp_Menu_GBA_Assets_256color_v1.2.zip` | `32005d4ac17d5e97fb5f89239a730c0d98826a1e41fa0246443bd0eb0c3dca36` | no (in repo) |
| `assets/edu_title/Edufp_Title_GBA_Assets_256color.zip` | `da718241c98cc59a77ed24d1dfc70be51134fe3d21554addec5a65c5dde3870a` | no (in repo, under `edu_fp_title/`) |

### Workflow

| Repo path | SHA-256 |
|---|---|
| `.github/workflows/build-reference.yml` (51 steps, artifact `pokemon-emerald-generations-v1.5-test-build`, BPS `Pokemon_Emerald_Generations_1.5_test.bps`) | `b7cbe17185a6c3020cb82278e0dc648543df92eab2b0514cc4c76af84856d56e` |

### Docs

| Repo path | Notes |
|---|---|
| `docs/PREPARE_V15_FINAL.md` (this file) | Combined-package record; commit with the package. |

## Exact upload order (same as previous uploads)

Direct commit on `main`, no PR. Upload in this order — scripts first (in
batches), then assets, then the workflow LAST (the workflow push is what
triggers the v1.5 CI build; uploading it earlier would build against an
incomplete tree).

1. **Scripts, batch A — v1.4 `.py` files (14 files, NO TSV):** the 14 v1.4
   scripts listed above. Do NOT upload the v1.4 TSV — it is superseded.
2. **Scripts, batch B — v1.5 files (15 files):** the 14 v1.5 scripts listed
   above (including the fixed `apply_edu_start_menu.py`) + the v1.5
   `translations_ptbr_full.tsv` (SHA `156d698a…`).
3. **Assets — the 8 NEW icon PNGs** under `assets/edu_start_menu_icons/`.
   (The 5 zips are already in the repo; skip them unless a re-upload is
   wanted as a no-op sanity check.)
4. **Workflow — `.github/workflows/build-reference.yml` LAST.** Push triggers
   CI automatically; if not, trigger `workflow_dispatch` on `main`.
5. **Docs — `docs/PREPARE_V15_FINAL.md`** (with the package, any batch).

After CI: monitor to completion. Download artifact
`pokemon-emerald-generations-v1.5-test-build`, read `build-report.txt`, hash
the BPS directly, compare with the report, extract to a v1.5 test-build
folder, and deliver BPS + build-report to Eduardo. If CI fails, report the
failing step/log plainly, preserve the failure, fix within authorized scope,
and do not claim completion.

## mGBA checklist for Eduardo (after CI delivers the v1.5 BPS)

1. Main menu: Hoenn scenery + NOVO JOGO / OPCOES, **no EDUFP letters at the top**.
2. Birch intro: Birch + **Charmander** next to him, clean light-blue background.
3. Starter region list: KANTO/JOHTO/HOENN, "A: ESCOLHER" fully visible,
   "Prof. Birch" nameplate fully visible, bottom message box frame clean.
4. Starter list: after choosing a region, the 3 starters + preview sprite appear
   (screen must NOT go black); confirm screen works; pick a starter and reach
   the Route 101 rescue battle.
5. Teach a TM from the party menu: the TM must **stay in the Bag** afterwards.
6. Walk until a Repel ends: the game must **ask to use another Repel**.
7. Open the PC: SwSh look (theme, 6x5 grid, side panel); deposit/withdraw works.
8. Enter a battle: BW-style HP boxes and move box; battle itself plays normally.
9. SELECT wheel still opens and uses key items; Bag/Party/settings menus as in v1.3.
10. Press START in the field → 4x2 grid with 8 labelled options opens (DEX /
    PKMN / BOLSA / POKENAV / TREIN. / SALVAR / OPCOES / SAIR); arrows move in
    the grid; A opens each option; B/START closes back to the field.
    (Icons do NOT show yet — labels only; that is expected in v1.5.)
11. Settings menu → change each of the 10 new options, save, reload: Auto Run
    (run without B), Instant Text, Exp Share, Auto Save (after Pokemon Center
    heal), R toggles Auto Run, Shiny Rate, Catch Combo, Time Speed, Require
    Badge, Poison Damage outside battle.
12. Trainer card → Hoenn card with seen/caught/badges/time. Pokedex → new
    filters work on the 386.
13. Grass → at most 3 visible wild Pokemon, all from the area's region
    (Rota 101: only Hoenn).
14. Bag → the 70 corrected item descriptions read correctly (3 lines max,
    no cut text); Frontier lobby → the 22 corrected texts read correctly.
15. Starter list black screen: try to reproduce the v1.2 bug (open the
    starter list repeatedly) — report whether it still goes black.

## Do NOT commit

`v15-final/` build-test leftovers are not in this folder by design — this
folder contains only the upload files. Do not commit: the `/tmp` clones
(`/tmp/repo-v13`, `/tmp/upstream-fresh`), the `v14-mega/build-test/` and
`v15-mega/build-test/` verification trees, the `v14-mega/scripts/__pycache__/`
directory, the superseded v1.4 TSV (SHA `4621c405…`), or the review CSVs
(workspace-only sources; the corrections are embedded in the scripts).
