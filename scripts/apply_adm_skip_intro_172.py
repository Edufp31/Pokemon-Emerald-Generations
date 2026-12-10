#!/usr/bin/env python3
r"""Adm skips the intro (Pokemon Emerald: Generations, 1.7.2).

Eduardo's request (2026-12-09 21:31 BRT, corrected 21:33 BRT, point
confirmed with a screenshot ~21:34 BRT): when a profile is created
with the name "Adm", the game must SKIP the introduction -- the truck,
the bedroom, mom, May and the clock -- and be born on Route 101, at
the exact spot of the screenshot (the moment Birch is being chased by
the Zigzagoon, his bag on the ground in the middle of the scene, the
player next to the bag). The Birch speech and the naming screen stay
(that is where "Adm" is typed); after the name, the game does NOT
start in the Littleroot bedroom. Everything after the starter choice
(the Route 103 May battle, the Pokedex, the DexNav, the follower)
must keep working exactly as before.

Design + verification:
grafica-18/scratch-adm-skip-intro/VERIFICACAO-ADM-SKIP-INTRO.md
(read it first).

How it works
------------
* Birth state (src/new_game.c, AdmProfile_SkipIntro(), called at the
  end of NewGameInitData() right after AdmProfile_Grant()). Gated on
  FLAG_ADM_PROFILE_TEST -- never on the name -- so the 1.7.2
  case-insensitive name fix applies here automatically. It replicates,
  at birth, the state the skipped intro would have left behind:
    - truck (InsideOfTruck SetIntroFlags, gender-specific): respawn
      and dynamic warp to the player's own house 2F, the rival-house
      mom / truck / rival-mom / rival-sibling / 2F Poke Ball hide
      flags, HOUSES_STATE 1 for the player's own gender only (the
      other gender's HOUSES_STATE stays 0 -- it gates the "new
      neighbour" scene in the OTHER house);
    - StepOffTruck: the player's own truck hidden;
    - GoInsideWithMom: FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN cleared;
    - bedroom + rival meeting + TV report: VAR_LITTLEROOT_INTRO_STATE
      7, VAR_LITTLEROOT_RIVAL_STATE 3, VAR_LITTLEROOT_TOWN_STATE 1,
      the player's own rival-bedroom flag cleared;
    - clock: InitTimeBasedEvents() (FLAG_SYS_CLOCK_SET,
      lastBerryTreeUpdate, VAR_DAYS) -- the bedroom clock-set is the
      only other caller, so without this berry trees would never grow
      and daily events would never run for Adm;
    - FLAG_HIDE_MAP_NAME_POPUP (set by the truck script, cleared by
      the bag event after the rescue);
    - VAR_ROUTE101_STATE 2 (rescue in progress: the exit fences are
      up, the StartBirchRescue trigger at state 1 never fires);
    - the warp: SetWarpDestination(ROUTE101, WARP_ID_NONE, 10, 15),
      overriding WarpToTruck(). (10, 15) is the exact spot the vanilla
      rescue cutscene leaves the player (Route101_Movement_EnterScene
      from the (10, 19) trigger: 4 steps up, then facing left); the
      bag at (7, 14) is 3 steps away.
* Birth facing (src/overworld.c, AdmSkipIntro_FieldCallback()): the
  vanilla spawn faces south (GetAdjustedInitialDirection's default),
  so the callback turns the player west before the fade-in starts.
  It runs once, during the map load (case 12, after
  InitObjectEventsLocal spawned the player in case 3), then delegates
  to the standard FieldCB_WarpExitFadeFromBlack. CB2_NewGame picks
  this callback instead of ExecuteTruckSequence for Adm.
* Rescue scene (data/maps/Route101/scripts.inc,
  Route101_EventScript_AdmSkipIntroSetup, called from OnTransition
  while VAR_ROUTE101_STATE == 2): moves Birch and the Zigzagoon to
  their post-chase standoff -- Birch (4, 13), Zigzagoon (5, 13) --
  with setobjectxyperm (template-level, because OnTransition runs
  before the objects spawn). The positions are the measured end of
  the vanilla cutscene (BirchRunAway1 + BirchRunInCircles from
  (0, 15); ZigzagoonChase1 + ZigzagoonChaseInCircles from (0, 16)),
  re-measured from scripts.inc at check time. The bag event hides
  both actors afterwards (removeobject sets the Zigzagoon's flag;
  the bag script sets Birch's), so the new positions never leak past
  the rescue. Gated on the Adm flag and on "not rescued".
* The bag event itself (Route101_EventScript_BirchsBag) is UNTOUCHED:
  it sets FLAG_SYS_POKEMON_GET / FLAG_RESCUED_BIRCH, removes the
  Zigzagoon, puts the player at (6, 13), runs the normal 9-starter
  choice (ChooseStarter), gives the DexNav, heals, sets
  VAR_BIRCH_LAB_STATE 2 / VAR_ROUTE101_STATE 3 and warps to the lab.
  The lab, the Pokedex, the Route 103 rival and the follower all
  follow the vanilla path from there.
* No SaveBlock2 layout change. No new flag (reuses
  FLAG_ADM_PROFILE_TEST). No new save field.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Adm-profile marker EDU_PERFIL_ADM_17 must be PRESENT in
    src/new_game.c (the v2 marker EDU_PERFIL_ADM_17_V2 contains it as
    a prefix, so v1, v1 + v2-UPGRADE and v2-FRESH all pass) and
    FLAG_ADM_PROFILE_TEST must be defined in
    include/constants/flags.h -- this script runs AFTER the Adm
    profile (1.7 passo 48 / its 1.7.2 case-insensitive v2). Missing
    marker = wrong order, exit 1, nothing written. The SkipIntro
    call anchor is the bare AdmProfile_Grant() call (unique in
    new_game.c), because the preceding comment differs between v1
    (EDU_PERFIL_ADM_17) and v2-FRESH (EDU_PERFIL_ADM_17_V2).
  * Every anchor below must occur exactly once in its file. All
    replacements are computed in memory first; nothing is written
    until all of them check out.
  * The marker EDU_ADM_SKIP_INTRO_172 must be absent (second run
    prints SKIP and exits 0 without changing anything).
  * The new identifiers must not already exist anywhere in the
    touched files (collision guard).
  * The constants the patch depends on (flags, vars, heal locations,
    map constants) are re-measured from the tree headers and the
    Route 101 map data, and asserted before patching (fail-high on a
    tree that drifted). The post-chase positions (4, 13) / (5, 13)
    and the spawn (10, 15) are recomputed from the movement tables
    in data/maps/Route101/scripts.inc.

Usage: apply_adm_skip_intro_172.py [--dry-run] --repo <repo>
  --dry-run: verify every anchor and constant, print what would
  change, exit 0 without modifying any file.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: 1.7.2 patch, AFTER the Adm profile script
  (1.7 passo 48 or its 1.7.2 v2). No earlier 1.7.2 step touches
  new_game.c, clock.c, overworld.c or Route101/scripts.inc.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MARKER = "EDU_ADM_SKIP_INTRO_172"
ADM_MARKER = "EDU_PERFIL_ADM_17"

# Birth position: the exact spot the vanilla rescue cutscene leaves
# the player (EnterScene from the (10, 19) trigger).
SPAWN_X, SPAWN_Y = 10, 15
# Post-chase standoff, recomputed from the movement tables (see
# check_route101): Birch (4, 13), Zigzagoon (5, 13).
BIRCH_X, BIRCH_Y = 4, 13
ZIGZAGOON_X, ZIGZAGOON_Y = 5, 13
# The bag, from data/maps/Route101/map.json.
BAG_X, BAG_Y = 7, 14

# Flags / vars / heal locations the new code references. Their names
# must exist in the tree headers (values are re-measured, not assumed,
# where the C code depends on the numeric value).
EXPECTED_FLAGS = (
    "FLAG_ADM_PROFILE_TEST",
    "FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_MOM",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_MOM",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_TRUCK",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_TRUCK",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_MOM",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_MOM",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_SIBLING",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_SIBLING",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F_POKE_BALL",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_2F_POKE_BALL",
    "FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_BEDROOM",
    "FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_BEDROOM",
    "FLAG_HIDE_MAP_NAME_POPUP",
    "FLAG_RESCUED_BIRCH",
)
EXPECTED_VARS = (
    "VAR_LITTLEROOT_INTRO_STATE",
    "VAR_LITTLEROOT_RIVAL_STATE",
    "VAR_LITTLEROOT_TOWN_STATE",
    "VAR_LITTLEROOT_HOUSES_STATE_BRENDAN",
    "VAR_LITTLEROOT_HOUSES_STATE_MAY",
    "VAR_ROUTE101_STATE",
)
EXPECTED_HEAL_LOCATIONS = {
    "HEAL_LOCATION_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F": 1,
    "HEAL_LOCATION_LITTLEROOT_TOWN_MAYS_HOUSE_2F": 2,
}

SKIP_INTRO_FUNCTION = r"""// EDU_ADM_SKIP_INTRO_172
// "Adm" skips the intro (1.7.2): the truck, the bedroom, mom, May and
// the clock are skipped; the player is born on Route 101 at (10, 15),
// facing the rescue scene (Birch at (4, 13), Zigzagoon at (5, 13) --
// see Route101_EventScript_AdmSkipIntroSetup), next to Birch's bag at
// (7, 14). The bag event itself is untouched: interacting with it runs
// the normal 9-starter choice (ChooseStarter), then the rescue
// continues exactly as in vanilla (DexNav, lab, Pokedex).
// Gated on FLAG_ADM_PROFILE_TEST (set by AdmProfile_Grant() above),
// never on the name -- so the case-insensitive name fix (1.7.2)
// applies here automatically.
// Replicates, at birth, the state the skipped intro would have left:
//   * truck (InsideOfTruck SetIntroFlags, gender-specific): respawn
//     and dynamic warp to the player's own house 2F, the rival-house
//     mom / truck / rival-mom / rival-sibling / 2F Poke Ball hide
//     flags, HOUSES_STATE 1 for the player's own gender (the other
//     gender's HOUSES_STATE stays 0 -- it gates the "new neighbour"
//     scene in the other house);
//   * StepOffTruck: the player's own truck hidden;
//   * GoInsideWithMom: FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN cleared;
//   * bedroom + rival meeting + TV report: INTRO_STATE 7, RIVAL_STATE
//     3, TOWN_STATE 1, the player's own rival-bedroom flag cleared;
//   * clock: InitTimeBasedEvents() (FLAG_SYS_CLOCK_SET,
//     lastBerryTreeUpdate, VAR_DAYS), so berry trees and daily events
//     work -- the bedroom clock-set is the only other caller;
//   * FLAG_HIDE_MAP_NAME_POPUP (set by the truck script, cleared by
//     the bag event after the rescue);
//   * VAR_ROUTE101_STATE 2 (rescue in progress: the exit fences are
//     up, the StartBirchRescue trigger at state 1 never fires).
// Runs at the end of NewGameInitData, after AdmProfile_Grant(), so
// WarpToTruck()'s warp is overridden below and the flag survives
// every clear above.
static void AdmProfile_SkipIntro(void)
{
    if (!FlagGet(FLAG_ADM_PROFILE_TEST))
        return;

    InitTimeBasedEvents();

    // Respawn + dynamic warp to the player's own house, and the
    // gender-specific truck flags (InsideOfTruck SetIntroFlags).
    if (gSaveBlock2Ptr->playerGender == MALE)
    {
        SetLastHealLocationWarp(HEAL_LOCATION_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F);
        SetDynamicWarpWithCoords(0, MAP_GROUP(LITTLEROOT_TOWN), MAP_NUM(LITTLEROOT_TOWN), WARP_ID_NONE, 3, 10);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_MOM);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_TRUCK);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_MOM);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_SIBLING);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F_POKE_BALL);
        VarSet(VAR_LITTLEROOT_HOUSES_STATE_BRENDAN, 1);
    }
    else
    {
        SetLastHealLocationWarp(HEAL_LOCATION_LITTLEROOT_TOWN_MAYS_HOUSE_2F);
        SetDynamicWarpWithCoords(0, MAP_GROUP(LITTLEROOT_TOWN), MAP_NUM(LITTLEROOT_TOWN), WARP_ID_NONE, 12, 10);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_MOM);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_TRUCK);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_MOM);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_SIBLING);
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_2F_POKE_BALL);
        VarSet(VAR_LITTLEROOT_HOUSES_STATE_MAY, 1);
    }

    // StepOffTruck: the player's own truck has left.
    if (gSaveBlock2Ptr->playerGender == MALE)
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_TRUCK);
    else
        FlagSet(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_TRUCK);

    // GoInsideWithMom: the fat man is out and about again.
    FlagClear(FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN);

    // Bedroom + rival meeting + TV report: intro done.
    VarSet(VAR_LITTLEROOT_INTRO_STATE, 7);
    VarSet(VAR_LITTLEROOT_RIVAL_STATE, 3);
    VarSet(VAR_LITTLEROOT_TOWN_STATE, 1);
    if (gSaveBlock2Ptr->playerGender == MALE)
        FlagClear(FLAG_HIDE_LITTLEROOT_TOWN_BRENDANS_HOUSE_RIVAL_BEDROOM);
    else
        FlagClear(FLAG_HIDE_LITTLEROOT_TOWN_MAYS_HOUSE_RIVAL_BEDROOM);

    // Route 101 rescue scene: Birch is being chased (state 2), the
    // map-name popup stays hidden until the bag event clears it.
    VarSet(VAR_ROUTE101_STATE, 2);
    FlagSet(FLAG_HIDE_MAP_NAME_POPUP);

    // Birth on Route 101 at (10, 15), the exact spot the vanilla
    // rescue cutscene leaves the player (Route101_Movement_EnterScene
    // from the (10, 19) trigger): the bag at (7, 14) is 3 steps away,
    // Birch and the Zigzagoon are placed by
    // Route101_EventScript_AdmSkipIntroSetup. Overrides WarpToTruck().
    SetWarpDestination(MAP_GROUP(ROUTE101), MAP_NUM(ROUTE101), WARP_ID_NONE, 10, 15);
}

