#!/usr/bin/env python3
"""Fix the v1.2 starter-list black screen (Bug 4).

Applies on top of the v1.2 starter script
(main-menu-visual/scripts/apply_edu_starter_v12.py, on top of the v0.6
starter flow). Anchors on the v1.2-modified code, not vanilla.

What was established (see the investigation note in
v14-fixes/docs/INVESTIGATION.md for the full evidence):

- The starter state machine was traced end to end against the pinned
  upstream (ff218fcf18679e87e61a2b2523c83aa9e3f0df69):
  Task_ShowRegionList -> Task_HandleRegionInput (A) ->
  Task_ShowStarterList -> DrawStarterList / CreatePreviewSprite /
  ShowBirchNameplate / ShowStarterQuestion. No step hides BG0/BG1,
  no window creation fails on the normal path, and every window's
  tile data reaches VRAM (speed-0 text prints render synchronously
  and flush, gflib/text.c AddTextPrinter; the preview also has the
  explicit v1.2 CopyWindowToVram). The render chain itself is sound.
- BUT the bottom message on the black screen is "Escolha um POKEMON
  ou CANCELE." - the translation of gText_ChoosePokemonCancel
  (src/strings.c), which is only ever printed by the PARTY menu
  (src/party_menu.c DisplayPartyMenuStdMessage, via
  PARTY_MSG_CHOOSE_MON_OR_CANCEL, when the party has no usable
  Pokemon). No v1.2 starter code prints that string or opens the
  party menu. So the screen Eduardo saw is not the starter list
  screen at all, and no root cause for it can be established from
  the v1.2 starter code alone. A runtime repro (mGBA) and a check
  of the repo's src/starter_choose.c at commit 1573995 are still
  needed to close Bug 4 - do not treat this script as that proof.
- One REAL defect WAS found on the exact region -> starter
  transition path, in the v1.2-modified CreatePreviewSprite: v1.2
  writes gSprites[spriteId] (affineMode, affineAnims) BEFORE the
  failure check, and the check only catches 0xFF. Failure values
  from CreatePokemonFrontSprite are 0xFF (pic/alloc failure:
  CreateMonPicSprite_Affine returns 0xFFFF, truncated to u8) and
  MAX_SPRITES (64, no free sprite slot: CreateSprite returns
  MAX_SPRITES). On failure, v1.2 writes past the 64-entry gSprites
  array into unrelated EWRAM (task/callback state) - a black screen
  or a wrong screen on exactly this transition. The same unguarded
  pattern exists in the confirm-sprite creation in
  Task_HandleStarterInput. This script fixes both, and makes the
  starter list's VRAM flush explicit (mirroring the v1.2 preview
  fix) so the list no longer depends only on the text printer's
  flush.

Files patched: src/starter_choose.c only. No accents in added
strings. Idempotent: a marker comment is left in the file and a
second run skips without duplicating anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.4, fix-starter-blackscreen): preview/confirm sprite failure guards + explicit starter-list VRAM flush."
REPORT_NAME = "edu_fix_starter_blackscreen_report.txt"


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - starter-list black screen fix (Bug 4, v1.4)",
        "Script: v14-fixes/scripts/apply_edu_fix_starter_blackscreen.py",
        "File patched: src/starter_choose.c",
        "",
        "CAVEAT - read this first:",
        "The bottom message on the black screen ('Escolha um POKEMON ou",
        "CANCELE.') is gText_ChoosePokemonCancel, which only the PARTY menu",
        "prints (src/party_menu.c DisplayPartyMenuStdMessage). No v1.2",
        "starter code prints that string or opens the party menu, and the",
        "starter state machine's render chain is sound on the normal path.",
        "So the full root cause of the black screen CANNOT be established",
        "from the v1.2 starter code alone. This script fixes the real",
        "defects found on the region -> starter transition path (below),",
        "but Bug 4 is only closed by an mGBA repro of the v1.2 BPS plus a",
        "check of the repo's src/starter_choose.c at commit 1573995.",
        "",
        "Defects fixed:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Verify in mGBA: region list -> A -> starter list renders",
            "(names, preview sprite, nameplate, question); DPAD changes",
            "the preview without garbage; A -> confirm; B returns clean.",
            "If the black screen still reproduces, it is not this code:",
            "capture the exact screen and check the repo at 1573995.",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_starter_blackscreen(root: Path, dry_run: bool) -> str:
    path = "src/starter_choose.c"
    src = read_text(root, path)

    if MARKER in src:
        return "SKIPPED: marker already present, fix-starter-blackscreen already applied; no changes made."

    changes: list[str] = []

    # --- Marker, before the CreatePreviewSprite definition. ---------
    src = replace_exact(
        src,
        """static void CreatePreviewSprite(u8 taskId)
{""",
        """// Generations (v1.4, fix-starter-blackscreen): preview/confirm sprite failure guards + explicit starter-list VRAM flush.
// See the script header: v1.2 wrote gSprites[spriteId] before
// checking for sprite-creation failure, and only checked == 0xFF,
// so a failed preview sprite wrote past the 64-entry gSprites array
// into unrelated EWRAM on the region -> starter transition.
static void CreatePreviewSprite(u8 taskId)
{""",
        1,
        "blackscreen marker before CreatePreviewSprite",
    )

    # --- 1. CreatePreviewSprite: check for failure BEFORE touching
    # gSprites, and catch both failure values (0xFF and
    # MAX_SPRITES). --------------------------------------------------
    src = replace_exact(
        src,
        """    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 40);
    // Static preview: CreateMonPicSprite_Affine gives the sprite the
    // battle opponent scale-in animation, which replayed on every
    // DPAD change. Turn affine off (Journey's preview is static).
    gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_OFF;
    gSprites[spriteId].affineAnims = gDummySpriteAffineAnimTable;
    if (spriteId == 0xFF)
        return;""",
        """    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 40);
    // Generations (v1.4): check for failure BEFORE touching gSprites.
    // CreateMonPicSprite_Affine returns 0xFFFF on pic/alloc failure
    // (truncated to 0xFF by the u8 return) and CreateSprite returns
    // MAX_SPRITES (64) when no sprite slot is free; v1.2 wrote
    // gSprites[spriteId] first and only then checked == 0xFF, so on
    // failure it wrote past the 64-entry gSprites array into
    // unrelated EWRAM (task/callback state) - a black screen or a
    // wrong screen on the region -> starter transition, which is
    // exactly where this runs. No preview sprite is better than a
    // corrupted one: the list still renders without it.
    if (spriteId == 0xFF || spriteId >= MAX_SPRITES)
        return;
    // Static preview: CreateMonPicSprite_Affine gives the sprite the
    // battle opponent scale-in animation, which replayed on every
    // DPAD change. Turn affine off (Journey's preview is static).
    gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_OFF;
    gSprites[spriteId].affineAnims = gDummySpriteAffineAnimTable;""",
        1,
        "preview sprite failure guard before gSprites writes",
    )
    changes.append(
        "CreatePreviewSprite: failure check moved before any gSprites write, "
        "and catches both 0xFF and MAX_SPRITES (no free sprite slot)."
    )

    # --- 2. Confirm sprite in Task_HandleStarterInput: same guard.
    # On failure there is no sprite to wait for, so go back to the
    # starter list (it redraws) instead of waiting on a bad id in
    # Task_WaitForStarterSprite. --------------------------------------
    src = replace_exact(
        src,
        """        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;""",
        """        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);
        // Generations (v1.4): same failure guard as the preview sprite
        // (see CreatePreviewSprite): never index gSprites with a failed
        // id, and never wait on a sprite that was not created - go back
        // to the list, which redraws.
        if (spriteId == 0xFF || spriteId >= MAX_SPRITES)
        {
            gTasks[taskId].func = Task_ShowStarterList;
            return;
        }
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;""",
        1,
        "confirm sprite failure guard",
    )
    changes.append(
        "Task_HandleStarterInput (A): confirm sprite guarded the same way; "
        "on failure returns to the starter list instead of waiting on a bad sprite id."
    )

    # --- 3. DrawStarterList: explicit VRAM flush for the starter
    # list, mirroring the v1.2 preview fix, so the list no longer
    # depends only on the text printer's sync flush. ------------------
    src = replace_exact(
        src,
        """    PutWindowTilemap(sStarterListWindowId);
    PutWindowTilemap(sPreviewWindowId);
    CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX);
    ScheduleBgCopyTilemapToVram(0);""",
        """    PutWindowTilemap(sStarterListWindowId);
    PutWindowTilemap(sPreviewWindowId);
    // Generations (v1.4): flush the starter list tiles explicitly,
    // mirroring the v1.2 preview fix, so the list no longer depends
    // only on the text printer's sync flush to reach VRAM.
    CopyWindowToVram(sStarterListWindowId, COPYWIN_GFX);
    CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX);
    ScheduleBgCopyTilemapToVram(0);""",
        1,
        "explicit starter-list VRAM flush",
    )
    changes.append(
        "DrawStarterList: explicit CopyWindowToVram(sStarterListWindowId, COPYWIN_GFX) "
        "alongside the preview flush."
    )

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied starter-list black screen fix (Bug 4) to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix v1.2 starter-list black screen (Bug 4).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_starter_blackscreen(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - starter-list black screen fix (Bug 4, v1.4)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations starter-list black screen fix (Bug 4) successfully.")


if __name__ == "__main__":
    main()
