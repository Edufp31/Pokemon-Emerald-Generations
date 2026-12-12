#!/usr/bin/env python3
r"""Titulo vanilla do Emerald + "GENERATIONS" + creditos EDUFP (1.9).

Decisao do Eduardo (2026-12-10 22:55 BRT): o titulo da 1.9 e o titulo
ORIGINAL do Pokemon Emerald + "GENERATIONS" + os creditos dele (EDUFP),
igual ao Definitivo (titulo original do Fire Red + "Definitivo"). O
redesign da 1.9 esta CANCELADO (titulo 100% pixel art, logo redesenhado
e nova animacao so do Rayquaza -- pastas grafica-18/scratch-titulo-19/ e
grafica-18/scratch-logo-19/, marcadas com CANCELADO.md).

O que faz (1 script, 2 ficheiros + 22 ficheiros apagados):
  src/title_screen.c -- reverte o titulo edu_v06 para o vanilla do pin
    ff218fc (logo Pokemon, Rayquaza, nuvens, banner EMERALD VERSION,
    PRESS START e copyright vanilla, brilho do logo, onda das nuvens,
    deslize do logo, UpdateLegendaryMarkingColor) e acrescenta
    "GENERATIONS" + creditos EDUFP por cima, nas letras 64x32 do
    projeto (graphics/title_screen/edu_title_logo.*, pecas 3-5 e 6-7).
  src/main_menu.c -- reverte o menu edu_v06 para o vanilla (paleta
    sMainMenuBgPal, sem BG2, sem ShowBg(2), sem a intro de voo
    Task_EduMenuFlyIntro com Treecko/Rayquaza) e NAO toca no resto:
    o menu principal continua so CONTINUAR / NOVO JOGO / OPCOES e a
    intro do Birch nao muda.
  Apaga os 12 ficheiros edu_v06 (title bg, press start, menu bg,
    rayquaza fly, treecko) e os 10 orfaos sem referencia no codigo
    (edu_fp_bg, edu_title_letters, edu_menu_bg, edu_menu_logo).
    NAO apaga edu_title_logo.* (reaproveitado) nem main_menu_bg.pal
    (fonte vanilla da paleta do menu).

Posicionamento (medido nos glifos, nao "a olho" -- ver
VERIFICACAO-TITULO-VANILLA-19.md): tela 240x160; banner EMERALD
VERSION em y 50..82 (centro 66); PRESS START em y 104..112;
copyright em y 144..152. GENERATIONS (pecas 3-5, glifos de 22 px)
em escala affine 0,75 -> 144x24, centros (72,93), (120,93),
(168,93), glifos ~85..101. EDUFP (pecas 6-7, glifos de 12 px) em
tamanho real, centros (88,128) e (152,128), glifos ~122..133.

Posicao na cadeia: 1.9, passo 160 (DEPOIS do R2, imediatamente
antes do Compile), no pacote upload-19b. Tem de correr depois do
passo v0.6, do fix da faixa 1.7.3 e do fix das listras 1b -- todos
regeram os assets edu_v06, que este script apaga. Nenhum passo da
1.9 depende do titulo v06 (a F1 edita src/menu.c, a C1-tela edita
src/start_menu.c). Se a re-base sobre a 1.7.4 mudar as regioes
ancoradas aqui, o script falha-high e as ancoras tem de ser
rechecadas -- nao adaptar no escuro.

Ancoras verificadas no pin ff218fc e na arvore 19b: cada OLD ocorre
1x (o par WININ/WINOUT, 3x), cada NEW nao menciona v06. O script
e fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.

Uso: apply_titulo_vanilla_generations_19.py [--repo DIR] [--check] [--dry-run]
"""

import argparse
import hashlib
import os
import sys

MARKER = "EDU_TITULO_VANILLA_19"

