#!/usr/bin/env python3
r"""Test profile "Adm" v2 -- case-insensitive name check (1.7).

Why v2: the v1 check was exact, case-sensitive "Adm"
(`StringCompare(gSaveBlock2Ptr->playerName, sText_Adm)`). Eduardo
typed "ADM" -- the menu font is all-caps, so the name looks
uppercase on screen -- and the grant (items + PC + no level cap +
infinite Rare Candy) never fired. The v2 check accepts "Adm" in ANY
case ("Adm", "ADM", "adm", "aDm", ...). Everything else about the
profile is unchanged (see
grafica-18/perfil-adm/VERIFICACAO-PERFIL-ADM-17.md for the v1
design: 247-item curation, PC 1-411, flag 0x28F, cap bypass, Rare
Candy). Design + verification of v2:
grafica-18/scratch-adm-case/VERIFICACAO-ADM-CASE-V2.md.

How the check works
-------------------
The player name is stored in charmap bytes (charmap.txt: 'A'=0xBB,
'D'=0xBE, 'M'=0xC7, 'a'=0xD5, 'd'=0xD8, 'm'=0xE1, EOS=0xFF), so a
plain ASCII fold would be wrong. The check compares each of the 3
letters against the uppercase AND lowercase charmap forms, using two
static arrays built with _() (the same pattern v1 used for sText_Adm
-- _() expands to a braced initializer and cannot be a function
argument). The 4th byte must be EOS, so longer names ("Admx") do
not match. No strcasecmp: agbcc's libc may not provide it, and a
charmap-aware per-letter test is exact anyway.

Two application modes (the script picks the right one)
------------------------------------------------------
* UPGRADE -- the tree already has v1 applied (marker
  EDU_PERFIL_ADM_17 in all 4 files). Only src/new_game.c changes:
  the sText_Adm line is replaced by the two arrays + the
  AdmProfile_IsAdmName() helper, and the StringCompare call becomes
  a call to the helper. The flag, the grant, the cap bypass and the
  Rare Candy edit are untouched. This is the state the CI produces
  when the workflow runs v1 (step 48) and then v2.
* FRESH -- the tree has no Adm code at all (no marker anywhere).
  The full profile is installed, identical to v1 except the grant
  uses the case-insensitive check from the start and no
  string_util.h include is added (nothing uses StringCompare
  any more). This is the state the CI produces if the workflow's
  Adm step points at v2 instead of v1.
* Second run in either mode: SKIP, exit 0, nothing written.
* Marker in only some files, or the v2 marker without the helper:
  exit 1, nothing written (partial / corrupt state).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * UPGRADE: the two v1 anchors in src/new_game.c (the sText_Adm
    line and the StringCompare line) must each occur exactly once,
    and the new v2 identifiers must not exist yet.
  * FRESH: same preconditions as v1 -- the level-cap marker
    EDU_BADGE_LEVEL_CAP_V165 must be PRESENT in src/battle_setup.c
    (this script is chain step 48 and runs AFTER the level cap);
    every anchor must occur exactly once; the free flag 0x28F must
    be used nowhere else; item/species constants, pocket capacities
    and slot counts are re-measured from the tree headers and
    asserted before patching.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_perfil_adm_17_v2.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: chain step 48 (Adm), replacing or following v1.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER_V1 = "EDU_PERFIL_ADM_17"
MARKER_V2 = "EDU_PERFIL_ADM_17_V2"
CAP_MARKER = "EDU_BADGE_LEVEL_CAP_V165"

# Held / evolution items granted x1 (23). Everything else in the
# ITEMS pocket is granted by ID range inside AdmProfile_Grant().
HELD_ITEMS = (
    "ITEM_BRIGHT_POWDER", "ITEM_WHITE_HERB", "ITEM_MACHO_BRACE",
    "ITEM_EXP_SHARE", "ITEM_QUICK_CLAW", "ITEM_SOOTHE_BELL",
    "ITEM_MENTAL_HERB", "ITEM_CHOICE_BAND", "ITEM_KINGS_ROCK",
    "ITEM_AMULET_COIN", "ITEM_SOUL_DEW", "ITEM_DEEP_SEA_TOOTH",
    "ITEM_DEEP_SEA_SCALE", "ITEM_EVERSTONE", "ITEM_FOCUS_BAND",
    "ITEM_LUCKY_EGG", "ITEM_SCOPE_LENS", "ITEM_METAL_COAT",
    "ITEM_LEFTOVERS", "ITEM_DRAGON_SCALE", "ITEM_LIGHT_BALL",
    "ITEM_UP_GRADE", "ITEM_SHELL_BELL",
)

# (label, first item, last item, quantity, pocket slots used)
GRANT_RANGES = (
    ("balls", "ITEM_MASTER_BALL", "ITEM_PREMIER_BALL", 99),
    ("berries", "ITEM_CHERI_BERRY", "ITEM_ENIGMA_BERRY", 99),
    ("tmhm", "ITEM_TM01", "ITEM_HM08", 1),
    ("key items", "ITEM_MACH_BIKE", "ITEM_DEVON_SCOPE", 1),
    ("medicines", "ITEM_POTION", "ITEM_LAVA_COOKIE", 99),
    ("shards", "ITEM_RED_SHARD", "ITEM_GREEN_SHARD", 99),
    ("vitamins", "ITEM_HP_UP", "ITEM_PP_MAX", 99),
    ("battle X", "ITEM_GUARD_SPEC", "ITEM_X_SPEED", 99),
    ("repels", "ITEM_SUPER_REPEL", "ITEM_REPEL", 99),
    ("evo stones", "ITEM_SUN_STONE", "ITEM_LEAF_STONE", 99),
    ("mega stones", "ITEM_BLAZIKENITE", "ITEM_LATIOSITE", 1),
)

# Single items granted (name, quantity). Sacred Ash and Heart Scale.
GRANT_SINGLES = (("ITEM_SACRED_ASH", 99), ("ITEM_HEART_SCALE", 99))

# Expected constant values, re-measured from the tree at check time.
EXPECTED_ITEM_IDS = {
    "ITEM_MASTER_BALL": 1, "ITEM_PREMIER_BALL": 12,
    "ITEM_POTION": 13, "ITEM_LAVA_COOKIE": 38,
    "ITEM_SACRED_ASH": 45, "ITEM_RED_SHARD": 48,
    "ITEM_GREEN_SHARD": 51, "ITEM_HP_UP": 63,
    "ITEM_RARE_CANDY": 68, "ITEM_PP_MAX": 71,
    "ITEM_GUARD_SPEC": 73, "ITEM_X_SPEED": 77,
    "ITEM_SUPER_REPEL": 83, "ITEM_REPEL": 86,
    "ITEM_SUN_STONE": 93, "ITEM_LEAF_STONE": 98,
    "ITEM_HEART_SCALE": 111, "ITEM_CHERI_BERRY": 133,
    "ITEM_ENIGMA_BERRY": 175, "ITEM_MACH_BIKE": 259,
    "ITEM_10B": 267, "ITEM_DEVON_SCOPE": 288,
    "ITEM_TM01": 289, "ITEM_HM08": 346,
    "ITEM_BLAZIKENITE": 379, "ITEM_LATIOSITE": 418,
}
EXPECTED_SPECIES_IDS = {
    "SPECIES_BULBASAUR": 1, "SPECIES_CHIMECHO": 411,
    "SPECIES_DEOXYS_SPEED": 412, "SPECIES_EGG": 415,
}
EXPECTED_POCKET_CAPACITIES = {
    "BAG_ITEMS_COUNT": 120, "BAG_KEYITEMS_COUNT": 30,
    "BAG_POKEBALLS_COUNT": 16, "BAG_TMHM_COUNT": 64,
    "BAG_BERRIES_COUNT": 46,
}
# ITEMS pocket: medicines 26 + Sacred Ash 1 + shards 4 + vitamins 9 +
# battle 5 + repels 4 + evo stones 6 + Heart Scale 1 + held 23 +
# Mega Stones 40 = 119/120 (1 spare slot).
EXPECTED_ITEMS_SLOTS = 119
# PC: species 1-411 in 14 boxes x 30 = 420 slots.
EXPECTED_PC_MONS = 411
TOTAL_BOXES_SLOTS = 14 * 30

# Case-insensitive name check (v2). The two arrays are the charmap
# forms of "ADM" and "adm" (charmap.txt: A=0xBB, D=0xBE, M=0xC7,
# a=0xD5, d=0xD8, m=0xE1); _() builds them the same way v1 built
# sText_Adm, so no hardcoded bytes and no ASCII assumption.
NAME_CHECK_V2 = r"""static const u8 sText_AdmUpper[] = _("ADM");
static const u8 sText_AdmLower[] = _("adm");

