#!/usr/bin/env python3
r"""Test profile "Adm" for Pokemon Emerald: Generations (1.7, passo 48).

A player who names the character exactly "Adm" is born with every
useful Hoenn item, every base species (1-411) in the PC at level 100,
no badge level cap, and infinite Rare Candies. Eduardo's idea
(2026-12-09 17:59 BRT), extra requirements 18:00 BRT (no level cap,
infinite Rare Candy), version decided by Eduardo 17:59 BRT: 1.7, as
the LAST step of the chain. Design + verification:
grafica-18/perfil-adm/VERIFICACAO-PERFIL-ADM-17.md (read it first).

How it works
------------
* The name is checked exactly once, at birth, in NewGameInitData()
  (src/new_game.c), against sText_Adm ("Adm" -- a static u8 array,
  because _() expands to a braced initializer and cannot be a
  function argument). The name is already final there: the naming
  screen wrote gSaveBlock2Ptr->playerName before CB2_NewGame ran
  NewGameInitData (src/main_menu.c: DoNamingScreen ->
  CB2_NewGameBirchSpeech_ReturnFromNamingScreen -> CB2_NewGame).
  The grant runs at the end of NewGameInitData, after ClearBag(),
  NewGameInitPCItems() and InitEventData(), so the bag is empty and
  the flag is not wiped by the clears.
* State lives in FLAG_ADM_PROFILE_TEST, an alias of the free flag
  FLAG_UNUSED_0x28F (include/constants/flags.h). Verified free in
  the chain-final tree: 0 uses outside flags.h, and the Mega Fatia 3
  v4 script explicitly does not touch flags.h (Mega ownership is by
  item possession, not flags). The cap bypass and the Rare Candy
  read the FLAG, never the name. No SaveBlock2 layout change.
* Items ("all useful Hoenn items", curated -- literally all do NOT
  fit: POCKET_ITEMS has 247 entries vs 120 slots):
    - Balls 1-12 x99 (12/16 slots), Berries 133-175 x99 (43/46),
      TMs 289-338 + HMs 339-346 x1 (58/64),
      Hoenn key items 259-288 x1 (29/30 -- ITEM_10B (267) is a dummy
      in POCKET_ITEMS, not a key item, so it is skipped),
      ITEMS pocket x99 consumables + x1 held/Mega (119/120 slots):
      medicines 13-38, Sacred Ash, shards 48-51, vitamins 63-71
      (incl. Rare Candy 68), battle X items 73-77, repels 83-86,
      evo stones 93-98, Heart Scale, 23 held/evolution items,
      Mega Stones 379-418 x1 (40).
    Excluded: dummies ITEM_0xx, mails, sellables (Tiny Mushroom
    etc.), FRLG 347-378 (DexNav 378 is already given in the story),
    type-boost held items 203-217, contest scarves, flutes, Berry
    Juice, Shoal Salt/Shell, Cleanse Tag, Smoke Ball, Silver Powder,
    incenses 220-221, Lucky Punch, Metal Powder, Thick Club, Stick,
    Brick Piece, X Accuracy / X Special, Poke Doll, Fluffy Tail.
    Cut priority, if the pocket ever overflows: Mega Stones >
    medicines > Rare Candy > evo stones > evolution/held > battle.
  The PC keeps only the vanilla starter items (NewGameInitPCItems:
  Potion x1); the Adm grant adds no PC items.
* PC Pokemon: species 1-411, one of each, straight into the boxes
  in order via CreateBoxMonAt, level 100, all IVs 31 (fixedIV 31 <
  USE_RANDOM_IVS 32), OT "Adm" (CreateBoxMon copies
  gSaveBlock2Ptr->playerName as the OT name and the player's trainer
  ID with OT_ID_PLAYER_ID), level-up moveset to level 100 automatic
  via GiveBoxMonInitialMoveset. 411 mons in 420 slots (14 boxes x 30).
  Deoxys forms 412-414, EGG 415 and Megas 416-455 are OUT. The
  starter is given normally afterwards -- the grant is additive.
* Level cap: `if (FlagGet(FLAG_ADM_PROFILE_TEST)) return 100;` at
  the top of GetBadgeLevelCap() (src/battle_setup.c). Every consumer
  (EXP clamp, cap message, EXP bar, Rare Candy gate, daycare,
  summary) goes through it, so one bypass covers them all.
* Rare Candy infinite: the RemoveBagItem in ItemUseCB_RareCandy
  (src/party_menu.c) is skipped for Adm, plus 99 seeded at birth.
  The cap gate already lets Adm use it (cap 100), so no gate change.
* Permanent easter egg: any save named "Adm" gets everything.
  Intentional, Eduardo's decision.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The level-cap marker EDU_BADGE_LEVEL_CAP_V165 must be PRESENT in
    src/battle_setup.c -- this script is chain step 48 and runs
    AFTER the level cap. Missing marker = wrong order, exit 1,
    nothing written.
  * Every anchor below must occur exactly once in its file. All
    replacements are computed in memory first; nothing is written
    until all of them check out.
  * The marker EDU_PERFIL_ADM_17 must be absent (second run prints
    SKIP and exits 0 without changing anything).
  * The new identifiers must not already exist anywhere in the
    touched files (collision guard).
  * Item/species constant values, pocket capacities and the curated
    slot counts are re-measured from the tree headers and asserted
    before patching (fail-high on a tree that drifted).

Usage: apply_perfil_adm_17.py [--dry-run] --repo <repo>
  --dry-run: verify every anchor and constant, print what would
  change, exit 0 without modifying any file.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: LAST step of the 1.7 chain (passo 48), after
  the level cap (and after every other chain step -- no earlier step
  touches new_game.c, battle_setup.c, party_menu.c or flags.h).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_PERFIL_ADM_17"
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
# Slot counts are asserted against the pocket capacities below.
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

GRANT_FUNCTION = r"""// EDU_PERFIL_ADM_17: test profile "Adm" (1.7, passo 48). Held /
// evolution items granted x1 (23). The rest of the ITEMS pocket is
// granted by ID range below; the full list and counts are in
// grafica-18/perfil-adm/VERIFICACAO-PERFIL-ADM-17.md.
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

