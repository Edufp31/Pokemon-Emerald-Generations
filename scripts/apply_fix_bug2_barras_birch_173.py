#!/usr/bin/env python3
r"""Fix Bug 2 (1.7.3): white bars at the start of the Birch intro.

Why: after pressing NOVO JOGO, the screen shows horizontal white bars
on black for a few seconds before Prof. Birch appears, and the bars
stay behind him until the dialogue window setup runs. Diagnosis in
grafica-18/scratch-bugs-173/DIAGNOSTICO-173.md (Bug 2), verified
independently here before writing this script:

  * ``Task_NewGameBirchSpeech_Init`` (src/main_menu.c, ~line 1237)
    does NOT clear VRAM/PLTT, does NOT reset BG0CNT/BG1CNT/BG2CNT/
    BG3CNT or the BG scrolls, and does NOT hide any BG. The stale
    main-menu v0.6 state therefore survives into the intro.
  * The Birch background itself lives on BG1, NOT on BG0: ``map.bin``
    is decompressed to ``BG_SCREEN_ADDR(7)`` (VRAM+0x3800), which is
    the menu BG1 tilemap base (``sMainMenuBgTemplates`` BG1:
    charBase 0, mapBase 7, priority 3), and the shadow gfx goes to
    VRAM+0 (charBase 0). BG1HOFS slides the platform and BLDCNT
    targets BG1 for the platform fade. So BG1 must stay visible.
  * BG0 (``sBirchBgTemplate``: charBase 3, mapBase 30, priority 0)
    reads its tilemap at VRAM+0xF000, which still holds the menu's
    BG0 window tilemap (NOVO JOGO / OPCOES boxes), rendered with
    whatever stale tiles sit at charBase 3 (VRAM+0xC000) and the
    stale 256-colour menu palettes -- the white/black horizontal
    bands measured on ev-03. BG0 has priority 0, so it draws OVER
    the correct BG1 background. The bars vanish later because
    ``Task_NewGameBirchSpeech_WaitForSpriteFadeInWelcome`` runs
    ``InitWindows`` + ``LoadMainMenuWindowFrameTiles`` +
    ``LoadMessageBoxGfx``, which rewrite BG0's charbase and tilemap.
  * The return path from the naming screen
    (``CB2_NewGameBirchSpeech_ReturnFromNamingScreen``, ~line 1877)
    does the full cleanup -- reset BG0/1/2CNT + scrolls,
    ``DmaFill16 VRAM`` / ``DmaFill32 OAM`` / ``DmaFill16 PLTT``,
    ``ResetPaletteFade()`` -- and renders correctly. This fix mirrors
    that path in the Init function.

What it does (1 edit, 1 file)
------------------------------
``src/main_menu.c`` -- in ``Task_NewGameBirchSpeech_Init``, between
the WIN/BLD register resets and the ``LZ77UnCompVram`` calls (so the
fills happen BEFORE the Birch gfx/palettes are loaded), insert:

    SetGpuReg(REG_OFFSET_BGxCNT, 0)   for BG0..BG3
    SetGpuReg(REG_OFFSET_BGxHOFS/VOFS, 0) for BG0..BG3
    DmaFill16(3, 0, VRAM, VRAM_SIZE)
    DmaFill32(3, 0, OAM, OAM_SIZE)
    DmaFill16(3, 0, PLTT, PLTT_SIZE)
    ResetPaletteFade()

Deliberately NOT done: ``HideBg(1)`` (the diagnosis' first draft
suggested hiding BG1-BG3). BG1 carries the Birch background, so
hiding it would blank the sky/platform. The existing
``ShowBg(0); ShowBg(1);`` at the end of the function is kept: it
rewrites BG0CNT/BG1CNT from the stored configs (BG0 = Birch
template, BG1 = menu template, mapBase 7), so the register resets
above are transient -- exactly like the return path, which also
writes ``BG1CNT = 0`` to the register and then lets ``ShowBg(1)``
restore mapBase 7 from the config. End state after this fix is
identical to the return path's end state (modulo the pre-existing
intentional differences: black platform palette instead of the
gradient, ``tBG1HOFS = 0`` instead of -60, no window setup yet).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The anchor block (Birch template init + WIN/BLD resets +
    ``LZ77UnCompVram(sBirchSpeechShadowGfx, (void *)VRAM)``) must
    occur exactly once -- this pins the tree to the 1.7.2 state
    (the Birch functions are unaltered vs the pin).
  * The fix must not already be applied (marker check).
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_bug2_barras_birch_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: any time before the 1.7.3 build; it only
  touches Task_NewGameBirchSpeech_Init in src/main_menu.c.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_FIX_BUG2_BARRAS_173"

TARGET = "src/main_menu.c"

# Exact anchor: Birch template init + WIN/BLD resets + first LZ77 call.
# The (void *)VRAM cast makes the LZ77 line unique to the Init path
# (the return path uses (u8 *)VRAM); the WIN/BLD block disambiguates
# the template line, which also occurs in the return path.
OLD_BLOCK = (
    "    InitBgFromTemplate(&sBirchBgTemplate);\n"
    "    SetGpuReg(REG_OFFSET_WIN0H, 0);\n"
    "    SetGpuReg(REG_OFFSET_WIN0V, 0);\n"
    "    SetGpuReg(REG_OFFSET_WININ, 0);\n"
    "    SetGpuReg(REG_OFFSET_WINOUT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDCNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDALPHA, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDY, 0);\n"
    "\n"
    "    LZ77UnCompVram(sBirchSpeechShadowGfx, (void *)VRAM);\n"
)

# The cleanup block, mirroring CB2_NewGameBirchSpeech_ReturnFromNamingScreen
# (same file): BG control/scroll registers to 0, VRAM/OAM/PLTT zeroed,
# palette fade reset -- all BEFORE the Birch gfx/palettes are loaded.
NEW_BLOCK = (
    "    InitBgFromTemplate(&sBirchBgTemplate);\n"
    "    SetGpuReg(REG_OFFSET_WIN0H, 0);\n"
    "    SetGpuReg(REG_OFFSET_WIN0V, 0);\n"
    "    SetGpuReg(REG_OFFSET_WININ, 0);\n"
    "    SetGpuReg(REG_OFFSET_WINOUT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDCNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDALPHA, 0);\n"
    "    SetGpuReg(REG_OFFSET_BLDY, 0);\n"
    "\n"
    "    // [EDU_FIX_BUG2_BARRAS_173] Limpa o estado de BG deixado pelo\n"
    "    // menu principal v0.6 antes de carregar a intro do Birch\n"
    "    // (1.7.3): sem isto, o tilemap do BG0 do menu (janelas NOVO\n"
    "    // JOGO / OPCOES) e os tiles/paletas da paisagem sobrevivem\n"
    "    // para dentro da intro e aparecem como barras horizontais\n"
    "    // brancas sobre preto durante a espera de 216 frames, por\n"
    "    // cima do fundo certo do Birch (que vive no BG1: map.bin na\n"
    "    // base 7 + shadow gfx no charbase 0). Espelha o caminho de\n"
    "    // volta da tela de nome\n"
    "    // (CB2_NewGameBirchSpeech_ReturnFromNamingScreen), que ja\n"
    "    // faz esta limpeza e por isso renderiza certo. Os ShowBg(0)\n"
    "    // / ShowBg(1) do fim desta funcao restauram BG0CNT/BG1CNT a\n"
    "    // partir da config (BG0 = template do Birch, BG1 = template\n"
    "    // do menu, base 7) -- o reset dos registradores aqui e\n"
    "    // transitorio. O BG1 NAO e escondido: ele carrega o fundo\n"
    "    // do Birch.\n"
    "    SetGpuReg(REG_OFFSET_BG3CNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG2CNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG1CNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG0CNT, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG3HOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG3VOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG2HOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG2VOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG1HOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG1VOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG0HOFS, 0);\n"
    "    SetGpuReg(REG_OFFSET_BG0VOFS, 0);\n"
    "    DmaFill16(3, 0, VRAM, VRAM_SIZE);\n"
    "    DmaFill32(3, 0, OAM, OAM_SIZE);\n"
    "    DmaFill16(3, 0, PLTT, PLTT_SIZE);\n"
    "    ResetPaletteFade();\n"
    "\n"
    "    LZ77UnCompVram(sBirchSpeechShadowGfx, (void *)VRAM);\n"
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- already applied / partial state -------------------------------
    if MARKER in content:
        if ("DmaFill16(3, 0, VRAM, VRAM_SIZE);" in content
                and content.count(MARKER) == 1):
            print("SKIP: Bug 2 Birch-bars fix already applied "
                  "(EDU_FIX_BUG2_BARRAS_173 present)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the cleanup block is incomplete "
            "-- restore the tree and re-apply from a clean state")

    # --- anchor: exactly once ------------------------------------------
    found = content.count(OLD_BLOCK)
    if found != 1:
        raise SystemExit(
            "Patch safety check failed: expected the Birch Init "
            f"anchor block exactly once, found {found} -- the tree "
            "is not in the expected 1.7.2 state (Birch functions "
            "must be unaltered vs the pin)")
    print("[OK] Birch Init anchor block found exactly once")

    patched = content.replace(OLD_BLOCK, NEW_BLOCK, 1)

    # --- post-conditions ------------------------------------------------
    if patched.count(MARKER) != 1:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly once, found "
            f"{patched.count(MARKER)}")
    # Cleanup must come BEFORE the Birch gfx/palette loads.
    idx_fill = patched.index("DmaFill16(3, 0, VRAM, VRAM_SIZE);")
    idx_lz = patched.index(
        "LZ77UnCompVram(sBirchSpeechShadowGfx, (void *)VRAM);")
    if not idx_fill < idx_lz:
        raise SystemExit(
            "Post-condition failed: VRAM fill must precede the "
            "Birch gfx decompress")
    # The return path's cleanup (reference) must be untouched.
    if patched.count("DmaFill16(3, 0, VRAM, VRAM_SIZE);") != 2:
        raise SystemExit(
            "Post-condition failed: expected exactly 2 VRAM fills "
            "in the file (Init + return-from-naming), found "
            f"{patched.count('DmaFill16(3, 0, VRAM, VRAM_SIZE);')}")
    # BG1 must stay shown: no HideBg(1) anywhere near the fix, and the
    # existing ShowBg(0)/ShowBg(1) pair at the end of Init intact.
    init_start = patched.index(
        "static void Task_NewGameBirchSpeech_Init(u8 taskId)")
    init_end = patched.index(
        "static void Task_NewGameBirchSpeech_WaitToShowBirch",
        init_start)
    init_body = patched[init_start:init_end]
    if "HideBg(1)" in init_body:
        raise SystemExit(
            "Post-condition failed: HideBg(1) in Birch Init -- BG1 "
            "carries the Birch background and must stay visible")
    if "ShowBg(0);\n    ShowBg(1);" not in init_body:
        raise SystemExit(
            "Post-condition failed: ShowBg(0)/ShowBg(1) pair at the "
            "end of Birch Init is missing or altered")
    print("[OK] Cleanup precedes Birch gfx loads; ShowBg(0)/ShowBg(1) "
          "intact; BG1 kept visible")

    if dry_run:
        print("DRY-RUN OK: 1/1 anchor matches exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Bug 2 Birch-bars fix (1.7.3): 1 file, 1 insertion "
          "(16 register resets + 3 DmaFill + ResetPaletteFade)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Clear stale main-menu BG state at the start of "
                    "the Birch intro (Bug 2, 1.7.3).")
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