// EDU_PERFIL_ADM_17_V2: case-insensitive "Adm" check. The v1 check
// was exact "Adm" only; Eduardo typed "ADM" (the menu font is
// all-caps) and the grant never fired. The player name is stored in
// charmap bytes, so each letter is accepted in either case; the 4th
// byte must be EOS so longer names ("Admx") do not match.
static bool8 AdmProfile_IsAdmName(const u8 *name)
{
    u8 i;

    for (i = 0; i < 3; i++)
    {
        if (name[i] != sText_AdmUpper[i] && name[i] != sText_AdmLower[i])
            return FALSE;
    }
    return name[3] == EOS;
}
"""

GRANT_FUNCTION_V2 = r"""// EDU_PERFIL_ADM_17_V2: test profile "Adm" (1.7, passo 48, v2).
// Held / evolution items granted x1 (23). The rest of the ITEMS
// pocket is granted by ID range below; the full list and counts are
// in grafica-18/perfil-adm/VERIFICACAO-PERFIL-ADM-17.md.
static const u16 sAdmHeldItems[] =
{
    ITEM_BRIGHT_POWDER, ITEM_WHITE_HERB, ITEM_MACHO_BRACE,
    ITEM_EXP_SHARE, ITEM_QUICK_CLAW, ITEM_SOOTHE_BELL,
    ITEM_MENTAL_HERB, ITEM_CHOICE_BAND, ITEM_KINGS_ROCK,
    ITEM_AMULET_COIN, ITEM_SOUL_DEW, ITEM_DEEP_SEA_TOOTH,
    ITEM_DEEP_SEA_SCALE, ITEM_EVERSTONE, ITEM_FOCUS_BAND,
    ITEM_LUCKY_EGG, ITEM_SCOPE_LENS, ITEM_METAL_COAT,
    ITEM_LEFTOVERS, ITEM_DRAGON_SCALE, ITEM_LIGHT_BALL,
    ITEM_UP_GRADE, ITEM_SHELL_BELL,
};

