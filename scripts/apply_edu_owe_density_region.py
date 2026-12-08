#!/usr/bin/env python3
"""Visible wild Pokemon: fewer on screen, one region per area
(Pokemon Emerald: Generations).

Problem (Eduardo, 2026-12-08): as soon as he enters the game, too many
visible wild Pokemon show in the grass at once, and they come from all
three regions mixed together. He wants fewer visible at once, and the
visible ones in each area to be from the region of that area
(Kanto, Johto or Hoenn).

Root cause, measured from the pinned upstream
(Mickosis/Modern_Emerald ff218fcf18679e87e61a2b2523c83aa9e3f0df69):
- Density: include/wild_encounter_ow.h has OWE_SPAWNS_MAX 4, and
  include/config/wild_encounter.h has WE_OWE_SPAWN_REPLACEMENT TRUE,
  so UpdateOverworldWildEncounter() constantly refills the screen up
  to 4 visible spawns inside a 15x9-tile window. On a 240x160 screen
  that is crowded, and it also costs sprite/palette slots that the
  follower and wild spawns share (16-sprite object limit).
- Regions: the visible species are picked by SetSpeciesInfoForOWE()
  -> CreateEnemyPartyOWE() -> TryGenerateWildMon() from the current
  map's own table in src/data/wild_encounters.json. Those tables mix
  regions: 129 of 185 encounter entries (134 distinct maps) contain
  species from more than one region, and 19.5% of all land slots
  (342 of 1752) belong to a region other than the area's dominant
  one. Route 101 itself is 8 Hoenn / 4 Kanto slots, so a third of
  the visible spawns on the very first route are Kanto Pokemon.

Fix (visible overworld spawns ONLY -- random grass battles, fishing
and rock smash battles are untouched, and no encounter table is
edited, so battle encounter rates do not change):
1. OWE_SPAWNS_MAX 4 -> 3 in include/wild_encounter_ow.h. At most 3
   visible wild Pokemon on screen at once. Every loop and cap in
   src/wild_encounter_ow.c is sized by OWE_SPAWNS_MAX, so nothing
   else needs to change for the density part.
2. Region filter in src/wild_encounter_ow.c, inside
   SetSpeciesInfoForOWE() only: the area's region is the dominant
   region of that area's own encounter table (land pool on land
   tiles, water pool on water tiles), counted at run time from
   gWildMonHeaders -- no new table is invented, so this stays
   consistent with the Enhanced Emerald unified encounters
   (apply_enhanced_slice2.py), which use the same tables. Ties
   prefer Hoenn, then Kanto, then Johto. The pick is re-rolled up
   to 8 times until it matches the area's region; if no roll
   matches, the last pick is kept so spawning is never blocked.
   Special spawns (roamers, Feebas spots, mass outbreaks) are never
   filtered. Manually placed overworld templates keep their explicit
   species (TryGetObjectEventTemplateForOWE overrides speciesId
   after this function).

Region boundaries follow the species constants
(include/constants/species.h): Kanto 1-151 (BULBASAUR-MEW), Johto
152-251 (CHIKORITA-CELEBI), Hoenn 277+ (TREECKO onwards, including
CHIMECHO 411 and the Deoxys forms). 252-276 are the old Unown
forms, which never spawn in the wild.

On a pristine tree the script applies both changes; a second run
skips via the marker comments. --dry-run really does not modify
anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER_HEADER = "// EDU_OWE_DENSITY_2"
MARKER_C = "// EDU_OWE_REGION_FILTER"

# --- include/wild_encounter_ow.h ------------------------------------
HEADER_OLD = "#define OWE_SPAWNS_MAX                  4"
HEADER_NEW = "#define OWE_SPAWNS_MAX                  3  " + MARKER_HEADER

# --- src/wild_encounter_ow.c ----------------------------------------
# 1. Retry budget, after the spawn-countdown defines.
DEFINE_OLD = "#define OWE_SPAWN_TIME_PER_ACTIVE       15  // The number of frames that will be added to the countdown per currently active spawn."
DEFINE_NEW = (
    DEFINE_OLD
    + "\n\n#define OWE_REGION_FILTER_MAX_ATTEMPTS  8  // Max re-rolls of a visible spawn pick until its species matches the area's region."
)

# 2. Enum + forward declarations, after the SetSpeciesInfoForOWE
#    declaration.
DECLS_OLD = "static void SetSpeciesInfoForOWE(struct InfoOWE *info, u32 x, u32 y);"
DECLS_NEW = (
    DECLS_OLD
    + "\n\n"
    + MARKER_C
    + "\n// Generations: visible wild Pokemon show only the region of the\n"
    + "// area they spawn in. See apply_edu_owe_density_region.py.\n"
    + "enum OWESpeciesRegion\n"
    + "{\n"
    + "    OWE_REGION_UNKNOWN,\n"
    + "    OWE_REGION_KANTO,\n"
    + "    OWE_REGION_JOHTO,\n"
    + "    OWE_REGION_HOENN,\n"
    + "};\n"
    + "\n"
    + "static enum OWESpeciesRegion GetOWESpeciesRegion(u16 species);\n"
    + "static enum OWESpeciesRegion GetCurrentMapDominantRegionOWE(s32 x, s32 y);"
)

# 3. The region helpers + the filtered SetSpeciesInfoForOWE.
#    NOTE: the OLD text below is verbatim from the pinned upstream,
#    including the line with a single space after the first if-block.
SPECIES_FN_OLD = """static void SetSpeciesInfoForOWE(struct InfoOWE *info, u32 x, u32 y)
{
    u32 personality;

    if (!CreateEnemyPartyOWE(info, x, y))
    {
        ZeroEnemyPartyMons();
        info->speciesId = SPECIES_NONE;
        return;
    }
 
    info->speciesId = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
    info->level = GetMonData(&gEnemyParty[0], MON_DATA_LEVEL);
    personality = GetMonData(&gEnemyParty[0], MON_DATA_PERSONALITY);

    info->isShiny = ComputePlayerShinyOdds(personality, READ_OTID_FROM_SAVE);
    if (GetGenderFromSpeciesAndPersonality(info->speciesId, personality) == MON_FEMALE)
        info->isFemale = TRUE;
    else
        info->isFemale = FALSE;

    if (WE_OWE_PREVENT_SHINY_DESPAWN && info->isShiny)
        info->noDespawn = TRUE;

    if (info->category == OWE_CATEGORY_UNDEFINED)
        info->category = OWE_CATEGORY_WILD;

    ZeroEnemyPartyMons();
}
"""

SPECIES_FN_NEW = """// Generations: the region a species belongs to, by species constant.
// Kanto 1-151 (BULBASAUR-MEW), Johto 152-251 (CHIKORITA-CELEBI),
// Hoenn 277+ (TREECKO onwards, including CHIMECHO 411 and the Deoxys
// forms). 252-276 are the old Unown forms, which never spawn wild.
static enum OWESpeciesRegion GetOWESpeciesRegion(u16 species)
{
    if (species >= SPECIES_BULBASAUR && species <= SPECIES_MEW)
        return OWE_REGION_KANTO;
    if (species >= SPECIES_CHIKORITA && species <= SPECIES_CELEBI)
        return OWE_REGION_JOHTO;
    if (species >= SPECIES_TREECKO)
        return OWE_REGION_HOENN;
    return OWE_REGION_UNKNOWN;
}

