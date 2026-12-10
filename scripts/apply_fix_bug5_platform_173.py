#!/usr/bin/env python3
r"""Fix the black oval platform at the end of the Birch intro (1.7.3).

Bug 5 (Eduardo, 2026-12-10 16:23 BRT, capture ev-08): after confirming
the talks with the professor, the oval platform shows BLACK instead of
white -- the blue gradient sky on top is right, the white field around
the oval is right, only the oval is black. On the previous screen
("PARA MINHA CIDADE NATAL, LITTLEROOT. AGORA ENTENDI!", ev-09) the
platform is white and right.

What was confirmed before implementing (measured, not assumed)
-------------------------------------------------------------
1. The platform tiles (map.bin rows 9-12, tiles 16-47) use BG palette 0
   and their pixels use indices 1-8 (bulk: index 1) and 15; the white
   field (tile 5) uses index 15 only; the sky (rows 0-3, tiles 1-4)
   uses BG palette 1, indices 7-14. So the platform lives in BG
   palette 0 entries 1-8 and the sky lives in BG palette 1 -- the two
   never share a slot. (Decoded from graphics/birch_speech/map.bin
   and shadow.png, 128x24 4-bit tileset.)
2. Every platform fade writes BG palette 0 entries 1-8:
   ``LoadPalette(x, BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8))`` -- BG_PLTT_ID(0)
   is 0, so offset 1 is entry 1 of palette 0, 8 entries. The sky
   (palette 1) is never touched by these tasks, which is why the sky
   is always right in ev-08.
3. The fade tasks read OUT OF BOUNDS (hypothesis CONFIRMED):
   ``sBirchSpeechBgGradientPal`` has only 8 entries
   (graphics/birch_speech/bg2.gbapal), but ``Task_NewGameBirchSpeech_
   FadePlatformIn`` loads windows ``&pal[tPalIndex]`` with ``tPalIndex``
   1..8 and ``FadePlatformOut`` with 7..0, each 8 entries -- so the
   last window reads ``pal[8..15]``, 8 entries past the array. The next
   symbol in .rodata is ``sBirchSpeechPlatformBlackPal`` (8x RGB_BLACK,
   declared on the very next line), and the built ROM proves the
   layout: in the 1.7.2 ELF the gradient symbol is at 0x0831e2a4 and
   the black palette at 0x0831e2b4 (exactly +16 bytes), with 16 zero
   bytes after the 8 gradient entries. So the final FadePlatformIn
   window loads 8 blacks into palette 0 entries 1-8: black oval,
   white field (index 15 untouched), right sky. Exactly ev-08.
4. The fade code is byte-identical to the pin (ff218fc, vanilla): the
   black platform is TRANSIENT vanilla choreography, not a stuck
   palette -- FadePlatformIn ends black, the following FadePlatformOut
   restores the ramp. ev-08 catches the ~8-frame window at the start
   of ``AreYouReady``: FadePlatformIn has just completed, FadePlatformOut
   is still in its 8-frame ``tDelayBefore``, the player sprite is still
   transparent (sprite blend fade just started) and the textbox was
   just created (text not printed yet). What Eduardo reported as a bug
   is that visible black flash at the end of the intro -- and the
   acceptance for 1.7.3 is: platform white during the whole end of the
   intro (LittleRoot -> AreYouReady -> shrink -> fade to white).

What it does (3 edits, 2 files)
--------------------------------
``graphics/birch_speech/bg2.pal`` -- the gradient palette grows from 8
to 16 entries by appending 8 black entries. The fade windows
``pal[i..i+7]`` for ``i`` 0..8 are then always in bounds, and return
byte-for-byte the same values the out-of-bounds read returned before
(the adjacent black array), so every earlier fade looks EXACTLY the
same. This removes the undefined behaviour; it does not change any
colour on its own.

``src/main_menu.c`` -- end of the intro only, the two fades that
blacken/restore the platform around ``AreYouReady`` are removed:
  * ``Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter``: no
    more ``StartFadePlatformIn`` after the LittleRoot text -- the
    platform stays on the final ramp (white) instead of fading to
    black. The Birch/Lotad sprite fade is untouched.
  * ``Task_NewGameBirchSpeech_AreYouReady``: no more
    ``StartFadePlatformOut`` -- calling it on an already-white
    platform would flash it blue/black again (its first window is
    ``pal[7..14]``, mostly black). Instead the final ramp is reloaded
    explicitly and in bounds:
    ``LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1,
    PLTT_SIZEOF(8))`` -- the exact end state of a FadePlatformOut.
The earlier fades (intro start, Birch/Lotad slide-away, player
fade-in, name screens) are untouched: the platform still fades to
black while it slides away and back, as in vanilla -- only the end
sequence (where the platform no longer slides: BG1HOFS is already
back to 0) stays white.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * ``bg2.pal`` must be exactly the 8-entry Generations blue ramp
    (247 251 254 ... 110 155 216). A pin tree (yellow ramp) or any
    other content fails the check.
  * Both fade task bodies must be the vanilla bodies (checked
    verbatim), and both call-site anchors must occur exactly once.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_bug5_platform_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: any time before the 1.7.3 build (no ordering
  dependency on the other 1.7.3 fixes; it only touches the two files
  above). No new art: the 1.9 visual redesign is untouched.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_FIX_BUG5_PLATFORM_173"

TARGET_C = "src/main_menu.c"
TARGET_PAL = "graphics/birch_speech/bg2.pal"

# --- bg2.pal: the 8-entry Generations blue ramp, exactly as on disk ---
OLD_PAL = (
    "JASC-PAL\n"
    "0100\n"
    "8\n"
    "247 251 254\n"
    "239 246 253\n"
    "228 238 251\n"
    "214 228 246\n"
    "194 212 239\n"
    "169 196 232\n"
    "143 178 224\n"
    "110 155 216\n"
)

# 16 entries: the same ramp, then 8 explicit blacks. The fade windows
# pal[i..i+7] (i = 0..8) then read exactly the bytes the out-of-bounds
# read used to return from the adjacent black array.
NEW_PAL = (
    "JASC-PAL\n"
    "0100\n"
    "16\n"
    "247 251 254\n"
    "239 246 253\n"
    "228 238 251\n"
    "214 228 246\n"
    "194 212 239\n"
    "169 196 232\n"
    "143 178 224\n"
    "110 155 216\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
    "0 0 0\n"
)

# --- fade task bodies: must be the vanilla bodies, checked verbatim ---
FADE_IN_BODY = (
    "static void Task_NewGameBirchSpeech_FadePlatformIn(u8 taskId)\n"
    "{\n"
    "    if (gTasks[taskId].tDelayBefore)\n"
    "    {\n"
    "        gTasks[taskId].tDelayBefore--;\n"
    "    }\n"
    "    else if (gTasks[taskId].tPalIndex == 8)\n"
    "    {\n"
    "        DestroyTask(taskId);\n"
    "    }\n"
    "    else if (gTasks[taskId].tDelayTimer)\n"
    "    {\n"
    "        gTasks[taskId].tDelayTimer--;\n"
    "    }\n"
    "    else\n"
    "    {\n"
    "        gTasks[taskId].tDelayTimer = gTasks[taskId].tDelay;\n"
    "        gTasks[taskId].tPalIndex++;\n"
    "        LoadPalette(&sBirchSpeechBgGradientPal[gTasks[taskId].tPalIndex], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));\n"
    "    }\n"
    "}\n"
)

FADE_OUT_BODY = (
    "static void Task_NewGameBirchSpeech_FadePlatformOut(u8 taskId)\n"
    "{\n"
    "    if (gTasks[taskId].tDelayBefore)\n"
    "    {\n"
    "        gTasks[taskId].tDelayBefore--;\n"
    "    }\n"
    "    else if (gTasks[taskId].tPalIndex == 0)\n"
    "    {\n"
    "        DestroyTask(taskId);\n"
    "    }\n"
    "    else if (gTasks[taskId].tDelayTimer)\n"
    "    {\n"
    "        gTasks[taskId].tDelayTimer--;\n"
    "    }\n"
    "    else\n"
    "    {\n"
    "        gTasks[taskId].tDelayTimer = gTasks[taskId].tDelay;\n"
    "        gTasks[taskId].tPalIndex--;\n"
    "        LoadPalette(&sBirchSpeechBgGradientPal[gTasks[taskId].tPalIndex], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));\n"
    "    }\n"
    "}\n"
)

# --- call site 1: end of the LittleRoot text ---------------------------
OLD_END_TEXT = (
    "            NewGameBirchSpeech_StartFadeOutTarget1InTarget2(taskId, 2);\n"
    "            NewGameBirchSpeech_StartFadePlatformIn(taskId, 1);\n"
    "            gTasks[taskId].tTimer = 64;\n"
    "            gTasks[taskId].func = Task_NewGameBirchSpeech_AreYouReady;\n"
)

NEW_END_TEXT = (
    "            NewGameBirchSpeech_StartFadeOutTarget1InTarget2(taskId, 2);\n"
    "            // [EDU_FIX_BUG5_PLATFORM_173] (1.7.3) Nao apagar a plataforma\n"
    "            // aqui: o FadePlatformIn terminava com a paleta 0 toda preta\n"
    "            // (a janela de fade lia 8 entradas alem do array de 8 do\n"
    "            // gradiente) e a plataforma ficava preta no inicio de\n"
    "            // AreYouReady. O fim da intro (LittleRoot -> AreYouReady ->\n"
    "            // encolher) fica com a plataforma branca.\n"
    "            gTasks[taskId].tTimer = 64;\n"
    "            gTasks[taskId].func = Task_NewGameBirchSpeech_AreYouReady;\n"
)

# --- call site 2: AreYouReady ------------------------------------------
OLD_ARE_YOU_READY = (
    "        NewGameBirchSpeech_StartFadeInTarget1OutTarget2(taskId, 2);\n"
    "        NewGameBirchSpeech_StartFadePlatformOut(taskId, 1);\n"
    "        StringExpandPlaceholders(gStringVar4, gText_Birch_AreYouReady);\n"
)

NEW_ARE_YOU_READY = (
    "        NewGameBirchSpeech_StartFadeInTarget1OutTarget2(taskId, 2);\n"
    "        // [EDU_FIX_BUG5_PLATFORM_173] (1.7.3) Sem FadePlatformOut aqui:\n"
    "        // a plataforma ja esta branca (rampa final do gradiente) e o\n"
    "        // fade-out recomecaria do passo 7, que apaga a plataforma\n"
    "        // (janela com 7 entradas pretas) antes de restaurar. Recarrega\n"
    "        // a rampa final explicitamente, dentro do array.\n"
    "        LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));\n"
    "        StringExpandPlaceholders(gStringVar4, gText_Birch_AreYouReady);\n"
)


def parse_pal(content: str) -> list[tuple[int, int, int]]:
    lines = content.split("\n")
    if len(lines) < 3 or lines[0] != "JASC-PAL" or lines[1] != "0100":
        raise SystemExit("bg2.pal is not a JASC-PAL file -- unexpected content")
    try:
        count = int(lines[2])
    except ValueError:
        raise SystemExit("bg2.pal has a non-numeric entry count")
    entries = []
    for line in lines[3:3 + count]:
        parts = line.split()
        if len(parts) != 3:
            raise SystemExit(f"bg2.pal has a malformed entry line: {line!r}")
        entries.append(tuple(int(p) for p in parts))
    if len(entries) != count:
        raise SystemExit(
            f"bg2.pal declares {count} entries but has {len(entries)}")
    return entries


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def count_calls(content: str, name: str) -> int:
    return len(re.findall(r"NewGameBirchSpeech_" + name + r"\(taskId, \d+\);", content))


def patch(root: Path, dry_run: bool) -> str:
    c_content = read_text(root, TARGET_C)
    pal_content = read_text(root, TARGET_PAL)

    # --- already applied / partial state -------------------------------
    if MARKER in c_content:
        pal_entries = parse_pal(pal_content)
        calls_in = count_calls(c_content, "StartFadePlatformIn")
        calls_out = count_calls(c_content, "StartFadePlatformOut")
        if (len(pal_entries) == 16
                and pal_entries[8:] == [(0, 0, 0)] * 8
                and calls_in == 3 and calls_out == 3
                and "LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));" in c_content):
            print("SKIP: Bug 5 platform fix already applied "
                  "(EDU_FIX_BUG5_PLATFORM_173 present, bg2.pal has 16 "
                  "entries, end-of-intro fades removed)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the tree is not in the expected "
            f"post-fix state (pal entries={len(pal_entries)}, "
            f"FadePlatformIn calls={calls_in}, FadePlatformOut "
            f"calls={calls_out}) -- restore the tree and re-apply "
            "from a clean state")

    # --- preconditions: the 8-entry Generations ramp -------------------
    if pal_content != OLD_PAL:
        entries = parse_pal(pal_content)
        raise SystemExit(
            "Precondition failed: graphics/birch_speech/bg2.pal is not "
            "the expected 8-entry Generations blue ramp "
            f"(found {len(entries)} entries, first={entries[0] if entries else None}) "
            "-- the tree is not in the expected pre-fix state")
    print("[OK] bg2.pal is the 8-entry Generations blue ramp")

    # --- preconditions: vanilla fade task bodies -----------------------
    for name, body in (("FadePlatformIn", FADE_IN_BODY),
                       ("FadePlatformOut", FADE_OUT_BODY)):
        found = c_content.count(body)
        if found != 1:
            raise SystemExit(
                "Precondition failed: expected the vanilla "
                f"Task_NewGameBirchSpeech_{name} body exactly once, "
                f"found {found} -- the tree is not in the expected "
                "pre-fix state")
    print("[OK] Both platform fade tasks are the vanilla bodies")

    # --- anchors: exactly once each ------------------------------------
    for name, anchor in (("end-of-text", OLD_END_TEXT),
                         ("AreYouReady", OLD_ARE_YOU_READY)):
        found = c_content.count(anchor)
        if found != 1:
            raise SystemExit(
                "Patch safety check failed: expected the "
                f"{name} anchor exactly once, found {found} -- the "
                "tree is not in the expected pre-fix state")
    print("[OK] Both end-of-intro call-site anchors found exactly once")

    # --- apply in memory ------------------------------------------------
    patched_c = c_content.replace(OLD_END_TEXT, NEW_END_TEXT, 1)
    patched_c = patched_c.replace(OLD_ARE_YOU_READY, NEW_ARE_YOU_READY, 1)
    patched_pal = NEW_PAL

    # --- post-conditions -------------------------------------------------
    if patched_c.count(MARKER) != 2:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly twice, found "
            f"{patched_c.count(MARKER)}")
    if count_calls(patched_c, "StartFadePlatformIn") != 3:
        raise SystemExit(
            "Post-condition failed: expected 3 remaining "
            "StartFadePlatformIn calls (the 3 earlier fades), found "
            f"{count_calls(patched_c, 'StartFadePlatformIn')}")
    if count_calls(patched_c, "StartFadePlatformOut") != 3:
        raise SystemExit(
            "Post-condition failed: expected 3 remaining "
            "StartFadePlatformOut calls (the 3 earlier fades), found "
            f"{count_calls(patched_c, 'StartFadePlatformOut')}")
    if "LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));" not in patched_c:
        raise SystemExit(
            "Post-condition failed: explicit final-ramp reload missing "
            "from AreYouReady")
    # The earlier fades keep working: their StartFade* calls are intact.
    if FADE_IN_BODY not in patched_c or FADE_OUT_BODY not in patched_c:
        raise SystemExit(
            "Post-condition failed: a fade task body moved -- only the "
            "two call sites may change")
    pal_entries = parse_pal(patched_pal)
    if len(pal_entries) != 16 or pal_entries[8:] != [(0, 0, 0)] * 8:
        raise SystemExit(
            "Post-condition failed: bg2.pal must have 16 entries with "
            "8 blacks appended")
    if pal_entries[:8] != parse_pal(OLD_PAL):
        raise SystemExit(
            "Post-condition failed: the first 8 ramp entries must be "
            "unchanged")
    print("[OK] Post-conditions hold: 2 markers, 3+3 earlier fade calls, "
          "explicit ramp reload, 16-entry pal with ramp unchanged")

    if dry_run:
        print("DRY-RUN OK: 2/2 anchors + pal + fade bodies match exactly "
              "once; nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET_C, patched_c)
    write_text(root, TARGET_PAL, patched_pal)
    print("Applied Bug 5 platform fix (1.7.3): 2 files, 3 edits "
          "(bg2.pal 8->16 entries; end-of-text FadePlatformIn removed; "
          "AreYouReady FadePlatformOut replaced by an explicit final-ramp "
          "reload)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix the black oval platform at the end of the Birch "
                    "intro (Bug 5, 1.7.3).")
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