REPLACEMENTS = [
    # enum: tag v06 -> tag das letras
    ('src/title_screen.c', '    TAG_EDUFP_TITLE_V06_PRESS_START = 0xE010,\n', '    TAG_EDU_TITLE_LETTERS = 1003,\n', 1),
    # decls: press-start v06 -> creates GENERATIONS/EDUFP
    ('src/title_screen.c', 'static void SpriteCB_EdufpTitleV06PressStart(struct Sprite *sprite);\nstatic void CreateEdufpTitleV06PressStart(void);\nstatic void CreatePressStartBanner(s16 x, s16 y);\n', 'static void CreatePressStartBanner(s16 x, s16 y);\nstatic void CreateEduTitleGenerations(void);\nstatic void CreateEduTitleCredits(void);\n', 1),
    # incbins: bg+press-start v06 -> letras
    ('src/title_screen.c', 'static const u32 sEdufpTitleBgGfx[] = INCBIN_U32("graphics/title_screen/edu_v06_title_bg.4bpp.lz");\nstatic const u32 sEdufpTitleBgTilemap[] = INCBIN_U32("graphics/title_screen/edu_v06_title_bg.bin.lz");\nstatic const u16 sEdufpTitleBgPal[] = INCBIN_U16("graphics/title_screen/edu_v06_title_bg.gbapal");\nstatic const u32 sEdufpTitleV06PressStartGfx[] = INCBIN_U32("graphics/title_screen/edu_v06_press_start.4bpp.lz");\nstatic const u16 sEdufpTitleV06PressStartPal[] = INCBIN_U16("graphics/title_screen/edu_v06_press_start.gbapal");\n', '// EDU_TITULO_VANILLA_19: letras GENERATIONS/EDUFP do projeto\n// (o arquivo se chama edu_title_logo.* por historia).\nstatic const u32 sEduTitleLettersGfx[] = INCBIN_U32("graphics/title_screen/edu_title_logo.4bpp.lz");\nstatic const u16 sEduTitleLettersPal[] = INCBIN_U16("graphics/title_screen/edu_title_logo.gbapal");\n', 1),
    # recursos: press-start v06 -> letras GENERATIONS/EDUFP
    ('src/title_screen.c', '// EDU_TITLE_V06_OAM_FIX_77: PRESS START in the v0.6 pixel font --\n// eight 32x8 slices of the 128x16 sheet ("PRESS " + "START"),\n// 32 tiles, one 16-colour palette. 64x16 is not a GBA OAM size\n// (horizontal sizes are 16x8, 32x8, 32x16, 64x32) -- the v0.6\n// script\'s 64x16 shape/size broke build #77.\n// A single 64x32 sprite is NOT the fix: the sheet is row-major\n// 128x16, so 64x32 would stack PRESS-top / START-top /\n// PRESS-bottom / START-bottom. See CreateEdufpTitleV06PressStart.\n// The v0.5 falling-logo sprites were removed here: the v0.6 art has\n// the logo baked into the background, so falling pieces would double\n// it. The vanilla PRESS START/copyright banner code stays in this\n// file, dormant; this sprite supersedes it on the v0.6 title.\nstatic const struct OamData sEdufpTitleV06PressStartOamData =\n{\n    .y = DISPLAY_HEIGHT,\n    .affineMode = ST_OAM_AFFINE_OFF,\n    .objMode = ST_OAM_OBJ_NORMAL,\n    .mosaic = FALSE,\n    .bpp = ST_OAM_4BPP,\n    .shape = SPRITE_SHAPE(32x8),\n    .x = 0,\n    .matrixNum = 0,\n    .size = SPRITE_SIZE(32x8),\n    .tileNum = 0,\n    .priority = 0,\n    .paletteNum = 0,\n    .affineParam = 0,\n};\n\nstatic const struct SpriteTemplate sEdufpTitleV06PressStartSpriteTemplate =\n{\n    .tileTag = TAG_EDUFP_TITLE_V06_PRESS_START,\n    .paletteTag = TAG_EDUFP_TITLE_V06_PRESS_START,\n    .oam = &sEdufpTitleV06PressStartOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCB_EdufpTitleV06PressStart,\n};\n\nstatic const struct CompressedSpriteSheet sSpriteSheet_EdufpTitleV06PressStart[] =\n{\n    {\n        .data = sEdufpTitleV06PressStartGfx,\n        .size = 0x400,\n        .tag = TAG_EDUFP_TITLE_V06_PRESS_START\n    },\n    {},\n};\n\nstatic const struct SpritePalette sSpritePalette_EdufpTitleV06PressStart[] =\n{\n    {\n        .data = sEdufpTitleV06PressStartPal,\n        .tag = TAG_EDUFP_TITLE_V06_PRESS_START\n    },\n    {},\n};\n', '// EDU_TITULO_VANILLA_19: "GENERATIONS" + creditos EDUFP, nas letras\n// 64x32 do projeto (edu_title_logo.4bpp.lz, 8 pecas de 32 tiles:\n// EMERALD 0-2, GENERATIONS 3-5, EDUFP 6-7), uma paleta de 16 cores.\n// O arquivo se chama edu_title_logo.* por historia (era o logo v0.5);\n// o conteudo sao as letras. O GENERATIONS usa escala affine 0,75\n// (matriz direta, ver CreateEduTitleGenerations); o EDUFP, tamanho real.\nstatic const struct OamData sEduTitleGenerationsOamData =\n{\n    .y = DISPLAY_HEIGHT,\n    .affineMode = ST_OAM_AFFINE_NORMAL,\n    .objMode = ST_OAM_OBJ_NORMAL,\n    .mosaic = FALSE,\n    .bpp = ST_OAM_4BPP,\n    .shape = SPRITE_SHAPE(64x32),\n    .x = 0,\n    .matrixNum = 0,\n    .size = SPRITE_SIZE(64x32),\n    .tileNum = 0,\n    .priority = 0,\n    .paletteNum = 0,\n    .affineParam = 0,\n};\n\nstatic const struct OamData sEduTitleCreditsOamData =\n{\n    .y = DISPLAY_HEIGHT,\n    .affineMode = ST_OAM_AFFINE_OFF,\n    .objMode = ST_OAM_OBJ_NORMAL,\n    .mosaic = FALSE,\n    .bpp = ST_OAM_4BPP,\n    .shape = SPRITE_SHAPE(64x32),\n    .x = 0,\n    .matrixNum = 0,\n    .size = SPRITE_SIZE(64x32),\n    .tileNum = 0,\n    .priority = 0,\n    .paletteNum = 0,\n    .affineParam = 0,\n};\n\nstatic const struct SpriteTemplate sEduTitleGenerationsSpriteTemplate =\n{\n    .tileTag = TAG_EDU_TITLE_LETTERS,\n    .paletteTag = TAG_EDU_TITLE_LETTERS,\n    .oam = &sEduTitleGenerationsOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCallbackDummy,\n};\n\nstatic const struct SpriteTemplate sEduTitleCreditsSpriteTemplate =\n{\n    .tileTag = TAG_EDU_TITLE_LETTERS,\n    .paletteTag = TAG_EDU_TITLE_LETTERS,\n    .oam = &sEduTitleCreditsOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCallbackDummy,\n};\n\nstatic const struct CompressedSpriteSheet sSpriteSheet_EduTitleLetters[] =\n{\n    {\n        .data = sEduTitleLettersGfx,\n        .size = 0x2000,\n        .tag = TAG_EDU_TITLE_LETTERS\n    },\n    {},\n};\n\nstatic const struct SpritePalette sSpritePalette_EduTitleLetters[] =\n{\n    {\n        .data = sEduTitleLettersPal,\n        .tag = TAG_EDU_TITLE_LETTERS\n    },\n    {},\n};\n', 1),
    # case 1: loads do bg v06 -> loads vanilla (logo/Rayquaza/nuvens)
    ('src/title_screen.c', '        // EDU_TITLE_V06 custom 240x160 Hoenn background, 256 colours\n        // (8bpp). The original title loads (logo, Rayquaza, clouds)\n        // are removed: in 8bpp the background spans charblocks 0-2\n        // (598 tiles, 38272 bytes, 0x0000-0x9580) and would collide\n        // with them in BG VRAM. The background is loaded last and\n        // alone, so nothing overwrites it. The baked PRESS START text\n        // was painted out of the art; the sprite below blinks it.\n        LZ77UnCompVram(sEdufpTitleBgGfx, (void *)(BG_CHAR_ADDR(0)));\n        LZ77UnCompVram(sEdufpTitleBgTilemap, (void *)(BG_SCREEN_ADDR(31)));\n        LoadPalette(sEdufpTitleBgPal, BG_PLTT_ID(0), sizeof(sEdufpTitleBgPal));\n', '        // bg2\n        LZ77UnCompVram(gTitleScreenPokemonLogoGfx, (void *)(BG_CHAR_ADDR(0)));\n        LZ77UnCompVram(gTitleScreenPokemonLogoTilemap, (void *)(BG_SCREEN_ADDR(9)));\n        LoadPalette(gTitleScreenBgPalettes, BG_PLTT_ID(0), 15 * PLTT_SIZE_4BPP);\n        // bg3\n        LZ77UnCompVram(sTitleScreenRayquazaGfx, (void *)(BG_CHAR_ADDR(2)));\n        LZ77UnCompVram(sTitleScreenRayquazaTilemap, (void *)(BG_SCREEN_ADDR(26)));\n        // bg1\n        LZ77UnCompVram(sTitleScreenCloudsGfx, (void *)(BG_CHAR_ADDR(3)));\n        LZ77UnCompVram(gTitleScreenCloudsTilemap, (void *)(BG_SCREEN_ADDR(27)));\n', 1),
    # case 1: sheet press-start v06 -> sheet letras
    ('src/title_screen.c', '        LoadCompressedSpriteSheet(&sSpriteSheet_EdufpTitleV06PressStart[0]);\n', '        LoadCompressedSpriteSheet(&sSpriteSheet_EduTitleLetters[0]);\n', 1),
    # case 1: paleta press-start v06 -> paleta letras
    ('src/title_screen.c', '        LoadSpritePalette(&sSpritePalette_EdufpTitleV06PressStart[0]);\n', '        LoadSpritePalette(&sSpritePalette_EduTitleLetters[0]);\n', 1),
    # case 2: tCounter 80 -> 256 (vanilla)
    ('src/title_screen.c', '        gTasks[taskId].tCounter = 80;\n', '        gTasks[taskId].tCounter = 256;\n', 1),
    # case 2: tBg2Y 0 -> -32 (vanilla)
    ('src/title_screen.c', '        gTasks[taskId].tBg2Y = 0;\n', '        gTasks[taskId].tBg2Y = -32;\n', 1),
    # case 4: regs v06 -> regs vanilla (pan/zoom, WIN/BLD, BG0-2, MODE_1)
    ('src/title_screen.c', '        // BG2 is unused on the EDUFP title (see DISPCNT below), so\n        // the original affine pan/zoom setup is dropped.\n        SetGpuReg(REG_OFFSET_WIN0H, 0);\n        SetGpuReg(REG_OFFSET_WIN0V, 0);\n        SetGpuReg(REG_OFFSET_WIN1H, 0);\n        SetGpuReg(REG_OFFSET_WIN1V, 0);\n        SetGpuReg(REG_OFFSET_WININ, 0);\n        SetGpuReg(REG_OFFSET_WINOUT, 0);\n        SetGpuReg(REG_OFFSET_BLDCNT, 0);\n        SetGpuReg(REG_OFFSET_BLDALPHA, 0);\n        SetGpuReg(REG_OFFSET_BLDY, 0);\n        SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(31) | BGCNT_256COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG1CNT, 0);\n        SetGpuReg(REG_OFFSET_BG2CNT, 0);\n        EnableInterrupts(INTR_FLAG_VBLANK);\n        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_1D_MAP\n                                    | DISPCNT_BG0_ON\n                                    | DISPCNT_OBJ_ON);\n', '        PanFadeAndZoomScreen(DISPLAY_WIDTH / 2, DISPLAY_HEIGHT / 2, 0x100, 0);\n        SetGpuReg(REG_OFFSET_BG2X_L, -29 * 256);\n        SetGpuReg(REG_OFFSET_BG2X_H, -1);\n        SetGpuReg(REG_OFFSET_BG2Y_L, -32 * 256);\n        SetGpuReg(REG_OFFSET_BG2Y_H, -1);\n        SetGpuReg(REG_OFFSET_WIN0H, 0);\n        SetGpuReg(REG_OFFSET_WIN0V, 0);\n        SetGpuReg(REG_OFFSET_WIN1H, 0);\n        SetGpuReg(REG_OFFSET_WIN1V, 0);\n        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG_ALL | WININ_WIN0_OBJ | WININ_WIN1_BG_ALL | WININ_WIN1_OBJ);\n        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG_ALL | WINOUT_WIN01_OBJ | WINOUT_WINOBJ_ALL);\n        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG2 | BLDCNT_EFFECT_LIGHTEN);\n        SetGpuReg(REG_OFFSET_BLDALPHA, 0);\n        SetGpuReg(REG_OFFSET_BLDY, 12);\n        SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(2) | BGCNT_SCREENBASE(26) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG1CNT, BGCNT_PRIORITY(2) | BGCNT_CHARBASE(3) | BGCNT_SCREENBASE(27) | BGCNT_16COLOR | BGCNT_TXT256x256);\n        SetGpuReg(REG_OFFSET_BG2CNT, BGCNT_PRIORITY(1) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(9) | BGCNT_256COLOR | BGCNT_AFF256x256);\n        EnableInterrupts(INTR_FLAG_VBLANK);\n        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_1\n                                    | DISPCNT_OBJ_1D_MAP\n                                    | DISPCNT_BG2_ON\n                                    | DISPCNT_OBJ_ON\n                                    | DISPCNT_WIN0_ON\n                                    | DISPCNT_OBJWIN_ON);\n', 1),
    # case 5: volta o brilho do logo + onda das nuvens
    ('src/title_screen.c', '            // The EDUFP title is animated by its falling-letter sprites.\n            SetMainCallback2(MainCB2);\n', '            StartPokemonLogoShine(SHINE_MODE_SINGLE_NO_BG_COLOR);\n            ScanlineEffect_InitWave(0, DISPLAY_HEIGHT, 4, 4, 0, SCANLINE_EFFECT_REG_BG1HOFS, TRUE);\n            SetMainCallback2(MainCB2);\n', 1),
    # Phase1+Phase2 v06 -> vanilla (brilho, banner, PRESS START, copyright, deslize do logo) + creates GENERATIONS/EDUFP
    ('src/title_screen.c', 'static void SpriteCB_EdufpTitleV06PressStart(struct Sprite *sprite)\n{\n    // Blink: visible for 32 frames, hidden for 32 frames.\n    if (++sprite->data[0] >= 64)\n        sprite->data[0] = 0;\n    sprite->invisible = (sprite->data[0] >= 32);\n}\n\nstatic void CreateEdufpTitleV06PressStart(void)\n{\n    u8 spriteId;\n    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_V06_PRESS_START);\n\n    // Eight 32x8 slices of the 128x16 sheet, on the bottom bar\n    // (x 64-192, y 144-160). The sheet is row-major: tiles 0-15 are\n    // the top row ("PRESS " 0-7, "START" 8-15), tiles 16-31 the\n    // bottom row ("PRESS " 16-23, "START" 24-31). Each slice is one\n    // 4-tile row, so tileNum advances by 4 per slice. Sprites are\n    // positioned by their centre (gflib/sprite.c: oam.x = sprite->x\n    // + x2 + centerToCornerVecX): top row y 148, bottom row y 156.\n    // data[0] is zeroed explicitly so all eight slices share the\n    // same blink phase in SpriteCB_EdufpTitleV06PressStart.\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 80, 148, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 112, 148, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 4;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 144, 148, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 8;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 176, 148, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 12;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 80, 156, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 16;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 112, 156, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 20;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 144, 156, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 24;\n        gSprites[spriteId].data[0] = 0;\n    }\n    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 176, 156, 0);\n    if (spriteId != MAX_SPRITES)\n    {\n        gSprites[spriteId].oam.tileNum = tileStart + 28;\n        gSprites[spriteId].data[0] = 0;\n    }\n}\n\n// Shine the Pokémon logo two more times, and fade in the version banner\nstatic void Task_TitleScreenPhase1(u8 taskId)\n{\n    // EDU_TITLE_V06: the logo is baked into the background art, so\n    // there are no falling logo sprites to start. The phase-1 timer\n    // is now just the fade-in wait before PRESS START appears.\n    if (gTasks[taskId].tPointless == -16)\n    {\n        gTasks[taskId].tPointless = 0;\n    }\n\n    // Skip the animation to reveal PRESS START when a key is pressed.\n    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)\n    {\n        gTasks[taskId].tSkipToNext = TRUE;\n        gTasks[taskId].tCounter = 0;\n    }\n\n    if (gTasks[taskId].tCounter != 0)\n    {\n        // No logo shine: StartPokemonLogoShine writes to\n        // gPlttBufferFaded[0] (BG palette 0, colour 0) and ends on\n        // RGB_BLACK, which erased colour 0 of the EDUFP background\n        // palette. The shine belonged to the Pokemon logo, which no\n        // longer exists on this title screen.\n        gTasks[taskId].tCounter--;\n    }\n    else\n    {\n        // The fade-in wait is over; reveal the blinking Start prompt.\n        gTasks[taskId].func = Task_TitleScreenPhase2;\n    }\n}\n\n#undef sParentTaskId\n#undef sAlphaBlendIdx\n\n// EDU_TITLE_V06: show the blinking PRESS START sprite, then wait for\n// input. The vanilla banner call is gone: the v0.6 pixel-font sprite\n// (CreateEdufpTitleV06PressStart) supersedes it on this title.\nstatic void Task_TitleScreenPhase2(u8 taskId)\n{\n    CreateEdufpTitleV06PressStart();\n    gTasks[taskId].func = Task_TitleScreenPhase3;\n}\n\n// Show Rayquaza silhouette and process main title screen input', '// Shine the Pokémon logo two more times, and fade in the version banner\nstatic void Task_TitleScreenPhase1(u8 taskId)\n{\n    // Skip to next phase when A, B, Start, or Select is pressed\n    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)\n    {\n        gTasks[taskId].tSkipToNext = TRUE;\n        gTasks[taskId].tCounter = 0;\n    }\n\n    if (gTasks[taskId].tCounter != 0)\n    {\n        u16 frameNum = gTasks[taskId].tCounter;\n        if (frameNum == 176)\n            StartPokemonLogoShine(SHINE_MODE_DOUBLE);\n        else if (frameNum == 64)\n            StartPokemonLogoShine(SHINE_MODE_SINGLE);\n\n        gTasks[taskId].tCounter--;\n    }\n    else\n    {\n        u8 spriteId;\n\n        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_1 | DISPCNT_OBJ_1D_MAP | DISPCNT_BG2_ON | DISPCNT_OBJ_ON);\n        SetGpuReg(REG_OFFSET_WININ, 0);\n        SetGpuReg(REG_OFFSET_WINOUT, 0);\n        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_OBJ | BLDCNT_EFFECT_BLEND | BLDCNT_TGT2_ALL);\n        SetGpuReg(REG_OFFSET_BLDALPHA, BLDALPHA_BLEND(16, 0));\n        SetGpuReg(REG_OFFSET_BLDY, 0);\n\n        // Create left side of version banner\n        spriteId = CreateSprite(&sVersionBannerLeftSpriteTemplate, VERSION_BANNER_LEFT_X, VERSION_BANNER_Y, 0);\n        gSprites[spriteId].sAlphaBlendIdx = ARRAY_COUNT(gTitleScreenAlphaBlend);\n        gSprites[spriteId].sParentTaskId = taskId;\n\n        // Create right side of version banner\n        spriteId = CreateSprite(&sVersionBannerRightSpriteTemplate, VERSION_BANNER_RIGHT_X, VERSION_BANNER_Y, 0);\n        gSprites[spriteId].sParentTaskId = taskId;\n\n        // EDU_TITULO_VANILLA_19: "GENERATIONS" + creditos EDUFP,\n        // nas letras do projeto (edu_title_logo, pecas 3-5 e 6-7).\n        // O nome fica logo abaixo do banner EMERALD VERSION; os\n        // creditos, abaixo do PRESS START.\n        CreateEduTitleGenerations();\n        CreateEduTitleCredits();\n\n        gTasks[taskId].tCounter = 144;\n        gTasks[taskId].func = Task_TitleScreenPhase2;\n    }\n}\n\n#undef sParentTaskId\n#undef sAlphaBlendIdx\n\n// Create "Press Start" and copyright banners, and slide Pokémon logo up\nstatic void Task_TitleScreenPhase2(u8 taskId)\n{\n    u32 yPos;\n\n    // Skip to next phase when A, B, Start, or Select is pressed\n    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)\n    {\n        gTasks[taskId].tSkipToNext = TRUE;\n        gTasks[taskId].tCounter = 0;\n    }\n\n    if (gTasks[taskId].tCounter != 0)\n    {\n        gTasks[taskId].tCounter--;\n    }\n    else\n    {\n        gTasks[taskId].tSkipToNext = TRUE;\n        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG1 | BLDCNT_EFFECT_BLEND | BLDCNT_TGT2_BG0 | BLDCNT_TGT2_BD);\n        SetGpuReg(REG_OFFSET_BLDALPHA, BLDALPHA_BLEND(6, 15));\n        SetGpuReg(REG_OFFSET_BLDY, 0);\n        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_1\n                                    | DISPCNT_OBJ_1D_MAP\n                                    | DISPCNT_BG0_ON\n                                    | DISPCNT_BG1_ON\n                                    | DISPCNT_BG2_ON\n                                    | DISPCNT_OBJ_ON);\n        CreatePressStartBanner(START_BANNER_X, 108);\n        CreateCopyrightBanner(START_BANNER_X, 148);\n        gTasks[taskId].tBg1Y = 0;\n        gTasks[taskId].func = Task_TitleScreenPhase3;\n    }\n\n    if (!(gTasks[taskId].tCounter & 3) && gTasks[taskId].tPointless != 0)\n        gTasks[taskId].tPointless++;\n    if (!(gTasks[taskId].tCounter & 1) && gTasks[taskId].tBg2Y != 0)\n        gTasks[taskId].tBg2Y++;\n\n    // Slide Pokémon logo up\n    yPos = gTasks[taskId].tBg2Y * 256;\n    SetGpuReg(REG_OFFSET_BG2Y_L, yPos);\n    SetGpuReg(REG_OFFSET_BG2Y_H, yPos / 0x10000);\n\n    gTasks[taskId].data[5] = 15; // Unused\n    gTasks[taskId].data[6] = 6;  // Unused\n}\n\n// EDU_TITULO_VANILLA_19: "GENERATIONS" sobre o titulo vanilla, nas\n// letras 64x32 do projeto (edu_title_logo.4bpp.lz, pecas 3-5). As\n// pecas tem 22 px de glifo e o vao livre entre o banner EMERALD\n// VERSION (termina em y 82) e o PRESS START (comeca em y 104) tem\n// 22 px: em tamanho real os glifos encostariam nos dois. Por isso as\n// tres pecas sao exibidas em escala affine 0,75 (0xC0): 144x24 na\n// tela, glifos de ~17 px, centros em (72, 93), (120, 93) e\n// (168, 93) -- faixa y 81..105, glifos ~85..101, com folga dos dois\n// lados. A matriz e direta (SetOamMatrixRotationScaling sobre a\n// matriz que o CreateSprite ja alocou para o modo affine), como a\n// intro de voo fazia; o titulo e desmontado por ResetSpriteData.\nstatic void CreateEduTitleGenerations(void)\n{\n    u8 i;\n    u16 tileStart = GetSpriteTileStartByTag(TAG_EDU_TITLE_LETTERS);\n    s16 x = 72;\n\n    for (i = 0; i < 3; i++, x += 48)\n    {\n        u8 spriteId = CreateSprite(&sEduTitleGenerationsSpriteTemplate, x, 93, 0);\n        if (spriteId == MAX_SPRITES)\n            continue;\n        gSprites[spriteId].oam.tileNum = tileStart + (3 + i) * 32;\n        SetOamMatrixRotationScaling(gSprites[spriteId].oam.matrixNum, 0xC0, 0xC0, 0);\n    }\n}\n\n// EDU_TITULO_VANILLA_19: creditos EDUFP (pecas 6-7, 128x32, glifos\n// de 12 px), em tamanho real no vao livre entre o PRESS START\n// (termina em y 112) e o copyright (comeca em y 144): centros em\n// (88, 128) e (152, 128), faixa y 112..144, glifos ~122..133.\nstatic void CreateEduTitleCredits(void)\n{\n    u8 i;\n    u8 spriteId;\n    u16 tileStart = GetSpriteTileStartByTag(TAG_EDU_TITLE_LETTERS);\n    s16 x = 88;\n\n    for (i = 0; i < 2; i++, x += 64)\n    {\n        spriteId = CreateSprite(&sEduTitleCreditsSpriteTemplate, x, 128, 0);\n        if (spriteId == MAX_SPRITES)\n            continue;\n        gSprites[spriteId].oam.tileNum = tileStart + (6 + i) * 32;\n    }\n}\n\n// Show Rayquaza silhouette and process main title screen input', 1),
    # Phase3: volta UpdateLegendaryMarkingColor
    ('src/title_screen.c', '        // No UpdateLegendaryMarkingColor: it overwrote EDUFP palette index 239.\n', '        UpdateLegendaryMarkingColor(gTasks[taskId].tCounter);\n', 1),
    # decl: remove Task_EduMenuFlyIntro
    ('src/main_menu.c', 'static void Task_MainMenuCheckBattery(u8);\nstatic void Task_EduMenuFlyIntro(u8);\n', 'static void Task_MainMenuCheckBattery(u8);\n', 1),
    # incbins: menu bg v06 -> paleta vanilla do menu
    ('src/main_menu.c', 'static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_v06_menu_bg.4bpp.lz");\nstatic const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_v06_menu_bg.bin.lz");\nstatic const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_v06_menu_bg.gbapal");\n', '// EDU_TITULO_VANILLA_19: menu vanilla -- so a paleta; o BG2 com\n// a arte customizada do menu foi removido (template, loads,\n// ShowBg, janela).\nstatic const u16 sMainMenuBgPal[] = INCBIN_U16("graphics/interface/main_menu_bg.gbapal");\n', 1),
    # template: remove a entrada BG2 do menu
    ('src/main_menu.c', '    },\n    {\n        .bg = 2,\n        .charBaseIndex = 0,\n        .mapBaseIndex = 31,\n        .screenSize = 0,\n        .paletteMode = 1,\n        .priority = 3,\n        .baseTile = 0\n    }\n', '    }\n', 1),
    # InitMainMenu: loads do menu bg v06 -> paleta vanilla
    ('src/main_menu.c', '    LZ77UnCompVram(sEduMenuBgGfx, (void *)VRAM);\n    LZ77UnCompVram(sEduMenuBgMap, (void *)(BG_SCREEN_ADDR(31)));\n    LoadPalette(sEduMenuBgPal, BG_PLTT_ID(0), PLTT_SIZEOF(256));\n', '    LoadPalette(sMainMenuBgPal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);\n', 1),
    # InitMainMenu: remove ShowBg(2) + flag data[13] da intro de voo
    ('src/main_menu.c', '    ShowBg(2);\n    {\n        u8 taskId = CreateTask(Task_MainMenuCheckSaveFile, 0);\n        // EDU_TITLE_V06: play the fly-toward intro on first entry from\n        // the title only, never when returning from OPCOES (data[13];\n        // see Task_EduMenuFlyIntro below).\n        gTasks[taskId].data[13] = returningFromOptionsMenu ? 0 : 1;\n    }\n', '    CreateTask(Task_MainMenuCheckSaveFile, 0);\n', 1),
    # remove o bloco inteiro da intro de voo (enum, INCBINs, OAM, templates, sheets, paletas, Task_EduMenuFlyIntro)
    ('src/main_menu.c', '\n// EDU_TITLE_V06: fly-toward intro. Treecko appears in battle pose at\n// the bottom left while Rayquaza zooms toward the screen (frame 0,\n// "perto", 0.5x -> ~1.2x, then frame 1, "cara na tela", to ~1.55x),\n// then both vanish and the menu text appears. Any of A/B/START skips\n// the intro. The "longe" frame is the perto art at small scale: the\n// rayquaza_longe.png shipped in the pack is a PRESS START image, not\n// Rayquaza (see docs/PREPARE_TITLE_ANIM.md). Runs only on first entry\n// from the title (data[13] set in InitMainMenu), never on return from\n// OPCOES. Task data slots 2-6 are free: the menu task only uses\n// data[0] (tMenuType), data[1] (tCurrItem) and data[12] (tItemCount).\n// The Birch speech later reuses slots 2-11 on this same task struct,\n// but only after the fly is done, and it writes each slot before\n// reading it. The flag itself lives in data[13], which nothing else\n// in this file uses.\nenum\n{\n    TAG_EDU_MENU_FLY_RAYQUAZA = 0xE011,\n    TAG_EDU_MENU_FLY_TREECKO = 0xE012,\n};\n\nstatic const u32 sEduMenuFlyRayquazaGfx[] = INCBIN_U32("graphics/interface/edu_v06_rayquaza_fly.4bpp.lz");\nstatic const u16 sEduMenuFlyRayquazaPal[] = INCBIN_U16("graphics/interface/edu_v06_rayquaza_fly.gbapal");\nstatic const u32 sEduMenuFlyTreeckoGfx[] = INCBIN_U32("graphics/interface/edu_v06_treecko.4bpp.lz");\nstatic const u16 sEduMenuFlyTreeckoPal[] = INCBIN_U16("graphics/interface/edu_v06_treecko.gbapal");\n\nstatic const struct OamData sEduMenuFlyOamData =\n{\n    .y = DISPLAY_HEIGHT,\n    .affineMode = ST_OAM_AFFINE_OFF,\n    .objMode = ST_OAM_OBJ_NORMAL,\n    .mosaic = FALSE,\n    .bpp = ST_OAM_4BPP,\n    .shape = SPRITE_SHAPE(64x64),\n    .x = 0,\n    .matrixNum = 0,\n    .size = SPRITE_SIZE(64x64),\n    .tileNum = 0,\n    .priority = 0,\n    .paletteNum = 0,\n    .affineParam = 0,\n};\n\nstatic const struct SpriteTemplate sEduMenuFlyRayquazaSpriteTemplate =\n{\n    .tileTag = TAG_EDU_MENU_FLY_RAYQUAZA,\n    .paletteTag = TAG_EDU_MENU_FLY_RAYQUAZA,\n    .oam = &sEduMenuFlyOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCB_Null,\n};\n\nstatic const struct SpriteTemplate sEduMenuFlyTreeckoSpriteTemplate =\n{\n    .tileTag = TAG_EDU_MENU_FLY_TREECKO,\n    .paletteTag = TAG_EDU_MENU_FLY_TREECKO,\n    .oam = &sEduMenuFlyOamData,\n    .anims = gDummySpriteAnimTable,\n    .images = NULL,\n    .affineAnims = gDummySpriteAffineAnimTable,\n    .callback = SpriteCB_Null,\n};\n\nstatic const struct CompressedSpriteSheet sSpriteSheet_EduMenuFlyRayquaza[] =\n{\n    {\n        .data = sEduMenuFlyRayquazaGfx,\n        .size = 0x1000,\n        .tag = TAG_EDU_MENU_FLY_RAYQUAZA\n    },\n    {},\n};\n\nstatic const struct CompressedSpriteSheet sSpriteSheet_EduMenuFlyTreecko[] =\n{\n    {\n        .data = sEduMenuFlyTreeckoGfx,\n        .size = 0x800,\n        .tag = TAG_EDU_MENU_FLY_TREECKO\n    },\n    {},\n};\n\nstatic const struct SpritePalette sSpritePalette_EduMenuFlyRayquaza[] =\n{\n    {\n        .data = sEduMenuFlyRayquazaPal,\n        .tag = TAG_EDU_MENU_FLY_RAYQUAZA\n    },\n    {},\n};\n\nstatic const struct SpritePalette sSpritePalette_EduMenuFlyTreecko[] =\n{\n    {\n        .data = sEduMenuFlyTreeckoPal,\n        .tag = TAG_EDU_MENU_FLY_TREECKO\n    },\n    {},\n};\n\n#define tFlyFrame data[2]\n#define tFlyTreecko data[3]\n#define tFlyRayquaza data[4]\n#define tFlyMatrix data[5]\n#define tFlyStarted data[6]\n\nstatic void Task_EduMenuFlyIntro(u8 taskId)\n{\n    if (!gTasks[taskId].tFlyStarted)\n    {\n        u8 spriteId;\n        u16 tileStart;\n\n        LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuFlyRayquaza[0]);\n        LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuFlyTreecko[0]);\n        LoadSpritePalette(&sSpritePalette_EduMenuFlyRayquaza[0]);\n        LoadSpritePalette(&sSpritePalette_EduMenuFlyTreecko[0]);\n\n        // Treecko, battle pose, bottom left (64x64, centre (80, 128)).\n        spriteId = CreateSprite(&sEduMenuFlyTreeckoSpriteTemplate, 80, 128, 0);\n        gTasks[taskId].tFlyTreecko = spriteId;\n\n        // Rayquaza, head-on, centre of the screen (64x64, centre (120, 80)).\n        gTasks[taskId].tFlyRayquaza = MAX_SPRITES;\n        gTasks[taskId].tFlyMatrix = 0;\n        tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_FLY_RAYQUAZA);\n        spriteId = CreateSprite(&sEduMenuFlyRayquazaSpriteTemplate, 120, 80, 0);\n        if (spriteId != MAX_SPRITES)\n        {\n            gSprites[spriteId].oam.tileNum = tileStart;  // frame 0: perto\n            gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_DOUBLE;\n            gSprites[spriteId].oam.matrixNum = AllocOamMatrix();\n            gTasks[taskId].tFlyMatrix = gSprites[spriteId].oam.matrixNum;\n            CalcCenterToCornerVec(&gSprites[spriteId], SPRITE_SHAPE(64x64),\n                                  SPRITE_SIZE(64x64), ST_OAM_AFFINE_DOUBLE);\n            gTasks[taskId].tFlyRayquaza = spriteId;\n        }\n\n        gTasks[taskId].tFlyFrame = 0;\n        gTasks[taskId].tFlyStarted = 1;\n    }\n\n    // Any of A/B/START skips the intro.\n    if (JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON))\n        gTasks[taskId].tFlyFrame = 90;\n\n    if (gTasks[taskId].tFlyFrame < 90)\n    {\n        s16 frame = gTasks[taskId].tFlyFrame;\n        s16 scale = 0x80 + frame * 3;  // 0.5x -> ~1.55x (8.8 fixed point)\n\n        if (gTasks[taskId].tFlyRayquaza != MAX_SPRITES)\n        {\n            if (scale > 0x200)\n                scale = 0x200;\n            if (frame == 60)\n            {\n                // "Cara na tela": switch to the closer frame.\n                u16 tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_FLY_RAYQUAZA);\n                gSprites[gTasks[taskId].tFlyRayquaza].oam.tileNum = tileStart + 64;\n            }\n            SetOamMatrixRotationScaling(gTasks[taskId].tFlyMatrix, scale, scale, 0);\n        }\n        gTasks[taskId].tFlyFrame++;\n    }\n    else\n    {\n        if (gTasks[taskId].tFlyRayquaza != MAX_SPRITES)\n        {\n            FreeOamMatrix(gTasks[taskId].tFlyMatrix);\n            DestroySprite(&gSprites[gTasks[taskId].tFlyRayquaza]);\n        }\n        if (gTasks[taskId].tFlyTreecko != MAX_SPRITES)\n            DestroySprite(&gSprites[gTasks[taskId].tFlyTreecko]);\n        gTasks[taskId].func = Task_DisplayMainMenu;\n    }\n}\n\n#undef tFlyFrame\n#undef tFlyTreecko\n#undef tFlyRayquaza\n#undef tFlyMatrix\n#undef tFlyStarted\n\n', '', 1),
    # bateria: volta direto ao menu (sem intro de voo)
    ('src/main_menu.c', '            // EDU_TITLE_V06: first entry plays the fly-toward intro,\n            // returning from OPCOES goes straight to the menu.\n            if (gTasks[taskId].data[13])\n                gTasks[taskId].func = Task_EduMenuFlyIntro;\n            else\n                gTasks[taskId].func = Task_DisplayMainMenu;\n', '            gTasks[taskId].func = Task_DisplayMainMenu;\n', 1),
    # bateria seca: volta direto ao menu (sem intro de voo)
    ('src/main_menu.c', '        // EDU_TITLE_V06: same first-entry rule as Task_MainMenuCheckBattery.\n        if (gTasks[taskId].data[13])\n            gTasks[taskId].func = Task_EduMenuFlyIntro;\n        else\n            gTasks[taskId].func = Task_DisplayMainMenu;\n', '        gTasks[taskId].func = Task_DisplayMainMenu;\n', 1),
    # WININ/WINOUT: tira o BG2 da janela (3 sitios)
    ('src/main_menu.c', '        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG0 | WININ_WIN0_BG2 | WININ_WIN0_OBJ);\n        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG0 | WINOUT_WIN01_BG2 | WINOUT_WIN01_OBJ | WINOUT_WIN01_CLR);\n', '        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG0 | WININ_WIN0_OBJ);\n        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG0 | WINOUT_WIN01_OBJ | WINOUT_WIN01_CLR);\n', 3),
]

