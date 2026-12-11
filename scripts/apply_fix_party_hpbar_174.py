#!/usr/bin/env python3
r"""Party HP bar alignment (1.7.4) -- v2.

Why: on the SwSh party screen (Gen16 2x3 layout) the HP bar is the
only element that does not start at the text column. Nickname and
Level start at in-window x=40, but the bar starts at x=52 -- 12 px
to the right -- so the three rows read 40 / 52 / 40 and the bar looks
jogged, "not straight, not centered, not pretty" (Eduardo, testing
1.7.3 on mGBA, 2026-12-10 21:49 BRT; capture
``~/workspace/user/media_library/image/image-6901e142.png``).
Measured on the capture: every bar starts at a fixed X per column
(GBA 60.0 left, 171.8 right) -- the bar does NOT start where the name
ends, so this is not a name-width bug. Full diagnosis in
grafica-18/scratch-bugs-173/DIAGNOSTICO-HPBAR-PARTY-174.md.

What it does (2 edits, 1 file)
------------------------------
``src/party_menu.c``:

1. The HP Bar entry of ``sGen16PartyBoxInfoRects`` (drawn by
   ``DisplayPartyPokemonHPBar`` from ``dimensions[20]``=x,
   ``[21]``=y, ``[22]``=maxWidth):

       52, 12, 56, 0,  // HP Bar (x, y, maxWidth)
         ->  40, 17, 68, 0,  // HP Bar (x, y, maxWidth)

   * x 52 -> 40: aligns with Nickname (40) and Level (40).
   * width 56 -> 68: keeps the right edge at 108 (40+68), the same
     right edge as today (52+56) and the Gender icon's right edge
     (100+8); the slot window is 112 wide, 4 px spare.
   * y 12 -> 17: centers the 3 px bar in the free band between the
     nickname ink (FONT_SMALL y=2, ink rows 6..13) and the level ink
     (y=19, ink rows 23..30): free band rows 14..22, center 18; bar
     rows 17,18,19, center 18.

2. The bar TRACK repaint inside ``BlitBitmapToPartyWindow_Gen16``
   (the box redraw function, called with ``hideHP=FALSE`` every time
   a box's text is redrawn). It repaints the track at HARDCODED
   coordinates -- the same old position as the rect:

       Gen16_FillRectClipped(windowId, 0x02, 50, 11, 60, 5, ...)
       Gen16_FillRectClipped(windowId, 0x0D, 52, 12, 56, 1, ...)
       Gen16_FillRectClipped(windowId, 0x02, 52, 13, 56, 2, ...)
         ->  (38, 16, 72, 5) / (40, 17, 68, 1) / (40, 18, 68, 2)

   The halo follows the same pattern as before (bar_x-2, bar_y-1,
   width+4, 5). This edit is REQUIRED: v1 (rect only) would leave a
   ghost track at (52,12,56) -- a second dark bar above the real one
   -- repainted on every box redraw, because the blit runs before
   ``DisplayPartyPokemonHPBar`` draws the fill at the new position.
   (Caught by a repo-wide grep of the Gen16 fix script's own lines,
   2026-12-10 22:15 BRT, before any upload.)

Why y must move too: the status-condition icon is a 32x8 OAM sprite
centered at in-window (44,11); its ink (measured on
``graphics/interface/status_icons.png``) spans in-window x 34..53,
rows 7..15. At y=12 the bar would run 13 px under the "PSN" label on
statused mons; at y=17 it clears the status ink by 2 px. The halo
(38,16,72,5) also clears it (top 16 > 15) and the level ink (bottom
20 < 23). The bar also clears the shiny star (rows 2..10), the
gender icon (rows 2..10), the held-item sprite (ends at screen x=42;
the bar starts at 48) and the mon icon (ends at screen x=40). The
description text (``descText`` 40,12, 68,16) is only drawn with
``hideHP=TRUE`` (the blit wipes the bar area first), so it never
coexists with the bar, and the bar is drawn last in
``DisplayPartyPokemonData``. Only the Gen16 2x3 rects change; the
vanilla/DOUBLE/MULTI/SHOWCASE rects are untouched, and all 6 slots
share the one rects struct, so every bar lands in the same fixed
column per side (screen x=48 left, x=160 right).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Gen16 party layout must already be applied (marker
    ``GEN16_PARTY_DEFECTS_16_V1`` and the ``sGen16PartyBoxInfoRects``
    block with the old bar line in ``src/party_menu.c``). This script
    is a follow-up to the 1.6.5 party defects fix; on a tree without
    it the script exits 1.
  * The neighboring rects must be the expected Gen16 values
    (Nickname 40,2,56,8; Level 40,19,32,8; Gender 100,2,8,8) --
    the alignment claim depends on them.
  * The old bar line and each old blit line must occur exactly once.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_party_hpbar_174.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  A tree already patched by v1 (rect only) is upgraded in place:
  the blit edit is applied and the run reports APPLIED (upgrade).
  Workflow position: anywhere after the 1.6.5 party defects fix
  (the Gen16 rects step); it only touches the HP Bar line and the
  three blit track lines.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_PARTY_HPBAR_174"
MARKER_GEN16 = "GEN16_PARTY_DEFECTS_16_V1"

TARGET = "src/party_menu.c"

OLD_BAR_LINE = "        52, 12, 56, 0,  // HP Bar (x, y, maxWidth)\n"

NEW_BAR_LINE = (
    "        // [EDU_PARTY_HPBAR_174] Barra alinhada a coluna de texto\n"
    "        // (1.7.4): x 52->40 (igual a apelido/nivel), largura\n"
    "        // 56->68 (borda direita continua em 108), y 12->17\n"
    "        // (centro da faixa livre entre apelido e nivel; 2 px\n"
    "        // abaixo da tinta do icone de status).\n"
    "        40, 17, 68, 0,  // HP Bar (x, y, maxWidth)\n"
)

# Bar track repaint inside BlitBitmapToPartyWindow_Gen16 (hideHP==FALSE).
OLD_BLIT_HALO = ("        Gen16_FillRectClipped(windowId, 0x02, 50, 11, 60, 5,"
                 " cx, cy, cw, ch);\n")
OLD_BLIT_TOP = ("        Gen16_FillRectClipped(windowId, 0x0D, 52, 12, 56, 1,"
                " cx, cy, cw, ch);\n")
OLD_BLIT_BOT = ("        Gen16_FillRectClipped(windowId, 0x02, 52, 13, 56, 2,"
                " cx, cy, cw, ch);\n")

NEW_BLIT_HALO = ("        Gen16_FillRectClipped(windowId, 0x02, 38, 16, 72, 5,"
                 " cx, cy, cw, ch);\n")
NEW_BLIT_TOP = ("        Gen16_FillRectClipped(windowId, 0x0D, 40, 17, 68, 1,"
                " cx, cy, cw, ch);\n")
NEW_BLIT_BOT = ("        Gen16_FillRectClipped(windowId, 0x02, 40, 18, 68, 2,"
                " cx, cy, cw, ch);\n")

NEW_BLIT_BLOCK = (
    "        // (1.7.4) Trilha da barra reposicionada junto com a\n"
    "        // barra (40,17,68): o blit redesenha o fundo da trilha\n"
    "        // a cada redesenho da caixa; sem isto a trilha velha\n"
    "        // (52,12,56) reapareceria como barra fantasma.\n"
    + NEW_BLIT_HALO + NEW_BLIT_TOP + NEW_BLIT_BOT
)

# Neighboring rects the alignment depends on (Gen16 2x3 layout).
NEIGHBORS = {
    "Nickname": (40, 2, 56, 8),
    "Level": (40, 19, 32, 8),
    "Gender": (100, 2, 8, 8),
    "Current HP": (68, 19, 24, 8),
    "Max HP": (82, 19, 24, 8),
}

OLD_BAR = {"x": 52, "y": 12, "width": 56}
NEW_BAR = {"x": 40, "y": 17, "width": 68}
OLD_BLIT = [(50, 11, 60, 5), (52, 12, 56, 1), (52, 13, 56, 2)]
NEW_BLIT = [(38, 16, 72, 5), (40, 17, 68, 1), (40, 18, 68, 2)]

RECT_RE = re.compile(
    r"^\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*//\s*(.+?)\s*$",
    re.MULTILINE,
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def rects(content: str) -> dict[str, tuple[int, int, int, int]]:
    """Parse the `// Name` rect lines of the Gen16 block."""
    found: dict[str, tuple[int, int, int, int]] = {}
    for m in RECT_RE.finditer(content):
        name = m.group(5).strip()
        if name.startswith("HP Bar"):
            name = "HP Bar"
        found[name] = (
            int(m.group(1)),
            int(m.group(2)),
            int(m.group(3)),
            int(m.group(4)),
        )
    return found


def bar_values(content: str) -> tuple[int, int, int]:
    m = re.search(
        r"^\s*(\d+),\s*(\d+),\s*(\d+),\s*0,\s*// HP Bar",
        content,
        re.MULTILINE,
    )
    if not m:
        raise SystemExit("HP Bar rect line not found in " + TARGET)
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def blit_state(content: str) -> str:
    """'old' if all 3 old blit lines present and no new ones,
    'new' if all 3 new ones present and no old ones, else 'mixed'."""
    n_old = sum(content.count(l) for l in
                (OLD_BLIT_HALO, OLD_BLIT_TOP, OLD_BLIT_BOT))
    n_new = sum(content.count(l) for l in
                (NEW_BLIT_HALO, NEW_BLIT_TOP, NEW_BLIT_BOT))
    if n_old == 3 and n_new == 0:
        return "old"
    if n_new == 3 and n_old == 0:
        return "new"
    return "mixed"


def check_blit_anchors(content: str) -> None:
    for label, line in (("halo", OLD_BLIT_HALO), ("top", OLD_BLIT_TOP),
                        ("bottom", OLD_BLIT_BOT)):
        n = content.count(line)
        if n != 1:
            raise SystemExit(
                "Patch safety check failed: expected the old blit "
                f"{label} line exactly once, found {n} -- the tree "
                "is not in the expected post-Gen16-fix state"
            )
    print("[OK] Old blit track lines (50,11,60,5 / 52,12,56,1 / "
          "52,13,56,2) found exactly once each")


def apply_blit(content: str) -> str:
    patched = content.replace(OLD_BLIT_HALO, NEW_BLIT_BLOCK, 1)
    patched = patched.replace(OLD_BLIT_TOP, "", 1)
    patched = patched.replace(OLD_BLIT_BOT, "", 1)
    return patched


def check_postconditions(content: str) -> None:
    x, y, w = bar_values(content)
    if (x, y, w) != (NEW_BAR["x"], NEW_BAR["y"], NEW_BAR["width"]):
        raise SystemExit(
            f"Post-condition failed: HP Bar is {(x, y, w)}, expected "
            f"{(NEW_BAR['x'], NEW_BAR['y'], NEW_BAR['width'])}"
        )
    if blit_state(content) != "new":
        raise SystemExit(
            "Post-condition failed: blit track lines are not all at "
            "the new position (38,16,72,5 / 40,17,68,1 / 40,18,68,2)"
        )
    if content.count(MARKER) != 1:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly once, found "
            f"{content.count(MARKER)}"
        )
    after = rects(content)
    for name, want in NEIGHBORS.items():
        if after.get(name) != want:
            raise SystemExit(
                f"Post-condition failed: {name} rect moved to "
                f"{after.get(name)} -- only the HP Bar line and the "
                "blit track lines may change"
            )
    print("[OK] HP Bar is 40/17/68 and blit track is 40/17/68 after "
          "patch; neighbors unchanged")


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- already applied / v1 partial state -----------------------------
    if MARKER in content:
        x, y, w = bar_values(content)
        blit = blit_state(content)
        if (x, y, w) == (NEW_BAR["x"], NEW_BAR["y"], NEW_BAR["width"]):
            if blit == "new":
                print(
                    "SKIP: party HP bar already aligned "
                    "(EDU_PARTY_HPBAR_174 present, bar 40/17/68, "
                    "blit track 40/17/68)"
                )
                return "SKIPPED"
            if blit == "old":
                # v1 -> v2 upgrade: rect is new, blit track is old.
                check_blit_anchors(content)
                patched = apply_blit(content)
                check_postconditions(patched)
                if dry_run:
                    print("DRY-RUN OK: v1->v2 upgrade, 3/3 blit anchors "
                          "match exactly once; nothing was written")
                    return "DRY-RUN OK"
                write_text(root, TARGET, patched)
                print("Applied party HP bar alignment upgrade (1.7.4 "
                      "v1->v2): blit track 52/12/56 -> 40/17/68")
                return "APPLIED (upgrade v1->v2)"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but HP Bar is {(x, y, w)}, blit is "
            f"{blit} -- restore the tree and re-apply from a clean state"
        )

    # --- chain order: Gen16 party rects must be applied ----------------
    if MARKER_GEN16 not in content:
        raise SystemExit(
            "Chain order check failed: the Gen16 party layout is not "
            "applied -- marker "
            f"{MARKER_GEN16} not found in {TARGET}. Apply "
            "apply_edu_fix_party_v16.py first; this script is a "
            "follow-up to it"
        )
    if "sGen16PartyBoxInfoRects" not in content:
        raise SystemExit(
            "Chain order check failed: sGen16PartyBoxInfoRects not "
            f"found in {TARGET}"
        )

    # --- neighbors must be the expected Gen16 values -------------------
    found = rects(content)
    for name, want in NEIGHBORS.items():
        got = found.get(name)
        if got != want:
            raise SystemExit(
                "Precondition failed: "
                f"{name} rect is {got}, expected {want} -- the tree "
                "is not in the expected post-Gen16-fix state"
            )
    print("[OK] Neighbor rects match the Gen16 2x3 layout")

    # --- anchors: exactly once ------------------------------------------
    n = content.count(OLD_BAR_LINE)
    if n != 1:
        raise SystemExit(
            "Patch safety check failed: expected the old HP Bar line "
            f"exactly once, found {n} -- the tree is not in the "
            "expected post-Gen16-fix state"
        )
    print("[OK] Old HP Bar line (52, 12, 56) found exactly once")
    check_blit_anchors(content)

    patched = content.replace(OLD_BAR_LINE, NEW_BAR_LINE, 1)
    patched = apply_blit(patched)

    # --- post-conditions -------------------------------------------------
    check_postconditions(patched)

    if dry_run:
        print("DRY-RUN OK: 4/4 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied party HP bar alignment (1.7.4): 1 file, 1 rect "
          "(52/12/56 -> 40/17/68) + blit track (52/12/56 -> 40/17/68)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Align the party HP bar with the text column "
                    "(1.7.4; runs after the Gen16 party defects fix).")
    parser.add_argument("--repo", default=".",
                        help="path to the upstream tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors only, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