// Generations: the region of the area the player is in, defined as the
// dominant region of that area's own encounter table (land pool on land
// tiles, water pool on water tiles). No encounters are invented: the
// pools come from src/data/wild_encounters.json, so this stays
// consistent with the Enhanced Emerald unified encounters. Ties prefer
// Hoenn, then Kanto, then Johto.
static enum OWESpeciesRegion GetCurrentMapDominantRegionOWE(s32 x, s32 y)
{
    const struct WildPokemonInfo *wildMonInfo;
    u32 headerId;
    u32 i, count;
    u32 kantoCount = 0;
    u32 johtoCount = 0;
    u32 hoennCount = 0;

    headerId = GetCurrentMapWildMonHeaderId();
    if (headerId == HEADER_NONE)
        return OWE_REGION_UNKNOWN;

    if (MetatileBehavior_IsWaterWildEncounter(MapGridGetMetatileBehaviorAt(x, y)))
    {
        wildMonInfo = gWildMonHeaders[headerId].waterMonsInfo;
        count = WATER_WILD_COUNT;
    }
    else
    {
        wildMonInfo = gWildMonHeaders[headerId].landMonsInfo;
        count = LAND_WILD_COUNT;
    }

    if (wildMonInfo == NULL)
        return OWE_REGION_UNKNOWN;

    for (i = 0; i < count; i++)
    {
        switch (GetOWESpeciesRegion(wildMonInfo->wildPokemon[i].species))
        {
        case OWE_REGION_KANTO:
            kantoCount++;
            break;
        case OWE_REGION_JOHTO:
            johtoCount++;
            break;
        case OWE_REGION_HOENN:
            hoennCount++;
            break;
        default:
            break;
        }
    }

