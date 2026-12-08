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

- CACADA DE BUGS (2026-12-08): the caller guards above are NOT
  enough on their own. CreatePokemonFrontSprite itself (v1.2,
  src/starter_choose.c) truncates the u16 CreateMonPicSprite_Affine
  result to u8 and then writes gSprites[spriteId].oam.priority = 0
  UNCONDITIONALLY, before returning. On pic/alloc failure
  CreateMonPicSprite_Affine returns 0xFFFF, truncated to 0xFF, so
  that write lands at index 255 - 190 entries past the 65-entry
  gSprites array (gflib/sprite.c: MAX_SPRITES + 1) - before either
  caller guard runs. (Index 64 = MAX_SPRITES, the no-free-slot
  case, lands in the deliberate spare slot and is harmless, but
  returning 0xFF for both failures keeps one failure value for the
  callers.) This script therefore also guards INSIDE
  CreatePokemonFrontSprite: it keeps the full u16 result, returns
  0xFF on failure without touching gSprites, and only then sets
  priority.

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

HELPER_OLD = """static u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y)
{
    u8 spriteId;

    spriteId = CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);
    gSprites[spriteId].oam.priority = 0;
    return spriteId;
}"""

HELPER_NEW = """static u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y)
{
    u16 spriteId;

    // Generations (v1.4, fix-starter-blackscreen, cacada de bugs):
    // CreateMonPicSprite_Affine returns u16: 0xFFFF on pic/alloc
    // failure, MAX_SPRITES (64) when CreateSprite finds no free
    // slot. The old code truncated that to u8 and wrote
    // gSprites[spriteId].oam.priority = 0 before returning, so on
    // pic/alloc failure (0xFFFF -> 0xFF) it wrote at index 255,
    // 190 entries past the 65-entry gSprites array (MAX_SPRITES
    // + 1, gflib/sprite.c) - before either caller guard below
    // could run. (Index 64 lands in the deliberate spare slot and
    // is harmless, but returning 0xFF for both failures keeps one
    // failure value for the callers.) Keep the full u16 value,
    // return 0xFF on failure without touching gSprites, and only
    // then set the priority. Both callers already treat 0xFF as
    // "no sprite".
    spriteId = CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);
    if (spriteId == 0xFFFF || spriteId >= MAX_SPRITES)
        return 0xFF;
    gSprites[spriteId].oam.priority = 0;
    return (u8)spriteId;
}"""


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
        # The v1.4 fix is already in the file - but the version that
        # ran before the cacada de bugs guarded only the two callers,
        # not the helper. If the helper guard is still missing, apply
        # just that patch instead of skipping outright.
        if HELPER_OLD not in src:
            return "SKIPPED: marker already present, fix-starter-blackscreen already applied; no changes made."
        changes = [
            "CreatePokemonFrontSprite: failure guard INSIDE the helper "
            "(cacada de bugs): the old helper truncated the u16 "
            "CreateMonPicSprite_Affine result to u8 and wrote "
            "gSprites[spriteId].oam.priority before returning, so on "
            "failure it corrupted EWRAM before either caller guard "
            "could run. The caller guards from the earlier run stay."
        ]
        src = replace_exact(
            src, HELPER_OLD, HELPER_NEW, 1,
            "CreatePokemonFrontSprite failure guard (helper)",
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
        print(f"Applied starter-list black screen fix (Bug 4, helper guard) to {path}.")
        print(f"Report written to build/{REPORT_NAME}.")
        return report

    changes: list[str] = []

    # --- 0. CreatePokemonFrontSprite: guard INSIDE the helper. ----
    # The caller guards in steps 1-2 below cannot prevent the write
    # this helper does itself before returning (see HELPER_NEW).
    src = replace_exact(
        src, HELPER_OLD, HELPER_NEW, 1,
        "CreatePokemonFrontSprite failure guard (helper)",
    )
    changes.append(
        "CreatePokemonFrontSprite: failure check INSIDE the helper - "
        "the u16 CreateMonPicSprite_Affine result is checked before "
        "any gSprites write, returning 0xFF on failure (0xFFFF or "
        "MAX_SPRITES); the old code truncated to u8 and wrote "
        "gSprites[spriteId].oam.priority unconditionally, corrupting "
        "EWRAM before either caller guard could run."
    )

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
