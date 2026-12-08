# Battle backgrounds v0.9 — RavePossum's Vanilla+ set

## What changed

Every battle background in the game is now RavePossum's **Vanilla+ Battle
Backgrounds**: Gen 4 style battle platforms fitted to the Gen 3
backgrounds, built from Ruki's HGSS/DPPt battle background ports. All
12 terrains are replaced: tall grass, long grass, sand, underwater,
water, pond, rock, cave, sky, building, plain and stadium — including
the gym, Team Magma/Aqua, Elite Four, Frontier and legendary palettes.

Which background a battle uses did **not** change: it is still decided
by the map and the tile under the player (`BattleSetup_GetTerrainId`)
and by the map battle scene (`DrawMainBattleBackground`). A battle on
Route 101 still shows grass, a cave battle still shows cave, a surf
battle still shows water. This is presentation only; battle mechanics
stay 100% Generation III.

Two scene routings change, exactly as the set's README requires:
- Gym leaders now fight on the **Stadium** background with the
  StadiumLeader palette (was the Building background).
- Team Magma / Team Aqua hideout scenes now use the **Building**
  background with the BuildingMagma / BuildingAqua palettes (was the
  Stadium background).
- The PLAIN terrain finally has its own tiles and tilemap instead of
  reusing the Building ones.

## Credits

- **RavePossum** — the Vanilla+ set.
- **Ruki** (also Gold, Overlord Kaktus) — the HGSS and DPPt battle
  background ports the set is built from.
- Source: Team Aqua's Hideout asset repo,
  `Battle Backgrounds/RavePossum`, commit `3e06f6f9` as credited by
  PKMN-World's `CREDITS.md`.
- Licence: the set is **free to use and modify for anyone, but please
  credit RavePossum and Ruki** (README of the set, Team Aqua's Hideout
  asset repo). No other licence applies to these files.

## Files

- `assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip` — the donor's
  `battle_terrain/` folder (12 subfolders, 67 files), zipped as-is.
- `scripts/apply_edu_battle_bg.py` — installs the pack into
  `graphics/battle_terrain/` and applies the code changes above.
- This document. The full preparation notes, manifest and verification
  are in `presentation-v09/PREPARE_V09.md` in the workspace (not
  committed).
