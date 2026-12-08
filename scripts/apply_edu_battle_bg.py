#!/usr/bin/env python3
"""Apply RavePossum's Vanilla+ battle backgrounds to the pinned Modern Emerald source.

Replaces the 10 vanilla battle terrains (plus the sky/stadium special
backgrounds) with the Vanilla+ set, which fits Gen 4 style battle
platforms to the Gen 3 backgrounds, and wires the code changes the
set's README requires. Battle terrain itself is unchanged: which
background a battle uses is still decided by the map/tile under the
player (BattleSetup_GetTerrainId) and the map battle scene
(DrawMainBattleBackground), so this is presentation only -- 100% Gen
III mechanics are preserved.

Donor: RavePossum's Vanilla+ Battle Backgrounds, from the Team Aqua's
Hideout asset repo
(https://github.com/TeamAquasHideout/Team-Aquas-Asset-Repo/tree/main/Battle%20Backgrounds/RavePossum),
commit 3e06f6f9 as credited by PKMN-World's CREDITS.md. The set is
"free to use and modify for anyone, but please credit RavePossum and
Ruki" (Ruki did the HGSS/DPPt ports the set is built from). Credits
are carried in docs/BATTLE_BACKGROUNDS_V0.9.md.

Asset pack: assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip --
the donor's battle_terrain/ folder (12 subfolders), zipped as-is.
The script verifies the manifest below before touching the tree, so a
wrong or incomplete pack fails loudly instead of breaking the build.

Code changes (from the set's README, adapted to Modern Emerald
ff218fcf...; the README's pokeemerald-expansion-only section,
src/pokemon_sprite_visualizer.c, does not exist here and is skipped):
- include/graphics.h: drop BuildingLeader / StadiumAqua / StadiumMagma
  externs; add BuildingAqua / BuildingMagma / StadiumLeader and the
  new Plain tiles/tilemap externs.
- src/data/graphics/battle_terrain.h: Frontier palette moves from
  stadium/ to building/; BuildingAqua = building/palette4,
  BuildingMagma = building/palette5, StadiumLeader = stadium/palette8;
  add Plain tiles/tilemap INCBINs.
- src/battle_bg.c sBattleTerrainTable: PLAIN now uses its own Plain
  tiles/tilemap instead of reusing the Building ones.
- src/battle_bg.c DrawMainBattleBackground + LoadChosenBattleElement:
  gym leaders fight on the Stadium background with the StadiumLeader
  palette (was Building + BuildingLeader); Magma/Aqua hideout scenes
  use the Building background with BuildingMagma/BuildingAqua palettes
  (was Stadium + StadiumMagma/StadiumAqua).
- Obsolete vanilla files are removed with the folders they live in:
  building/palette3.pal, stadium/palette1.pal, stadium/palette2.pal,
  stadium/battle_frontier.pal. Nothing else in the tree is touched:
  no title, starter, menu or translation files.

Files patched: src/battle_bg.c, include/graphics.h,
src/data/graphics/battle_terrain.h, graphics/battle_terrain/*.
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PACK = PROJECT_ROOT / "assets" / "edu_battle_bg" / "Battle_Terrain_Vanilla_Plus.zip"

# Required files per terrain folder in the donor pack. Verified against
# the Team Aqua's Hideout asset repo (building, cave, plain, sky and
# stadium via the GitHub API; tall_grass and water via PKMN-World's
# copy of the same set, which matches file for file apart from
# PKMN-World's own extra palettes). The remaining folders follow the
# same standard 5-file pattern; the script fails loudly if any required
# file is missing, so a wrong pack cannot slip through.
REQUIRED_FILES = {
    "building": {
        "anim_map.bin", "anim_tiles.png", "battle_frontier.pal",
        "map.bin", "palette.pal", "palette2.pal", "palette4.pal",
        "palette5.pal", "tiles.png",
    },
    "cave": {
        "anim_map.bin", "anim_tiles.png", "groudon.pal", "map.bin",
        "palette.pal", "tiles.png",
    },
    "long_grass": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "plain": {"map.bin", "palette.pal", "tiles.png"},
    "pond_water": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "rock": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "sand": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "sky": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "stadium": {
        "map.bin", "palette3.pal", "palette4.pal", "palette5.pal",
        "palette6.pal", "palette7.pal", "palette8.pal", "tiles.png",
    },
    "tall_grass": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "underwater": {
        "anim_map.bin", "anim_tiles.png", "map.bin", "palette.pal",
        "tiles.png",
    },
    "water": {
        "anim_map.bin", "anim_tiles.png", "kyogre.pal", "map.bin",
        "palette.pal", "tiles.png",
    },
}

# Vanilla files that the pack does not contain and that nothing
# references after the code changes below. install_graphics() deletes
# the whole terrain folder before copying the pack in, so these go
# away with it; listed here so the intent is explicit.
OBSOLETE_VANILLA_FILES = {
    "building/palette3.pal",
    "stadium/palette1.pal",
    "stadium/palette2.pal",
    "stadium/battle_frontier.pal",
}


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    (ROOT / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def install_graphics() -> None:
    if not PACK.is_file():
        raise SystemExit(f"Vanilla+ battle background pack not found: {PACK}")
    with zipfile.ZipFile(PACK, "r") as archive:
        if archive.testzip() is not None:
            raise SystemExit(f"Vanilla+ battle background pack is corrupt: {PACK}")
        entries = set(archive.namelist())
        for terrain, required in sorted(REQUIRED_FILES.items()):
            missing = sorted(f"battle_terrain/{terrain}/{name}" for name in required
                             if f"battle_terrain/{terrain}/{name}" not in entries)
            if missing:
                raise SystemExit(
                    "Vanilla+ battle background pack is missing: " + ", ".join(missing)
                )
        # Manifest verified: only now touch the tree. Replace each
        # terrain folder wholesale so obsolete vanilla files (see
        # OBSOLETE_VANILLA_FILES) cannot linger and get built.
        for terrain in sorted(REQUIRED_FILES):
            destination = ROOT / "graphics" / "battle_terrain" / terrain
            if destination.exists():
                shutil.rmtree(destination)
            destination.mkdir(parents=True)
            for name in sorted(entries):
                prefix = f"battle_terrain/{terrain}/"
                if name.startswith(prefix) and not name.endswith("/"):
                    (destination / name[len(prefix):]).write_bytes(archive.read(name))
    print(f"Battle backgrounds: installed Vanilla+ pack ({PACK.name}) "
          f"into graphics/battle_terrain/ ({len(REQUIRED_FILES)} terrains).")


def patch_graphics_header() -> None:
    path = "include/graphics.h"
    src = read_text(path)
    src = replace_exact(
        src,
        """extern const u32 gBattleTerrainPalette_BuildingGym[];
