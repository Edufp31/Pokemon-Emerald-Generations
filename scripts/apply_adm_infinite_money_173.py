#!/usr/bin/env python3
r"""Infinite money for the "Adm" test profile (1.7.3).

Why: Eduardo's Adm save has P3000 and each Mega Stone costs
P10000, so he could not test Mega Charizard. He asked for infinite
money on the Adm account (2026-12-10 16:32 BRT).

Why a hook and not just the birth grant: the birth grant alone
(setting P999999 in AdmProfile_Grant) only helps NEW profiles.
Eduardo's save already exists -- it has the flag
FLAG_ADM_PROFILE_TEST set and P3000. A hook in the money functions
covers new and existing saves alike.

What it does (3 edits, 2 files)
--------------------------------
1. ``src/new_game.c`` -- AdmProfile_Grant(): new Adm profiles start
   at P999999 (MAX_MONEY in src/money.c; that define has no shared
   header, so the literal is used with a comment).
2. ``src/money.c`` -- IsEnoughMoney(): the Adm profile always has
   enough money, so the shop / script check never refuses a
   purchase (this is what lets the existing P3000 save buy a P10000
   stone at all).
3. ``src/money.c`` -- RemoveMoney(): for Adm, refill to MAX_MONEY
   before the normal deduction, so the balance stays at
   999999 - cost after every purchase and effectively never runs
   out.

All money spending in the game funnels through these two functions:
the shop (src/shop.c: IsEnoughMoney + RemoveMoney), the script
commands ``checkmoney`` / ``removemoney`` (src/scrcmd.c) and the
``Var0x8005`` helpers (IsEnoughForCostInVar0x8005 /
SubtractMoneyFromVar0x8005, both thin wrappers). Every other
moneyPtr in the tree is ``&gSaveBlock1Ptr->money``. The hooks are
guarded by FlagGet(FLAG_ADM_PROFILE_TEST): with the flag clear the
code path is byte-identical logic.

Known edge case, deliberately NOT patched: white-out halves the
money with a direct SetMoney in src/overworld.c, so an Adm profile
that whites out drops to P499999 on the display. The next purchase
refills to P999999 (hook 3), so money stays effectively infinite
for buying; only the displayed balance dips. Patching the white-out
would add a fourth file for a self-healing cosmetic dip.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Adm profile v2 must already be applied (marker
    EDU_PERFIL_ADM_17_V2, AdmProfile_IsAdmName and AdmProfile_Grant
    in src/new_game.c, FLAG_ADM_PROFILE_TEST in
    include/constants/flags.h). This script is a follow-up to the
    v2 script; on a tree without it the script exits 1.
  * Every anchor must occur exactly once.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_adm_infinite_money_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: chain step 48+ (after the Adm profile v2).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_ADM_INFINITE_MONEY_173"
MARKER_V2 = "EDU_PERFIL_ADM_17_V2"

# MAX_MONEY is 999999 (src/money.c). The define lives only in that
# file, so the birth grant uses the literal with a comment.
MAX_MONEY_LITERAL = 999999

# The 3 edit sites. The marker comment is part of each replacement,
# so a partial application (marker in only some files) is detected.
PATCHES: list[tuple[str, str, str, str]] = [
    # 1. Birth grant: new Adm profiles start at P999999.
    (
        "src/new_game.c",
        "    FlagSet(FLAG_ADM_PROFILE_TEST);\n"
        "\n"
        "    // Balls x99 (12/16 slots).\n",
        "    FlagSet(FLAG_ADM_PROFILE_TEST);\n"
        "\n"
        "    // EDU_ADM_INFINITE_MONEY_173: infinite money for the \"Adm\"\n"
        "    // test profile (1.7.3). New profiles start at the maximum\n"
        "    // (999999 -- MAX_MONEY in src/money.c, which has no shared\n"
        "    // header); the hooks in IsEnoughMoney/RemoveMoney keep it\n"
        "    // there, so the money effectively never runs out, in new\n"
        "    // and existing saves.\n"
        "    SetMoney(&gSaveBlock1Ptr->money, 999999);\n"
        "\n"
        "    // Balls x99 (12/16 slots).\n",
        "new_game.c AdmProfile_Grant() infinite money birth grant",
    ),
    # 2. IsEnoughMoney: Adm always has enough money.
    (
        "src/money.c",
        "bool8 IsEnoughMoney(u32 *moneyPtr, u32 cost)\n"
        "{\n"
        "    if (GetMoney(moneyPtr) >= cost)\n",
        "bool8 IsEnoughMoney(u32 *moneyPtr, u32 cost)\n"
        "{\n"
        "    // EDU_ADM_INFINITE_MONEY_173: the \"Adm\" test profile always\n"
        "    // has enough money -- the shop / script check never refuses\n"
        "    // a purchase (see RemoveMoney below, which refills to\n"
        "    // MAX_MONEY first). Existing saves with P3000 can buy a\n"
        "    // P10000 Mega Stone.\n"
        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "        return TRUE;\n"
        "\n"
        "    if (GetMoney(moneyPtr) >= cost)\n",
        "money.c IsEnoughMoney() Adm always-enough hook",
    ),
    # 3. RemoveMoney: refill to MAX_MONEY before deducting. Inserted
    # AFTER the declaration (C89: no statement before declarations).
    (
        "src/money.c",
        "    u32 toSet = GetMoney(moneyPtr);\n"
        "\n"
        "    // can't subtract more than you already have\n",
        "    u32 toSet = GetMoney(moneyPtr);\n"
        "\n"
        "    // EDU_ADM_INFINITE_MONEY_173: infinite money for the \"Adm\"\n"
        "    // test profile -- refill to MAX_MONEY before the normal\n"
        "    // deduction, so the balance stays at 999999 - cost after\n"
        "    // every purchase and effectively never runs out.\n"
        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "    {\n"
        "        SetMoney(moneyPtr, MAX_MONEY);\n"
        "        toSet = MAX_MONEY;\n"
        "    }\n"
        "\n"
        "    // can't subtract more than you already have\n",
        "money.c RemoveMoney() Adm refill-to-MAX hook",
    ),
]

TOUCHED_FILES = ("src/new_game.c", "src/money.c")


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
    contents = {rel: read_text(root, rel) for rel in TOUCHED_FILES}
    new_game = contents["src/new_game.c"]
    money = contents["src/money.c"]

    # --- already applied / partial state -------------------------------
    marker_sites = (
        MARKER in new_game,
        MARKER in money,
    )
    if all(marker_sites):
        print("SKIP: Adm infinite money already applied "
              "(EDU_ADM_INFINITE_MONEY_173 present in new_game.c and "
              "money.c)")
        return "SKIPPED"
    if any(marker_sites):
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present in new_game.c={marker_sites[0]}, "
            f"money.c={marker_sites[1]} -- restore the tree and "
            "re-apply from a clean state")

    # --- chain order: Adm profile v2 must be applied -------------------
    flags = read_text(root, "include/constants/flags.h")
    missing = []
    if MARKER_V2 not in new_game:
        missing.append(f"marker {MARKER_V2} in src/new_game.c")
    if "AdmProfile_IsAdmName" not in new_game:
        missing.append("AdmProfile_IsAdmName in src/new_game.c")
    if "AdmProfile_Grant" not in new_game:
        missing.append("AdmProfile_Grant in src/new_game.c")
    if "FLAG_ADM_PROFILE_TEST" not in flags:
        missing.append("FLAG_ADM_PROFILE_TEST in "
                       "include/constants/flags.h")
    if missing:
        raise SystemExit(
            "Chain order check failed: the Adm profile v2 is not "
            "applied -- missing " + "; ".join(missing) +
            ". Apply apply_perfil_adm_17_v2.py first; this script is "
            "chain step 48+ (after the Adm profile v2)")
    print("[OK] Adm profile v2 present (chain order)")

    # MAX_MONEY must be the expected value -- the birth grant hardcodes
    # the same number, so drift here would silently desync them.
    if f"#define MAX_MONEY {MAX_MONEY_LITERAL}" not in money:
        raise SystemExit(
            "Constant drift: #define MAX_MONEY "
            f"{MAX_MONEY_LITERAL} not found in src/money.c -- the birth "
            "grant hardcodes this value; check the tree before applying")
    print(f"[OK] MAX_MONEY is {MAX_MONEY_LITERAL} in src/money.c")

    patched = dict(contents)
    for relative, old, new, label in PATCHES:
        patched[relative] = replace_exact(
            patched[relative], old, new, 1, label)
        print(f"[OK] {label} ({relative})")

    if dry_run:
        print("DRY-RUN OK: 3/3 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for relative in TOUCHED_FILES:
        if patched[relative] != contents[relative]:
            write_text(root, relative, patched[relative])
    print("Applied Adm infinite money (1.7.3): 2 files, 3 edits "
          "(birth grant P999999 + IsEnoughMoney + RemoveMoney hooks)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply infinite money for the Adm test profile "
                    "(1.7.3; runs after the Adm profile v2).")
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
