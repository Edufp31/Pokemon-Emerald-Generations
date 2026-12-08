# Starter-selection bugs — status (v1.2 fixes them)

Eduardo's mGBA screenshots, 2026-12-08 10:45-10:46 BRT
(`Screenshot_5.png`, `Screenshot_6.png`, `Screenshot_7.png`,
`Screenshot_8.png`, `Screenshot_9.png`). All items below are fixed in
the combined v1.2 package (script
`main-menu-visual/scripts/apply_edu_starter_v12.py` + menu script
`main-menu-visual/scripts/apply_edu_main_menu.py`), except the Bag,
which is a separate Phase 2 item. The v0.6 layout is REPLACED by the
Journey-style layout in `docs/STARTER_V12_DESIGN.md`.

## 1. Bottom text clipped at the left edge — FIXED

- Region list: "O PROF. BIRCH ESTA EM PERIGO! LIBERE UM POKEMON E
  SALVE-O!" lost its first glyphs at the left edge.
- Confirm screen: "VOCE ESCOLHE ESTE POKEMON?" — the "V" was partial.
- Root cause: window-0 texts printed at x=0 are clipped. Evidence x=8
  fixes it: the v0.6 info text prints species + category at x=8 in the
  SAME window 0 and is NOT clipped (Screenshot_6 bottom "BULBASAUR /
  SEMENTE POKEMON" is clean); list texts at x=4/16 are also clean. The
  v0.6 comment claiming the (0,1) texts "were not cut" was wrong —
  Eduardo's screenshots prove they are.
- Fix: the two `AddTextPrinterParameterized(0, FONT_NORMAL, ..., 0, 1, 0,
  NULL)` calls (Birch text in `Task_ShowRegionList`, confirm text in
  `Task_AskConfirmStarter`) now print at x=8. The v1.2 partner question
  and confirm wording also print at x=8.

## 2. Preview-box garbage pixels — FIXED

- Starter list: Bulbasaur preview shows, but with colourful garbage
  pixels to the right of the sprite (preview-box glitch NOT fully fixed
  in v0.6/v1.0).
- Root cause found: the preview window never gets its tile data copied
  to VRAM. `PutWindowTilemap` only writes tilemap entries into the BG
  tilemap buffer; tile DATA is copied by `CopyWindowToVram(win,
  COPYWIN_GFX)` (`gflib/window.c:266-284`). The text printer calls
  `CopyWindowToVram(..., COPYWIN_GFX)` as it renders, so every window
  that gets TEXT printed into it is flushed automatically — that is why
  the region list, starter list and bottom window render. The preview
  window gets NO text — only `FillWindowPixelBuffer(..., PIXEL_FILL(1))`
  + `PutWindowTilemap` — so its tiles (baseBlock 0x0382-0x03F9) keep
  STALE VRAM contents, rendered as colourful vertical-stripe garbage.
  The v0.6 note ("fill it on every redraw") fixed the RAM buffer but not
  the missing VRAM copy. Verified visually by cropping Screenshot_6:
  garbage bands are inside the preview rectangle, background shows
  through where tilemap entries are 0.
- Fix: explicit `CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX)` in
  `DrawStarterList` (one line).

## 3. Preview sprite plays battle zoom on every selection change — FIXED

- `CreatePokemonFrontSprite` uses `CreateMonPicSprite_Affine(...,
  MON_PIC_AFFINE_FRONT, ...)` which sets `affineAnims =
  gAffineAnims_BattleSpriteOpponentSide` (`src/trainer_pokemon_sprites.c:
  199-260`). v0.6 never overrode it.
- Fix: in `CreatePreviewSprite`, set
  `gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_OFF;` and
  `affineAnims = gDummySpriteAffineAnimTable;` (static preview).

## 4. "KANTO - GEN I" (not "GERACAO I") — KEPT

- Screenshot_6 shows the header "KANTO - GEN I" (v0.6
  `sText_StarterKanto`); Eduardo did not flag it. v1.2 keeps
  "GEN I/II/III" and does NOT switch to the approved table's
  "GERACAO I" for this header.

## 5. Key-item wheel hint still in English — FIXED

- Screenshot_8: "An item in the BAG can be registered to SELECT for easy
  use." — v1.0 missed this string.
- Found at `data/event_scripts.s:863-864`, label
  `gText_SelectWithoutRegisteredItem`. Translated to pt-BR without
  accents: "Um item da MOCHILA pode ser\nregistrado no SELECT\npara uso
  facil.$" (BAG→MOCHILA per the approved jo5k table; SELECT stays).
- Fix is in the menu script (`apply_edu_main_menu.py`,
  `patch_wheel_hint`). The translation TSV has 0 rows for
  `event_scripts`, so the translation step cannot overwrite it.

## 6. Bag screen — NOT changed, answer for Eduardo

- Screenshot_9 (FRUTAS tab, green backpack, pink/blue striped
  background, "FECHAR MOCHILA", "Voltar para o campo.") is the BASE
  Modern Emerald bag, NOT modified by us. v1.0 only added the wheel
  direction icons (`graphics/bag/select_button_*.png`). The SwSh Bag
  port is Phase 2, not done yet. So the answer to "a bag é essa mesmo
  ou você modificou?" is: it is the original base bag, we did not modify
  it yet.
- Quek is the person Eduardo asked on 2026-12-08 to make Bag art while
  Muse works on the script. Eduardo rejected basing the Bag on the title
  screen and rejected Emerald Azure as inspiration (same as the current
  Bag); he wants inspiration from a different hack ROM.

## 7. Confirm screen white circle — REMOVED (Journey design)

- v0.6 confirm showed Bulbasaur in a white circle centre with SIM/NAO.
  v1.2 removes the circle sprite entirely (Journey shows the Pokemon big
  in the scene, no circle) and waits for the Pokemon sprite at (120,64).
  `Task_DeclineStarter` retargets to `Task_ShowStarterList`; no branch
  destroys Pokemon + circle sprites. Circle resources stay in the file
  unused (harmless; same precedent as v0.6's unused `sTextColors`).