// EDU_PERFIL_ADM_17
// Birth grant for the "Adm" test profile. Checked exactly once, here:
// the player name is already final (the naming screen wrote
// gSaveBlock2Ptr->playerName before CB2_NewGame ran NewGameInitData;
// src/main_menu.c: DoNamingScreen ->
// CB2_NewGameBirchSpeech_ReturnFromNamingScreen -> CB2_NewGame).
// Runs at the end of NewGameInitData, after ClearBag(),
// NewGameInitPCItems() and InitEventData(), so the bag is empty and
// the flag is not wiped by the clears. Everything else in the game
// reads FLAG_ADM_PROFILE_TEST, never the name.
static const u8 sText_Adm[] = _("Adm");

static void AdmProfile_Grant(void)
{
    u16 item;
    u16 species;
    u8 i;

    if (StringCompare(gSaveBlock2Ptr->playerName, sText_Adm) != 0)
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

PATCHES: list[tuple[str, str, str, str]] = [
    # 1. Flag alias: FLAG_ADM_PROFILE_TEST = free flag 0x28F.
    (
        "include/constants/flags.h",
        "#define FLAG_UNUSED_0x28F  0x28F // Unused Flag\n",
        "#define FLAG_UNUSED_0x28F  0x28F // Unused Flag\n"
        "// EDU_PERFIL_ADM_17: alias of the free flag above -- the \"Adm\"\n"
        "// test profile state (1.7, passo 48). Set once at birth in\n"
        "// NewGameInitData when the player name is exactly \"Adm\"; read by\n"
        "// GetBadgeLevelCap() and ItemUseCB_RareCandy(). No SaveBlock2 change.\n"
        "#define FLAG_ADM_PROFILE_TEST FLAG_UNUSED_0x28F\n",
        "flags.h FLAG_ADM_PROFILE_TEST alias",
    ),
    # 2. string_util.h include (StringCompare lives in gflib/string_util.h;
    # new_game.c does not include it today).
    (
        "src/new_game.c",
        '#include "script.h"\n',
        '#include "script.h"\n#include "string_util.h"\n',
        "new_game.c string_util.h include",
    ),
    # 3. Grant tables + function, before NewGameInitData().
    (
        "src/new_game.c",
        "void NewGameInitData(void)\n{\n",
        GRANT_FUNCTION + "void NewGameInitData(void)\n{\n",
        "new_game.c AdmProfile_Grant()",
    ),
    # 4. Call the grant at the end of NewGameInitData(), after every clear.
    (
        "src/new_game.c",
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);\n"
        "    hardPrev ? FlagSet(FLAG_HARD) : FlagClear(FLAG_HARD);\n"
        "}\n",
        "    nuzlockePrev ? FlagSet(FLAG_NUZLOCKE) : FlagClear(FLAG_NUZLOCKE);\n"
        "    hardPrev ? FlagSet(FLAG_HARD) : FlagClear(FLAG_HARD);\n"
        "\n"
        "    // EDU_PERFIL_ADM_17: birth grant for the \"Adm\" test profile\n"
        "    // (last step of NewGameInitData, after every clear above).\n"
        "    AdmProfile_Grant();\n"
        "}\n",
        "new_game.c AdmProfile_Grant() call",
    ),
    # 5. Level cap bypass: Adm always caps at 100. Inserted after the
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
        "    // EDU_PERFIL_ADM_17: the \"Adm\" test profile has no badge level cap.\n"
        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "        return 100;\n"
        "\n"
        "    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n",
        "battle_setup.c GetBadgeLevelCap() Adm bypass",
    ),
    # 6. Rare Candy infinite: skip the RemoveBagItem for Adm. The call
    # site is pinned by the preceding UpdateMonDisplayInfoAfterRareCandy
    # line because the RemoveBagItem line alone occurs 5x in this file.
    (
        "src/party_menu.c",
        "        UpdateMonDisplayInfoAfterRareCandy(gPartyMenu.slotId, mon);\n"
        "        RemoveBagItem(gSpecialVar_ItemId, 1);\n",
        "        UpdateMonDisplayInfoAfterRareCandy(gPartyMenu.slotId, mon);\n"
        "        // EDU_PERFIL_ADM_17: infinite Rare Candy for the \"Adm\" test profile.\n"
        "        if (!FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "            RemoveBagItem(gSpecialVar_ItemId, 1);\n",
        "party_menu.c ItemUseCB_RareCandy infinite Rare Candy",
    ),
]