DELETE_FILES = [
    'graphics/title_screen/edu_v06_title_bg.4bpp.lz',
    'graphics/title_screen/edu_v06_title_bg.bin.lz',
    'graphics/title_screen/edu_v06_title_bg.gbapal',
    'graphics/title_screen/edu_v06_press_start.4bpp.lz',
    'graphics/title_screen/edu_v06_press_start.gbapal',
    'graphics/title_screen/edu_fp_bg.4bpp.lz',
    'graphics/title_screen/edu_fp_bg.bin.lz',
    'graphics/title_screen/edu_fp_bg.gbapal',
    'graphics/title_screen/edu_title_letters.4bpp.lz',
    'graphics/title_screen/edu_title_letters.gbapal',
    'graphics/interface/edu_v06_menu_bg.4bpp.lz',
    'graphics/interface/edu_v06_menu_bg.bin.lz',
    'graphics/interface/edu_v06_menu_bg.gbapal',
    'graphics/interface/edu_v06_rayquaza_fly.4bpp.lz',
    'graphics/interface/edu_v06_rayquaza_fly.gbapal',
    'graphics/interface/edu_v06_treecko.4bpp.lz',
    'graphics/interface/edu_v06_treecko.gbapal',
    'graphics/interface/edu_menu_bg.4bpp.lz',
    'graphics/interface/edu_menu_bg.bin.lz',
    'graphics/interface/edu_menu_bg.gbapal',
    'graphics/interface/edu_menu_logo.4bpp.lz',
    'graphics/interface/edu_menu_logo.gbapal',
]

