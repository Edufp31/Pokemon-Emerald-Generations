# Key-item wheel v1.0 — ORAS-style SELECT wheel

Date: 2026-12-08. Phase 1, item 2 of the presentation review
(`presentation-review-2026-12-08.md`), after the v0.9 battle
backgrounds. Applied by `scripts/apply_edu_key_item_wheel.py` (runs
after the v0.9 battle-backgrounds step in the workflow).

## What it does

Up to **4 key items** can be registered to SELECT, one per D-Pad
direction (UP / RIGHT / DOWN / LEFT) — the ORAS key-item wheel,
ported to the vanilla bag.

- **Registering:** in the Bag, open a key item's context menu and
  choose REGISTRAR. If the item is already registered, the menu shows
  CANCELAR REGISTRO instead (deselect). If nothing is registered yet,
  the item goes to slot 1 (UP) with no prompt. If something is already
  registered, the description box asks: "Pressione uma direcao do
  {DPAD_NONE} para registrar neste espaco." — press a D-Pad direction
  to pick the slot (B cancels).
- **Bag list:** each registered item shows a small direction icon
  (arrow + SELECT button) next to it, instead of the vanilla single
  SELECT icon.
- **On the field, SELECT:**
  - 0 usable registered items → the vanilla message ("no item
    registered", `EventScript_SelectWithoutRegisteredItem`).
  - exactly 1 usable registered item → it is used directly, exactly
    like vanilla SELECT.
  - 2 or more → a chooser window opens (22x10 tiles, centred): four
    rows, one per D-Pad direction, each with its direction icon and
    the registered key item's name (or `---` for an empty/stale slot).
    D-Pad moves the cursor to that slot, A uses the item, B or SELECT
    cancels and returns control to the player.
- **Stale slots:** a registered key item that has left the Bag keeps
  its slot (it is not silently cleared, unlike vanilla, which cleared
  `registeredItem`). It is skipped when counting and shown as `---`
  in the wheel, and the cursor starts on the first usable slot. This
  matches the donor's documented behaviour
  (`test/overworld/lua/SelectWheelStaleSlot.lua` in PKMN-World).
- **Bike swap:** `SwapRegisteredBike` (Mach <-> Acro) now works on
  whichever slot holds the bike.

Out of scope, deliberately: the cheap summary slice and the SwSh
suite (Bag, Party, Summary, PC) — those are the next Phase 1/2 items,
one at a time, after v1.0. No Gen III mechanics change: the wheel is
pure UI over the existing registered-item field functions.

## How it was ported

Donor design: pokeemerald-expansion (RHH) key-item wheel config
(`I_KEY_ITEM_WHEEL` / `I_MAX_REGISTERED_ITEMS 4`, SaveBlock1
`registeredItemsExtra[]`), as shipped in PKMN-World
(evilchinesefood/PKMN-World, expansion 1.16.4 dev). Reference code:
`src/swsh_item_menu.c` (`Task_KeyItemWheel`,
`DpadInputToRegisteredItemIndex`, `Task_RegisterUsingDpad`,
`ItemMenu_Register`, `UseRegisteredKeyItemOnField`), `src/item.c`
(`GetRegisteredItem`, `SetRegisteredItem`, `RegisteredItemIndex`,
`CountRegisteredItems`, `SwapRegisteredBike`), `include/config/item.h`
and `include/global.h` (SaveBlock1).

Adaptations to Modern Emerald `ff218fcf...` (vanilla bag, not the SwSh
bag):

- **The wheel UI is vanilla windows, not sprites.** The donor draws
  the wheel with box sprites, affine animations, an HBlank palette
  trick for the 4th item and OBJWIN for dark caves. That machinery
  does not exist in the vanilla bag and would be the riskiest part of
  the port, so the wheel here is a centred standard window
  (`CreateWindowFromRect(3, 4, 22, 10)`, palette 15) with four text
  rows: direction icon (`{DPAD_UP}` etc., rendered by the vanilla
  keypad-icon font), item name, cursor `▶` (`gText_SelectorArrow2`).
  Same semantics (one item per D-Pad direction), no new sprite/VRAM
  machinery.
- **Direction icons in the bag list** come from the donor's SwSh bag
  (`graphics/bag/swsh/select_button_{up,right,down,left}.png`,
  PKMN-World): 24x16 bitmaps, installed as
  `graphics/bag/select_button_{up,right,down,left}.png` and converted
  to `.4bpp` at build time by the Makefile's `%.4bpp: %.png` rule,
  exactly like the vanilla `select_button.png`. They render correctly
  in the vanilla bag with no palette remapping: the bag window palette
  1 (`graphics/bag/menu_male.pal` entries 16-31, same in
  `menu_female.pal`) has the same colours at the indices the icons
  use — black 1, white 2, red 5, grey 6 (verified by reading the
  palettes and the icon pixels).
- **The vanilla single SELECT icon is removed**
  (`sRegisteredSelect_Gfx`): its only use site is replaced by the
  per-direction icons.
- **New strings are pt-BR without accents**, written directly by the
  script (it runs after the v0.8 translation step, so the translation
  TSV never sees them): `gText_PressAnyDpadKey` — "Pressione uma
  direcao do {DPAD_NONE}\npara registrar neste espaco." — and
  `gText_WheelDir{Up,Right,Down,Left}` — "{DPAD_UP}" etc. The
  `{DPAD_*}` tokens render in vanilla (charmap `F8 06`-`F8 0C`,
  keypad icons font; vanilla already uses `{DPAD_UPDOWN}` in
  `gText_PickOk`).

## Files changed

| File | Change |
|---|---|
| `include/global.h` | `MAX_REGISTERED_ITEMS 4` + `registeredItemsExtra[3]` in SaveBlock1; offset comments from `pcItems` down shifted +8; sizeof 0x3D88 → 0x3D90 |
| `include/item.h` | Declarations for the 4 helpers |
| `src/item.c` | `GetRegisteredItem`, `SetRegisteredItem`, `RegisteredItemIndex`, `CountRegisteredItems`; `SwapRegisteredBike` rewritten on top of them |
| `src/strings.c` / `include/strings.h` | `gText_PressAnyDpadKey` + 4 `gText_WheelDir*` (+ externs) |
| `src/item_menu.c` | Direction icon INCBINs; bag list prints the direction icon of the slot an item is registered in; context menu DESELECT uses `RegisteredItemIndex`; `ItemMenu_Register` gains the deselect / slot-0-no-prompt / D-Pad-prompt flow (`Task_RegisterUsingDpad`, `RefreshBagAfterRegister`); new `Task_KeyItemWheel` window chooser; `UseRegisteredKeyItemOnField` gains the count>1 wheel branch |
| `graphics/bag/select_button_{up,right,down,left}.png` | Donor direction icons (from `assets/edu_key_item_wheel/KeyItemWheel_DirectionIcons.zip`) |

Not touched: title, starter, main menu, translation, battle
backgrounds (their files are byte-identical after the v1.0 apply;
verified by diff against the v0.9 tree).

## Save layout — declared break (v1.0 bump)

SaveBlock1 gains `u16 registeredItemsExtra[3]` right after
`registeredItem` (slots 2-4). Everything from `pcItems` down shifts
by 8 bytes (6 data + 2 alignment padding): `pcItems` 0x498 → 0x4A0,
sizeof(SaveBlock1) 0x3D88 → 0x3D90. The struct still fits the save
sectors (the `STATIC_ASSERT` in `src/save.c` is a `<=` check).

**Test saves from v0.1-v0.9 will not load correctly** — the fields
after `registeredItem` will be read 8 bytes off. That is expected and
declared with this version bump; Eduardo should start a fresh save
for the v1.0 test (same as every version so far, which were tested
with fresh saves).

## Licence / credits

- The wheel design and the direction icons are from
  pokeemerald-expansion / PKMN-World. No standalone licence file was
  found in PKMN-World for the wheel component; PKMN-World's
  `CREDITS.md` asks to carry credits forward and to credit **RHH
  (Rom Hacking Hideout)** for the underlying engine
  (pokeemerald-expansion 1.16.4 dev). Credits are carried here and in
  the script docstring: wheel design — pokeemerald-expansion (RHH);
  direction icons + SwSh bag reference — PKMN-World.
- No other licence applies. The wheel is original UI code written for
  this project (vanilla-window rendering), following the donor's
  semantics.

## Verification (local, 2026-12-08)

Applied the v0.9 script then the v1.0 script to a copy of the
v0.7+translation tree (`translation-v08/build-test/upstream_v07_fullapply`):
both exit 0, scripts compose. Static checks on the patched tree:

- Brace/paren/bracket balance OK on all 6 patched files.
- SaveBlock1 offset comments: 92, strictly increasing, no duplicates;
  `registeredItem` 0x496, `registeredItemsExtra` starts 0x498,
  `pcItems` 0x4A0, sizeof 0x3D90.
- All new symbols defined and referenced (`Get/Set/RegisteredItemIndex/
  CountRegisteredItems`, `gText_PressAnyDpadKey`, 4 `gText_WheelDir*`,
  `Task_KeyItemWheel`, `sRegisteredDir_Gfx`,
  `DpadInputToRegisteredItemIndex`, `RefreshBagAfterRegister`,
  `Task_RegisterUsingDpad`); no references to removed symbols
  (`sRegisteredSelect_Gfx` is gone from `item_menu.c`; `item_menu.c`
  no longer touches `registeredItem` directly).
- API signatures verified against the pinned source:
  `AddTextPrinterParameterized(windowId, FONT_NORMAL, str, x, y,
  TEXT_SKIP_DRAW, NULL)` (same as `src/apprentice.c`),
  `CreateWindowFromRect(u8 x, u8 y, u8 width, u8 height)`,
  `SetStandardWindowBorderStyle(u8, bool8)`,
  `ClearToTransparentAndRemoveWindow` (declared in `script_menu.h`,
  now included), `ScriptUnfreezeObjectEvents` (declared in
  `event_object_lock.h`, now included), `SE_WIN_OPEN` exists.
- Wheel window fits the screen: (3,4) + 22x10 tiles = up to (25,14)
  on the 30x20 tile screen; rows at y 8/24/40/56 px fit the 80 px
  window height.
- Double `RemoveWindow` safety (register-prompt path): the prompt
  removes the context window, then `ItemMenu_Cancel` removes it
  again — safe, because `BagMenu_RemoveWindow` guards on
  `WINDOW_NONE` and sets it after removing (same pattern as the donor).
- Icon zip verified: 4 PNGs at top level, `testzip()` None, SHA-256
  `be3d54a896b3f4f86125c89e1adcd71bcccd1aff2539af2e2da9f4526fac2e3f`.

**Not verified locally:** the full ARM build (no `arm-none-eabi-gcc`
in this environment) and the mGBA visual test — CI is the build proof.
The script fails loudly (exit non-zero, no partial writes per file)
if any anchor is missing, so a base drift shows up in CI instead of
silently producing a wrong build.

## What to test in mGBA (fresh save)

1. Get 2+ key items (e.g. Mach Bike + Itemfinder, or via debug): Bag →
   key item → REGISTRAR. First item registers silently (slot UP).
   Second item: the description box asks for a direction — press
   RIGHT, it registers to slot 2. Bag list shows the UP icon on the
   first item and the RIGHT icon on the second.
2. On the field, press SELECT: the wheel window opens with 4 rows
   (UP: first item, RIGHT: second, DOWN/LEFT: `---`). D-Pad DOWN
   moves the cursor to the empty row (it must not select it — the
   cursor only moves to usable slots; pressing A on `---` must not
   happen because the cursor never lands there). A uses the item,
   B closes the wheel and returns control.
3. With exactly 1 registered item, SELECT uses it directly (no wheel).
4. With none registered, SELECT shows the vanilla "no item" message.
5. Register an item, then remove it from the Bag (toss/sell if
   possible, or use it up): SELECT must skip the stale slot (count
   drops), and the wheel must show `---` for it.
6. Mach Bike ↔ Acro Bike swap still works from any slot.
7. Old v0.9 save: expected to break (declared) — start fresh.