// EDU_PERFIL_ADM_17_V2
// Birth grant for the "Adm" test profile. Checked exactly once, here:
// the player name is already final (the naming screen wrote
// gSaveBlock2Ptr->playerName before CB2_NewGame ran NewGameInitData;
// src/main_menu.c: DoNamingScreen ->
// CB2_NewGameBirchSpeech_ReturnFromNamingScreen -> CB2_NewGame).
// Runs at the end of NewGameInitData, after ClearBag(),
// NewGameInitPCItems() and InitEventData(), so the bag is empty and
// the flag is not wiped by the clears. Everything else in the game
// reads FLAG_ADM_PROFILE_TEST, never the name. The name check is
// case-insensitive (v2): "Adm", "ADM", "adm", ... all match.
""" + NAME_CHECK_V2 + r"""
static void AdmProfile_Grant(void)
{
    u16 item;
    u16 species;
    u8 i;

    if (!AdmProfile_IsAdmName(gSaveBlock2Ptr->playerName))
        return;

    FlagSet(FLAG_ADM_PROFILE_TEST);

    // Balls x99 (12/16 slots).
    for (item = ITEM_MASTER_BALL; item <= ITEM_PREMIER_BALL; item++)
        AddBagItem(item, 99);

    // Berries x99 (43/46 slots).
    for (item = ITEM_CHERI_BERRY; item <= ITEM_ENIGMA_BERRY; item++)
        AddBagItem(item, 99);

    // TMs/HMs x1 (58/64 slots).
    for (item = ITEM_TM01; item <= ITEM_HM08; item++)
        AddBagItem(item, 1);

    // Hoenn key items x1 (29/30 slots). ITEM_10B (267) is a dummy in
    // POCKET_ITEMS, not a key item -- skipped.
    for (item = ITEM_MACH_BIKE; item <= ITEM_DEVON_SCOPE; item++)
    {
        if (item != ITEM_10B)
            AddBagItem(item, 1);
    }

    // ITEMS pocket x99 consumables (119/120 slots with the held items
    // and Mega Stones below): medicines 13-38, Sacred Ash, shards,
    // vitamins (incl. Rare Candy), battle X items, repels, evo
    // stones, Heart Scale.
    for (item = ITEM_POTION; item <= ITEM_LAVA_COOKIE; item++)
        AddBagItem(item, 99);
    AddBagItem(ITEM_SACRED_ASH, 99);
    for (item = ITEM_RED_SHARD; item <= ITEM_GREEN_SHARD; item++)
        AddBagItem(item, 99);
    for (item = ITEM_HP_UP; item <= ITEM_PP_MAX; item++)
        AddBagItem(item, 99);
    for (item = ITEM_GUARD_SPEC; item <= ITEM_X_SPEED; item++)
        AddBagItem(item, 99);
    for (item = ITEM_SUPER_REPEL; item <= ITEM_REPEL; item++)
        AddBagItem(item, 99);
    for (item = ITEM_SUN_STONE; item <= ITEM_LEAF_STONE; item++)
        AddBagItem(item, 99);
    AddBagItem(ITEM_HEART_SCALE, 99);

    // Held / evolution items x1 (23).
    for (i = 0; i < ARRAY_COUNT(sAdmHeldItems); i++)
        AddBagItem(sAdmHeldItems[i], 1);

    // Mega Stones x1 (40).
    for (item = ITEM_BLAZIKENITE; item <= ITEM_LATIOSITE; item++)
        AddBagItem(item, 1);

    // PC: every base species 1-411, level 100, all IVs 31, OT "Adm"
    // (CreateBoxMon copies gSaveBlock2Ptr->playerName as the OT name
    // and the player's trainer ID with OT_ID_PLAYER_ID; the level-up
    // moveset to level 100 is automatic via GiveBoxMonInitialMoveset).
    // 411 mons in 420 slots.
    for (species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++)
        CreateBoxMonAt((species - 1) / IN_BOX_COUNT, (species - 1) % IN_BOX_COUNT, species, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
}

"""

# FRESH mode: full install (v1's 6 edits, minus the string_util.h
# include -- nothing uses StringCompare any more -- and with the v2
# grant function). Same anchors as v1, same files.
PATCHES_FRESH: list[tuple[str, str, str, str]] = [
    # 1. Flag alias: FLAG_ADM_PROFILE_TEST = free flag 0x28F.
    (
        "include/constants/flags.h",
        "#define FLAG_UNUSED_0x28F  0x28F // Unused Flag\n",
        "#define FLAG_UNUSED_0x28F  0x28F // Unused Flag\n"
        "// EDU_PERFIL_ADM_17_V2: alias of the free flag above -- the \"Adm\"\n"
        "// test profile state (1.7, passo 48, v2). Set once at birth in\n"
        "// NewGameInitData when the player name is \"Adm\" in any case;\n"
        "// read by GetBadgeLevelCap() and ItemUseCB_RareCandy().\n"
        "// No SaveBlock2 change.\n"
        "#define FLAG_ADM_PROFILE_TEST FLAG_UNUSED_0x28F\n",
        "flags.h FLAG_ADM_PROFILE_TEST alias",
    ),
    # 2. Grant tables + function, before NewGameInitData().
    (
        "src/new_game.c",
        "void NewGameInitData(void)\n{\n",
        GRANT_FUNCTION_V2 + "void NewGameInitData(void)\n{\n",
        "new_game.c AdmProfile_Grant() v2",
    ),
    # 3. Call the grant at the end of NewGameInitData(), after every clear.
    (
        "src/new_game.c",
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);\n"
        "    hardPrev ? FlagSet(FLAG_HARD) : FlagClear(FLAG_HARD);\n"
        "}\n",
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);\n"
        "    hardPrev ? FlagSet(FLAG_HARD) : FlagClear(FLAG_HARD);\n"
        "\n"
        "    // EDU_PERFIL_ADM_17_V2: birth grant for the \"Adm\" test profile\n"
        "    // (last step of NewGameInitData, after every clear above).\n"
        "    AdmProfile_Grant();\n"
        "}\n",
        "new_game.c AdmProfile_Grant() call",
    ),
    # 4. Level cap bypass: Adm always caps at 100. Inserted after the
    # declarations (C89: no statement before the declarations) and
    # before the first check, so every consumer is covered.
    (
        "src/battle_setup.c",
        "    u8 badges = 0;\n"
        "    u8 i;\n"
        "\n"
        "    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n",
        "    u8 badges = 0;\n"
        "    u8 i;\n"
        "\n"
        "    // EDU_PERFIL_ADM_17_V2: the \"Adm\" test profile has no badge level cap.\n"
        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "        return 100;\n"
        "\n"
        "    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n",
        "battle_setup.c GetBadgeLevelCap() Adm bypass",
    ),
    # 5. Rare Candy infinite: skip the RemoveBagItem for Adm. The call
    # site is pinned by the preceding UpdateMonDisplayInfoAfterRareCandy
    # line because the RemoveBagItem line alone occurs 5x in this file.
    (
        "src/party_menu.c",
        "        UpdateMonDisplayInfoAfterRareCandy(gPartyMenu.slotId, mon);\n"
        "        RemoveBagItem(gSpecialVar_ItemId, 1);\n",
        "        UpdateMonDisplayInfoAfterRareCandy(gPartyMenu.slotId, mon);\n"
        "        // EDU_PERFIL_ADM_17_V2: infinite Rare Candy for the \"Adm\" test profile.\n"
        "        if (!FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "            RemoveBagItem(gSpecialVar_ItemId, 1);\n",
        "party_menu.c ItemUseCB_RareCandy infinite Rare Candy",
    ),
]

# UPGRADE mode: only the name check changes (src/new_game.c).
PATCHES_UPGRADE: list[tuple[str, str, str, str]] = [
    # 1. Replace the v1 exact-match array with the two case arrays +
    # the case-insensitive helper.
    (
        "src/new_game.c",
        'static const u8 sText_Adm[] = _("Adm");\n',
        NAME_CHECK_V2,
        "new_game.c AdmProfile_IsAdmName() v2 check",
    ),
    # 2. Call the helper instead of StringCompare.
    (
        "src/new_game.c",
        "    if (StringCompare(gSaveBlock2Ptr->playerName, sText_Adm) != 0)\n"
        "        return;\n",
        "    if (!AdmProfile_IsAdmName(gSaveBlock2Ptr->playerName))\n"
        "        return;\n",
        "new_game.c AdmProfile_Grant() v2 call",
    ),
]

# New identifiers; they must not exist yet in the touched files.
NEW_IDENTIFIERS_FRESH = (
    "FLAG_ADM_PROFILE_TEST",
    "AdmProfile_Grant",
    "sAdmHeldItems",
    "sText_AdmUpper",
    "sText_AdmLower",
    "AdmProfile_IsAdmName",
)
NEW_IDENTIFIERS_UPGRADE = (
    "sText_AdmUpper",
    "sText_AdmLower",
    "AdmProfile_IsAdmName",
)

TOUCHED_FILES = (
    "include/constants/flags.h",
    "src/new_game.c",
    "src/battle_setup.c",
    "src/party_menu.c",
)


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


def parse_defines(text: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for match in re.finditer(r"#define\s+(\w+)\s+(\d+)", text):
        out[match.group(1)] = int(match.group(2))
    return out


def check_constants(root: Path) -> None:
    """Re-measure the anchors the curation depends on; fail-high."""
    items = parse_defines(read_text(root, "include/constants/items.h"))
    for name, expected in EXPECTED_ITEM_IDS.items():
        if items.get(name) != expected:
            raise SystemExit(
                f"Constant drift: {name} is {items.get(name)}, "
                f"expected {expected} (include/constants/items.h)")
    species = parse_defines(read_text(root, "include/constants/species.h"))
    for name, expected in EXPECTED_SPECIES_IDS.items():
        if species.get(name) != expected:
            raise SystemExit(
                f"Constant drift: {name} is {species.get(name)}, "
                f"expected {expected} (include/constants/species.h)")
    capacities = parse_defines(
        read_text(root, "include/constants/global.h"))
    for name, expected in EXPECTED_POCKET_CAPACITIES.items():
        if capacities.get(name) != expected:
            raise SystemExit(
                f"Capacity drift: {name} is {capacities.get(name)}, "
                f"expected {expected} (include/constants/global.h)")

    # Slot counts, computed from the same ranges the C code loops over.
    slots = {"balls": 0, "berries": 0, "tmhm": 0, "key items": 0,
             "items": 0}
    for label, first, last, _qty in GRANT_RANGES:
        count = items[last] - items[first] + 1
        if label in ("balls", "berries", "tmhm"):
            slots[label] = count
        elif label == "key items":
            # ITEM_10B (267) is a dummy in POCKET_ITEMS, not a key item.
            slots[label] = count - 1
        else:  # medicines, shards, vitamins, battle, repels, stones, mega
            slots["items"] += count
    slots["items"] += len(GRANT_SINGLES) + len(HELD_ITEMS)
    checks = (
        ("balls", slots["balls"], capacities["BAG_POKEBALLS_COUNT"]),
        ("berries", slots["berries"], capacities["BAG_BERRIES_COUNT"]),
        ("tmhm", slots["tmhm"], capacities["BAG_TMHM_COUNT"]),
        ("key items", slots["key items"], capacities["BAG_KEYITEMS_COUNT"]),
        ("items", slots["items"], capacities["BAG_ITEMS_COUNT"]),
    )
    for label, used, capacity in checks:
        if used > capacity:
            raise SystemExit(
                f"Grant overflow: {label} pocket needs {used} slots, "
                f"capacity is {capacity}")
    if slots["items"] != EXPECTED_ITEMS_SLOTS:
        raise SystemExit(
            f"Grant drift: ITEMS pocket needs {slots['items']} slots, "
            f"expected {EXPECTED_ITEMS_SLOTS}")
    print(f"[OK] pockets: balls {slots['balls']}/16, berries "
          f"{slots['berries']}/46, tmhm {slots['tmhm']}/64, key "
          f"{slots['key items']}/30, items {slots['items']}/120")

    # PC: species 1-411 in 14 boxes x 30.
    if species["SPECIES_CHIMECHO"] - species["SPECIES_BULBASAUR"] + 1 \
            != EXPECTED_PC_MONS:
        raise SystemExit("Grant drift: PC species range is not 411 mons")
    if EXPECTED_PC_MONS > TOTAL_BOXES_SLOTS:
        raise SystemExit("Grant overflow: 411 mons do not fit 420 PC slots")
    print(f"[OK] PC: {EXPECTED_PC_MONS} mons in {TOTAL_BOXES_SLOTS} slots")

    # ITEM_10B really is a dummy in POCKET_ITEMS (its exclusion from
    # the key-items loop depends on it); Rare Candy really is ITEMS.
    data_items = read_text(root, "src/data/items.h")

    def pocket_of(item: str) -> str:
        match = re.search(
            r"\[" + re.escape(item) + r"\]\s*=\s*\{([^}]*)\}",
            data_items, re.S)
        if not match:
            raise SystemExit(f"Item entry not found in src/data/items.h: "
                             f"{item}")
        pocket = re.search(r"\.pocket\s*=\s*(POCKET_\w+)", match.group(1))
        if not pocket:
            raise SystemExit(f"No .pocket in src/data/items.h for {item}")
        return pocket.group(1)

    if pocket_of("ITEM_10B") != "POCKET_ITEMS":
        raise SystemExit("Drift: ITEM_10B is no longer a POCKET_ITEMS dummy")
    if pocket_of("ITEM_RARE_CANDY") != "POCKET_ITEMS":
        raise SystemExit("Drift: ITEM_RARE_CANDY is no longer POCKET_ITEMS")
    tmhm_entries = len(re.findall(r"\.pocket\s*=\s*POCKET_TM_HM",
                                  data_items))
    if tmhm_entries != 58:
        raise SystemExit(
            f"Drift: {tmhm_entries} POCKET_TM_HM entries in "
            f"src/data/items.h, expected 58")
    print("[OK] ITEM_10B is a POCKET_ITEMS dummy; Rare Candy is POCKET_ITEMS; "
          "58 TM/HM entries")


def patch(root: Path, dry_run: bool) -> str:
    contents = {rel: read_text(root, rel) for rel in TOUCHED_FILES}
    new_game = contents["src/new_game.c"]

    # --- mode detection -------------------------------------------------
    v2_marker = MARKER_V2 in new_game
    v2_helper = "AdmProfile_IsAdmName" in new_game
    if v2_marker or v2_helper:
        if v2_marker and v2_helper:
            print("SKIP: Adm profile v2 already applied "
                  "(case-insensitive check present)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt v2 state: marker "
            f"{MARKER_V2} present={v2_marker}, helper present={v2_helper} "
            "in src/new_game.c -- restore the tree and re-apply from a "
            "clean state")

    v1_in = {rel: MARKER_V1 in contents[rel] for rel in TOUCHED_FILES}
    if all(v1_in.values()):
        mode = "UPGRADE"
    elif not any(v1_in.values()):
        mode = "FRESH"
    else:
        raise SystemExit(
            "Partial v1 application detected: marker "
            f"{MARKER_V1} present in "
            f"{', '.join(r for r, v in v1_in.items() if v)} but missing in "
            f"{', '.join(r for r, v in v1_in.items() if not v)} -- "
            "restore the tree and re-apply from a clean state")
    print(f"Mode: {mode}")

    if mode == "UPGRADE":
        # The v1 grant must be intact: the flag alias and the grant
        # function have to be there, otherwise the tree is not a
        # clean v1 state.
        if "FLAG_ADM_PROFILE_TEST" not in contents[
                "include/constants/flags.h"]:
            raise SystemExit(
                "Upgrade check failed: FLAG_ADM_PROFILE_TEST not found "
                "in include/constants/flags.h -- not a clean v1 state")
        if "AdmProfile_Grant" not in new_game:
            raise SystemExit(
                "Upgrade check failed: AdmProfile_Grant not found in "
                "src/new_game.c -- not a clean v1 state")
        for ident in NEW_IDENTIFIERS_UPGRADE:
            if ident in new_game:
                raise SystemExit(
                    "Patch safety check failed: identifier "
                    f"{ident} already present in src/new_game.c")
        patched = dict(contents)
        for relative, old, new, label in PATCHES_UPGRADE:
            patched[relative] = replace_exact(
                patched[relative], old, new, 1, label)
            print(f"[OK] {label} ({relative})")
        if dry_run:
            print("DRY-RUN OK: UPGRADE -- 2/2 v1 anchors match exactly "
                  "once; nothing was written")
            return "DRY-RUN OK"
        write_text(root, "src/new_game.c", patched["src/new_game.c"])
        print("Applied Adm profile v2 (UPGRADE): 1 file, 2 edits "
              "(case-insensitive name check)")
        return "APPLIED"

    # --- FRESH mode: full install, v1 preconditions ---------------------
    if CAP_MARKER not in contents["src/battle_setup.c"]:
        raise SystemExit(
            "Chain order check failed: level-cap marker "
            f"{CAP_MARKER} not found in src/battle_setup.c -- apply the "
            "level cap first; this script is chain step 48 (last)")

    # The free flag must be used nowhere else in the touched files.
    flags = contents["include/constants/flags.h"]
    if flags.count("FLAG_UNUSED_0x28F") != 1:
        raise SystemExit(
            "Patch safety check failed: FLAG_UNUSED_0x28F must occur "
            "exactly once (its #define) in include/constants/flags.h, "
            f"found {flags.count('FLAG_UNUSED_0x28F')}")
    for relative, content in contents.items():
        if relative == "include/constants/flags.h":
            continue
        if "FLAG_UNUSED_0x28F" in content:
            raise SystemExit(
                "Patch safety check failed: FLAG_UNUSED_0x28F already "
                f"used in {relative}")

    # Collision guard: the new identifiers must not exist yet.
    for relative, content in contents.items():
        for ident in NEW_IDENTIFIERS_FRESH:
            if ident in content:
                raise SystemExit(
                    f"Patch safety check failed: identifier {ident} "
                    f"already present in {relative}")

    check_constants(root)

    patched = dict(contents)
    for relative, old, new, label in PATCHES_FRESH:
        patched[relative] = replace_exact(
            patched[relative], old, new, 1, label)
        print(f"[OK] {label} ({relative})")

    if dry_run:
        print("DRY-RUN OK: FRESH -- 5/5 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for relative in TOUCHED_FILES:
        if patched[relative] != contents[relative]:
            write_text(root, relative, patched[relative])
    print("Applied Adm profile v2 (FRESH): 4 files, 5 edits "
          "(flag alias + grant + cap bypass + infinite Rare Candy)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply the Adm test profile v2 (case-insensitive "
                    "name check; 1.7, chain step 48).")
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
