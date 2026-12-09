#!/usr/bin/env python3
r"""Level cap by badge for Pokemon Emerald: Generations (1.6.5, item 2).

Soft cap: a mon stops gaining EXP when it reaches the cap for the
player's current badges, keeps its level, and still gains EVs at the
cap. No save change: the cap is derived from the badge flags, which
already exist. Design: level-cap-16/DESIGN.md (read it first).

Table (final, recalibrated 2026-12-08 21:34 BRT)
-------------------------------------------------
Badges  Cap     Rule
0       15      next boss (Roxanne, 15); first boss level exactly
1       25      Eduardo's example (19:20 BRT); Brawly 19 + 6
2       35      Eduardo's example (19:20 BRT); Wattson 25 + 10
3       36      Flannery 32 + 2, floored by prev + 1 (36); forced
                above +2 by Eduardo's 2:35
4       37      Norman 33 + 2, floored by prev + 1 (37); same reason
5       40      Winona 38 + 2
6       47      Tate & Liza 45 + 2
7       48      Juan 46 + 2
8       58      Eduardo's decision (21:34 BRT); Drake 56 + 2
E4      60      Eduardo's decision (21:34 BRT); Steven 58 + 2
Champ   100     Eduardo's decision; FLAG_SYS_GAME_CLEAR, set after
                beating the champion (src/post_battle_event_funcs.c:30)

100 only after the champion. Rule (design section 3.3): cap after
badge N = strongest mon of the NEXT boss + 0..+2, and the table
must stay strictly increasing. Eduardo's 1:25 and 2:35 sit above
the rule (+6, +10); they force 3 and 4 up (36, 37) so the table
stays increasing -- see RELATORIO.md. The first version's 82/85/100
table is superseded by his 21:34 BRT decision (8:58, E4:60,
champion:100). The "3-number change" claim in the first
RELATORIO.md was WRONG: with 8 at 58, the old 5:65, 6:75, 7:80
would sit above 58, and keeping 4:55 leaves no room for three
strictly increasing integers below 58 (only 56, 57 fit between 55
and 58) -- 3 and 4 had to come down too. This version re-derives
3-7 from the boss levels (all verified in the pin: Roxanne 15,
Brawly 19, Wattson 25, Flannery 32, Norman 33, Winona 38,
Tate & Liza 45, Juan 46, E4 max Drake 56, Steven 58).

Cap message (Eduardo's decision, 21:34 BRT: show it, not silent)
------------------------------------------------------------------
When a mon's EXP gain lands it exactly on the cap, the battle
shows a message (pt-BR, no accents) -- once per mon per cap-hit,
never on later gains at the cap (those take the capped branch,
EVs only, no message at all):
  * Active battler or EXP Share holder: the normal EXP message
    becomes STRINGID_PKMNGAINEDEXPCAP (same buffers: nick,
    boosted, EXP number), two pages:
      "{B_BUFF1} ganhou{B_BUFF2}\n{B_BUFF3} Pontos de EXP.!\p
       {B_BUFF1} atingiu o limite de level!\p"
  * Benched mon under EXP ALL: no individual EXP message exists,
    so the cap notice alone shows once:
    STRINGID_PKMNHITLEVELCAP:
      "{B_BUFF1} atingiu o limite de level!\p"
  Both strings live in src/battle_message.c (new STRINGIDs 384
  and 385, BATTLESTRINGS_COUNT 384 -> 386); the predicate is
  BadgeLevelCap_GainHitsCap(), true exactly when the gain brings
  the mon to capExp (it works on the gain before or after
  clamping). Daycare and Rare Candy stay silent (no battle
  message system there); the Summary screen already shows the
  cap (bar zeroed, "EXP to next" = 0).

How the cap is enforced (same gates as the Nuzlocke cap, which is
inert in Generations because FLAG_HARD is cleared on new game)
------------------------------------------------------------------
New code, src/battle_setup.c next to getLevelCap()/levelCapped-
Nuzlocke(), prototypes in include/battle_setup.h:
  * sBadgeLevelCaps[NUM_BADGES + 1] = {15, 25, 35, 36, 37, 40,
    47, 48, 58} (static const: .rodata, never .data -- rule #72)
  * GetBadgeLevelCap(): 100 if game clear, 60 if entered the E4,
    else the table by badge count (loop over FLAG_BADGE01_GET..+8,
    same pattern as main_menu.c / menu.c)
  * levelCappedBadge(level): level >= GetBadgeLevelCap()
  * BadgeLevelCap_ClampExpGain(mon, expGain): cuts the gain to
    gExperienceTables[growthRate][cap] - currExp (min 0), so a mon
    never jumps past the cap in a single battle (no overshoot)
  * BadgeLevelCap_GainHitsCap(mon, expGain): true when the gain
    brings the mon exactly to the cap (the cap-message predicate)

Gates, each extended with the badge predicate (Nuzlocke predicate
left untouched):
  * Cmd_getexp state 2 (src/battle_script_commands.c): capped branch
    (EVs only, no EXP) gains `|| levelCappedBadge(...)`; the clamp
    call goes after all EXP multipliers and before the "gained X
    EXP" message buffers, so the message shows the clamped value.
    This one point covers active battler, Exp Share and EXP ALL,
    because the per-mon loop passes through it. The message
    selection right after it swaps in the cap strings when
    BadgeLevelCap_GainHitsCap() is true.
  * Cmd_getexp state 3: emit gate gains `&& !levelCappedBadge(...)`.
  * PlayerHandleExpUpdate (src/battle_controller_player.c) and
    PlayerPartnerHandleExpUpdate (..._partner.c): no EXP task at cap.
  * Daycare (src/daycare.c TakeSelectedPokemonFromDaycare): guard
    gains `&& !levelCappedBadge(...)` and the clamp target becomes
    min(getLevelCap(), GetBadgeLevelCap()).
  * Rare Candy (src/party_menu.c ItemUseCB_RareCandy): blocked at
    cap (same gText_WontHaveEffect as today).
  * EXP bar (src/battle_interface.c, EXP_BAR case) and Summary
    (src/pokemon_summary_screen.c DrawExperienceProgressBar and
    PrintExpPointsNextLevel): bar zeroed / "EXP to next" = 0 at cap.
  * Battle strings (src/battle_message.c,
    include/constants/battle_string_ids.h): two new strings +
    STRINGIDs (384, 385) + BATTLESTRINGS_COUNT 384 -> 386.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * Every anchor below must occur exactly once in its file. All
    replacements are computed in memory first; nothing is written
    until all of them check out.
  * The marker EDU_BADGE_LEVEL_CAP_V165 must be absent (second run
    prints SKIP and exits 0 without changing anything).
  * The new identifiers must not already exist anywhere in the tree
    (collision guard).

Usage: apply_edu_level_cap_v165.py [--dry-run] --repo <repo>
  --dry-run: verify every anchor, print what would change, exit 0
  without modifying any file.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: after the learnset step (chain step 46), before
  the rest of the chain (steps 46b-d: dry-run / apply / second).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_BADGE_LEVEL_CAP_V165"

# (relative path, old text, new text, label) -- old text must occur
# exactly once; checked before anything is written.
PATCHES: list[tuple[str, str, str, str]] = [
    # 1. Prototypes, next to getLevelCap()/levelCappedNuzlocke().
    (
        "include/battle_setup.h",
        "u8 getLevelCap(void);\nbool8 levelCappedNuzlocke(u8 level);",
        "u8 getLevelCap(void);\nbool8 levelCappedNuzlocke(u8 level);\n"
        "u8 GetBadgeLevelCap(void);\nbool8 levelCappedBadge(u8 level);\n"
        "s32 BadgeLevelCap_ClampExpGain(struct Pokemon *mon, s32 expGain);\n"
        "bool8 BadgeLevelCap_GainHitsCap(struct Pokemon *mon, s32 expGain);",
        "battle_setup.h prototypes",
    ),
    # 2. Table + predicate + clamp + hit-cap predicate, appended after
    # levelCappedNuzlocke() (the last function in src/battle_setup.c;
    # the file ends there).
    (
        "src/battle_setup.c",
        "    if (level >= levelCap)\n        return TRUE;\n    return FALSE;\n}",
        "    if (level >= levelCap)\n        return TRUE;\n    return FALSE;\n}\n"
        "\n"
        "// EDU 1.6.5: badge level cap (soft cap, always on). The mon stops\n"
        "// gaining EXP at the cap, keeps its level, and still gains EVs.\n"
        "// Table by badge count (design level-cap-16/DESIGN.md), recalibrated\n"
        "// 2026-12-08 21:34 BRT on Eduardo's decision (8:58, E4:60, champion:\n"
        "// 100): cap after badge N = strongest mon of the NEXT boss + 2,\n"
        "// floored so the table stays strictly increasing -- 0:15 (Roxanne),\n"
        "// 1:25 and 2:35 (Eduardo's examples), 3:36 (Flannery 32), 4:37\n"
        "// (Norman 33), 5:40 (Winona 38), 6:47 (Tate & Liza 45), 7:48\n"
        "// (Juan 46), 8:58 (Drake 56); 60 once the player has entered the\n"
        "// Elite Four (FLAG_ENTERED_ELITE_FOUR, set on League entry);\n"
        "// 100 only after beating the champion (FLAG_SYS_GAME_CLEAR).\n"
        f"// {MARKER}\n"
        "static const u8 sBadgeLevelCaps[NUM_BADGES + 1] = {15, 25, 35, 36, 37, 40, 47, 48, 58};\n"
        "\n"
        "u8 GetBadgeLevelCap(void)\n"
        "{\n"
        "    u8 badges = 0;\n"
        "    u8 i;\n"
        "\n"
        "    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n"
        "        return 100;\n"
        "    if (FlagGet(FLAG_ENTERED_ELITE_FOUR))\n"
        "        return 60;\n"
        "    for (i = 0; i < NUM_BADGES; i++)\n"
        "    {\n"
        "        if (FlagGet(FLAG_BADGE01_GET + i))\n"
        "            badges++;\n"
        "    }\n"
        "    return sBadgeLevelCaps[badges];\n"
        "}\n"
        "\n"
        "bool8 levelCappedBadge(u8 level)\n"
        "{\n"
        "    return level >= GetBadgeLevelCap();\n"
        "}\n"
        "\n"
        "// True when awarding expGain to mon would bring it exactly to the\n"
        "// badge cap (it hits the cap with this gain). Works on the gain\n"
        "// before or after clamping: currExp + gain >= capExp is the same\n"
        "// condition either way. False when the mon stays below the cap, is\n"
        "// already at/above it, or gains nothing.\n"
        "bool8 BadgeLevelCap_GainHitsCap(struct Pokemon *mon, s32 expGain)\n"
        "{\n"
        "    u8 cap = GetBadgeLevelCap();\n"
        "    u8 level = GetMonData(mon, MON_DATA_LEVEL);\n"
        "    u32 currExp;\n"
        "    u32 capExp;\n"
        "\n"
        "    if (level >= cap || expGain <= 0)\n"
        "        return FALSE;\n"
        "    currExp = GetMonData(mon, MON_DATA_EXP);\n"
        "    capExp = gExperienceTables[gSpeciesInfo[GetMonData(mon, MON_DATA_SPECIES)].growthRate][cap];\n"
        "    if (currExp >= capExp)\n"
        "        return FALSE;\n"
        "    return currExp + (u32)expGain >= capExp;\n"
        "}\n"
        "\n"
        "// Clamp an EXP gain so a mon never passes the badge cap in a single\n"
        "// battle (no overshoot). Returns the gain to actually award.\n"
        "s32 BadgeLevelCap_ClampExpGain(struct Pokemon *mon, s32 expGain)\n"
        "{\n"
        "    u8 cap = GetBadgeLevelCap();\n"
        "    u8 level = GetMonData(mon, MON_DATA_LEVEL);\n"
        "    u32 currExp;\n"
        "    u32 capExp;\n"
        "\n"
        "    if (level >= cap || expGain <= 0)\n"
        "        return 0;\n"
        "    currExp = GetMonData(mon, MON_DATA_EXP);\n"
        "    capExp = gExperienceTables[gSpeciesInfo[GetMonData(mon, MON_DATA_SPECIES)].growthRate][cap];\n"
        "    if (currExp >= capExp)\n"
        "        return 0;\n"
        "    if (currExp + (u32)expGain > capExp)\n"
        "        return (s32)(capExp - currExp);\n"
        "    return expGain;\n"
        "}\n",
        "battle_setup.c cap table + predicate + clamp",
    ),
    # 3. Cmd_getexp state 2: capped branch gains the badge predicate.
    (
        "src/battle_script_commands.c",
        "            // Level-capped or max level: gain EVs only, no EXP\n"
        "            else if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) == MAX_LEVEL\n"
        "                || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "            // Level-capped or max level: gain EVs only, no EXP\n"
        "            else if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) == MAX_LEVEL\n"
        "                || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL))\n"
        "                || levelCappedBadge(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "Cmd_getexp state 2 capped branch",
    ),
    # 4. Cmd_getexp state 2: clamp the gain after all multipliers,
    # before the "gained X EXP" message buffers are prepared.
    (
        "src/battle_script_commands.c",
        "                    else\n"
        "                    {\n"
        "                        i = STRINGID_EMPTYSTRING4;\n"
        "                    }\n"
        "\n"
        "                    // get exp getter battlerId",
        "                    else\n"
        "                    {\n"
        "                        i = STRINGID_EMPTYSTRING4;\n"
        "                    }\n"
        "\n"
        "                    // EDU 1.6.5: badge level cap -- clamp the gain so\n"
        "                    // the mon never passes the cap in a single battle.\n"
        "                    gBattleMoveDamage = BadgeLevelCap_ClampExpGain(&gPlayerParty[monId], gBattleMoveDamage);\n"
        "\n"
        "                    // get exp getter battlerId",
        "Cmd_getexp state 2 clamp call",
    ),
    # 5. Cmd_getexp state 3: emit gate gains the badge predicate.
    (
        "src/battle_script_commands.c",
        "            if (GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_HP) && GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_LEVEL) != MAX_LEVEL\n"
        "            && !levelCappedNuzlocke(GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_LEVEL)))",
        "            if (GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_HP) && GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_LEVEL) != MAX_LEVEL\n"
        "            && !levelCappedNuzlocke(GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_LEVEL))\n"
        "            && !levelCappedBadge(GetMonData(&gPlayerParty[gBattleStruct->expGetterMonId], MON_DATA_LEVEL)))",
        "Cmd_getexp state 3 emit gate",
    ),
    # 6. PlayerHandleExpUpdate: no EXP task at the badge cap.
    (
        "src/battle_controller_player.c",
        "    if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_LEVEL\n"
        "    || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "    if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_LEVEL\n"
        "    || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL))\n"
        "    || levelCappedBadge(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "PlayerHandleExpUpdate gate",
    ),
    # 7. PlayerPartnerHandleExpUpdate: same, for partner doubles.
    (
        "src/battle_controller_player_partner.c",
        "    if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_LEVEL\n"
        "    || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "    if (GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL) >= MAX_LEVEL\n"
        "    || levelCappedNuzlocke(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL))\n"
        "    || levelCappedBadge(GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL)))",
        "PlayerPartnerHandleExpUpdate gate",
    ),
    # 8. Daycare: guard gains the badge predicate...
    (
        "src/daycare.c",
        "    && !levelCappedNuzlocke(GetMonData(&pokemon, MON_DATA_LEVEL)))",
        "    && !levelCappedNuzlocke(GetMonData(&pokemon, MON_DATA_LEVEL))\n"
        "    && !levelCappedBadge(GetMonData(&pokemon, MON_DATA_LEVEL)))",
        "daycare guard",
    ),
    # 9. ...and the clamp target becomes min(Nuzlocke cap, badge cap).
    (
        "src/daycare.c",
        "        levelCap = getLevelCap();",
        "        levelCap = getLevelCap();\n"
        "        if (GetBadgeLevelCap() < levelCap)\n"
        "            levelCap = GetBadgeLevelCap();",
        "daycare clamp target",
    ),
    # 10. Rare Candy: blocked at the badge cap.
    (
        "src/party_menu.c",
        "    if ((GetMonData(mon, MON_DATA_LEVEL) != MAX_LEVEL\n"
        "    && !levelCappedNuzlocke(GetMonData(mon, MON_DATA_LEVEL)))",
        "    if ((GetMonData(mon, MON_DATA_LEVEL) != MAX_LEVEL\n"
        "    && !levelCappedNuzlocke(GetMonData(mon, MON_DATA_LEVEL))\n"
        "    && !levelCappedBadge(GetMonData(mon, MON_DATA_LEVEL)))",
        "Rare Candy gate",
    ),
    # 11. Battle EXP bar: zeroed at the badge cap.
    (
        "src/battle_interface.c",
        "        if (level == MAX_LEVEL || levelCappedNuzlocke(level))",
        "        if (level == MAX_LEVEL || levelCappedNuzlocke(level) || levelCappedBadge(level))",
        "battle EXP bar",
    ),
    # 12. Summary EXP progress bar: zeroed at the badge cap.
    (
        "src/pokemon_summary_screen.c",
        "    if (summary->level < MAX_LEVEL && !levelCappedNuzlocke(summary->level))",
        "    if (summary->level < MAX_LEVEL && !levelCappedNuzlocke(summary->level) && !levelCappedBadge(summary->level))",
        "Summary EXP progress bar",
    ),
    # 13. Summary "EXP to next level": 0 at the badge cap.
    (
        "src/pokemon_summary_screen.c",
        "    if (sum->level < MAX_LEVEL && !levelCappedNuzlocke(sum->level))",
        "    if (sum->level < MAX_LEVEL && !levelCappedNuzlocke(sum->level) && !levelCappedBadge(sum->level))",
        "Summary EXP to next level",
    ),
    # 14. Cmd_getexp state 2: cap message. When this gain lands the mon
    # exactly on the cap, the EXP message gains the cap notice (active
    # battler / EXP Share holder); a benched mon under EXP ALL gets the
    # notice alone. Later gains at the cap take the capped branch
    # (patch 3) and show no message, so there is no spam.
    (
        "src/battle_script_commands.c",
        "                    // Show individual EXP message for active battlers and held EXP Share\n"
        "                    // When EXP. ALL is on, benched mons get a summary message in state 5 instead\n"
        "                    if (isActiveBattler || (holdEffect == HOLD_EFFECT_EXP_SHARE && !expAllOn))\n"
        "                        PrepareStringBattle(STRINGID_PKMNGAINEDEXP, GetExpMessageBattlerId(gBattleStruct->expGetterBattlerId));",
        "                    // Show individual EXP message for active battlers and held EXP Share\n"
        "                    // When EXP. ALL is on, benched mons get a summary message in state 5 instead\n"
        "                    if (isActiveBattler || (holdEffect == HOLD_EFFECT_EXP_SHARE && !expAllOn))\n"
        "                    {\n"
        "                        // EDU 1.6.5: badge level cap -- if this gain lands\n"
        "                        // the mon exactly on the cap, the EXP message\n"
        "                        // gains a second page with the cap notice (once:\n"
        "                        // later gains at the cap take the capped branch\n"
        "                        // above and show no message at all).\n"
        "                        if (BadgeLevelCap_GainHitsCap(&gPlayerParty[monId], gBattleMoveDamage))\n"
        "                            PrepareStringBattle(STRINGID_PKMNGAINEDEXPCAP, GetExpMessageBattlerId(gBattleStruct->expGetterBattlerId));\n"
        "                        else\n"
        "                            PrepareStringBattle(STRINGID_PKMNGAINEDEXP, GetExpMessageBattlerId(gBattleStruct->expGetterBattlerId));\n"
        "                    }\n"
        "                    else if (BadgeLevelCap_GainHitsCap(&gPlayerParty[monId], gBattleMoveDamage))\n"
        "                    {\n"
        "                        // EDU 1.6.5: benched mon under EXP. ALL hit the\n"
        "                        // cap -- no individual EXP message exists for it,\n"
        "                        // but the cap notice shows once.\n"
        "                        PrepareStringBattle(STRINGID_PKMNHITLEVELCAP, GetExpMessageBattlerId(gBattleStruct->expGetterBattlerId));\n"
        "                    }",
        "Cmd_getexp state 2 cap message",
    ),
    # 15a. New STRINGIDs for the cap messages (384, 385).
    (
        "include/constants/battle_string_ids.h",
        "#define STRINGID_PKMNGAINEDEXPALL           383",
        "#define STRINGID_PKMNGAINEDEXPALL           383\n"
        "#define STRINGID_PKMNGAINEDEXPCAP           384\n"
        "#define STRINGID_PKMNHITLEVELCAP            385",
        "battle STRINGIDs for cap messages",
    ),
    # 15b. Grow the battle strings table count to cover them.
    (
        "include/constants/battle_string_ids.h",
        "#define BATTLESTRINGS_COUNT                 384",
        "#define BATTLESTRINGS_COUNT                 386",
        "BATTLESTRINGS_COUNT 384 -> 386",
    ),
    # 16. The two cap strings, in pt-BR without accents, inserted just
    # before the battle strings table (anchor is code, not a string
    # literal, so it matches in the pristine tree and after the
    # translation step alike).
    (
        "src/battle_message.c",
        "const u8 * const gBattleStringsTable[BATTLESTRINGS_COUNT - BATTLESTRINGS_TABLE_START] =",
        "// EDU 1.6.5: badge level cap messages (pt-BR, no accents). Shown once\n"
        "// when a mon's EXP gain lands it exactly on the cap: the first string\n"
        "// is the normal EXP message with a second page carrying the cap notice\n"
        "// (active battler / EXP Share holder); the second is the notice alone\n"
        "// (benched mon under EXP. ALL, which gets no individual EXP message).\n"
        "static const u8 sText_PkmnGainedExpCap[] = _(\n"
        "    \"{B_BUFF1} ganhou{B_BUFF2}\\n\"\n"
        "    \"{B_BUFF3} Pontos de EXP.!\\p\"\n"
        "    \"{B_BUFF1} atingiu o limite de level!\\p\"\n"
        "    \"\");\n"
        "static const u8 sText_PkmnHitLevelCap[] = _(\n"
        "    \"{B_BUFF1} atingiu o limite de level!\\p\"\n"
        "    \"\");\n"
        "\n"
        "const u8 * const gBattleStringsTable[BATTLESTRINGS_COUNT - BATTLESTRINGS_TABLE_START] =",
        "battle_message.c cap strings",
    ),
    # 17. Table entries for the two new strings.
    (
        "src/battle_message.c",
        "    [STRINGID_PKMNGAINEDEXPALL - BATTLESTRINGS_TABLE_START] = sText_PkmnGainedEXPAll,",
        "    [STRINGID_PKMNGAINEDEXPALL - BATTLESTRINGS_TABLE_START] = sText_PkmnGainedEXPAll,\n"
        "    [STRINGID_PKMNGAINEDEXPCAP - BATTLESTRINGS_TABLE_START] = sText_PkmnGainedExpCap,\n"
        "    [STRINGID_PKMNHITLEVELCAP - BATTLESTRINGS_TABLE_START] = sText_PkmnHitLevelCap,",
        "battle strings table entries for cap messages",
    ),
]

# New identifiers this script introduces; they must not exist yet.
NEW_IDENTIFIERS = (
    "GetBadgeLevelCap",
    "levelCappedBadge",
    "BadgeLevelCap_ClampExpGain",
    "BadgeLevelCap_GainHitsCap",
    "sBadgeLevelCaps",
    "STRINGID_PKMNGAINEDEXPCAP",
    "STRINGID_PKMNHITLEVELCAP",
    "sText_PkmnGainedExpCap",
    "sText_PkmnHitLevelCap",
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


def patch(root: Path, dry_run: bool) -> str:
    files = sorted({relative for relative, _, _, _ in PATCHES})
    contents = {relative: read_text(root, relative) for relative in files}

    if MARKER in contents["src/battle_setup.c"]:
        print("SKIP: badge level cap already applied (marker present)")
        return "SKIPPED"

    # Collision guard: the new identifiers must not exist anywhere in
    # the touched files yet (a second script, or a partial application).
    for relative, content in contents.items():
        for ident in NEW_IDENTIFIERS:
            if ident in content:
                raise SystemExit(
                    f"Patch safety check failed: identifier {ident} "
                    f"already present in {relative}")

    new_contents = dict(contents)
    for relative, old, new, label in PATCHES:
        new_contents[relative] = replace_exact(
            new_contents[relative], old, new, 1, label)
        print(f"[OK] {label} ({relative})")

    if dry_run:
        print("DRY-RUN OK: all 17 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    for relative in files:
        if new_contents[relative] != contents[relative]:
            write_text(root, relative, new_contents[relative])
    print("Applied badge level cap: 11 files, 17 edits "
          "(table 15/25/35/36/37/40/47/48/58, E4 60, champion 100)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply the badge level cap (1.6.5, item 2).")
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