"""

FIELD_CALLBACK_FUNCTION = r"""// EDU_ADM_SKIP_INTRO_172: field callback for a new "Adm" game. The
// player is born on Route 101 facing the rescue scene; the vanilla
// spawn faces south (GetAdjustedInitialDirection's default), so turn
// west before the fade-in starts. Runs once, during the map load
// (case 12, after InitObjectEventsLocal spawned the player in case
// 3), then delegates to the standard warp-exit fade. The truck
// sequence is skipped entirely (see CB2_NewGame below).
static void AdmSkipIntro_FieldCallback(void)
{
    ObjectEventTurn(&gObjectEvents[gPlayerAvatar.objectEventId], DIR_WEST);
    FieldCB_WarpExitFadeFromBlack();
}

"""

ROUTE101_SETUP_SCRIPT = r"""
@ EDU_ADM_SKIP_INTRO_172: place Birch and the Zigzagoon in their
@ post-chase standoff for a profile that skips the intro (born at
@ (10, 15) with VAR_ROUTE101_STATE already 2, so StartBirchRescue
@ never runs and the actors would otherwise sit at their map
@ defaults (9, 13)/(10, 13)). Positions reproduce the end of the
@ vanilla cutscene: BirchRunAway1 + BirchRunInCircles end Birch at
@ (4, 13); ZigzagoonChase1 + ZigzagoonChaseInCircles end the
@ Zigzagoon at (5, 13). setobjectxyperm (template) because
@ OnTransition runs before the objects spawn; the bag event hides
@ both actors afterwards (removeobject sets the Zigzagoon's flag,
@ the bag script sets Birch's), so the new positions never leak
@ past the rescue. Gated on the Adm flag and on "not rescued".
Route101_EventScript_AdmSkipIntroSetup::
	goto_if_unset FLAG_ADM_PROFILE_TEST, Route101_EventScript_AdmSkipIntroSetupRet
	goto_if_set FLAG_RESCUED_BIRCH, Route101_EventScript_AdmSkipIntroSetupRet
	setobjectxyperm LOCALID_BIRCH, 4, 13
	setobjectxyperm LOCALID_ZIGZAGOON, 5, 13
Route101_EventScript_AdmSkipIntroSetupRet:
	return
"""

PATCHES: list[tuple[str, str, str, str]] = [
    # 1. clock.h include (InitTimeBasedEvents) in new_game.c.
    (
        "src/new_game.c",
        '#include "rtc.h"\n',
        '#include "rtc.h"\n'
        '// EDU_ADM_SKIP_INTRO_172: InitTimeBasedEvents() for the skipped\n'
        '// bedroom clock-set (see AdmProfile_SkipIntro below).\n'
        '#include "clock.h"\n',
        "new_game.c clock.h include",
    ),
    # 2. heal_locations.h include (respawn constants) in new_game.c.
    (
        "src/new_game.c",
        '#include "overworld.h"\n',
        '#include "overworld.h"\n'
        '// EDU_ADM_SKIP_INTRO_172: HEAL_LOCATION_* for the skipped-intro\n'
        '// respawn (see AdmProfile_SkipIntro below).\n'
        '#include "constants/heal_locations.h"\n',
        "new_game.c heal_locations.h include",
    ),
    # 3. SkipIntro function, right after AdmProfile_Grant(), before
    # NewGameInitData().
    (
        "src/new_game.c",
        "        CreateBoxMonAt((species - 1) / IN_BOX_COUNT, (species - 1) % IN_BOX_COUNT, species, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);\n"
        "}\n"
        "\n"
        "void NewGameInitData(void)\n",
        "        CreateBoxMonAt((species - 1) / IN_BOX_COUNT, (species - 1) % IN_BOX_COUNT, species, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);\n"
        "}\n"
        "\n"
        + SKIP_INTRO_FUNCTION +
        "void NewGameInitData(void)\n",
        "new_game.c AdmProfile_SkipIntro()",
    ),
    # 4. Call SkipIntro at the end of NewGameInitData(), right after the
    # Adm grant. Anchored on the grant call + the closing brace only:
    # the preceding comment says EDU_PERFIL_ADM_17 in v1 (and in
    # v1 + v2-UPGRADE) but EDU_PERFIL_ADM_17_V2 in v2-FRESH, so the
    # comment is deliberately NOT part of the anchor. The call itself
    # is unique in new_game.c in all three shapes.
    (
        "src/new_game.c",
        "    AdmProfile_Grant();\n"
        "}\n",
        "    AdmProfile_Grant();\n"
        "\n"
        "    // EDU_ADM_SKIP_INTRO_172: \"Adm\" skips the intro and is born\n"
        "    // on Route 101 (see AdmProfile_SkipIntro above).\n"
        "    AdmProfile_SkipIntro();\n"
        "}\n",
        "new_game.c AdmProfile_SkipIntro() call",
    ),
    # 5. Expose InitTimeBasedEvents (clock.c): the bedroom clock-set is
    # the only other caller (ReturnFromStartWallClock).
    (
        "src/clock.c",
        "static void InitTimeBasedEvents(void)\n",
        "// EDU_ADM_SKIP_INTRO_172: no longer static -- AdmProfile_SkipIntro()\n"
        "// (src/new_game.c) calls it at birth so time-based events (berry\n"
        "// trees, daily flags) work for a profile that skips the bedroom\n"
        "// clock-set, the only other caller (ReturnFromStartWallClock).\n"
        "void InitTimeBasedEvents(void)\n",
        "clock.c expose InitTimeBasedEvents",
    ),
    # 6. Prototype for InitTimeBasedEvents (clock.h).
    (
        "include/clock.h",
        "void DoTimeBasedEvents(void);\n",
        "void DoTimeBasedEvents(void);\n"
        "void InitTimeBasedEvents(void);  // EDU_ADM_SKIP_INTRO_172\n",
        "clock.h InitTimeBasedEvents prototype",
    ),
    # 7. Field callback that faces the player west, before CB2_NewGame.
    (
        "src/overworld.c",
        "void CB2_NewGame(void)\n{\n",
        FIELD_CALLBACK_FUNCTION + "void CB2_NewGame(void)\n{\n",
        "overworld.c AdmSkipIntro_FieldCallback()",
    ),
    # 8. CB2_NewGame: Adm skips the truck sequence entirely.
    (
        "src/overworld.c",
        "    gFieldCallback = ExecuteTruckSequence;\n",
        "    // EDU_ADM_SKIP_INTRO_172: \"Adm\" skips the truck entirely and\n"
        "    // is born on Route 101 (see AdmProfile_SkipIntro in\n"
        "    // src/new_game.c); the fade-in still runs, after facing the\n"
        "    // rescue scene (AdmSkipIntro_FieldCallback above).\n"
        "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
        "        gFieldCallback = AdmSkipIntro_FieldCallback;\n"
        "    else\n"
        "        gFieldCallback = ExecuteTruckSequence;\n",
        "overworld.c CB2_NewGame Adm branch",
    ),
    # 9. Route 101 OnTransition: place the rescue scene for Adm.
    (
        "data/maps/Route101/scripts.inc",
        "Route101_OnTransition:\n"
        "\tcall ProfBirch_EventScript_UpdateLocation\n"
        "\tend\n",
        "Route101_OnTransition:\n"
        "\tcall ProfBirch_EventScript_UpdateLocation\n"
        "\tcall_if_eq VAR_ROUTE101_STATE, 2, Route101_EventScript_AdmSkipIntroSetup\n"
        "\tend\n",
        "Route101 OnTransition Adm setup call",
    ),
    # 10. The Adm rescue-scene setup script itself.
    (
        "data/maps/Route101/scripts.inc",
        "Route101_EventScript_HideMapNamePopup::\n"
        "\tsetflag FLAG_HIDE_MAP_NAME_POPUP\n"
        "\tsetvar VAR_ROUTE101_STATE, 1\n"
        "\tend\n",
        "Route101_EventScript_HideMapNamePopup::\n"
        "\tsetflag FLAG_HIDE_MAP_NAME_POPUP\n"
        "\tsetvar VAR_ROUTE101_STATE, 1\n"
        "\tend\n"
        + ROUTE101_SETUP_SCRIPT,
        "Route101 AdmSkipIntroSetup script",
    ),
]

# New identifiers this script introduces; they must not exist yet.
NEW_IDENTIFIERS = (
    "AdmProfile_SkipIntro",
    "AdmSkipIntro_FieldCallback",
    "Route101_EventScript_AdmSkipIntroSetup",
    "Route101_EventScript_AdmSkipIntroSetupRet",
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
    for match in re.finditer(r"#define\s+(\w+)\s+(0x[0-9A-Fa-f]+|\d+)",
                             text):
        out[match.group(1)] = int(match.group(2), 0)
    return out


def parse_names(text: str) -> set[str]:
    return set(re.findall(r"#define\s+(\w+)", text))


def check_constants(root: Path) -> None:
    """Re-measure the anchors the patch depends on; fail-high."""
    flags = parse_names(read_text(root, "include/constants/flags.h"))
    for name in EXPECTED_FLAGS:
        if name not in flags:
            raise SystemExit(f"Constant drift: {name} not defined in "
                             f"include/constants/flags.h")
    flag_values = parse_defines(read_text(root,
                                          "include/constants/flags.h"))
    if flag_values.get("FLAG_UNUSED_0x28F") != 0x28F:
        raise SystemExit("Constant drift: FLAG_UNUSED_0x28F is not 0x28F "
                         "(include/constants/flags.h)")
    flags_text = read_text(root, "include/constants/flags.h")
    if not re.search(r"#define\s+FLAG_ADM_PROFILE_TEST\s+"
                     r"FLAG_UNUSED_0x28F\b", flags_text):
        raise SystemExit("Constant drift: FLAG_ADM_PROFILE_TEST is not "
                         "defined as the FLAG_UNUSED_0x28F alias "
                         "(include/constants/flags.h)")
    print("[OK] flags: all 16 referenced flags defined; "
          "FLAG_ADM_PROFILE_TEST is the 0x28F alias")

    variables = parse_names(read_text(root, "include/constants/vars.h"))
    for name in EXPECTED_VARS:
        if name not in variables:
            raise SystemExit(f"Constant drift: {name} not defined in "
                             f"include/constants/vars.h")
    print("[OK] vars: all 6 referenced vars defined")

    heal = parse_defines(read_text(
        root, "include/constants/heal_locations.h"))
    for name, expected in EXPECTED_HEAL_LOCATIONS.items():
        if heal.get(name) != expected:
            raise SystemExit(
                f"Constant drift: {name} is {heal.get(name)}, expected "
                f"{expected} (include/constants/heal_locations.h)")
    print("[OK] heal locations: BrendansHouse_2F=1, MaysHouse_2F=2")

    check_route101(root)


def _movement_net_delta(scripts: str, label: str) -> tuple[int, int]:
    """Net (dx, dy) of a movement table, from its walk_* steps."""
    match = re.search(r"^" + re.escape(label) + r":\n(.*?)^\tstep_end\n",
                      scripts, re.M | re.S)
    if not match:
        raise SystemExit(f"Movement table not found: {label}")
    dx = dy = 0
    for step in re.findall(r"^\t(walk_\w+)", match.group(1), re.M):
        if step in ("walk_fast_up", "walk_up"):
            dy -= 1
        elif step in ("walk_fast_down", "walk_down"):
            dy += 1
        elif step in ("walk_fast_left", "walk_left"):
            dx -= 1
        elif step in ("walk_fast_right", "walk_right"):
            dx += 1
        elif step.startswith("walk_in_place") or step == "delay_8":
            pass
        else:
            raise SystemExit(f"Unknown movement step {step} in {label}")
    return dx, dy


def check_route101(root: Path) -> None:
    """Re-measure Route 101: object positions, spawn, chase end."""
    map_json = json.loads(read_text(root,
                                    "data/maps/Route101/map.json").strip())
    objects = {}
    for idx, obj in enumerate(map_json["object_events"]):
        # local_id 0 is the player; map objects start at 1.
        objects[idx + 1] = obj
    by_gfx: dict[str, dict] = {}
    for local_id, obj in objects.items():
        by_gfx.setdefault(obj["graphics_id"], []).append((local_id, obj))
    bag = by_gfx["OBJ_EVENT_GFX_BIRCHS_BAG"][0][1]
    if (bag["x"], bag["y"]) != (BAG_X, BAG_Y):
        raise SystemExit(
            f"Map drift: Birch's bag is at ({bag['x']}, {bag['y']}), "
            f"expected ({BAG_X}, {BAG_Y}) (data/maps/Route101/map.json)")
    chase_birch = [o for _, o in by_gfx["OBJ_EVENT_GFX_PROF_BIRCH"]
                   if o["flag"] == "FLAG_HIDE_ROUTE_101_BIRCH_ZIGZAGOON_BATTLE"]
    zigzagoon = by_gfx["OBJ_EVENT_GFX_ZIGZAGOON_1"][0][1]
    if len(chase_birch) != 1:
        raise SystemExit("Map drift: expected exactly 1 chase Birch on "
                         "Route 101")
    if (chase_birch[0]["x"], chase_birch[0]["y"]) != (9, 13):
        raise SystemExit(
            f"Map drift: chase Birch is at ({chase_birch[0]['x']}, "
            f"{chase_birch[0]['y']}), expected (9, 13)")
    if (zigzagoon["x"], zigzagoon["y"]) != (10, 13):
        raise SystemExit(
            f"Map drift: Zigzagoon is at ({zigzagoon['x']}, "
            f"{zigzagoon['y']}), expected (10, 13)")
    print("[OK] Route 101 map: bag (7, 14), chase Birch (9, 13), "
          "Zigzagoon (10, 13)")

    # The spawn tile must be free: no object and no coord trigger on it.
    for local_id, obj in objects.items():
        if (obj["x"], obj["y"]) == (SPAWN_X, SPAWN_Y):
            raise SystemExit(
                f"Spawn drift: object {local_id} ({obj['graphics_id']}) "
                f"is on the spawn tile ({SPAWN_X}, {SPAWN_Y})")
    for trigger in map_json["coord_events"]:
        if (trigger["x"], trigger["y"]) == (SPAWN_X, SPAWN_Y):
            raise SystemExit(
                f"Spawn drift: coord trigger on the spawn tile "
                f"({SPAWN_X}, {SPAWN_Y}): {trigger['script']}")
    print(f"[OK] spawn tile ({SPAWN_X}, {SPAWN_Y}) is free "
          f"(no object, no trigger)")

    # Recompute the vanilla cutscene end positions from the movement
    # tables, starting at the teleport targets in StartBirchRescue.
    scripts = read_text(root, "data/maps/Route101/scripts.inc")
    for anchor in (
            "\tsetobjectxy LOCALID_BIRCH, 0, 15\n",
            "\tsetobjectxy LOCALID_ZIGZAGOON, 0, 16\n"):
        if anchor not in scripts:
            raise SystemExit(
                "Script drift: StartBirchRescue teleport changed: "
                f"{anchor.strip()!r} not found")
    birch_dx, birch_dy = _movement_net_delta(
        scripts, "Route101_Movement_BirchRunAway1")
    birch_dx2, birch_dy2 = _movement_net_delta(
        scripts, "Route101_Movement_BirchRunInCircles")
    birch_end = (0 + birch_dx + birch_dx2, 15 + birch_dy + birch_dy2)
    zig_dx, zig_dy = _movement_net_delta(
        scripts, "Route101_Movement_ZigzagoonChase1")
    zig_dx2, zig_dy2 = _movement_net_delta(
        scripts, "Route101_Movement_ZigzagoonChaseInCircles")
    zig_end = (0 + zig_dx + zig_dx2, 16 + zig_dy + zig_dy2)
    if birch_end != (BIRCH_X, BIRCH_Y):
        raise SystemExit(
            f"Script drift: Birch chase ends at {birch_end}, expected "
            f"({BIRCH_X}, {BIRCH_Y})")
    if zig_end != (ZIGZAGOON_X, ZIGZAGOON_Y):
        raise SystemExit(
            f"Script drift: Zigzagoon chase ends at {zig_end}, expected "
            f"({ZIGZAGOON_X}, {ZIGZAGOON_Y})")
    # The player: EnterScene from the (10, 19) trigger.
    enter_dx, enter_dy = _movement_net_delta(
        scripts, "Route101_Movement_EnterScene")
    if (10 + enter_dx, 19 + enter_dy) != (SPAWN_X, SPAWN_Y):
        raise SystemExit(
            f"Script drift: EnterScene ends at "
            f"({10 + enter_dx}, {19 + enter_dy}), expected "
            f"({SPAWN_X}, {SPAWN_Y})")
    print(f"[OK] chase end recomputed: Birch {birch_end}, Zigzagoon "
          f"{zig_end}; EnterScene ends at ({SPAWN_X}, {SPAWN_Y})")


def patch(root: Path, dry_run: bool) -> str:
    files = sorted({relative for relative, _, _, _ in PATCHES})
    contents = {relative: read_text(root, relative) for relative in files}

    # Chain order gate: the Adm profile must already be applied.
    if ADM_MARKER not in contents["src/new_game.c"]:
        raise SystemExit(
            "Chain order check failed: Adm-profile marker "
            f"{ADM_MARKER} not found in src/new_game.c -- apply the Adm "
            "profile first (1.7 passo 48 or its 1.7.2 v2); this script "
            "runs after it")
    if "AdmProfile_Grant();" not in contents["src/new_game.c"]:
        raise SystemExit(
            "Chain order check failed: AdmProfile_Grant() call not found "
            "in src/new_game.c -- the Adm profile script changed its "
            "call site; re-check this script's anchors before applying")

    if any(MARKER in content for content in contents.values()):
        marked = [rel for rel, c in contents.items() if MARKER in c]
        if len(marked) == len(contents):
            print("SKIP: Adm skip-intro already applied (marker present)")
            return "SKIPPED"
        raise SystemExit(
            "Partial application detected: marker present in "
            f"{', '.join(marked)} but missing in "
            f"{', '.join(r for r in contents if r not in marked)} -- "
            "restore the tree and re-apply from a clean state")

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
        print("DRY-RUN OK: all 10 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for relative in files:
        if new_contents[relative] != contents[relative]:
            write_text(root, relative, new_contents[relative])
    print("Applied Adm skip-intro: 5 files, 10 edits "
          "(birth state + clock + warp + facing + rescue scene)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply the Adm skip-intro (1.7.2 patch).")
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
