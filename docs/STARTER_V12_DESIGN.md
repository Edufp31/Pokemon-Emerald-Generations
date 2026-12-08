# Starter selection v1.2 — Pokemon Journey design (Eduardo's exact example)

- Status: DESIGN, not implemented. Scoped as its own version **v1.2** (after
  v1.1, which is scoped to the main-menu visual + Birch intro + wheel-hint
  fix). Do not fold into v1.1: it rewrites `src/starter_choose.c` flow and
  needs its own mGBA test pass.
- Reference: Eduardo 2026-12-08 11:09 BRT, `image-b7de73ed.png` (list screen)
  and `image-099bca13.png` (confirm screen) — Pokemon Journey starter choice.
  Eduardo: "Aqui, eu quero assim, a tela de escolha do Pokemon. Assim,
  exatamente assim. Algo simples."
- Rules: pt-BR WITHOUT accents; species names unchanged; 9 starters, 3
  regions (KANTO / JOHTO / HOENN only); Birch (not Oak); keep the flow
  region list -> starter list -> confirm; keep it SIMPLE.

## What the reference shows

List screen (`image-b7de73ed.png`):
- Background is the LAB interior (tiled floor, machines, bulletin boards,
  player + professor standing in the room) — NOT a separate dark screen.
  Generations equivalent: the existing overworld/bag scene (Route 101 grass
  + Birch's bag) stays as the background; no new lab map is needed. The
  player + Birch are already visible in our scene.
- LEFT: white list box, BLUE border (thin blue line + darker outline),
  starter names, cursor arrow (▶) on the selected row. Red up-arrow at the
  top only when the list scrolls (Journey has 4 items; Generations has 3
  starters per region, all visible, no scroll -> NO arrow).
- RIGHT: white preview box, BLUE border, big sprite of the selected Pokemon
  centred, thin grey divider line under the sprite, category line below it
  (Journey: "Let's Go"; Generations: e.g. "SEMENTE POKEMON").
- BOTTOM LEFT: black nameplate with white text "Prof. Oak" -> "Prof. Birch".
- BOTTOM: rounded white message box with the question (2 lines):
  "Which Pokemon will be your first partner?" ->
  pt-BR (NEW string, not in the approved table): "Qual POKEMON sera o seu
  primeiro parceiro?"
- Region screen keeps the story line (approved `gText_BirchInTrouble`):
  "O PROF. BIRCH ESTA EM PERIGO! LIBERE UM POKEMON E SALVE-O!" — the
  partner question is for the starter list screen only.

Confirm screen (`image-099bca13.png`):
- List + preview boxes are GONE. The chosen Pokemon stands BIG in the
  centre of the scene (on the floor, in front of the player).
- RIGHT: white Yes/No box ("Yes"/"No" -> "SIM"/"NAO") with the standard
  Yes/No frame (blue border deferred — CreateYesNoMenu owns that window).
- BOTTOM LEFT: black nameplate "Prof. Birch".
- BOTTOM: rounded white message box: "So, you'd like Partner Pikachu.
  Is that your choice?" -> pt-BR (NEW string, with species name):
  "Entao, voce quer o {SPECIES}. E essa a sua escolha?"
  (Current approved string `gText_ConfirmStarterChoice` is the shorter
  "VOCE ESCOLHE ESTE POKEMON?" — the Journey wording replaces it on this
  screen; keep the approved string in the table as a fallback.)

## Layout (game px, 240x160) — adapted from the reference

- List box: white panel, blue border, tiles (1,2) 13x10 (same rect as v0.6
  starter list). Header row: "KANTO - GEN I" (keep "GEN I", not "GERACAO I"
  — Eduardo's Screenshot_6 shows GEN I and he did not complain about it;
  the approved table's "KANTO - GERACAO I" is therefore NOT used here).
  Rows at y 18/34/50 (16 px), cursor ▶ at x 4, names at x 16.
- Preview box: white panel, blue border, tiles (17,1) 12x10 (same rect as
  v0.6). Sprite 64x64 centred at (184,40). Divider line: 1 px grey line
  across the box at local y 64 (drawn into the preview window's pixel
  buffer). Category line centred under the divider at local y 66,
  FONT_NARROW, e.g. "SEMENTE POKEMON".
- Nameplate: black rectangle with white "Prof. Birch", bottom-left, above
  the message box (approx tiles (1,13) 8x2 — measure against the Journey
  shot: it sits just above the bottom box, left-aligned with the list box).
- Bottom message box: window 0, tiles (3,15) 24x4 (unchanged). Text at
  x=8 (see clipping fix below), y=1.
- Confirm: white circle sprite at (184,48) REMOVED — Journey shows the
  Pokemon big in the scene with no circle. Sprite at screen centre
  (120,64) 64x64 with the vanilla zoom animation (`sAffineAnims_StarterPokemon`,
  `SpriteCB_StarterPokemon` — unchanged). SIM/NAO window:
  `sWindowTemplate_ConfirmStarter` (24,9) 5x4 (unchanged) with the standard
  Yes/No frame (CreateYesNoMenu owns that window; a blue border there is a
  follow-up, deferred). Bottom text: the new confirm string at x=8.

## Blue border (replaces the plain white panels)

v0.6 draws plain white rectangles (no frame) because `DrawStdFrame` left a
ring behind on B/A. The Journey look needs a border, so v1.2 draws the
border INTO the window's own pixel buffer instead of using DrawStdFrame:
- After `FillWindowPixelBuffer(win, PIXEL_FILL(1))`, draw a 2 px blue
  rectangle outline at the window's edge (palette 14: add a blue at
  index 2 — the starter screen's palette 14 is the bag/grass palette;
  check which indices are free, or use palette 15 index 2 if free).
  Fill the outline with `FillWindowPixelRect`-style pixel writes (there is
  no public rect-fill helper for windows; write the pixels directly into
  `gWindows[win].tileData` or draw with `AddTextPrinterParameterized` —
  simplest robust route: draw the border as 4 thin filled rectangles via
  a small static helper that writes PIXEL_FILL values into the window
  buffer row by row).
- Because the border lives INSIDE the window rectangle, `ClearWindowTilemap`
  / `ClearStdWindowAndFrameToTransparent` erases it completely — no ring
  left behind on B or A. This is the same "no outside ring" principle as
  v0.6, just with a border drawn inside.
- The bottom message box keeps its vanilla frame (Journey's bottom box is
  also a framed rounded box; the frame colour is the player's frame).

## Bug fixes (root causes found — see below for the evidence)

### 1. Preview-box garbage pixels (Screenshot_6) — ROOT CAUSE FOUND
The preview window NEVER gets its tile data copied to VRAM.
- `PutWindowTilemap` only writes tilemap entries into the BG tilemap
  buffer; the tile DATA (gfx) is copied by `CopyWindowToVram(win,
  COPYWIN_GFX)` (`gflib/window.c:266-284`).
- The text printer calls `CopyWindowToVram(..., COPYWIN_GFX)` as it renders
  (`gflib/text.c:312, 830, 847, 927, 1221`), so every window that gets
  TEXT printed into it is flushed to VRAM automatically. That is why the
  region list, starter list and bottom window all render (white + text).
- The preview window gets NO text — only `FillWindowPixelBuffer(...,
  PIXEL_FILL(1))` + `PutWindowTilemap`. Nothing ever flushes its tile
  data, so its tiles (baseBlock 0x0382-0x03F9) keep STALE VRAM contents
  from the previous screens, rendered as colourful vertical-stripe
  garbage inside the preview rectangle. The v0.6 note ("fill it on every
  redraw") fixed the RAM buffer but not the missing VRAM copy.
- FIX (one line in `DrawStarterList`, after the preview fill):
  `CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX);`
  (COPYWIN_FULL also works; GFX is enough — the tilemap is already put.)
- Verification: mGBA — preview box must be solid white behind the sprite
  on first entry and after every DPAD change; no coloured pixels.

### 2. Bottom text clipped at the left edge (Screenshot_5, Screenshot_7)
- Window-0 texts printed at x=0 are clipped: "O PROF. BIRCH ESTA EM
  PERIGO!..." (region screen) and "VOCE ESCOLHE ESTE POKEMON?"
  (confirm) both lose the first glyph's left pixels.
- Evidence that x=8 fixes it: the v0.6 info text (`UpdateStarterInfoText`)
  prints species + category at x=8 in the SAME window 0 and is NOT
  clipped (Screenshot_6 bottom "BULBASAUR / SEMENTE POKEMON" is clean).
  The list texts at x=4/16 are also clean.
- The v0.6 comment claiming the (0,1) texts "were not cut" is wrong —
  Eduardo's v0.9 screenshots prove they are.
- FIX: change the two `AddTextPrinterParameterized(0, FONT_NORMAL, ...,
  0, 1, 0, NULL)` calls (Birch text in `Task_ShowRegionList`, confirm
  text in the vanilla confirm task) to x=8. (Exact pixel mechanism
  unconfirmed — likely the frame/tilemap edge eating the first glyph —
  but the fix is evidence-based and matches the already-working x=8
  texts in the same window.)

### 3. Preview sprite plays the battle zoom on every selection change
- `CreatePokemonFrontSprite` uses `CreateMonPicSprite_Affine(...,
  MON_PIC_AFFINE_FRONT, ...)` which sets
  `affineAnims = gAffineAnims_BattleSpriteOpponentSide`
  (`src/trainer_pokemon_sprites.c:199-260`). The v0.6 preview never
  overrides it, so the sprite replays the battle scale-in on every
  DPAD change.
- FIX: in `CreatePreviewSprite`, after creating the sprite, set
  `gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_OFF;` and
  `gSprites[spriteId].affineAnims = gDummySpriteAffineAnimTable;`
  so the preview is static. Verify in mGBA (sprite must not zoom on
  DPAD). If the affineMode switch misbehaves, instead create the preview
  with a separate `CreateMonPicSprite` non-affine call
  (`F_MON_PIC_NO_AFFINE` flag exists in `trainer_pokemon_sprites.h`).

### 4. "KANTO - GEN I" (not "GERACAO I")
- Screenshot_6 shows the header "KANTO - GEN I" — that is the v0.6
  `sText_StarterKanto` string. Eduardo did not flag it; the Journey
  example uses short region labels too. Keep "GEN I/II/III" in v1.2 and
  do NOT switch to the approved table's "GERACAO I" wording for this
  header. (The table's other wordings — Birch texts, categories, SIM/NAO
  — still apply.)

## Strings needed (v1.2, pt-BR without accents)

| Use | Text |
|---|---|
| Starter list bottom (NEW) | "Qual POKEMON sera o seu primeiro parceiro?" |
| Confirm bottom (NEW, {SPECIES} = species name) | "Entao, voce quer o {SPECIES}. E essa a sua escolha?" |
| Region list bottom (keep approved `gText_BirchInTrouble`) | "O PROF. BIRCH ESTA EM PERIGO! LIBERE UM POKEMON E SALVE-O!" |
| Nameplate | "Prof. Birch" |
| Confirm options | "SIM" / "NAO" (existing) |
| Categories | existing `CopyMonCategoryText` (e.g. "SEMENTE POKEMON") |

## Files to change in v1.2

- `src/starter_choose.c` (via a new script `scripts/apply_edu_starter_v12.py`,
  building on `starter-redesign/apply_generations.py` as the base — the v1.2
  script must apply AFTER the v0.6 starter script, in workflow order):
  blue-border helper, preview divider + category, nameplate window,
  `CopyWindowToVram` for the preview window, x=8 bottom texts, static
  preview sprite, new bottom/confirm strings.
- `src/strings.c` (or the translation script): the two NEW strings above.
- Workflow: new version v1.2 (`pokemon-emerald-generations-v1.2-test-build`,
  BPS `Pokemon_Emerald_Generations_1.2_test.bps`), step after the v0.6
  starter script.

## Verification (v1.2, mGBA, fresh save)

1. Region list: KANTO/JOHTO/HOENN in a white box with blue border; bottom
   text "O PROF. BIRCH ESTA EM PERIGO!..." fully visible, first "O" intact.
2. Starter list: names + cursor, preview box solid white with blue border,
   sprite centred, divider + category under it, "Prof. Birch" nameplate,
   bottom question fully visible. DPAD up/down: sprite changes, NO garbage,
   NO zoom animation.
3. Confirm: big sprite centre (no white circle), SIM/NAO box right with
   standard frame, bottom confirm text fully visible.
4. B returns clean (no rings, no leftover boxes); A confirm clears clean.
