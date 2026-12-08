#!/usr/bin/env python3
"""Apply the EDUFP animated title screen to the pinned Modern Emerald source.

Title background is 256 colours (8bpp): the background files in the assets
zip are 8bpp tile data kept under the historical ``.4bpp.lz`` filenames, so
the INCBIN paths below are unchanged. The original title loads (Pokemon
logo, Rayquaza, clouds) are removed from ``CB2_InitTitleScreen`` case 1:
in 8bpp the background spans charblocks 0-2 and would collide with them.
The logo shine is also neutralised: ``StartPokemonLogoShine`` writes to
``gPlttBufferFaded[0]`` (BG palette 0, colour 0) and ends on RGB_BLACK,
which erased colour 0 of the EDUFP background palette.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PROJECT_ROOT = Path(__file__).resolve().parent.parent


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
    # v0.4 pack: same art and palette as v0.3, with the streaked top
    # (rows 0-11) and bottom (rows 147-159) edges replaced by flat bars.
    # Built by scripts/build_edu_title_v04_assets.py from the v0.3 pack.
    pack = PROJECT_ROOT / "assets" / "edu_fp_title" / "Edufp_Title_GBA_Assets_256color_v0.4.zip"
    if not pack.is_file():
        raise SystemExit(f"EDUFP title graphics pack not found: {pack}")

    destination = ROOT / "graphics" / "title_screen"
    destination.mkdir(parents=True, exist_ok=True)
    expected = {
        "edu_fp_bg.4bpp.lz",
        "edu_fp_bg.bin.lz",
        "edu_fp_bg.gbapal",
        "edu_title_letters.4bpp.lz",
        "edu_title_letters.gbapal",
        "edu_title_logo.4bpp.lz",
        "edu_title_logo.gbapal",
    }
    with zipfile.ZipFile(pack, "r") as archive:
        entries = set(archive.namelist())
        missing = sorted(expected - entries)
        if missing:
            raise SystemExit("EDUFP title graphics pack is missing: " + ", ".join(missing))
        for name in expected:
            (destination / name).write_bytes(archive.read(name))


def patch_title_screen() -> None:
    path = "src/title_screen.c"
    src = read_text(path)

    src = replace_exact(
        src,
        "    TAG_LOGO_SHINE,\n};",
        "    TAG_LOGO_SHINE,\n    TAG_EDUFP_TITLE_LOGO,\n};",
        1,
        "EDUFP title sprite tag",
    )
    src = replace_exact(
        src,
        "static void SpriteCB_PokemonLogoShine(struct Sprite *sprite);",
        """static void SpriteCB_PokemonLogoShine(struct Sprite *sprite);
static void SpriteCB_EdufpTitleLogo(struct Sprite *sprite);
static void CreateEdufpTitleLogo(void);
static void CreateEdufpTitleLogoWord(u8 firstPiece, u8 numPieces, s16 centerY, u8 delay, u8 phase);
static void CreatePressStartBanner(s16 x, s16 y);""",
        1,
        "EDUFP title function declarations",
    )
    src = replace_exact(
        src,
        'static const u32 sTitleScreenCloudsGfx[] = INCBIN_U32("graphics/title_screen/clouds.4bpp.lz");',
        """static const u32 sTitleScreenCloudsGfx[] = INCBIN_U32("graphics/title_screen/clouds.4bpp.lz");

static const u32 sEdufpTitleBgGfx[] = INCBIN_U32("graphics/title_screen/edu_fp_bg.4bpp.lz");
static const u32 sEdufpTitleBgTilemap[] = INCBIN_U32("graphics/title_screen/edu_fp_bg.bin.lz");
static const u16 sEdufpTitleBgPal[] = INCBIN_U16("graphics/title_screen/edu_fp_bg.gbapal");
static const u32 sEdufpTitleLogoGfx[] = INCBIN_U32("graphics/title_screen/edu_title_logo.4bpp.lz");
static const u16 sEdufpTitleLogoPal[] = INCBIN_U16("graphics/title_screen/edu_title_logo.gbapal");""",
        1,
        "EDUFP title graphics includes",
    )
    src = replace_exact(
        src,
        """static const struct SpritePalette sSpritePalette_PressStart[] =
{
    {
        .data = gTitleScreenPressStartPal,
        .tag = TAG_PRESS_START_COPYRIGHT
    },
    {},
};""",
        """static const struct SpritePalette sSpritePalette_PressStart[] =
{
    {
        .data = gTitleScreenPressStartPal,
        .tag = TAG_PRESS_START_COPYRIGHT
    },
    {},
};