extern const u32 gBattleTerrainPalette_BuildingLeader[];
extern const u32 gBattleTerrainPalette_StadiumAqua[];
extern const u32 gBattleTerrainPalette_StadiumMagma[];""",
        """extern const u32 gBattleTerrainPalette_BuildingGym[];
extern const u32 gBattleTerrainPalette_BuildingAqua[];
extern const u32 gBattleTerrainPalette_BuildingMagma[];
extern const u32 gBattleTerrainPalette_StadiumLeader[];
extern const u32 gBattleTerrainTiles_Plain[];
extern const u32 gBattleTerrainTilemap_Plain[];""",
        1,
        "graphics.h battle terrain palette externs",
    )
    write_text(path, src)
    print("graphics.h: BuildingLeader/StadiumAqua/StadiumMagma externs replaced.")


def patch_battle_terrain_header() -> None:
    path = "src/data/graphics/battle_terrain.h"
    src = read_text(path)
    src = replace_exact(
        src,
        'const u32 gBattleTerrainPalette_Frontier[] = INCBIN_U32("graphics/battle_terrain/stadium/battle_frontier.gbapal.lz"); // this is also used for link battles',
        'const u32 gBattleTerrainPalette_Frontier[] = INCBIN_U32("graphics/battle_terrain/building/battle_frontier.gbapal.lz"); // this is also used for link battles',
        1,
        "Frontier palette moves from stadium/ to building/",
    )
    src = replace_exact(
        src,
        """const u32 gBattleTerrainPalette_BuildingLeader[] = INCBIN_U32("graphics/battle_terrain/building/palette3.gbapal.lz");
