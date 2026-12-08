#!/usr/bin/env python3
"""Remove the EDUFP wordmark from the main menu (Pokemon Emerald: Generations v1.4).

Bug: on the v1.2 main menu (Hoenn scenery + NOVO JOGO / OPCOES boxes),
the letters "EDUFP" are still visible at the top of the screen, cut
off. They must NOT show on the main menu.

Root cause: NOT the title screen. The title-screen falling letters
(scripts/apply_edu_title.py, CreateEdufpTitleLetters in
src/title_screen.c) cannot survive into the menu: CB2_InitMainMenu ->
InitMainMenu does DmaFill OAM + ResetSpriteData + FreeAllSpritePalettes
(src/main_menu.c, InitMainMenu), which destroys every title sprite.
The visible EDUFP is the v1.2 menu's OWN wordmark, added by
scripts/apply_edu_main_menu.py (patch_menu_visual): two 64x32 OBJ
sprites (x=56 and x=120, y=0, TAG_EDU_MENU_LOGO) created by
CreateEduMenuLogo(), called from Task_DisplayMainMenu, the single
display task reached from BOTH menu entries (CB2_InitMainMenu from the
title, and CB2_ReinitMainMenu when returning from OPCOES).

Fix: remove the wordmark completely, on every entry path:
- the CreateEduMenuLogo() call in Task_DisplayMainMenu (replaced by a
  marker comment, which is also the idempotency guard),
- the Create/DestroyEduMenuLogo functions, their sprite data, the
  TAG_EDU_MENU_LOGO enum and statics,
- the two forward declarations and the two INCBIN logo lines,
- the DestroyEduMenuLogo() calls on the A-pressed and B-pressed exits.

Kept on purpose: the BG2 Hoenn scenery (sEduMenuBg* INCBIN lines),
HideBg(2) on both exits (the Birch speech overwrites charblock 0, so
a still-shown BG2 would display stale scenery as garbage), and both
frame-recolor helpers (RecolorMainMenuFrameToEmerald,
RecolorBirchSpeechFrameToBlueGray). The build uses -Werror, so no dead
logo code is left behind: every reference to the removed symbols goes
with it.

On a pristine tree (no v1.2 logo code present) the script reports
"logo code not present" and changes nothing; on a v1.2 tree it removes
the logo; a second run skips via the marker comment.

Compatibility fix (build #69, commit b24af36): scripts/apply_edu_main_menu.py
now inserts the visual prototypes at the top of src/main_menu.c as a
4-line block without HighlightSelectedMainMenuItem, while this script
previously expected a single contiguous 5-line block starting with
Highlight. The DECLS step below now accepts BOTH layouts (5-line old
layout and 4-line top layout from b24af36) and skips cleanly when the
Create/Destroy declarations are already gone. That is the only change
in behaviour versus the repo version (SHA 21a1974d); every other anchor
(INCBIN, CALLSITE, APRESSED, BPRESSED, LOGO_BLOCK) is unchanged, because
b24af36 did not move those blocks.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

MARKER = "// EDUFIX_MENU_LOGO_REMOVED"

# --- Exact v1.2 anchors (verbatim from apply_edu_main_menu.py). ----
# Filled in by the extraction step; each OLD text is exactly what the
# v1.2 script inserted, each NEW text is what remains after removal.
INCBIN_OLD = 'static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");\nstatic const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");\nstatic const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");\nstatic const u32 sEduMenuLogoGfx[] = INCBIN_U32("graphics/interface/edu_menu_logo.4bpp.lz");\nstatic const u16 sEduMenuLogoPal[] = INCBIN_U16("graphics/interface/edu_menu_logo.gbapal");'
INCBIN_NEW = 'static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");\nstatic const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");\nstatic const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");'
DECLS_OLD = 'static void HighlightSelectedMainMenuItem(u8, u8);\nstatic void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);\nstatic void CreateEduMenuLogo(void);\nstatic void DestroyEduMenuLogo(void);'
DECLS_NEW = 'static void HighlightSelectedMainMenuItem(u8, u8);\nstatic void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);'
# Layout B (b24af36): apply_edu_main_menu.py inserts visual_prototypes at
# the top of src/main_menu.c as 4 lines, without the Highlight line.
# The Highlight declaration lives elsewhere in the file in that layout,
# so only the two Recolor prototypes must be kept here.
DECLS_OLD_TOP = 'static void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);\nstatic void CreateEduMenuLogo(void);\nstatic void DestroyEduMenuLogo(void);'
DECLS_NEW_TOP = 'static void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);'
CALLSITE_OLD = '        CopyWindowToVram(8, COPYWIN_GFX);\n\n        // Generations: EDUFP wordmark at the top of the menu.\n        CreateEduMenuLogo();\n\n        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;'
CALLSITE_NEW = '        CopyWindowToVram(8, COPYWIN_GFX);\n\n        // EDUFP menu logo removed (v1.4 fix): the EDUFP wordmark\n        // sprites sat at the top of the menu, cut off, and must not\n        // show on the main menu. See apply_edu_fix_menu_logo.py.\n        // EDUFIX_MENU_LOGO_REMOVED\n\n        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;'
APRESSED_OLD = '        ClearStdWindowAndFrame(8, TRUE);\n        DestroyEduMenuLogo();\n        HideBg(2);'
APRESSED_NEW = '        ClearStdWindowAndFrame(8, TRUE);\n        HideBg(2);'
BPRESSED_OLD = '        sCurrItemAndOptionMenuCheck = 0;\n        DestroyEduMenuLogo();\n        HideBg(2);\n        FreeAllWindowBuffers();'
BPRESSED_NEW = '        sCurrItemAndOptionMenuCheck = 0;\n        HideBg(2);\n        FreeAllWindowBuffers();'
LOGO_BLOCK_OLD = 'enum\n{\n    TAG_EDU_MENU_LOGO = 0xE001,\n};\n\nstatic u8 sEduMenuLogoSpriteId1;\nstatic u8 sEduMenuLogoSpriteId2;\nstatic bool8 sEduMenuLogoCreated;\n\nstatic const struct OamData sEduMenuLogoOamData =\n{\n    .y = DISPLAY_HEIGHT,\n    .affineMode = ST_OAM_AFFINE_OFF,\n    .objMode = ST_OAM_OBJ_NORMAL,\n    .mosaic = FALSE,\n    .bpp = ST_OAM_4BPP,\n    .shape = SPRITE_SHAPE(64x32),\n    .x = 0,\n    .matrixNum = 0,\n    .size = SPRITE_SIZE(64x32),\n    .tileNum = 0,\n    .priority = 1,\n    .paletteNum = 0,\n    .affineParam = 0,\n};\n\nstatic const struct SpriteTemplate sEduMenuLogoSpriteTemplate =\n{\n    .tileTag = TAG_EDU_MENU_LOGO,\n    .paletteTag = TAG_EDU_MENU_LOGO,\n    .oam = &sEduMenuLogoOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCB_Null,\n};\n\nstatic const struct CompressedSpriteSheet sSpriteSheet_EduMenuLogo[] =\n{\n    {\n        .data = sEduMenuLogoGfx,\n        .size = 0x800,\n        .tag = TAG_EDU_MENU_LOGO\n    },\n    {},\n};\n\nstatic const struct SpritePalette sSpritePalette_EduMenuLogo[] =\n{\n    {\n        .data = sEduMenuLogoPal,\n        .tag = TAG_EDU_MENU_LOGO\n    },\n    {},\n};\n\nstatic void CreateEduMenuLogo(void)\n{\n    u16 tileStart;\n    u8 spriteId;\n\n    if (sEduMenuLogoCreated)\n        return;\n    LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuLogo[0]);\n    LoadSpritePalette(&sSpritePalette_EduMenuLogo[0]);\n    tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_LOGO);\n    spriteId = CreateSprite(&sEduMenuLogoSpriteTemplate, 56, 0, 1);\n    if (spriteId >= MAX_SPRITES)\n        return;\n    gSprites[spriteId].oam.tileNum = tileStart;\n    sEduMenuLogoSpriteId1 = spriteId;\n    spriteId = CreateSprite(&sEduMenuLogoSpriteTemplate, 120, 0, 1);\n    if (spriteId >= MAX_SPRITES)\n    {\n        DestroySprite(&gSprites[sEduMenuLogoSpriteId1]);\n        return;\n    }\n    gSprites[spriteId].oam.tileNum = tileStart + 32;\n    sEduMenuLogoSpriteId2 = spriteId;\n    sEduMenuLogoCreated = TRUE;\n}\n\nstatic void DestroyEduMenuLogo(void)\n{\n    if (!sEduMenuLogoCreated)\n        return;\n    DestroySprite(&gSprites[sEduMenuLogoSpriteId1]);\n    DestroySprite(&gSprites[sEduMenuLogoSpriteId2]);\n    sEduMenuLogoCreated = FALSE;\n}\n\n'
LOGO_BLOCK_NEW = ""


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Remove the EDUFP wordmark sprites from the main menu."
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Repository root (positional, same as --repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any file",
    )
    args = parser.parse_args(argv)
    repo_arg = args.repo or args.repo_path
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def patch_decls(content: str, report_lines: list[str]) -> str:
    """Remove only the Create/DestroyEduMenuLogo forward declarations.

    Accepts both layouts (see DECLS_OLD / DECLS_OLD_TOP). If neither
    layout is present but both logo declarations are already gone,
    skips instead of failing, so a re-run after a partial fix (or a
    tree already fixed by hand) does not break the build. Any other
    state fails with the same safety-check message the #69 log showed,
    so a real mismatch still stops the workflow instead of patching
    the wrong text.
    """
    label = "menu logo forward declarations"
    if content.count(DECLS_OLD) == 1:
        report_lines.append(f"[OK] {label} (layout antigo, 5 linhas): removed.")
        return content.replace(DECLS_OLD, DECLS_NEW)
    if content.count(DECLS_OLD_TOP) == 1:
        report_lines.append(f"[OK] {label} (layout b24af36, 4 linhas no topo): removed.")
        return content.replace(DECLS_OLD_TOP, DECLS_NEW_TOP)
    if (
        "static void CreateEduMenuLogo(void);" not in content
        and "static void DestroyEduMenuLogo(void);" not in content
    ):
        report_lines.append(
            f"[SKIP] {label}: Create/Destroy declarations already removed."
        )
        return content
    raise SystemExit(
        f"Patch safety check failed for {label}: expected 1 occurrence(s), found 0"
    )


def assert_no_accents(text: str, label: str) -> None:
    forbidden = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")
    found = sorted(ch for ch in text if ch in forbidden)
    if found:
        raise SystemExit(f"Accent check failed for {label}: found {''.join(found)}")


def patch_menu_logo(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/main_menu.c"
    src = read_text(root, path)

    if MARKER in src:
        report_lines.append(
            f"[SKIP] {path}: {MARKER} already present, logo already removed."
        )
        return

    if "CreateEduMenuLogo" not in src and "TAG_EDU_MENU_LOGO" not in src:
        report_lines.append(
            f"[SKIP] {path}: no v1.2 EDUFP logo code present "
            f"(pristine tree), nothing to remove."
        )
        return

    assert_no_accents(CALLSITE_NEW, "logo removal marker comment")
    # INCBIN first: unchanged anchor, still expected exactly once.
    src = replace_exact(src, INCBIN_OLD, INCBIN_NEW, 1, "menu logo INCBIN lines")
    report_lines.append("[OK] menu logo INCBIN lines: removed.")
    # DECLS: tolerant to both layouts (see patch_decls).
    src = patch_decls(src, report_lines)
    for old, new, label in (
        (CALLSITE_OLD, CALLSITE_NEW, "CreateEduMenuLogo call in Task_DisplayMainMenu"),
        (APRESSED_OLD, APRESSED_NEW, "DestroyEduMenuLogo on A-pressed exit"),
        (BPRESSED_OLD, BPRESSED_NEW, "DestroyEduMenuLogo on B-pressed exit"),
        (LOGO_BLOCK_OLD, LOGO_BLOCK_NEW, "EDUFP logo enum/statics/sprites/helpers"),
    ):
        src = replace_exact(src, old, new, 1, label)
        report_lines.append(f"[OK] {label}: removed.")
    write_text(root, path, src, dry_run)
    if dry_run:
        report_lines.append(
            f"[DRY-RUN] {path}: would remove the EDUFP wordmark (6 sites)."
        )


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO - MENU PRINCIPAL: REMOCAO DO LOGO EDUFP (POKEMON EMERALD: GENERATIONS v1.4)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Escopo: apenas src/main_menu.c; cenario BG2, HideBg(2) e recolor das molduras mantidos.",
        "Causa raiz: wordmark do proprio menu v1.2 (CreateEduMenuLogo), nao as letras do titulo.",
        "Compatibilidade: aceita layout antigo (5 linhas com Highlight) e layout b24af36 (4 linhas no topo, sem Highlight).",
        "Idioma: pt-BR sem acento | Especies: sem mudar.",
        "=" * 78,
    ]
    write_text(
        root,
        "build/edu_fix_menu_logo_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/edu_fix_menu_logo_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_menu_logo(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