KEEP_FILES = [
    "graphics/title_screen/edu_title_logo.4bpp.lz",
    "graphics/title_screen/edu_title_logo.gbapal",
    "graphics/interface/main_menu_bg.pal",
]


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def replace_exact(text, old, new, expected, label):
    found = text.count(old)
    if found != expected:
        fail("ancora %s: esperava %dx, achei %dx -- nada escrito"
             % (label, expected, found))
    return text.replace(old, new)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    texts = {}
    for rel in ("src/title_screen.c", "src/main_menu.c"):
        texts[rel] = read_text(repo + "/" + rel)

    # Pre-condicoes: o que o script reaproveita tem de existir.
    for rel in KEEP_FILES:
        if not os.path.isfile(repo + "/" + rel):
            fail("pre-condicao: %s nao existe (o titulo vanilla + nome "
                 "precisam dele)" % rel)

    # Deteccao de estado: o OLD tem de sumir e o NEW tem de estar la.
    # Contagem exata do NEW nao serve: o NEW da bateria seca ja existe
    # 1x no ficheiro antes de aplicar, e o NEW vazio (remocao do bloco
    # da intro) nao se conta. Por isso: presenca do NEW (ou vazio), e
    # contagem exata so no par WININ/WINOUT (3 sitios).
    aplicado = True
    pendente = True
    for rel, old, new, expected in REPLACEMENTS:
        text = texts[rel]
        has_old = text.count(old) == expected
        old_gone = text.count(old) == 0
        if new == "":
            has_new = True
        elif expected == 3:
            has_new = text.count(new) == expected
        else:
            has_new = new in text
        has_marker = MARKER in text
        if not (old_gone and has_new and has_marker):
            aplicado = False
        if not (has_old and not has_marker):
            pendente = False

    files_gone = all(not os.path.exists(repo + "/" + f)
                     for f in DELETE_FILES)
    code_aplicado = aplicado
    code_pendente = pendente
    if code_aplicado and files_gone:
        aplicado = True
        pendente = False
    elif code_pendente:
        # Codigo pendente: aplica. A remocao tolera ficheiro ja ausente
        # (reporta "ja ausente"); o que falha-high sao as ancoras.
        aplicado = False
        pendente = True
    else:
        aplicado = False
        pendente = False

    # Estado parcial (nem aplicado, nem pendente) falha-high.
    if not aplicado and not pendente:
        if args.check:
            print("CHECK: estado parcial (codigo aplicado mas ficheiros "
                  "presentes, ou ancoras fora do esperado)")
            return 1
        fail("estado parcial: ancoras fora do esperado -- nada escrito "
             "(rode --check para ver; nao adaptar no escuro)")

    if args.check:
        if aplicado:
            print("SKIP: titulo vanilla + GENERATIONS/EDUFP ja aplicado")
            return 0
        print("CHECK: pendente (titulo edu_v06 presente)")
        return 1

    if aplicado:
        print("SKIP: titulo vanilla + GENERATIONS/EDUFP ja aplicado")
        return 0

    for rel in ("src/title_screen.c", "src/main_menu.c"):
        print("sha256 antes (%s): %s" % (rel, sha256(repo + "/" + rel)))

    new_texts = dict(texts)
    for rel, old, new, expected in REPLACEMENTS:
        new_texts[rel] = replace_exact(new_texts[rel], old, new,
                                        expected, rel)

    # Round-trip: o resultado nao pode mencionar v06 nem perder o marker.
    for rel, text in new_texts.items():
        if "edu_v06" in text or "EDU_TITLE_V06" in text \
                or "EdufpTitleV06" in text or "Task_EduMenuFlyIntro" in text:
            fail("round-trip: %s ainda menciona v06 -- nada escrito" % rel)
        if MARKER not in text:
            fail("round-trip: %s sem o marker -- nada escrito" % rel)
    if "TAG_EDU_TITLE_LETTERS" not in new_texts["src/title_screen.c"]:
        fail("round-trip: title_screen.c sem TAG_EDU_TITLE_LETTERS -- "
             "nada escrito")
    if "sMainMenuBgPal" not in new_texts["src/main_menu.c"]:
        fail("round-trip: main_menu.c sem sMainMenuBgPal -- nada escrito")

    print("mudanca: titulo edu_v06 -> vanilla + GENERATIONS/EDUFP "
          "(%d substituicoes, %d ficheiros a apagar)"
          % (len(REPLACEMENTS), len(DELETE_FILES)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    for rel in DELETE_FILES:
        path = repo + "/" + rel
        if os.path.exists(path):
            os.remove(path)
            print("apagado: %s" % rel)
        else:
            print("ja ausente: %s" % rel)

    for rel in ("src/title_screen.c", "src/main_menu.c"):
        print("sha256 depois (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("OK: titulo vanilla + GENERATIONS/EDUFP aplicado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