    if (hoennCount > 0 && hoennCount >= kantoCount && hoennCount >= johtoCount)
        return OWE_REGION_HOENN;
    if (kantoCount > 0 && kantoCount >= johtoCount)
        return OWE_REGION_KANTO;
    if (johtoCount > 0)
        return OWE_REGION_JOHTO;
    return OWE_REGION_UNKNOWN;
}

static void SetSpeciesInfoForOWE(struct InfoOWE *info, u32 x, u32 y)
{
    u32 personality;
    u32 attempt;
    enum CategoryOWE startCategory;
    enum OWESpeciesRegion mapRegion;

    // Generations: visible spawns show only the region of the area they
    // are in (dominant region of the area's own encounter table). The
    // pick is re-rolled a few times until it matches; if no roll
    // matches, the last pick is kept so spawning is never blocked.
    // Special spawns (roamers, Feebas spots, mass outbreaks) are never
    // filtered, and random grass battles are untouched: this only
    // changes the visible overworld spawns picked here.
    mapRegion = GetCurrentMapDominantRegionOWE(x, y);
    startCategory = info->category;

    for (attempt = 0; attempt < OWE_REGION_FILTER_MAX_ATTEMPTS; attempt++)
    {
        if (!CreateEnemyPartyOWE(info, x, y))
        {
            ZeroEnemyPartyMons();
            info->speciesId = SPECIES_NONE;
            return;
        }

        // Special spawn (roamer, Feebas spot, mass outbreak): keep it.
        if (info->category != OWE_CATEGORY_UNDEFINED && info->category != OWE_CATEGORY_WILD)
            break;

        if (mapRegion == OWE_REGION_UNKNOWN
         || GetOWESpeciesRegion(GetMonData(&gEnemyParty[0], MON_DATA_SPECIES)) == mapRegion)
            break;

        // Wrong region for this area: discard this roll and try again.
        // Keep the last pick if no attempt matches, so the spawn is
        // never blocked entirely.
        if (attempt + 1 < OWE_REGION_FILTER_MAX_ATTEMPTS)
        {
            ZeroEnemyPartyMons();
            info->category = startCategory;
        }
    }

    info->speciesId = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES);
    info->level = GetMonData(&gEnemyParty[0], MON_DATA_LEVEL);
    personality = GetMonData(&gEnemyParty[0], MON_DATA_PERSONALITY);

    info->isShiny = ComputePlayerShinyOdds(personality, READ_OTID_FROM_SAVE);
    if (GetGenderFromSpeciesAndPersonality(info->speciesId, personality) == MON_FEMALE)
        info->isFemale = TRUE;
    else
        info->isFemale = FALSE;

    if (WE_OWE_PREVENT_SHINY_DESPAWN && info->isShiny)
        info->noDespawn = TRUE;

    if (info->category == OWE_CATEGORY_UNDEFINED)
        info->category = OWE_CATEGORY_WILD;

    ZeroEnemyPartyMons();
}
"""


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Fewer visible wild Pokemon (max 3) and one region per area."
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


def _replace_once(path: Path, old: str, new: str, label: str, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return f"[SKIP] {label}: already applied in {path.name}"
    if old not in text:
        raise SystemExit(
            f"[FAIL] {label}: anchor not found in {path} "
            "(tree differs from the pinned upstream?)"
        )
    if text.count(old) != 1:
        raise SystemExit(f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1")
    if dry_run:
        return f"[DRY-RUN] {label}: would change {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return f"[OK] {label}: applied to {path.name}"


def main(argv: list[str] | None = None) -> int:
    root, dry_run = parse_args(sys.argv[1:] if argv is None else argv)

    header = root / "include" / "wild_encounter_ow.h"
    source = root / "src" / "wild_encounter_ow.c"
    for path in (header, source):
        if not path.is_file():
            raise SystemExit(f"[FAIL] missing file: {path}")

    results = []
    results.append(
        _replace_once(
            header, HEADER_OLD, HEADER_NEW, "OWE_SPAWNS_MAX 4 -> 3", dry_run
        )
    )
    results.append(
        _replace_once(
            source,
            DEFINE_OLD,
            DEFINE_NEW,
            "OWE_REGION_FILTER_MAX_ATTEMPTS define",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            source, DECLS_OLD, DECLS_NEW, "region enum + declarations", dry_run
        )
    )
    results.append(
        _replace_once(
            source,
            SPECIES_FN_OLD,
            SPECIES_FN_NEW,
            "region helpers + filtered SetSpeciesInfoForOWE",
            dry_run,
        )
    )

    for line in results:
        print(line)
    if dry_run:
        print("[DRY-RUN] Simulation complete; disk was not modified.")
    else:
        print("[OK] All changes applied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