# New identifiers this script introduces; they must not exist yet.
NEW_IDENTIFIERS = (
    "FLAG_ADM_PROFILE_TEST",
    "AdmProfile_Grant",
    "sAdmHeldItems",
    "sText_Adm",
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
    files = sorted({relative for relative, _, _, _ in PATCHES})
    contents = {relative: read_text(root, relative) for relative in files}

    # Chain order gate: the level cap (passo anterior) must be present.
    if CAP_MARKER not in contents["src/battle_setup.c"]:
        raise SystemExit(
            "Chain order check failed: level-cap marker "
            f"{CAP_MARKER} not found in src/battle_setup.c -- apply the "
            "level cap first; this script is chain step 48 (last)")

    if any(MARKER in content for content in contents.values()):
        marked = [rel for rel, c in contents.items() if MARKER in c]
        if len(marked) == len(contents):
            print("SKIP: Adm profile already applied (marker present)")
            return "SKIPPED"
        raise SystemExit(
            "Partial application detected: marker present in "
            f"{', '.join(marked)} but missing in "
            f"{', '.join(r for r in contents if r not in marked)} -- "
            "restore the tree and re-apply from a clean state")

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
        for ident in NEW_IDENTIFIERS:
            if ident in content:
                raise SystemExit(
                    f"Patch safety check failed: identifier {ident} "
                    f"already present in {relative}")

    check_constants(root)

    new_contents = dict(contents)
    for relative, old, new, label in PATCHES:
        new_contents[relative] = replace_exact(
            new_contents[relative], old, new, 1, label)
        print(f"[OK] {label} ({relative})")

    if dry_run:
        print("DRY-RUN OK: all 6 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for relative in files:
        if new_contents[relative] != contents[relative]:
            write_text(root, relative, new_contents[relative])
    print("Applied Adm profile: 4 files, 6 edits "
          "(flag alias + grant + cap bypass + infinite Rare Candy)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply the Adm test profile (1.7, chain step 48).")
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
