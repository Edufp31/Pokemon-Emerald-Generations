#!/usr/bin/env python3
r"""Pergunta "Mega Evoluir?" (sim/nao) na tela de golpes (1.7.3).

Why: Eduardo approved a yes/no "Mega Evoluir?" question on the
move screen (2026-12-08), but Fatia 2 shipped a silent START-button
toggle instead (the Fatia 2 verification accepted "question OR
visual indicator" without him deciding the swap). In game he pressed
a move expecting the question and nothing happened; the START toggle
does work (he confirmed Mega Charizard X in game, 2026-12-10), but
he wants the question back as the main, visible path (decision
2026-12-10 16:42 BRT, option 1).

What it does (5 edits, 1 file: src/battle_controller_player.c)
--------------------------------------------------------------
1. Forward declarations for the 3 new static functions.
2. Two EWRAM statics next to sDescriptionSubmenu:
   sMegaQuestionCursor (0 = Sim, 1 = Nao) and
   sMegaQuestionAnswered (deferred move-confirm flag, see below).
3. Three new static functions, inserted before
   HandleInputChooseMove:
   - EduMegaEvolutionAvailable(battler): the same availability
     check the START toggle uses (valid Mega target for the held
     item -- or Dragon Ascent for Rayquaza -- and Mega not yet
     used by this side in this battle).
   - MegaQuestionShow(): draws "Mega Evoluir?" + "> Sim" / "  Nao"
     (cursor on Sim by default) in B_WIN_MOVE_DESCRIPTION, the
     window the move screen already uses for the description. The
     vanilla battle yes/no box (B_WIN_YESNO + BattleCreateYesNo-
     CursorAt) can NOT be used here: during move selection BG0 is
     scrolled down by DISPLAY_HEIGHT * 2, so the yes/no window and
     its tile cursor at rows 8-13 are off-screen. The question
     therefore lives in the description window, which is visible
     in the move screen, with a text ">" cursor (charmap has '>').
   - MegaQuestionHide(): restores the description window exactly
     like closing the description submenu does (clear frame +
     refresh PP/type).
   - PlayerHandleMegaQuestionInput(): the controller function
     while the question is up. DPAD_UP/DOWN moves the cursor
     (redraws the question). A answers: Sim arms the Mega
     (megaRequested = 1) and Nao does not; either way the move
     confirm runs right after (see the deferred flag). B cancels
     the question and goes back to move selection without arming
     and without confirming the move.
4. Hook in the A branch of HandleInputChooseMove: when A is
   pressed on a move and the Mega is available and not already
   armed (via START), the question opens instead of confirming
   the move immediately. The confirm logic is NOT duplicated:
   the question handler sets sMegaQuestionAnswered and returns
   to HandleInputChooseMove, which then runs the exact same
   confirm block on the next frame (the A condition accepts the
   flag as if A had just been pressed). Answering Nao still
   confirms the move (without Mega); B cancels and the move is
   NOT confirmed, so the player goes back to choosing moves.
5. Display: the " (START)" hint is removed from
   MoveSelectionDisplayMoveNames -- the question is the
   discoverability mechanism now, and the hint was truncated to
   "DRAGON RAGE (S" in the 64 px move window. The " (MEGA)"
   armed marker stays (it is the feedback for the START path,
   which remains as a secondary shortcut).

The START toggle itself is untouched: arming via START still
works, and pressing A with an armed Mega confirms directly
without the question. Mega once per battle per side, the
transformation in HandleAction_UseMove, and the Rayquaza branch
are all unchanged.

Edge cases (by construction, not by luck)
-----------------------------------------
* Doubles: the question is per battler (gActiveBattler) and uses
  the same megaUsed[side] / megaRequested[battler] fields as the
  START toggle, so each battler asks once at most.
* Battle Palace: auto-battle never runs HandleInputChooseMove,
  so no question appears there (same as the START toggle).
* Link battles: the question is local to the player controller;
  the armed flag travels with the normal move-confirm buffer,
  exactly like the START toggle.
* Description submenu: the question only opens from the A branch,
  which requires !sDescriptionSubmenu, so the submenu can never
  be open under the question and the hide/restore sequence is
  always the "submenu closed" one.
* The deferred flag is set only by A in the question handler and
  cleared at the top of the A branch, so it can neither leak
  into a later turn nor re-trigger the question after Nao.

Known cosmetic remainder: the " (MEGA)" armed suffix is still
clipped on very long move names ("DRAGON RAGE (M..."), the same
as before -- the window is 64 px and the suffix shares the line
with the name. The question flow confirms immediately, so the
suffix is only ever seen on the START path.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Mega Fatia 2 (v4) must already be applied: the START
    toggle (megaRequested), the display suffixes (sText_MegaArmed
    / sText_MegaHint) and the Rayquaza branch
    (GetRayquazaMegaEvolutionTargetSpecies) in
    src/battle_controller_player.c, plus GetMegaEvolutionTarget-
    Species in src/pokemon.c (Fatia 1). On a tree without them
    the script exits 1.
  * Every anchor must occur exactly once.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_mega_pergunta_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: 1.7.3 chain, after the Mega Fatia 2 (v4)
  step (and after Fatia 5 / Rayquaza, which provides the
  GetRayquazaMegaEvolutionTargetSpecies branch).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_MEGA_QUESTION_173"
FILE = "src/battle_controller_player.c"

# New static functions, inserted right before the definition of
# HandleInputChooseMove. All locals are declared at block start
# (C89: the agbcc build rejects declaration-after-statement).
NEW_FUNCTIONS = r'''
/* === EDU_MEGA_QUESTION_173 START === */
// Pergunta "Mega Evoluir?" (sim/nao) na tela de golpes (1.7.3).
// Decisao do Eduardo (2026-12-10): a pergunta e o caminho principal
// e visivel; o atalho START continua como secundario. Quando o mon
// ativo pode mega-evoluir (pedra valida, Mega ainda nao usada na
// batalha) e ainda nao foi armado via START, o A no golpe abre a
// pergunta em vez de confirmar o golpe na hora. Sim arma a Mega e
// confirma o golpe; Nao confirma o golpe sem Mega; B volta a
// escolha de golpe sem confirmar nada.
// A caixa sim/nao vanilla (B_WIN_YESNO) nao serve aqui: na escolha
// de golpe o BG0 esta rolado para baixo (DISPLAY_HEIGHT * 2) e a
// caixa ficaria fora da tela. A pergunta usa a janela de descricao
// (B_WIN_MOVE_DESCRIPTION), ja visivel na tela de golpes, com um
// cursor ">" de texto.
static bool8 EduMegaEvolutionAvailable(u8 battler)
{
    u16 megaTarget;

    if (gBattleMons[battler].species == SPECIES_RAYQUAZA)
        megaTarget = GetRayquazaMegaEvolutionTargetSpecies(gBattleMons[battler].species, gBattleMons[battler].moves);
    else
        megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[battler].species, gBattleMons[battler].item);

    return megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(battler)] & gBitTable[battler]);
}

static void MegaQuestionShow(void)
{
    static const u8 sText_MegaQuestion[] = _("Mega Evoluir?");
    static const u8 sText_MegaYesCursor[] = _("> Sim");
    static const u8 sText_MegaYes[] = _("  Sim");
    static const u8 sText_MegaNoCursor[] = _("> Nao");
    static const u8 sText_MegaNo[] = _("  Nao");

    LoadMessageBoxAndBorderGfx();
    DrawStdWindowFrame(B_WIN_MOVE_DESCRIPTION, FALSE);
    StringCopy(gDisplayedStringBattle, sText_MegaQuestion);
    StringAppend(gDisplayedStringBattle, gText_NewLine);
    if (sMegaQuestionCursor == 0)
        StringAppend(gDisplayedStringBattle, sText_MegaYesCursor);
    else
        StringAppend(gDisplayedStringBattle, sText_MegaYes);
    StringAppend(gDisplayedStringBattle, gText_NewLine);
    if (sMegaQuestionCursor == 1)
        StringAppend(gDisplayedStringBattle, sText_MegaNoCursor);
    else
        StringAppend(gDisplayedStringBattle, sText_MegaNo);
    BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_MOVE_DESCRIPTION);
    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_FULL);
}

static void MegaQuestionHide(void)
{
    FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));
    ClearStdWindowAndFrame(B_WIN_MOVE_DESCRIPTION, FALSE);
    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_GFX);
    MoveSelectionDisplayPpNumber();
    MoveSelectionDisplayMoveType();
}

static void PlayerHandleMegaQuestionInput(void)
{
    if (JOY_NEW(DPAD_UP) && sMegaQuestionCursor != 0)
    {
        PlaySE(SE_SELECT);
        sMegaQuestionCursor = 0;
        MegaQuestionShow();
    }
    else if (JOY_NEW(DPAD_DOWN) && sMegaQuestionCursor == 0)
    {
        PlaySE(SE_SELECT);
        sMegaQuestionCursor = 1;
        MegaQuestionShow();
    }
    else if (JOY_NEW(A_BUTTON))
    {
        if (sMegaQuestionCursor == 0)
            gBattleStruct->megaRequested[gActiveBattler] = 1;
        MegaQuestionHide();
        sMegaQuestionAnswered = TRUE;
        gBattlerControllerFuncs[gActiveBattler] = HandleInputChooseMove;
    }
    else if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        MegaQuestionHide();
        gBattlerControllerFuncs[gActiveBattler] = HandleInputChooseMove;
    }
}
/* === EDU_MEGA_QUESTION_173 END === */

static void HandleInputChooseMove(void)
{
'''

# The 5 edit sites. Each replacement carries the marker comment (or
# is inside the marker block), so a partial application is detected.
PATCHES: list[tuple[str, str, str]] = [
    # 1. Forward declarations.
    (
        "static void HandleInputChooseMove(void);\n",
        "static void HandleInputChooseMove(void);\n"
        "static void PlayerHandleMegaQuestionInput(void);\n"
        "static void MegaQuestionShow(void);\n"
        "static void MegaQuestionHide(void);\n",
        "forward declarations of the Mega question functions",
    ),
    # 2. EWRAM statics next to sDescriptionSubmenu.
    (
        "static EWRAM_DATA bool8 sDescriptionSubmenu = 0;\n",
        "static EWRAM_DATA bool8 sDescriptionSubmenu = 0;\n"
        "static EWRAM_DATA u8 sMegaQuestionCursor = 0;\n"
        "static EWRAM_DATA bool8 sMegaQuestionAnswered = 0;\n",
        "EWRAM statics sMegaQuestionCursor/sMegaQuestionAnswered",
    ),
    # 3. The three new functions + availability helper.
    (
        "static void HandleInputChooseMove(void)\n"
        "{\n",
        NEW_FUNCTIONS,
        "Mega question functions (EduMegaEvolutionAvailable / "
        "MegaQuestionShow / MegaQuestionHide / "
        "PlayerHandleMegaQuestionInput)",
    ),
    # 4. Hook in the A branch: open the question instead of
    # confirming the move at once; the deferred flag makes the
    # very same confirm block run on the next frame.
    (
        "    if (JOY_NEW(A_BUTTON) && !sDescriptionSubmenu)\n"
        "    {\n"
        "        u8 moveTarget;\n"
        "\n"
        "        PlaySE(SE_SELECT);\n",
        "    if ((JOY_NEW(A_BUTTON) || sMegaQuestionAnswered) && !sDescriptionSubmenu)\n"
        "    {\n"
        "        u8 moveTarget;\n"
        "\n"
        "        if (sMegaQuestionAnswered)\n"
        "        {\n"
        "            sMegaQuestionAnswered = FALSE;\n"
        "        }\n"
        "        else if (EduMegaEvolutionAvailable(gActiveBattler) && !gBattleStruct->megaRequested[gActiveBattler])\n"
        "        {\n"
        "            sMegaQuestionCursor = 0;\n"
        "            MegaQuestionShow();\n"
        "            gBattlerControllerFuncs[gActiveBattler] = PlayerHandleMegaQuestionInput;\n"
        "            return;\n"
        "        }\n"
        "\n"
        "        PlaySE(SE_SELECT);\n",
        "A branch hook: open the Mega question before confirming",
    ),
    # 5. Display: drop the " (START)" hint. The question is the
    # discoverability mechanism now, and the hint was truncated to
    # "DRAGON RAGE (S" in the 64 px move window. The " (MEGA)"
    # armed marker stays, for the START shortcut path.
    (
        "            if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))\n"
        "            {\n"
        "                if (gBattleStruct->megaRequested[gActiveBattler])\n"
        "                {\n"
        "                    static const u8 sText_MegaArmed[] = _(\" (MEGA)\");\n"
        "                    StringAppend(txtPtr, sText_MegaArmed);\n"
        "                }\n"
        "                else\n"
        "                {\n"
        "                    static const u8 sText_MegaHint[] = _(\" (START)\");\n"
        "                    StringAppend(txtPtr, sText_MegaHint);\n"
        "                }\n"
        "            }\n",
        "            if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))\n"
        "            {\n"
        "                // EDU_MEGA_QUESTION_173: the \" (START)\" hint was\n"
        "                // removed -- the \"Mega Evoluir?\" question is the\n"
        "                // visible path now, and the hint was truncated\n"
        "                // to \"DRAGON RAGE (S\" in the 64 px move window.\n"
        "                // The \" (MEGA)\" armed marker stays, for the\n"
        "                // START shortcut path.\n"
        "                if (gBattleStruct->megaRequested[gActiveBattler])\n"
        "                {\n"
        "                    static const u8 sText_MegaArmed[] = _(\" (MEGA)\");\n"
        "                    StringAppend(txtPtr, sText_MegaArmed);\n"
        "                }\n"
        "            }\n",
        "display: remove the truncated \" (START)\" hint",
    ),
]


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} "
            f"occurrence(s), found {found}")
    return content.replace(old, new)


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, FILE)
    pokemon = read_text(root, "src/pokemon.c")

    # --- already applied / partial state -------------------------------
    markers_present = [
        MARKER in content,
        "PlayerHandleMegaQuestionInput(void);" in content,
        "sMegaQuestionCursor" in content,
        "sMegaQuestionAnswered" in content,
    ]
    if all(markers_present):
        if "sText_MegaHint" in content:
            raise SystemExit(
                "Partial/corrupt state: marker "
                f"{MARKER} is present but the \" (START)\" hint "
                "(sText_MegaHint) is still in the file -- restore the "
                "tree and re-apply from a clean state")
        print("SKIP: Mega question already applied "
              f"({MARKER} present in {FILE})")
        return "SKIPPED"
    if any(markers_present):
        raise SystemExit(
            "Partial/corrupt state: some Mega question markers are "
            "present and some are missing -- restore the tree and "
            "re-apply from a clean state")

    # --- chain order: Mega Fatia 2 (v4) + Rayquaza must be applied ----
    missing = []
    if "megaRequested[gActiveBattler]" not in content:
        missing.append("START toggle (megaRequested) in " + FILE)
    if "sText_MegaArmed" not in content:
        missing.append("display suffix (sText_MegaArmed) in " + FILE)
    if "GetRayquazaMegaEvolutionTargetSpecies" not in content:
        missing.append("Rayquaza branch "
                       "(GetRayquazaMegaEvolutionTargetSpecies) in " + FILE)
    if "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)" \
            not in pokemon:
        missing.append("GetMegaEvolutionTargetSpecies in src/pokemon.c")
    if ("u16 GetRayquazaMegaEvolutionTargetSpecies(u16 species, "
            "const u16 *moves)") not in pokemon:
        missing.append("GetRayquazaMegaEvolutionTargetSpecies "
                       "definition in src/pokemon.c")
    if missing:
        raise SystemExit(
            "Chain order check failed: the Mega Fatia 2 (v4) + "
            "Rayquaza are not applied -- missing " + "; ".join(missing) +
            ". Apply the 1.7.2 Mega chain first; this script is a "
            "1.7.3 follow-up to it")
    print("[OK] Mega Fatia 2 (v4) + Rayquaza present (chain order)")

    patched = content
    for old, new, label in PATCHES:
        patched = replace_exact(patched, old, new, 1, label)
        print(f"[OK] {label} ({FILE})")

    if dry_run:
        print("DRY-RUN OK: 5/5 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    if patched != content:
        write_text(root, FILE, patched)
    print("Applied Mega question (1.7.3): 1 file, 5 edits "
          "(forward decls + statics + 4 functions + A-branch hook + "
          "display hint removal)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ask \"Mega Evoluir?\" (yes/no) on the move screen "
                    "(1.7.3; runs after the Mega Fatia 2 (v4) + "
                    "Rayquaza).")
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