// EDUFP logo: eight 64x32 4bpp pieces (EMERALD 0-2, GENERATIONS 3-5,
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
};""",
        1,
        "EDUFP title sprite resources",
    )

    src = replace_exact(
        src,
        """        // bg2
        LZ77UnCompVram(gTitleScreenPokemonLogoGfx, (void *)(BG_CHAR_ADDR(0)));
        LZ77UnCompVram(gTitleScreenPokemonLogoTilemap, (void *)(BG_SCREEN_ADDR(9)));
        LoadPalette(gTitleScreenBgPalettes, BG_PLTT_ID(0), 15 * PLTT_SIZE_4BPP);
        // bg3
        LZ77UnCompVram(sTitleScreenRayquazaGfx, (void *)(BG_CHAR_ADDR(2)));
        LZ77UnCompVram(sTitleScreenRayquazaTilemap, (void *)(BG_SCREEN_ADDR(26)));
        // bg1
        LZ77UnCompVram(sTitleScreenCloudsGfx, (void *)(BG_CHAR_ADDR(3)));
        LZ77UnCompVram(gTitleScreenCloudsTilemap, (void *)(BG_SCREEN_ADDR(27)));
        ScanlineEffect_Stop();""",
        """        // EDUFP custom 240x160 Hoenn background, 256 colours (8bpp).
        // The original title loads (logo, Rayquaza, clouds) are removed:
        // in 8bpp the background spans charblocks 0-2 (596 tiles, 38144
        // bytes, 0x0000-0x9500) and would collide with them in BG VRAM.
        // The background is loaded last and alone, so nothing overwrites it.
        LZ77UnCompVram(sEdufpTitleBgGfx, (void *)(BG_CHAR_ADDR(0)));
        LZ77UnCompVram(sEdufpTitleBgTilemap, (void *)(BG_SCREEN_ADDR(31)));
        LoadPalette(sEdufpTitleBgPal, BG_PLTT_ID(0), sizeof(sEdufpTitleBgPal));

        ScanlineEffect_Stop();""",
        1,
        "EDUFP title background loading (256-color, dead loads removed)",
    )
    src = replace_exact(
        src,
        """        LoadCompressedSpriteSheet(&sSpriteSheet_PressStart[0]);
        LoadCompressedSpriteSheet(&sPokemonLogoShineSpriteSheet[0]);
        LoadPalette(gTitleScreenEmeraldVersionPal, OBJ_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadSpritePalette(&sSpritePalette_PressStart[0]);""",
        """        LoadCompressedSpriteSheet(&sSpriteSheet_PressStart[0]);
        LoadCompressedSpriteSheet(&sPokemonLogoShineSpriteSheet[0]);
        LoadCompressedSpriteSheet(&sSpriteSheet_EdufpTitleLogo[0]);
        LoadPalette(gTitleScreenEmeraldVersionPal, OBJ_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadSpritePalette(&sSpritePalette_PressStart[0]);
        LoadSpritePalette(&sSpritePalette_EdufpTitleLogo[0]);""",
        1,
        "EDUFP title sprite loading",
    )
    src = replace_exact(src, "gTasks[taskId].tCounter = 256;", "gTasks[taskId].tCounter = 80;", 1, "title fall duration")
    src = replace_exact(src, "gTasks[taskId].tBg2Y = -32;", "gTasks[taskId].tBg2Y = 0;", 1, "title background scroll")

    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(2) | BGCNT_SCREENBASE(26) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG1CNT, BGCNT_PRIORITY(2) | BGCNT_CHARBASE(3) | BGCNT_SCREENBASE(27) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG2CNT, BGCNT_PRIORITY(1) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(9) | BGCNT_256COLOR | BGCNT_AFF256x256);",
        """SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(31) | BGCNT_256COLOR | BGCNT_TXT256x256);
        SetGpuReg(REG_OFFSET_BG1CNT, 0);
        SetGpuReg(REG_OFFSET_BG2CNT, 0);""",
        1,
        "EDUFP title background registers",
    )
    # Case 4 leftovers from the original title: BG2 is off and no window
    # is enabled, so the affine pan/zoom, window registers and the BG2
    # lighten blend did nothing visible -- but BLDCNT/BLDY targeted BG2
    # and the window registers stayed armed. Neutralise them all.
    src = replace_exact(
        src,
        """        PanFadeAndZoomScreen(DISPLAY_WIDTH / 2, DISPLAY_HEIGHT / 2, 0x100, 0);
        SetGpuReg(REG_OFFSET_BG2X_L, -29 * 256);
        SetGpuReg(REG_OFFSET_BG2X_H, -1);
        SetGpuReg(REG_OFFSET_BG2Y_L, -32 * 256);
        SetGpuReg(REG_OFFSET_BG2Y_H, -1);""",
        """        // BG2 is unused on the EDUFP title (see DISPCNT below), so
        // the original affine pan/zoom setup is dropped.""",
        1,
        "remove original BG2 pan/zoom setup",
    )
    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG_ALL | WININ_WIN0_OBJ | WININ_WIN1_BG_ALL | WININ_WIN1_OBJ);",
        "SetGpuReg(REG_OFFSET_WININ, 0);",
        1,
        "clear original window-in register",
    )
    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG_ALL | WINOUT_WIN01_OBJ | WINOUT_WINOBJ_ALL);",
        "SetGpuReg(REG_OFFSET_WINOUT, 0);",
        1,
        "clear original window-out register",
    )
    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG2 | BLDCNT_EFFECT_LIGHTEN);",
        "SetGpuReg(REG_OFFSET_BLDCNT, 0);",
        1,
        "clear original BG2 lighten blend",
    )
    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_BLDY, 12);",
        "SetGpuReg(REG_OFFSET_BLDY, 0);",
        1,
        "clear original blend level",
    )
    src = replace_exact(
        src,
        """SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_1
                                    | DISPCNT_OBJ_1D_MAP
                                    | DISPCNT_BG2_ON
                                    | DISPCNT_OBJ_ON
                                    | DISPCNT_WIN0_ON
                                    | DISPCNT_OBJWIN_ON);""",
        """SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_1D_MAP
                                    | DISPCNT_BG0_ON
                                    | DISPCNT_OBJ_ON);""",
        1,
        "EDUFP title display mode",
    )
    src = replace_exact(
        src,
        """            StartPokemonLogoShine(SHINE_MODE_SINGLE_NO_BG_COLOR);
            ScanlineEffect_InitWave(0, DISPLAY_HEIGHT, 4, 4, 0, SCANLINE_EFFECT_REG_BG1HOFS, TRUE);
            SetMainCallback2(MainCB2);""",
        """            // The EDUFP title is animated by its falling-letter sprites.
            SetMainCallback2(MainCB2);""",
        1,
        "remove original logo reveal from title entry",
    )

    marker = """static void MainCB2(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}
"""
    helpers = """static void MainCB2(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void SpriteCB_EdufpTitleLogo(struct Sprite *sprite)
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
}
"""
    src = replace_exact(src, marker, helpers, 1, "EDUFP title letter animation helpers")

    phase1_start = src.index("static void Task_TitleScreenPhase1(u8 taskId)\n{")
    phase1_end = src.index("\n#undef sParentTaskId", phase1_start)
    phase1 = src[phase1_start:phase1_end]
    phase1 = replace_exact(
        phase1,
        """    // Skip to next phase when A, B, Start, or Select is pressed
    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)""",
        """    // Start the logo once; each character drops into its final position.
    if (gTasks[taskId].tPointless == -16)
    {
        CreateEdufpTitleLogo();
        gTasks[taskId].tPointless = 0;
    }

    // Skip the animation to reveal PRESS START when a key is pressed.
    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)""",
        1,
        "start EDUFP letter animation",
    )
    phase1 = replace_exact(
        phase1,
        """    if (gTasks[taskId].tCounter != 0)
    {
        u16 frameNum = gTasks[taskId].tCounter;
        if (frameNum == 176)
            StartPokemonLogoShine(SHINE_MODE_DOUBLE);
        else if (frameNum == 64)
            StartPokemonLogoShine(SHINE_MODE_SINGLE);

        gTasks[taskId].tCounter--;
    }""",
        """    if (gTasks[taskId].tCounter != 0)
    {
        // No logo shine: StartPokemonLogoShine writes to
        // gPlttBufferFaded[0] (BG palette 0, colour 0) and ends on
        // RGB_BLACK, which erased colour 0 of the EDUFP background
        // palette. The shine belonged to the Pokemon logo, which no
        // longer exists on this title screen.
        gTasks[taskId].tCounter--;
    }""",
        1,
        "remove logo shine from title phase 1",
    )
    phase1 = replace_exact(
        phase1,
        """    else
    {
        u8 spriteId;

        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_1 | DISPCNT_OBJ_1D_MAP | DISPCNT_BG2_ON | DISPCNT_OBJ_ON);
        SetGpuReg(REG_OFFSET_WININ, 0);
        SetGpuReg(REG_OFFSET_WINOUT, 0);
        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_OBJ | BLDCNT_EFFECT_BLEND | BLDCNT_TGT2_ALL);
        SetGpuReg(REG_OFFSET_BLDALPHA, BLDALPHA_BLEND(16, 0));
        SetGpuReg(REG_OFFSET_BLDY, 0);

        // Create left side of version banner
        spriteId = CreateSprite(&sVersionBannerLeftSpriteTemplate, VERSION_BANNER_LEFT_X, VERSION_BANNER_Y, 0);
        gSprites[spriteId].sAlphaBlendIdx = ARRAY_COUNT(gTitleScreenAlphaBlend);
        gSprites[spriteId].sParentTaskId = taskId;

        // Create right side of version banner
        spriteId = CreateSprite(&sVersionBannerRightSpriteTemplate, VERSION_BANNER_RIGHT_X, VERSION_BANNER_Y, 0);
        gSprites[spriteId].sParentTaskId = taskId;

        gTasks[taskId].tCounter = 144;
        gTasks[taskId].func = Task_TitleScreenPhase2;
    }""",
        """    else
    {
        // The logo has landed; reveal the blinking Start prompt.
        gTasks[taskId].func = Task_TitleScreenPhase2;
    }""",
        1,
        "transition to PRESS START",
    )
    src = src[:phase1_start] + phase1 + src[phase1_end:]

    phase2_start = src.index("static void Task_TitleScreenPhase2(u8 taskId)\n{")
    phase2_end = src.index("\n// Show Rayquaza silhouette and process main title screen input", phase2_start)
    phase2 = """static void Task_TitleScreenPhase2(u8 taskId)
{
    // Centred on the v0.4 bottom bar (rows 148-159): 8 px tall, rows 149-156.
    CreatePressStartBanner(START_BANNER_X, 153);
    gTasks[taskId].func = Task_TitleScreenPhase3;
}
"""
    src = src[:phase2_start] + phase2 + src[phase2_end:]

    # UpdateLegendaryMarkingColor pulses BG colour BG_PLTT_ID(14) + 15,
    # i.e. index 239. With 16-colour BGs that was Rayquaza's markings; with
    # the 256-colour EDUFP palette it is an ordinary colour of the artwork
    # (all of row 159 and the bottom edge), which then blinked yellow.
    src = replace_exact(
        src,
        "        UpdateLegendaryMarkingColor(gTasks[taskId].tCounter);\n",
        "        // No UpdateLegendaryMarkingColor: it overwrote EDUFP palette index 239.\n",
        1,
        "stop animating BG palette index 239 in title phase 3",
    )

    write_text(path, src)
    print("Title screen pass: EDUFP 256-color background installed; dead original title loads removed; logo shine neutralised; EDUFP logo words fall in sequence; blinking PRESS START appears afterward.")


def main() -> None:
    install_graphics()
    patch_title_screen()


if __name__ == "__main__":
    main()
