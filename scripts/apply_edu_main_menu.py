#!/usr/bin/env python3
"""Apply the EDUFP post-title main menu to the pinned Modern Emerald source.

Scope of v0.7 (deliberately small, functional + pt-BR only):

* The menu has exactly 3 items with a valid save (CONTINUAR / NOVO JOGO /
  OPCOES) and 2 without a save (NOVO JOGO / OPCOES).  Mystery Gift /
  Mystery Events never appear, are never drawn and are never selectable.
* Menu and save-info strings are pt-BR without accents, from the approved
  translation table (translation-menu-iniciais.md).  Move names are
  untouched; species names are untouched.
* The starter line is OMITTED in v0.7.  Audit (PREPARE_V07.md §1):
  VAR_STARTER_MON is documented 0=Treecko, 1=Torchic, 2=Mudkip, every
  script switch only handles 0/1/2, and the v0.6 9-starter flow stores the
  absolute index 0-8 in it through the unchanged vanilla handoff, so the
  value is out of contract and an old save would be mislabelled (0 meant
  Treecko, the v0.6 table maps 0 to Bulbasaur).  There is also no free row
  in the CONTINUE window (rows y17/y33 already full).  The reliable fix
  (store index+1 in the unused saved VAR_GIFT_UNUSED_1, 0x40DE, at
  battle_setup.c:909, plus a guarded menu read) is documented for a later
  version, not implemented here.
* NO background / logo change in v0.7.  The v0.5 title background has 541
  8bpp tiles; the menu layout proposed in the handoff needs <=512, and
  flip deduplication saves zero tiles (540 of 541 tiles are used once and
  are asymmetric under every flip).  Copying it would overrun charblock 2
  by 29 tiles (0x740) straight into the BG0 window/font tiles, and the
  vanilla menu also loads BG palette 0 and the frame palette 2, which the
  art uses.  The safe visual (flatten rows 17-18 to the flat bar colour
  -> 481 tiles, remap 7 colours out of palette indices 240-255, drop the
  palette-0 load, merge frame+text palettes into palette 15) needs the
  pack regenerated and re-verified, and changes the art Eduardo approved
  -- that is a v0.8 decision, not smuggled into v0.7.  The vanilla menu
  background and windows are therefore kept as-is.

How the Mystery removal works (upstream src/main_menu.c):
``Task_MainMenuCheckSaveFile`` sets ``tMenuType`` from ``gSaveFileStatus``
and ``tItemCount = tMenuType + 2``.  The only way to reach the Mystery
types is the single ``tMenuType++`` in the SAVE_STATUS_OK branch and the
single one in the SAVE_STATUS_ERROR branch, both guarded by
``IsMysteryGiftEnabled()``.  Deleting both increments forces the type to
HAS_NO_SAVED_GAME (0, 2 items) or HAS_SAVED_GAME (1, 3 items) only, which
makes every Mystery display case, input case and highlight case
unreachable dead code -- no further edit is needed for behaviour, and the
enum values are left in place.  Returning from the OPTIONS menu already
highlights OPCOES correctly for those two types
(``sCurrItemAndOptionMenuCheck = tMenuType + 1``), so that arm is kept
unchanged and only asserted here.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    (ROOT / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def assert_contains(content: str, needle: str, label: str) -> None:
    if needle not in content:
        raise SystemExit(f"Patch safety check failed for {label}: anchor not found: {needle!r}")


def patch_main_menu() -> None:
    path = "src/main_menu.c"
    src = read_text(path)

    # A1: SAVE_STATUS_OK branch -- the only increment that can reach
    # HAS_MYSTERY_GIFT (1 -> 2).  HAS_MYSTERY_EVENTS (3) is already
    # unreachable: nothing ever sets the type to 3 and the increment is
    # a single ++.
    src = replace_exact(
        src,
        """                if (IsMysteryGiftEnabled())
                    tMenuType++;
""",
        """                // Generations: no Mystery Gift in the main menu.
""",
        1,
        "remove Mystery Gift increment (SAVE_STATUS_OK)",
    )

    # A2: SAVE_STATUS_ERROR branch -- same increment, == TRUE spelling.
    src = replace_exact(
        src,
        """                if (IsMysteryGiftEnabled() == TRUE)
                    tMenuType++;
""",
        """                // Generations: no Mystery Gift in the main menu.
""",
        1,
        "remove Mystery Gift increment (SAVE_STATUS_ERROR)",
    )

    # Verify-only anchors: with the type forced to 0/1, the item count is
    # exactly 2 (no save) / 3 (save), and returning from OPTIONS still
    # highlights OPCOES (index tMenuType + 1).
    assert_contains(src, "tItemCount = tMenuType + 2;", "item count from menu type")
    assert_contains(
        src,
        "sCurrItemAndOptionMenuCheck = tMenuType + 1;",
        "return from OPTIONS highlights OPCOES",
    )

    write_text(path, src)
    print("Main menu pass: Mystery Gift/Events can no longer be reached; menu is 3 items with save, 2 without.")


def patch_strings() -> None:
    path = "src/strings.c"
    src = read_text(path)

    # pt-BR without accents, from the approved menu/starter table.
    # All targets are plain unaccented ASCII, so no GBA charmap work.
    # The Mystery strings (gText_MainMenuMysteryGift*) are left in English
    # and untranslated on purpose: they are only referenced from the
    # now-unreachable display cases.
    replacements = [
        ('const u8 gText_MainMenuNewGame[] = _("NEW GAME");',
         'const u8 gText_MainMenuNewGame[] = _("NOVO JOGO");',
         "menu NEW GAME -> NOVO JOGO"),
        ('const u8 gText_MainMenuContinue[] = _("CONTINUE");',
         'const u8 gText_MainMenuContinue[] = _("CONTINUAR");',
         "menu CONTINUE -> CONTINUAR"),
        ('const u8 gText_MainMenuOption[] = _("OPTION");',
         'const u8 gText_MainMenuOption[] = _("OPCOES");',
         "menu OPTION -> OPCOES"),
        ('const u8 gText_ContinueMenuPlayer[] = _("PLAYER");',
         'const u8 gText_ContinueMenuPlayer[] = _("JOGADOR");',
         "save info PLAYER -> JOGADOR"),
        ('const u8 gText_ContinueMenuTime[] = _("TIME");',
         'const u8 gText_ContinueMenuTime[] = _("TEMPO");',
         "save info TIME -> TEMPO"),
        ('const u8 gText_ContinueMenuPokedex[] = _("POKéDEX");',
         'const u8 gText_ContinueMenuPokedex[] = _("POKEDEX");',
         "save info POKEDEX -> POKEDEX (drops the accented e)"),
        ('const u8 gText_ContinueMenuBadges[] = _("BADGES");',
         'const u8 gText_ContinueMenuBadges[] = _("INSIGNIAS");',
         "save info BADGES -> INSIGNIAS"),
    ]
    for old, new, label in replacements:
        src = replace_exact(src, old, new, 1, label)

    write_text(path, src)
    print("Strings pass: 7 main-menu / save-info strings translated to pt-BR without accents.")


def main() -> None:
    patch_main_menu()
    patch_strings()


if __name__ == "__main__":
    main()
