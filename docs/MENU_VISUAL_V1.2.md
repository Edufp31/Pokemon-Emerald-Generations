# Main-menu visual — v1.2

Combined version v1.2 (Eduardo's batch plan, 2026-12-08 11:16 BRT: one
combined upload, not v1.1 then v1.2). This doc covers the menu visual
only; starter selection is in `STARTER_V12_DESIGN.md`, the combined
package in `PREPARE_V12.md`.

## What Eduardo saw (2026-12-08 10:41 BRT, `image-7fc318a4.png`)

After PRESS START: NOVO JOGO / OPCOES on the vanilla blue background,
no EDUFP scenery, no logo. The v0.7 menu was functional-only (vanilla
visuals, deliberately) — the fuller v0.7 script with emerald panels was
prepared but NEVER committed, so the visuals never shipped.

## Background: ChatGPT art, not the flattened v0.5 pack

Source: `~/workspace/user/files/emerald_generations_menu_background_GBA_assets.zip`
(SHA-256 `6d91ff15a22e08c630189501abfe5785bb359facec9e31f7b7e73fa1cfa539c0`).
Contents: 240x160 indexed PNG (256 colours, sunrise over ocean, islands,
distant volcano, clouds, dark foliage framing the lower edge; no text,
logo, UI or creatures), a 256-entry `.gbapal`, a 3x preview (NOT inserted
into the ROM), and a README (clouds are static; motion would need a
separate transparent BG1 layer — not done in v1.2).

Tile count: EXACTLY 512 distinct tiles (exact dedup, no flips) = the
charblock-0 limit, so no flattening was needed. The art uses all 256
palette indices, so the 32 indices reserved for the window frame (32-47)
and the text palette (240-255) had to be MERGED into nearest non-reserved
neighbours (RGB555 distance): 32-47 mostly d=1.0-4.2 (light greens in
sky/clouds, invisible); 240-255 are dark teals merged into 238/239 at
d=1.0-6.7 — worst is index 255 (18 px, d=6.7) and index 248 (4,774 px,
d=4.1, dark ocean/foliage at tile rows 15-19, mostly behind the help
window/panels). Total 7,038 px moved (18% of the image). Visual cost:
slight lightening of the darkest ocean/foliage. Acceptable for a menu
backdrop; documented here so Eduardo can judge it on screen.

## Pack

- Builder: `scripts/build_edu_menu_chatgpt_assets.py`
- Pack: `assets/edu_menu/Edufp_Menu_GBA_Assets_256color_v1.2.zip`,
  SHA-256 `32005d4ac17d5e97fb5f89239a730c0d98826a1e41fa0246443bd0eb0c3dca36`
  (verified stable across two runs)
- 508 tiles (32,512 bytes, VRAM 0x0000-0x7F00, 4 tiles spare); tilemap
  2,048 bytes at screenbase 31; logo EDUFP 128x32, 2,048 bytes, 16 colours.
- Source copies: `assets/chatgpt_menu_bg/` (+ `SOURCE.md`).
- Previews: `previews/menu_bg.png`, `previews/menu_mock.png` (mock viewed:
  EDUFP logo reads clearly against the blue sky, panels sit over
  ocean/sunset, help line at the bottom).
- The v1.1 flattened v0.5 pack is superseded — see `superseded/README.md`.

## How it is rendered (script `scripts/apply_edu_main_menu.py`, 1,907 lines)

- Scenery on **BG2** (charBase 0, mapBase 31, priority 3, 8bpp).
  BG1 mapBase 7 must NOT change: the Birch speech relies on the menu's
  BG1CNT persisting (it decompresses its map to screenbase 7).
- BG2 tiles 0x0000-0x7F00, tilemap 0xF800-0xFFFF — no overlap with BG0
  tiles/map. WIN registers cover BG2 at all three sites so the scenery
  stays full brightness while BG0 darkens behind windows.
- Palette load order in `InitMainMenu`: scenery (256 entries, overwrites
  pal 2 and pal 15) FIRST, then text pal (15), then frame tiles (pal 2).
  `sMainMenuBgPal` declaration/load removed (scenery replaces it).
- `ShowBg(2)` in `InitMainMenu`; A/B handlers `HideBg(2)` + destroy the
  logo before leaving (Birch speech overwrites charblock 0 with its own
  tiles; a still-shown BG2 would show stale scenery as garbage).
- Logo: EDUFP wordmark only (192x32 EMERALD/GENERATIONS words do NOT fit
  the menu) as 2 OBJ sprites 64x32 at x=56 / x=120, y=0 (letters land
  y10-21). Palette = `edu_title_logo.gbapal` (16 colours, index 0 magenta
  = transparent). Sprite IDs are file-static UNINITIALISED (.bss) — the
  linker script discards .data, so an initialised writable static fails
  the link. Guarded by a `bool8 sEduMenuLogoCreated` flag. Tag
  `TAG_EDU_MENU_LOGO = 0xE001`.
- Window frame: recolored to emerald by luminance after the frame palette
  is loaded — each entry (skip index 0) becomes `RGB(lum/4, lum, lum/4)`.
  `LoadMainMenuWindowFrameTiles` itself is NOT changed (Birch calls it too).
- Window tops shifted down for the logo: WIN0 1→4, WIN1 5→8, WIN2 1→4,
  WIN3 9→11, WIN4 13→14; help window stays top 17 h2; WIN5/WIN6/error
  window unchanged. `MENU_WIN_VCOORDS` follows the defines, so the
  highlight follows automatically.
- Help line: "Escolha uma opcao" (fuller v0.7 script).
- Starter line in save info: sentinel `VAR_GIFT_UNUSED_1` (0x40DE,
  "written to, but never read"; only other writer is `ClearMysteryGiftVars`,
  only called from `mystery_gift.c` — harmless). Written in `CB2_GiveStarter`
  (`src/battle_setup.c:909`): `*GetVarPointer(VAR_GIFT_UNUSED_1) =
  gSpecialVar_Result + 1;` (index+1, 1-9; 0 = unknown). Menu read: sentinel
  1-9 → `GetStarterPokemon(value-1)`; else falls back to `VAR_STARTER_MON`
  with the party-count guard (covers v0.4-v1.0 saves and the Mystery-Gift
  wipe case).

## Birch intro (same script)

Vanilla art, NOT a code regression: decoded `graphics/birch_speech/` and
rendered it — the screenshot matches vanilla exactly (black field, yellow
oval, green gradient bars at top). Fix = palette + tile-order only, no new
tiles (Journey target `image-5ef9f84e.png`: clean light blue/white
gradient, light-blue oval): map rows 0-3 reversed (4,3,2,1), new palettes
`BIRCH_BG0_NEW` / `BIRCH_BG1_NEW` / `BIRCH_BG2_NEW` (bg2[7] must equal
band 7, it is loaded into pal 1 [0..7] at the end of FadePlatformOut),
blue-grey message-box frame recolor at both `LoadMainMenuWindowFrameTiles`
0xF3 sites. Birch sprite unchanged; no new species.

## Rules honoured

3 options only (CONTINUAR / NOVO JOGO / OPCOES), no Mystery Gift/Events,
pt-BR without accents, move names English, species names unchanged,
Gen III mechanics preserved. Title-screen streaks stay with Matheus.
