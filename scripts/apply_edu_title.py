#!/usr/bin/env python3
"""Apply the EDUFP animated title screen to the pinned Modern Emerald source."""

from __future__ import annotations

import shutil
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
    pack = PROJECT_ROOT / "assets" / "edu_fp_title" / "Edufp_Title_GBA_Assets_16color.zip"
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
        "    TAG_LOGO_SHINE,\n    TAG_EDUFP_TITLE_LETTERS,\n};",
        1,
        "EDUFP title sprite tag",
    )
    src = replace_exact(
        src,
        "static void SpriteCB_PokemonLogoShine(struct Sprite *sprite);",
        """static void SpriteCB_PokemonLogoShine(struct Sprite *sprite);
static void SpriteCB_EdufpTitleLetter(struct Sprite *sprite);
static void CreateEdufpTitleLetters(void);
static void CreateEdufpTitleWord(const u8 *text, s16 x, s16 targetY, s16 stride, u8 style, u8 firstDelay);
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
static const u32 sEdufpTitleLettersGfx[] = INCBIN_U32("graphics/title_screen/edu_title_letters.4bpp.lz");
static const u16 sEdufpTitleLettersPal[] = INCBIN_U16("graphics/title_screen/edu_title_letters.gbapal");""",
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

static const struct OamData sEdufpTitleLetterOamData =
{
    .y = DISPLAY_HEIGHT,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(16x16),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(16x16),
    .tileNum = 0,
    .priority = 0,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sEdufpTitleLetterSpriteTemplate =
{
    .tileTag = TAG_EDUFP_TITLE_LETTERS,
    .paletteTag = TAG_EDUFP_TITLE_LETTERS,
    .oam = &sEdufpTitleLetterOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_EdufpTitleLetter,
};

static const struct CompressedSpriteSheet sSpriteSheet_EdufpTitleLetters[] =
{
    {
        .data = sEdufpTitleLettersGfx,
        .size = 0x1A00,
        .tag = TAG_EDUFP_TITLE_LETTERS
    },
    {},
};

static const struct SpritePalette sSpritePalette_EdufpTitleLetters[] =
{
    {
        .data = sEdufpTitleLettersPal,
        .tag = TAG_EDUFP_TITLE_LETTERS
    },
    {},
};""",
        1,
        "EDUFP title sprite resources",
    )

    src = replace_exact(
        src,
        """        LZ77UnCompVram(gTitleScreenCloudsTilemap, (void *)(BG_SCREEN_ADDR(27)));
        ScanlineEffect_Stop();""",
        """        LZ77UnCompVram(gTitleScreenCloudsTilemap, (void *)(BG_SCREEN_ADDR(27)));

        // EDUFP custom 240x160 Hoenn background.
        LZ77UnCompVram(sEdufpTitleBgGfx, (void *)(BG_CHAR_ADDR(0)));
        LZ77UnCompVram(sEdufpTitleBgTilemap, (void *)(BG_SCREEN_ADDR(31)));
        LoadPalette(sEdufpTitleBgPal, BG_PLTT_ID(0), sizeof(sEdufpTitleBgPal));

        ScanlineEffect_Stop();""",
        1,
        "EDUFP title background loading",
    )
    src = replace_exact(
        src,
        """        LoadCompressedSpriteSheet(&sSpriteSheet_PressStart[0]);
        LoadCompressedSpriteSheet(&sPokemonLogoShineSpriteSheet[0]);
        LoadPalette(gTitleScreenEmeraldVersionPal, OBJ_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadSpritePalette(&sSpritePalette_PressStart[0]);""",
        """        LoadCompressedSpriteSheet(&sSpriteSheet_PressStart[0]);
        LoadCompressedSpriteSheet(&sPokemonLogoShineSpriteSheet[0]);
        LoadCompressedSpriteSheet(&sSpriteSheet_EdufpTitleLetters[0]);
        LoadPalette(gTitleScreenEmeraldVersionPal, OBJ_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadSpritePalette(&sSpritePalette_PressStart[0]);
        LoadSpritePalette(&sSpritePalette_EdufpTitleLetters[0]);""",
        1,
        "EDUFP title sprite loading",
    )
    src = replace_exact(src, "gTasks[taskId].tCounter = 256;", "gTasks[taskId].tCounter = 80;", 1, "title fall duration")
    src = replace_exact(src, "gTasks[taskId].tBg2Y = -32;", "gTasks[taskId].tBg2Y = 0;", 1, "title background scroll")

    src = replace_exact(
        src,
        "SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(2) | BGCNT_SCREENBASE(26) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG1CNT, BGCNT_PRIORITY(2) | BGCNT_CHARBASE(3) | BGCNT_SCREENBASE(27) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG2CNT, BGCNT_PRIORITY(1) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(9) | BGCNT_256COLOR | BGCNT_AFF256x256);",
        """SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(31) | BGCNT_16COLOR | BGCNT_TXT256x256);
        SetGpuReg(REG_OFFSET_BG1CNT, 0);
        SetGpuReg(REG_OFFSET_BG2CNT, 0);""",
        1,
        "EDUFP title background registers",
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

static void SpriteCB_EdufpTitleLetter(struct Sprite *sprite)
{
    if (sprite->data[0] > 0)
    {
        sprite->data[0]--;
        return;
    }

    if (sprite->data[3] == 0)
    {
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
}

static void CreateEdufpTitleWord(const u8 *text, s16 x, s16 targetY, s16 stride, u8 style, u8 firstDelay)
{
    u8 i;
    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_LETTERS);
    u8 paletteNum = IndexOfSpritePaletteTag(TAG_EDUFP_TITLE_LETTERS);

    for (i = 0; text[i] != '\\0'; i++)
    {
        u8 letterIndex;
        u8 spriteId;

        if (text[i] < 'A' || text[i] > 'Z')
            continue;

        letterIndex = text[i] - 'A';
        spriteId = CreateSprite(&sEdufpTitleLetterSpriteTemplate, x + i * stride, -20, 0);
        if (spriteId == MAX_SPRITES)
            continue;

        // First alphabet: emerald green. Second alphabet: cream/gold.
        gSprites[spriteId].oam.tileNum = tileStart + style * 26 * 4 + letterIndex * 4;
        gSprites[spriteId].oam.paletteNum = paletteNum;
        gSprites[spriteId].data[0] = (firstDelay + i) * 2;
        gSprites[spriteId].data[1] = 0;
        gSprites[spriteId].data[2] = targetY;
        gSprites[spriteId].data[3] = 0;
    }
}

static void CreateEdufpTitleLetters(void)
{
    CreateEdufpTitleWord((const u8 *)"EMERALD", 66, 44, 16, 0, 0);
    CreateEdufpTitleWord((const u8 *)"GENERATIONS", 38, 64, 15, 1, 7);
    CreateEdufpTitleWord((const u8 *)"EDUFP", 90, 84, 13, 0, 18);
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
        CreateEdufpTitleLetters();
        gTasks[taskId].tPointless = 0;
    }

    // Skip the animation to reveal PRESS START when a key is pressed.
    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)""",
        1,
        "start EDUFP letter animation",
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
        // All letters have landed; reveal the blinking Start prompt.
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
    CreatePressStartBanner(START_BANNER_X, 140);
    gTasks[taskId].func = Task_TitleScreenPhase3;
}
"""
    src = src[:phase2_start] + phase2 + src[phase2_end:]

    write_text(path, src)
    print("Title screen pass: EDUFP background installed; letters fall in sequence; blinking PRESS START appears afterward.")


def main() -> None:
    install_graphics()
    patch_title_screen()


if __name__ == "__main__":
    main()