const u32 gBattleTerrainPalette_StadiumAqua[] = INCBIN_U32("graphics/battle_terrain/stadium/palette1.gbapal.lz");
const u32 gBattleTerrainPalette_StadiumMagma[] = INCBIN_U32("graphics/battle_terrain/stadium/palette2.gbapal.lz");""",
        """const u32 gBattleTerrainPalette_BuildingAqua[] = INCBIN_U32("graphics/battle_terrain/building/palette4.gbapal.lz");
const u32 gBattleTerrainPalette_BuildingMagma[] = INCBIN_U32("graphics/battle_terrain/building/palette5.gbapal.lz");
const u32 gBattleTerrainPalette_StadiumLeader[] = INCBIN_U32("graphics/battle_terrain/stadium/palette8.gbapal.lz");""",
        1,
        "BuildingAqua/BuildingMagma/StadiumLeader palette INCBINs",
    )
    src = replace_exact(
        src,
        'const u32 gBattleTerrainPalette_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/palette.gbapal.lz");',
        """const u32 gBattleTerrainPalette_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/palette.gbapal.lz");
const u32 gBattleTerrainTiles_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/tiles.4bpp.lz");
const u32 gBattleTerrainTilemap_Plain[] = INCBIN_U32("graphics/battle_terrain/plain/map.bin.lz");""",
        1,
        "Plain tiles/tilemap INCBINs",
    )
    write_text(path, src)
    print("battle_terrain.h: Frontier/Aqua/Magma/Leader palettes and Plain tiles rewired.")


def patch_battle_bg() -> None:
    path = "src/battle_bg.c"
    src = read_text(path)

    # --- sBattleTerrainTable: PLAIN gets its own tiles/tilemap. ----
    src = replace_exact(
        src,
        """    [BATTLE_TERRAIN_PLAIN] =
    {
        .tileset = gBattleTerrainTiles_Building,
        .tilemap = gBattleTerrainTilemap_Building,
        .entryTileset = gBattleTerrainAnimTiles_Building,
        .entryTilemap = gBattleTerrainAnimTilemap_Building,
        .palette = gBattleTerrainPalette_Plain,
    },""",
        """    [BATTLE_TERRAIN_PLAIN] =
    {
        .tileset = gBattleTerrainTiles_Plain,
        .tilemap = gBattleTerrainTilemap_Plain,
        .entryTileset = gBattleTerrainAnimTiles_Building,
        .entryTilemap = gBattleTerrainAnimTilemap_Building,
        .palette = gBattleTerrainPalette_Plain,
    },""",
        1,
        "PLAIN terrain uses its own tiles/tilemap",
    )

    # --- DrawMainBattleBackground: gym leaders on Stadium. ---------
    src = replace_exact(
        src,
        """            if (trainerClass == TRAINER_CLASS_LEADER)
            {
                LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
                LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
                LoadCompressedPalette(gBattleTerrainPalette_BuildingLeader, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                return;
            }""",
        """            if (trainerClass == TRAINER_CLASS_LEADER)
            {
                LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
                LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
                LoadCompressedPalette(gBattleTerrainPalette_StadiumLeader, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                return;
            }""",
        1,
        "DrawMainBattleBackground: leaders use Stadium + StadiumLeader",
    )
    src = replace_exact(
        src,
        """        case MAP_BATTLE_SCENE_MAGMA:
            LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
            LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
            LoadCompressedPalette(gBattleTerrainPalette_StadiumMagma, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
            break;""",
        """        case MAP_BATTLE_SCENE_MAGMA:
            LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
            LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
            LoadCompressedPalette(gBattleTerrainPalette_BuildingMagma, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
            break;""",
        1,
        "DrawMainBattleBackground: Magma scene uses Building + BuildingMagma",
    )
    src = replace_exact(
        src,
        """        case MAP_BATTLE_SCENE_AQUA:
            LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
            LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
            LoadCompressedPalette(gBattleTerrainPalette_StadiumAqua, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
            break;""",
        """        case MAP_BATTLE_SCENE_AQUA:
            LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
            LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
            LoadCompressedPalette(gBattleTerrainPalette_BuildingAqua, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
            break;""",
        1,
        "DrawMainBattleBackground: Aqua scene uses Building + BuildingAqua",
    )

    # --- LoadChosenBattleElement case 3 (tiles): leaders on Stadium;
    # Magma/Aqua scenes on Building. --------------------------------
    src = replace_exact(
        src,
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
                    break;
                }""",
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
                    break;
                }""",
        1,
        "LoadChosenBattleElement case 3: leaders use Stadium tiles",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_MAGMA:
                LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
                break;""",
        """            case MAP_BATTLE_SCENE_MAGMA:
                LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
                break;""",
        1,
        "LoadChosenBattleElement case 3: Magma scene uses Building tiles",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_AQUA:
                LZDecompressVram(gBattleTerrainTiles_Stadium, (void *)(BG_CHAR_ADDR(2)));
                break;""",
        """            case MAP_BATTLE_SCENE_AQUA:
                LZDecompressVram(gBattleTerrainTiles_Building, (void *)(BG_CHAR_ADDR(2)));
                break;""",
        1,
        "LoadChosenBattleElement case 3: Aqua scene uses Building tiles",
    )

    # --- LoadChosenBattleElement case 4 (tilemaps): same swaps. ----
    src = replace_exact(
        src,
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
                    break;
                }""",
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
                    break;
                }""",
        1,
        "LoadChosenBattleElement case 4: leaders use Stadium tilemap",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_MAGMA:
                LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
                break;""",
        """            case MAP_BATTLE_SCENE_MAGMA:
                LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
                break;""",
        1,
        "LoadChosenBattleElement case 4: Magma scene uses Building tilemap",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_AQUA:
                LZDecompressVram(gBattleTerrainTilemap_Stadium, (void *)(BG_SCREEN_ADDR(26)));
                break;""",
        """            case MAP_BATTLE_SCENE_AQUA:
                LZDecompressVram(gBattleTerrainTilemap_Building, (void *)(BG_SCREEN_ADDR(26)));
                break;""",
        1,
        "LoadChosenBattleElement case 4: Aqua scene uses Building tilemap",
    )

    # --- LoadChosenBattleElement case 5 (palettes): same swaps. ----
    src = replace_exact(
        src,
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LoadCompressedPalette(gBattleTerrainPalette_BuildingLeader, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                    break;
                }""",
        """                if (trainerClass == TRAINER_CLASS_LEADER)
                {
                    LoadCompressedPalette(gBattleTerrainPalette_StadiumLeader, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                    break;
                }""",
        1,
        "LoadChosenBattleElement case 5: leaders use StadiumLeader palette",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_MAGMA:
                LoadCompressedPalette(gBattleTerrainPalette_StadiumMagma, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                break;""",
        """            case MAP_BATTLE_SCENE_MAGMA:
                LoadCompressedPalette(gBattleTerrainPalette_BuildingMagma, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                break;""",
        1,
        "LoadChosenBattleElement case 5: Magma scene uses BuildingMagma palette",
    )
    src = replace_exact(
        src,
        """            case MAP_BATTLE_SCENE_AQUA:
                LoadCompressedPalette(gBattleTerrainPalette_StadiumAqua, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                break;""",
        """            case MAP_BATTLE_SCENE_AQUA:
                LoadCompressedPalette(gBattleTerrainPalette_BuildingAqua, BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP);
                break;""",
        1,
        "LoadChosenBattleElement case 5: Aqua scene uses BuildingAqua palette",
    )

    write_text(path, src)
    print("battle_bg.c: PLAIN terrain, leaders on Stadium, Magma/Aqua on Building.")


def main() -> None:
    install_graphics()
    patch_graphics_header()
    patch_battle_terrain_header()
    patch_battle_bg()
    print("Vanilla+ battle backgrounds applied.")


if __name__ == "__main__":
    main()
