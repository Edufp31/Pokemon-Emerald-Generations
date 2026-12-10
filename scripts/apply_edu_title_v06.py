#!/usr/bin/env python3
"""Apply the Pokemon Emerald: Generations v0.6 title + main-menu animation.

Replaces the v0.5 title art path (scripts/apply_edu_title.py: sunset scene
+ falling EMERALD/GENERATIONS/EDUFP logo pieces) with the v0.6 art:
a finished 240x160 composite title scene (logo, Rayquaza, Treecko baked
in), a blinking PRESS START sprite in the v0.6 pixel font, and a
Treecko/Rayquaza fly-toward intro on the new menu background.

What changes
------------
src/title_screen.c
  * Title background: graphics/title_screen/edu_v06_title_bg.* (8bpp,
    598 tiles, 38272 bytes, VRAM 0x0000-0x9580, tilemap screenbase 31).
    The baked PRESS START text was painted out of the art (one smooth
    cliff/sea gradient strip) so the sprite below can blink it.
  * The v0.5 falling-logo sprites are REMOVED (enum value, forward
    declarations, INCBIN lines, OamData/template/sheet/palette, the
    fall callback, CreateEdufpTitleLogoWord/CreateEdufpTitleLogo, the
    Phase1 start call and the sheet/palette loads). They would double
    the logo: the v0.6 art already has the logo baked in, and the
    separate logo.png is a tall stacked layout (1200x748) that cannot
    land on this 240x160 scene without covering Rayquaza. The v0.2
    flow is kept as a state machine: fade in -> PRESS START blinks ->
    START -> main menu; only the falling sprites are gone.
  * PRESS START is now two 64x16 sprites
    (graphics/title_screen/edu_v06_press_start.*, 0x400 bytes, tag
    0xE010) with a 32-frames-on / 32-frames-off blink callback.
    The vanilla PRESS START/copyright banner code is left in place,
    dormant: it is only kept alive by the Phase2 call, and removing
    it would be a bigger, riskier deletion for no benefit.
  * The logo shine stays neutralised (v0.3): it writes to BG palette
    0 and would corrupt the background palette.
  * NOT done: Rayquaza blink. The baked eye is a ~3-5 px slit that
    cannot be isolated reliably, and the separate aberto/fechado
    frames are different art whose eye region (head stripe, scales,
    mouth) does not isolate to a clean sprite. See
    docs/PREPARE_TITLE_ANIM.md (pending). The baked eye stays as-is.

src/main_menu.c
  * Menu background: graphics/interface/edu_v06_menu_bg.* (8bpp, 482
    tiles, 30848 bytes, VRAM 0x0000-0x7880). Tile rows 4-5 and 8-9,
    cols 2-27, are flat bands of the row's margin-average colour:
    they sit behind the opaque BG0 menu windows (save info / menu
    items) in both states (WIN0 rows 4-5 + WIN1 rows 8-9 without a
    save; WIN2 rows 4-9 with one), so their art is never visible
    once the menu text is drawn; flattening them is what brings
    the photographic art under the 512-tile ceiling imposed by the
    BG0 windows at charbase 2 (0x8000). Rows 6-7 keep their full
    art -- [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): they are exposed
    below OPCOES in the menu without a save, and during the fly
    intro no window is drawn yet. The menu windows still need BG
    palette 2 (indices 32-47) and palette 15 (indices 240-255),
    which the art never uses.
  * Fly-toward intro (first entry from the title only, never when
    returning from OPCOES): Treecko appears in battle pose
    (graphics/interface/edu_v06_treecko.*, 64x64, tag 0xE012) at the
    bottom left while Rayquaza (graphics/interface/
    edu_v06_rayquaza_fly.*, two 64x64 frames, tag 0xE011) zooms toward
    the screen with an affine matrix (frame 0 "perto" 0.5x -> 1.2x,
    then frame 1 "cara na tela" to ~1.55x), then both vanish and the
    menu text (NOVO JOGO / CONTINUAR / OPCOES) appears. Any of
    A/B/START skips the intro. The v1.4 menu-logo fix is respected:
    no EDUFP wordmark sprites are created here.
  * NOT done: moving clouds / falling leaves. Both need a second BG
    layer with its own tiles and no cloud/leaf layer art was supplied.
    See docs/PREPARE_TITLE_ANIM.md (pending).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The v1.3 chain + v1.4 fixes are already applied: the v0.5 title
    logo code must be present in src/title_screen.c, and the v1.4
    menu-logo fix must already have removed the EDUFP wordmark from
    src/main_menu.c (TAG_EDU_MENU_LOGO / CreateEduMenuLogo must be
    absent). Run this script AFTER the v1.3/v1.4 chain, never before.
  * All asset files must exist under title-v06/assets/ with the exact
    decompressed sizes checked below (LZ77 payloads are decompressed
    and measured; .gbapal sizes are checked exactly).

Usage: apply_edu_title_v06.py [--dry-run] [repo]
  --dry-run: verify every anchor and asset, print what would change,
  exit 0 without modifying any file.
  Second run: prints SKIP and exits 0 without changing anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// EDU_TITLE_V06"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS = PROJECT_ROOT / "assets"

# name -> (repo-relative destination, decompressed size or None)
TITLE_ASSETS = {
    "edu_v06_title_bg.4bpp.lz": ("graphics/title_screen/edu_v06_title_bg.4bpp.lz", 38272),
    "edu_v06_title_bg.bin.lz": ("graphics/title_screen/edu_v06_title_bg.bin.lz", 2048),
    "edu_v06_title_bg.gbapal": ("graphics/title_screen/edu_v06_title_bg.gbapal", 512),
    "edu_v06_press_start.4bpp.lz": ("graphics/title_screen/edu_v06_press_start.4bpp.lz", 1024),
    "edu_v06_press_start.gbapal": ("graphics/title_screen/edu_v06_press_start.gbapal", 32),
}
MENU_ASSETS = {
    "edu_v06_menu_bg.4bpp.lz": ("graphics/interface/edu_v06_menu_bg.4bpp.lz", 30848),
    "edu_v06_menu_bg.bin.lz": ("graphics/interface/edu_v06_menu_bg.bin.lz", 2048),
    "edu_v06_menu_bg.gbapal": ("graphics/interface/edu_v06_menu_bg.gbapal", 512),
    "edu_v06_rayquaza_fly.4bpp.lz": ("graphics/interface/edu_v06_rayquaza_fly.4bpp.lz", 4096),
    "edu_v06_rayquaza_fly.gbapal": ("graphics/interface/edu_v06_rayquaza_fly.gbapal", 32),
    "edu_v06_treecko.4bpp.lz": ("graphics/interface/edu_v06_treecko.4bpp.lz", 2048),
    "edu_v06_treecko.gbapal": ("graphics/interface/edu_v06_treecko.gbapal", 32),
}


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Apply the Generations v0.6 title + menu animation.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Verify only; do not modify any file.")
    parser.add_argument("repo", nargs="?", default=None,
                        help="Repository root (default: current directory).")
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve() if args.repo else Path.cwd().resolve()
    return root, bool(args.dry_run)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} "
            f"occurrence(s), found {found}")
    return content.replace(old, new)


def lz77_decompressed_size(data: bytes) -> int:
    """GBA LZ77 (type 0x10) payload size from the header, then verify by
    actually decompressing (cheap at these sizes)."""
    if len(data) < 4 or data[0] != 0x10:
        raise SystemExit("Not a GBA LZ77 (0x10) payload")
    size = int.from_bytes(data[1:4], "little")
    out = bytearray()
    i = 4
    while len(out) < size:
        flags = data[i]
        i += 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if flags >> bit & 1:
                v = (data[i] << 8) | data[i + 1]
                i += 2
                n = (v >> 12) + 3
                disp = (v & 0xFFF) + 1
                for _ in range(n):
                    out.append(out[-disp])
            else:
                out.append(data[i])
                i += 1
    if len(out) != size:
        raise SystemExit(f"LZ77 decompress size mismatch: got {len(out)}, "
                         f"header says {size}")
    return size


def install_assets(root: Path, mapping: dict[str, tuple[str, int]],
                   dry_run: bool, report: list[str]) -> None:
    for name, (dest, raw_size) in sorted(mapping.items()):
        src = ASSETS / name
        if not src.is_file():
            raise SystemExit(f"Required asset not found: {src}")
        data = src.read_bytes()
        if name.endswith(".lz"):
            got = lz77_decompressed_size(data)
            if got != raw_size:
                raise SystemExit(
                    f"Asset {name}: decompressed size {got}, "
                    f"expected {raw_size}")
        elif len(data) != raw_size:
            raise SystemExit(f"Asset {name}: size {len(data)}, "
                             f"expected {raw_size}")
        if not dry_run:
            target = root / dest
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        report.append(f"[OK] {dest} ({len(data)} bytes, "
                      f"raw {raw_size} bytes)")


# ----------------------------------------------------------------------
# src/title_screen.c
# ----------------------------------------------------------------------
TITLE_ENUM_OLD = "    TAG_EDUFP_TITLE_LOGO,\n};"
TITLE_ENUM_NEW = "    TAG_EDUFP_TITLE_V06_PRESS_START = 0xE010,\n};"

TITLE_DECLS_OLD = """static void SpriteCB_EdufpTitleLogo(struct Sprite *sprite);
static void CreateEdufpTitleLogo(void);
static void CreateEdufpTitleLogoWord(u8 firstPiece, u8 numPieces, s16 centerY, u8 delay, u8 phase);
static void CreatePressStartBanner(s16 x, s16 y);"""
TITLE_DECLS_NEW = """static void SpriteCB_EdufpTitleV06PressStart(struct Sprite *sprite);
static void CreateEdufpTitleV06PressStart(void);
static void CreatePressStartBanner(s16 x, s16 y);"""

TITLE_INCBIN_OLD = """static const u32 sEdufpTitleBgGfx[] = INCBIN_U32("graphics/title_screen/edu_fp_bg.4bpp.lz");
static const u32 sEdufpTitleBgTilemap[] = INCBIN_U32("graphics/title_screen/edu_fp_bg.bin.lz");
static const u16 sEdufpTitleBgPal[] = INCBIN_U16("graphics/title_screen/edu_fp_bg.gbapal");
static const u32 sEdufpTitleLogoGfx[] = INCBIN_U32("graphics/title_screen/edu_title_logo.4bpp.lz");
static const u16 sEdufpTitleLogoPal[] = INCBIN_U16("graphics/title_screen/edu_title_logo.gbapal");"""
TITLE_INCBIN_NEW = """static const u32 sEdufpTitleBgGfx[] = INCBIN_U32("graphics/title_screen/edu_v06_title_bg.4bpp.lz");
static const u32 sEdufpTitleBgTilemap[] = INCBIN_U32("graphics/title_screen/edu_v06_title_bg.bin.lz");
static const u16 sEdufpTitleBgPal[] = INCBIN_U16("graphics/title_screen/edu_v06_title_bg.gbapal");
static const u32 sEdufpTitleV06PressStartGfx[] = INCBIN_U32("graphics/title_screen/edu_v06_press_start.4bpp.lz");
static const u16 sEdufpTitleV06PressStartPal[] = INCBIN_U16("graphics/title_screen/edu_v06_press_start.gbapal");"""

TITLE_LOGO_RESOURCES_OLD = """// EDUFP logo: eight 64x32 4bpp pieces (EMERALD 0-2, GENERATIONS 3-5,
// EDUFP 6-7), 32 tiles each, one 16-colour palette.
static const struct OamData sEdufpTitleLogoOamData =
{
    .y = DISPLAY_HEIGHT,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(64x32),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(64x32),
    .tileNum = 0,
    .priority = 0,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sEdufpTitleLogoSpriteTemplate =
{
    .tileTag = TAG_EDUFP_TITLE_LOGO,
    .paletteTag = TAG_EDUFP_TITLE_LOGO,
    .oam = &sEdufpTitleLogoOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_EdufpTitleLogo,
};

static const struct CompressedSpriteSheet sSpriteSheet_EdufpTitleLogo[] =
{
    {
        .data = sEdufpTitleLogoGfx,
        .size = 0x2000,
        .tag = TAG_EDUFP_TITLE_LOGO
    },
    {},
};

static const struct SpritePalette sSpritePalette_EdufpTitleLogo[] =
{
    {
        .data = sEdufpTitleLogoPal,
        .tag = TAG_EDUFP_TITLE_LOGO
    },
    {},
};"""

TITLE_PRESS_START_RESOURCES_NEW = """// EDU_TITLE_V06: PRESS START in the v0.6 pixel font -- two 64x16
// halves ("PRESS " and "START"), 32 tiles, one 16-colour palette.
// The v0.5 falling-logo sprites were removed here: the v0.6 art has
// the logo baked into the background, so falling pieces would double
// it. The vanilla PRESS START/copyright banner code stays in this
// file, dormant; this sprite supersedes it on the v0.6 title.
static const struct OamData sEdufpTitleV06PressStartOamData =
{
    .y = DISPLAY_HEIGHT,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(64x16),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(64x16),
    .tileNum = 0,
    .priority = 0,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sEdufpTitleV06PressStartSpriteTemplate =
{
    .tileTag = TAG_EDUFP_TITLE_V06_PRESS_START,
    .paletteTag = TAG_EDUFP_TITLE_V06_PRESS_START,
    .oam = &sEdufpTitleV06PressStartOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_EdufpTitleV06PressStart,
};

static const struct CompressedSpriteSheet sSpriteSheet_EdufpTitleV06PressStart[] =
{
    {
        .data = sEdufpTitleV06PressStartGfx,
        .size = 0x400,
        .tag = TAG_EDUFP_TITLE_V06_PRESS_START
    },
    {},
};

static const struct SpritePalette sSpritePalette_EdufpTitleV06PressStart[] =
{
    {
        .data = sEdufpTitleV06PressStartPal,
        .tag = TAG_EDUFP_TITLE_V06_PRESS_START
    },
    {},
};"""

TITLE_BG_COMMENT_OLD = """        // EDUFP custom 240x160 Hoenn background, 256 colours (8bpp).
        // The original title loads (logo, Rayquaza, clouds) are removed:
        // in 8bpp the background spans charblocks 0-2 (596 tiles, 38144
        // bytes, 0x0000-0x9500) and would collide with them in BG VRAM.
        // The background is loaded last and alone, so nothing overwrites it."""
TITLE_BG_COMMENT_NEW = """        // EDU_TITLE_V06 custom 240x160 Hoenn background, 256 colours
        // (8bpp). The original title loads (logo, Rayquaza, clouds)
        // are removed: in 8bpp the background spans charblocks 0-2
        // (598 tiles, 38272 bytes, 0x0000-0x9580) and would collide
        // with them in BG VRAM. The background is loaded last and
        // alone, so nothing overwrites it. The baked PRESS START text
        // was painted out of the art; the sprite below blinks it."""

TITLE_LOGO_LOAD_OLD = "        LoadCompressedSpriteSheet(&sSpriteSheet_EdufpTitleLogo[0]);"
TITLE_LOGO_LOAD_NEW = "        LoadCompressedSpriteSheet(&sSpriteSheet_EdufpTitleV06PressStart[0]);"
TITLE_LOGO_PAL_LOAD_OLD = "        LoadSpritePalette(&sSpritePalette_EdufpTitleLogo[0]);"
TITLE_LOGO_PAL_LOAD_NEW = "        LoadSpritePalette(&sSpritePalette_EdufpTitleV06PressStart[0]);"

TITLE_LOGO_FUNCS_OLD = """static void SpriteCB_EdufpTitleLogo(struct Sprite *sprite)
{
    if (sprite->data[0] > 0)
    {
        sprite->data[0]--;
        return;
    }

    if (sprite->data[3] == 0)
    {
        // Fall in, accelerating, then stop on the target line.
        sprite->data[1] += 3;
        if (sprite->data[1] > 24)
            sprite->data[1] = 24;

        sprite->y += 1 + (sprite->data[1] >> 2);
        if (sprite->y >= sprite->data[2])
        {
            sprite->y = sprite->data[2];
            sprite->data[3] = 1;
        }
    }
    else
    {
        // Landed: gentle idle wave of +/-2 px. All pieces of one word share
        // the same phase, so the word moves as one block.
        sprite->data[4] += 2;
        sprite->y2 = Sin((sprite->data[4] + sprite->data[5]) & 0xFF, 2);
    }
}

static void CreateEdufpTitleLogoWord(u8 firstPiece, u8 numPieces, s16 centerY, u8 delay, u8 phase)
{
    u8 i;
    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_LOGO);
    s16 x = DISPLAY_WIDTH / 2 - numPieces * 32 + 32;

    for (i = 0; i < numPieces; i++, x += 64)
    {
        u8 spriteId = CreateSprite(&sEdufpTitleLogoSpriteTemplate, x, -24, 0);
        if (spriteId == MAX_SPRITES)
            continue;

        gSprites[spriteId].oam.tileNum = tileStart + (firstPiece + i) * 32;
        gSprites[spriteId].data[0] = delay;
        gSprites[spriteId].data[1] = 0;
        gSprites[spriteId].data[2] = centerY;
        gSprites[spriteId].data[3] = 0;
        gSprites[spriteId].data[4] = 0;
        gSprites[spriteId].data[5] = phase;
    }
}

static void CreateEdufpTitleLogo(void)
{
    // Words drop one after another, centred on the 240 px screen.
    CreateEdufpTitleLogoWord(0, 3, 52, 0, 0);     // EMERALD     (192x32)
    CreateEdufpTitleLogoWord(3, 3, 78, 14, 48);   // GENERATIONS (192x32)
    CreateEdufpTitleLogoWord(6, 2, 98, 28, 96);   // EDUFP       (128x32)
}"""

TITLE_PRESS_START_FUNCS_NEW = """static void SpriteCB_EdufpTitleV06PressStart(struct Sprite *sprite)
{
    // Blink: visible for 32 frames, hidden for 32 frames.
    if (++sprite->data[0] >= 64)
        sprite->data[0] = 0;
    sprite->invisible = (sprite->data[0] >= 32);
}

static void CreateEdufpTitleV06PressStart(void)
{
    u8 spriteId;
    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_V06_PRESS_START);

    // Two 64x16 halves, centred on the bottom bar (x 64-192, y 144-160).
    // Sprites are positioned by their centre: (96, 152) and (160, 152).
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 96, 152, 0);
    if (spriteId != MAX_SPRITES)
        gSprites[spriteId].oam.tileNum = tileStart;
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 160, 152, 0);
    if (spriteId != MAX_SPRITES)
        gSprites[spriteId].oam.tileNum = tileStart + 8;
}"""

TITLE_PHASE1_OLD = """    // Start the logo once; each character drops into its final position.
    if (gTasks[taskId].tPointless == -16)
    {
        CreateEdufpTitleLogo();
        gTasks[taskId].tPointless = 0;
    }"""
TITLE_PHASE1_NEW = """    // EDU_TITLE_V06: the logo is baked into the background art, so
    // there are no falling logo sprites to start. The phase-1 timer
    // is now just the fade-in wait before PRESS START appears.
    if (gTasks[taskId].tPointless == -16)
    {
        gTasks[taskId].tPointless = 0;
    }"""

TITLE_PHASE1_COMMENT_OLD = "        // The logo has landed; reveal the blinking Start prompt."
TITLE_PHASE1_COMMENT_NEW = ("        // The fade-in wait is over; reveal the blinking "
                            "Start prompt.")

TITLE_PHASE2_OLD = """// Create "Press Start" and copyright banners, and slide Pokémon logo up
static void Task_TitleScreenPhase2(u8 taskId)
{
    // Centred on the v0.4 bottom bar (rows 148-159): 8 px tall, rows 149-156.
    CreatePressStartBanner(START_BANNER_X, 153);
    gTasks[taskId].func = Task_TitleScreenPhase3;
}"""
TITLE_PHASE2_NEW = """// EDU_TITLE_V06: show the blinking PRESS START sprite, then wait for
// input. The vanilla banner call is gone: the v0.6 pixel-font sprite
// (CreateEdufpTitleV06PressStart) supersedes it on this title.
static void Task_TitleScreenPhase2(u8 taskId)
{
    CreateEdufpTitleV06PressStart();
    gTasks[taskId].func = Task_TitleScreenPhase3;
}"""


def patch_title_screen(root: Path, dry_run: bool, report: list[str]) -> None:
    path = "src/title_screen.c"
    src = read_text(root, path)

    if MARKER in src:
        report.append(f"[SKIP] {path}: {MARKER} already present.")
        return
    if "TAG_EDUFP_TITLE_LOGO" not in src or "CreateEdufpTitleLogo" not in src:
        raise SystemExit(
            f"{path}: v0.5 title logo code not found. This script replaces "
            f"the v0.5 title (scripts/apply_edu_title.py) -- run the v1.3 "
            f"chain first, then this script.")

    for old, new, label in (
        (TITLE_ENUM_OLD, TITLE_ENUM_NEW, "title sprite tag enum"),
        (TITLE_DECLS_OLD, TITLE_DECLS_NEW, "title forward declarations"),
        (TITLE_INCBIN_OLD, TITLE_INCBIN_NEW, "title INCBIN paths"),
        (TITLE_LOGO_RESOURCES_OLD, TITLE_PRESS_START_RESOURCES_NEW,
         "logo sprite resources -> PRESS START sprite resources"),
        (TITLE_BG_COMMENT_OLD, TITLE_BG_COMMENT_NEW, "title BG comment"),
        (TITLE_LOGO_LOAD_OLD, TITLE_LOGO_LOAD_NEW, "title sprite sheet load"),
        (TITLE_LOGO_PAL_LOAD_OLD, TITLE_LOGO_PAL_LOAD_NEW,
         "title sprite palette load"),
        (TITLE_LOGO_FUNCS_OLD, TITLE_PRESS_START_FUNCS_NEW,
         "logo fall code -> PRESS START blink code"),
        (TITLE_PHASE1_OLD, TITLE_PHASE1_NEW, "phase 1 logo start"),
        (TITLE_PHASE1_COMMENT_OLD, TITLE_PHASE1_COMMENT_NEW,
         "phase 1 stale comment"),
        (TITLE_PHASE2_OLD, TITLE_PHASE2_NEW, "phase 2 PRESS START"),
    ):
        src = replace_exact(src, old, new, 1, label)
        report.append(f"[OK] {path}: {label}.")
    if "TAG_EDUFP_TITLE_LOGO" in src or "CreateEdufpTitleLogo" in src:
        raise SystemExit(f"{path}: v0.5 logo references remain after patch")
    write_text(root, path, src, dry_run)


# ----------------------------------------------------------------------
# src/main_menu.c
# ----------------------------------------------------------------------
MENU_INCBIN_OLD = """static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");
static const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");
static const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");"""
MENU_INCBIN_NEW = """static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_v06_menu_bg.4bpp.lz");
static const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_v06_menu_bg.bin.lz");
static const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_v06_menu_bg.gbapal");"""

MENU_DECLS_OLD = "static void Task_MainMenuCheckBattery(u8);\n"
MENU_DECLS_NEW = ("static void Task_MainMenuCheckBattery(u8);\n"
                  "static void Task_EduMenuFlyIntro(u8);\n")

MENU_INIT_TASK_OLD = "    CreateTask(Task_MainMenuCheckSaveFile, 0);\n"
MENU_INIT_TASK_NEW = """    {
        u8 taskId = CreateTask(Task_MainMenuCheckSaveFile, 0);
        // EDU_TITLE_V06: play the fly-toward intro on first entry from
        // the title only, never when returning from OPCOES (data[13];
        // see Task_EduMenuFlyIntro below).
        gTasks[taskId].data[13] = returningFromOptionsMenu ? 0 : 1;
    }
"""

MENU_BATTERY_OLD = """        if (!(RtcGetErrorStatus() & RTC_ERR_FLAG_MASK))
        {
            gTasks[taskId].func = Task_DisplayMainMenu;
        }"""
MENU_BATTERY_NEW = """        if (!(RtcGetErrorStatus() & RTC_ERR_FLAG_MASK))
        {
            // EDU_TITLE_V06: first entry plays the fly-toward intro,
            // returning from OPCOES goes straight to the menu.
            if (gTasks[taskId].data[13])
                gTasks[taskId].func = Task_EduMenuFlyIntro;
            else
                gTasks[taskId].func = Task_DisplayMainMenu;
        }"""

MENU_BATTERY_DRY_OLD = """static void Task_WaitForBatteryDryErrorWindow(u8 taskId)
{
    RunTextPrinters();
    if (!IsTextPrinterActive(7) && (JOY_NEW(A_BUTTON)))
    {
        ClearWindowTilemap(7);
        ClearMainMenuWindowTilemap(&sWindowTemplates_MainMenu[7]);
        gTasks[taskId].func = Task_DisplayMainMenu;
    }
}"""
MENU_BATTERY_DRY_NEW = """static void Task_WaitForBatteryDryErrorWindow(u8 taskId)
{
    RunTextPrinters();
    if (!IsTextPrinterActive(7) && (JOY_NEW(A_BUTTON)))
    {
        ClearWindowTilemap(7);
        ClearMainMenuWindowTilemap(&sWindowTemplates_MainMenu[7]);
        // EDU_TITLE_V06: same first-entry rule as Task_MainMenuCheckBattery.
        if (gTasks[taskId].data[13])
            gTasks[taskId].func = Task_EduMenuFlyIntro;
        else
            gTasks[taskId].func = Task_DisplayMainMenu;
    }
}"""

MENU_FLY_BLOCK = """
// EDU_TITLE_V06: fly-toward intro. Treecko appears in battle pose at
// the bottom left while Rayquaza zooms toward the screen (frame 0,
// "perto", 0.5x -> ~1.2x, then frame 1, "cara na tela", to ~1.55x),
// then both vanish and the menu text appears. Any of A/B/START skips
// the intro. The "longe" frame is the perto art at small scale: the
// rayquaza_longe.png shipped in the pack is a PRESS START image, not
// Rayquaza (see docs/PREPARE_TITLE_ANIM.md). Runs only on first entry
// from the title (data[13] set in InitMainMenu), never on return from
// OPCOES. Task data slots 2-6 are free: the menu task only uses
// data[0] (tMenuType), data[1] (tCurrItem) and data[12] (tItemCount).
// The Birch speech later reuses slots 2-11 on this same task struct,
// but only after the fly is done, and it writes each slot before
// reading it. The flag itself lives in data[13], which nothing else
// in this file uses.
enum
{
    TAG_EDU_MENU_FLY_RAYQUAZA = 0xE011,
    TAG_EDU_MENU_FLY_TREECKO = 0xE012,
};

static const u32 sEduMenuFlyRayquazaGfx[] = INCBIN_U32("graphics/interface/edu_v06_rayquaza_fly.4bpp.lz");
static const u16 sEduMenuFlyRayquazaPal[] = INCBIN_U16("graphics/interface/edu_v06_rayquaza_fly.gbapal");
static const u32 sEduMenuFlyTreeckoGfx[] = INCBIN_U32("graphics/interface/edu_v06_treecko.4bpp.lz");
static const u16 sEduMenuFlyTreeckoPal[] = INCBIN_U16("graphics/interface/edu_v06_treecko.gbapal");

static const struct OamData sEduMenuFlyOamData =
{
    .y = DISPLAY_HEIGHT,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(64x64),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(64x64),
    .tileNum = 0,
    .priority = 0,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sEduMenuFlyRayquazaSpriteTemplate =
{
    .tileTag = TAG_EDU_MENU_FLY_RAYQUAZA,
    .paletteTag = TAG_EDU_MENU_FLY_RAYQUAZA,
    .oam = &sEduMenuFlyOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Null,
};

static const struct SpriteTemplate sEduMenuFlyTreeckoSpriteTemplate =
{
    .tileTag = TAG_EDU_MENU_FLY_TREECKO,
    .paletteTag = TAG_EDU_MENU_FLY_TREECKO,
    .oam = &sEduMenuFlyOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Null,
};

static const struct CompressedSpriteSheet sSpriteSheet_EduMenuFlyRayquaza[] =
{
    {
        .data = sEduMenuFlyRayquazaGfx,
        .size = 0x1000,
        .tag = TAG_EDU_MENU_FLY_RAYQUAZA
    },
    {},
};

static const struct CompressedSpriteSheet sSpriteSheet_EduMenuFlyTreecko[] =
{
    {
        .data = sEduMenuFlyTreeckoGfx,
        .size = 0x800,
        .tag = TAG_EDU_MENU_FLY_TREECKO
    },
    {},
};

static const struct SpritePalette sSpritePalette_EduMenuFlyRayquaza[] =
{
    {
        .data = sEduMenuFlyRayquazaPal,
        .tag = TAG_EDU_MENU_FLY_RAYQUAZA
    },
    {},
};

static const struct SpritePalette sSpritePalette_EduMenuFlyTreecko[] =
{
    {
        .data = sEduMenuFlyTreeckoPal,
        .tag = TAG_EDU_MENU_FLY_TREECKO
    },
    {},
};

#define tFlyFrame data[2]
#define tFlyTreecko data[3]
#define tFlyRayquaza data[4]
#define tFlyMatrix data[5]
#define tFlyStarted data[6]

static void Task_EduMenuFlyIntro(u8 taskId)
{
    if (!gTasks[taskId].tFlyStarted)
    {
        u8 spriteId;
        u16 tileStart;

        LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuFlyRayquaza[0]);
        LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuFlyTreecko[0]);
        LoadSpritePalette(&sSpritePalette_EduMenuFlyRayquaza[0]);
        LoadSpritePalette(&sSpritePalette_EduMenuFlyTreecko[0]);

        // Treecko, battle pose, bottom left (64x64, centre (80, 128)).
        spriteId = CreateSprite(&sEduMenuFlyTreeckoSpriteTemplate, 80, 128, 0);
        gTasks[taskId].tFlyTreecko = spriteId;

        // Rayquaza, head-on, centre of the screen (64x64, centre (120, 80)).
        gTasks[taskId].tFlyRayquaza = MAX_SPRITES;
        gTasks[taskId].tFlyMatrix = 0;
        tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_FLY_RAYQUAZA);
        spriteId = CreateSprite(&sEduMenuFlyRayquazaSpriteTemplate, 120, 80, 0);
        if (spriteId != MAX_SPRITES)
        {
            gSprites[spriteId].oam.tileNum = tileStart;  // frame 0: perto
            gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_DOUBLE;
            gSprites[spriteId].oam.matrixNum = AllocOamMatrix();
            gTasks[taskId].tFlyMatrix = gSprites[spriteId].oam.matrixNum;
            CalcCenterToCornerVec(&gSprites[spriteId], SPRITE_SHAPE(64x64),
                                  SPRITE_SIZE(64x64), ST_OAM_AFFINE_DOUBLE);
            gTasks[taskId].tFlyRayquaza = spriteId;
        }

        gTasks[taskId].tFlyFrame = 0;
        gTasks[taskId].tFlyStarted = 1;
    }

    // Any of A/B/START skips the intro.
    if (JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON))
        gTasks[taskId].tFlyFrame = 90;

    if (gTasks[taskId].tFlyFrame < 90)
    {
        s16 frame = gTasks[taskId].tFlyFrame;
        s16 scale = 0x80 + frame * 3;  // 0.5x -> ~1.55x (8.8 fixed point)

        if (gTasks[taskId].tFlyRayquaza != MAX_SPRITES)
        {
            if (scale > 0x200)
                scale = 0x200;
            if (frame == 60)
            {
                // "Cara na tela": switch to the closer frame.
                u16 tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_FLY_RAYQUAZA);
                gSprites[gTasks[taskId].tFlyRayquaza].oam.tileNum = tileStart + 64;
            }
            SetOamMatrixRotationScaling(gTasks[taskId].tFlyMatrix, scale, scale, 0);
        }
        gTasks[taskId].tFlyFrame++;
    }
    else
    {
        if (gTasks[taskId].tFlyRayquaza != MAX_SPRITES)
        {
            FreeOamMatrix(gTasks[taskId].tFlyMatrix);
            DestroySprite(&gSprites[gTasks[taskId].tFlyRayquaza]);
        }
        if (gTasks[taskId].tFlyTreecko != MAX_SPRITES)
            DestroySprite(&gSprites[gTasks[taskId].tFlyTreecko]);
        gTasks[taskId].func = Task_DisplayMainMenu;
    }
}

#undef tFlyFrame
#undef tFlyTreecko
#undef tFlyRayquaza
#undef tFlyMatrix
#undef tFlyStarted

"""


def patch_main_menu(root: Path, dry_run: bool, report: list[str]) -> None:
    path = "src/main_menu.c"
    src = read_text(root, path)

    if MARKER in src:
        report.append(f"[SKIP] {path}: {MARKER} already present.")
        return
    if "TAG_EDU_MENU_LOGO" in src or "CreateEduMenuLogo" in src:
        raise SystemExit(
            f"{path}: v1.2 EDUFP menu wordmark still present. Run the v1.4 "
            f"menu-logo fix (scripts/apply_edu_fix_menu_logo.py) first; "
            f"this script must not reintroduce those sprites.")
    if "EDUFIX_MENU_LOGO_REMOVED" not in src:
        raise SystemExit(
            f"{path}: v1.4 menu-logo fix marker not found. Run the v1.4 "
            f"fixes first, then this script.")

    for old, new, label in (
        (MENU_INCBIN_OLD, MENU_INCBIN_NEW, "menu INCBIN paths"),
        (MENU_DECLS_OLD, MENU_DECLS_NEW, "fly intro forward declaration"),
        (MENU_INIT_TASK_OLD, MENU_INIT_TASK_NEW, "fly intro flag in InitMainMenu"),
        (MENU_BATTERY_OLD, MENU_BATTERY_NEW, "fly intro hook (battery OK)"),
        (MENU_BATTERY_DRY_OLD, MENU_BATTERY_DRY_NEW,
         "fly intro hook (battery error dismissed)"),
    ):
        src = replace_exact(src, old, new, 1, label)
        report.append(f"[OK] {path}: {label}.")
    anchor = "static void Task_MainMenuCheckSaveFile(u8 taskId)\n{"
    src = replace_exact(src, anchor, MENU_FLY_BLOCK + anchor, 1,
                        "fly intro resources + task")
    report.append(f"[OK] {path}: fly intro resources + task.")
    if "CreateEduMenuLogo" in src or "TAG_EDU_MENU_LOGO" in src:
        raise SystemExit(f"{path}: EDUFP menu wordmark reintroduced -- abort")
    write_text(root, path, src, dry_run)


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report: list[str] = []
    mode = "DRY-RUN" if dry_run else "APPLY"
    report.append(f"EDU title v0.6 ({mode}) -- repo: {root}")

    title_src = read_text(root, "src/title_screen.c")
    menu_src = read_text(root, "src/main_menu.c")
    if MARKER in title_src and MARKER in menu_src:
        print(f"[SKIP] {MARKER} already present in both files; "
              f"nothing to do.")
        return
    if (MARKER in title_src) != (MARKER in menu_src):
        raise SystemExit(
            f"Partial state: {MARKER} present in only one of "
            f"src/title_screen.c / src/main_menu.c. Refusing to continue; "
            f"review manually.")

    install_assets(root, TITLE_ASSETS, dry_run, report)
    install_assets(root, MENU_ASSETS, dry_run, report)
    patch_title_screen(root, dry_run, report)
    patch_main_menu(root, dry_run, report)

    if dry_run:
        report.append("[DRY-RUN] All anchors and assets verified; "
                      "no file was modified.")
    else:
        report.append("[DONE] Title v0.6 installed. Full ARM build + mGBA "
                      "test are NOT verified here -- CI is build proof.")
    print("\n".join(report))


if __name__ == "__main__":
    main()
