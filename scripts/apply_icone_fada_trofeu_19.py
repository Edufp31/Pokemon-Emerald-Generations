#!/usr/bin/env python3
r"""Item 3 do fechamento da 1.9: icone Fada rosa + arte do trofeu Q4.

FADA (D-19-003, corrigido): medido na arvore pos-1.8+1.9
(scratch-composicao-19c), o fairy.png atual JA sai rosa no slot 15:
a PLTE dele e identica a move_types_3.pal (idx 7 = 214,133,173;
idx 11 = 231,184,207) -- o dossie D-19-003 descreveu outra paleta
("verde/teal") e o apply_fix_paleta_icone_fada_19.py le o .pal JASC
como binario, por isso ele nao deve entrar na cadeia. Este passo
faz o redesenho rosa pedido: mesmo desenho/letreiro FADA, corpo e
brilho mais vivos nos indices 12/13 do slot 15 (hoje duplicatas
sem uso de nenhum icone do slot: bug 4/8, grass 5/9, dragon 6/10,
contest smart 5/7/8 -- nenhum usa 12+). Sem troca de slot, sem
efeito colateral no Contest Smart (que usa o idx 7). Edita
graphics/types/fairy.png (payload fairy-rosa.png embutido, SHA
conferido) + 2 linhas de graphics/types/move_types_3.pal.

TROFEU (Q4, decisao do Eduardo 2026-12-10: 1 trofeu simples):
sprite 16x16 dourado (cinza = mesmos pixels, outra paleta) no
toast (texto x 8->28) e 5 sprites na lista (item_X 8->28,
dourado/cinza por estado, atualizados na rolagem via
moveCursorFunc). Tiles/paletas embutidos em src/achievements.c
(payload trofeu_conquista.png + .pal); helpers declarados em
include/achievements.h e reusados pela tela. Sem arquivo grafico
novo na arvore, sem regra de make, sem SaveBlock.

Uso: apply_icone_fada_trofeu_19.py --repo DIR [--check|--dry-run]
Posicao proposta na cadeia: depois da F1 e das conquistas
(nucleo+tela); substitui o apply_fix_paleta_icone_fada_19.py
(fora da cadeia). Idempotente, fail-high, --dry-run nao escreve.
"""

import argparse
import base64
import hashlib
import os
import sys

MARKER = "EDU_ICONE_FADA_TROFEU_19"
OLD_FAIRY_SHA = ("b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc74"
                 "98b7b086934")
NEW_FAIRY_SHA = ("c6f0ffe1e4fac13daabd0af06c716cfa132832c5654bb75523a"
                 "3afecab753d5f")
NEW_FAIRY_B64 = "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3nuM/wgKj/vtfnuM/nuM9z8+jgAAAATUlEQVR4nGNgEEQBDAyMZ1CAAIPMXRRwkEEGVQUOAWObw2eMzxxGCNicsQEDhAqgGhsbYxvcKkACxmeQBAhZi+wVkIASCjiI6Tl07wMAHPOGQcwB1pYAAAAASUVORK5CYII="
FAIRY_REL = "graphics/types/fairy.png"
PAL3_REL = "graphics/types/move_types_3.pal"
# linhas idx 12/13 do move_types_3.pal (apos o cabecalho JASC de 3)
# idx 11-15 sao 5 linhas iguais; so idx 12/13 mudam.
OLD_PAL_TAIL = "231 184 207\n231 184 207\n231 184 207\n231 184 207\n231 184 207\n"
NEW_PAL_TAIL = ("231 184 207\n240 128 168\n255 190 215\n"
                "231 184 207\n231 184 207\n")

TROPHY_C = r'''/* EDU_ICONE_FADA_TROFEU_19: arte do trofeu Q4 (1 trofeu simples
   16x16, decisao do Eduardo 2026-12-10). Tiles 4bpp embutidos
   (payload trofeu_conquista.png) + 2 paletas dos MESMOS pixels:
   dourada (desbloqueada) e cinza (bloqueada). Sem arquivo grafico
   novo na arvore nem regra de make: sprite criado sob demanda no
   toast e na lista, liberado ao sair. Tags conferidas livres. */
#define ACHV_TROPHY_TILE_TAG     0xAC19
#define ACHV_TROPHY_GOLD_PAL_TAG 0xAC1A
#define ACHV_TROPHY_GRAY_PAL_TAG 0xAC1B

static const u8 sAchvTrophyTiles[] =
{
    0x00, 0x00, 0x00, 0x00, 0x00, 0x10, 0x11, 0x11,
    0x00, 0x51, 0x44, 0x44, 0x10, 0x11, 0x45, 0x44,
    0x41, 0x10, 0x51, 0x44, 0x41, 0x00, 0x51, 0x44,
    0x10, 0x14, 0x51, 0x44, 0x00, 0x11, 0x41, 0x34,
    0x00, 0x00, 0x00, 0x00, 0x11, 0x11, 0x01, 0x00,
    0x33, 0x33, 0x12, 0x00, 0x33, 0x43, 0x11, 0x01,
    0x33, 0x14, 0x01, 0x12, 0x33, 0x14, 0x00, 0x12,
    0x33, 0x14, 0x12, 0x00, 0x23, 0x11, 0x11, 0x00,
    0x00, 0x00, 0x00, 0x41, 0x00, 0x00, 0x00, 0x41,
    0x00, 0x00, 0x10, 0x45, 0x00, 0x00, 0x11, 0x11,
    0x00, 0x00, 0x31, 0x66, 0x00, 0x10, 0x11, 0x11,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x12,
    0x00, 0x00, 0x00, 0x12, 0x00, 0x00, 0x00, 0x34,
    0x12, 0x00, 0x00, 0x11, 0x11, 0x00, 0x00, 0x66,
    0x12, 0x00, 0x00, 0x11, 0x11, 0x01, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
};
static const u16 sAchvTrophyGoldPal[] =
{
    0x0000, 0x04A9, 0x09F6, 0x12DD, 0x2B5F, 0x63DF, 0x0971, 0x0000,
    0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000,
};
static const u16 sAchvTrophyGrayPal[] =
{
    0x0000, 0x18A5, 0x39AD, 0x5273, 0x6718, 0x7BBD, 0x2D4A, 0x0000,
    0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000, 0x0000,
};
static const struct SpriteSheet sAchvTrophySheet =
{
    .data = sAchvTrophyTiles,
    .size = sizeof(sAchvTrophyTiles),
    .tag = ACHV_TROPHY_TILE_TAG,
};
static const struct SpritePalette sAchvTrophyGoldPalette =
{
    .data = sAchvTrophyGoldPal,
    .tag = ACHV_TROPHY_GOLD_PAL_TAG,
};
static const struct SpritePalette sAchvTrophyGrayPalette =
{
    .data = sAchvTrophyGrayPal,
    .tag = ACHV_TROPHY_GRAY_PAL_TAG,
};
static const struct OamData sAchvTrophyOam =
{
    .y = 0,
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
static const struct SpriteTemplate sAchvTrophyTemplate =
{
    .tileTag = ACHV_TROPHY_TILE_TAG,
    .paletteTag = ACHV_TROPHY_GOLD_PAL_TAG,
    .oam = &sAchvTrophyOam,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

void Achievements_SetTrophySpriteUnlocked(u8 spriteId, bool8 unlocked)
{
    u8 palIndex;

    if (spriteId == SPRITE_NONE)
        return;
    palIndex = IndexOfSpritePaletteTag(unlocked ? ACHV_TROPHY_GOLD_PAL_TAG
                                                  : ACHV_TROPHY_GRAY_PAL_TAG);
    if (palIndex != 0xFF)
        gSprites[spriteId].oam.paletteNum = palIndex;
}

u8 Achievements_CreateTrophySprite(s16 x, s16 y, bool8 unlocked)
{
    u8 spriteId;

    if (LoadSpriteSheet(&sAchvTrophySheet) == TAG_NONE)
        return SPRITE_NONE;
    if (LoadSpritePalette(&sAchvTrophyGoldPalette) == 0xFF)
        return SPRITE_NONE;
    if (LoadSpritePalette(&sAchvTrophyGrayPalette) == 0xFF)
        return SPRITE_NONE;
    spriteId = CreateSprite(&sAchvTrophyTemplate, x, y, 0);
    Achievements_SetTrophySpriteUnlocked(spriteId, unlocked);
    return spriteId;
}

void Achievements_DestroyTrophySprite(u8 spriteId)
{
    if (spriteId != SPRITE_NONE)
        DestroySprite(&gSprites[spriteId]);
}

void Achievements_FreeTrophySpriteGfx(void)
{
    FreeSpriteTilesByTag(ACHV_TROPHY_TILE_TAG);
    FreeSpritePaletteByTag(ACHV_TROPHY_GOLD_PAL_TAG);
    FreeSpritePaletteByTag(ACHV_TROPHY_GRAY_PAL_TAG);
}

'''

EDITS = {
    "src/achievements.c": [
        ('#include "sound.h"\n',
         '#include "sound.h"\n#include "sprite.h" /* %s */\n' % MARKER),
        ("struct AchievementDef\n{",
         TROPHY_C + "struct AchievementDef\n{"),
        ("#define tToastAchvId   data[3]\n",
         "#define tToastAchvId   data[3]\n#define tToastSpriteId data[4] /* %s */\n"
         % MARKER),
        ("            gTasks[taskId].tToastAchvId = id;\n",
         "            gTasks[taskId].tToastAchvId = id;\n"
         "            gTasks[taskId].tToastSpriteId = SPRITE_NONE;\n"),
        ('        AddTextPrinterParameterized(windowId, FONT_NORMAL, sToastTitle, 8, 2, TEXT_SKIP_DRAW, NULL);\n'
         '        AddTextPrinterParameterized(windowId, FONT_NORMAL, Achievements_GetName(gTasks[taskId].tToastAchvId), 8, 16, TEXT_SKIP_DRAW, NULL);\n',
         '        AddTextPrinterParameterized(windowId, FONT_NORMAL, sToastTitle, 28, 2, TEXT_SKIP_DRAW, NULL);\n'
         '        AddTextPrinterParameterized(windowId, FONT_NORMAL, Achievements_GetName(gTasks[taskId].tToastAchvId), 28, 16, TEXT_SKIP_DRAW, NULL);\n'),
        ("        PutWindowTilemap(windowId);\n"
         "        CopyWindowToVram(windowId, COPYWIN_FULL);\n",
         "        PutWindowTilemap(windowId);\n"
         "        CopyWindowToVram(windowId, COPYWIN_FULL);\n"
         "        /* %s: trofeu 16x16 a esquerda da janela (centro\n"
         "           24,136); se nao houver tile/paleta livre, o toast\n"
         "           segue so com texto. */\n"
         "        gTasks[taskId].tToastSpriteId =\n"
         "            Achievements_CreateTrophySprite(24, 136, TRUE);\n"
         % MARKER),
        ("            RemoveWindow(windowId);\n        }\n        DestroyTask(taskId);",
         "            RemoveWindow(windowId);\n        }\n"
         "        /* %s: com batalha a comecar, os sprites ja sao da\n"
         "           batalha (ResetSpriteData) -- nao destruir slot\n"
         "           alheio nem liberar tags que ja sumiram. */\n"
         "        if (!gMain.inBattle)\n"
         "        {\n"
         "            Achievements_DestroyTrophySprite(gTasks[taskId].tToastSpriteId);\n"
         "            Achievements_FreeTrophySpriteGfx();\n"
         "        }\n"
         "        DestroyTask(taskId);" % MARKER),
        ("#undef tToastAchvId\n",
         "#undef tToastAchvId\n#undef tToastSpriteId\n"),
    ],
    "include/achievements.h": [
        ("#endif // GUARD_ACHIEVEMENTS_H\n",
         "// %s: sprite do trofeu Q4 (16x16; dourado = desbloqueada,\n"
         "// cinza = bloqueada, mesmos pixels). Create devolve\n"
         "// SPRITE_NONE se nao houver tile/paleta de sprite livre.\n"
         "u8 Achievements_CreateTrophySprite(s16 x, s16 y, bool8 unlocked);\n"
         "void Achievements_SetTrophySpriteUnlocked(u8 spriteId, bool8 unlocked);\n"
         "void Achievements_DestroyTrophySprite(u8 spriteId);\n"
         "void Achievements_FreeTrophySpriteGfx(void);\n\n"
         "#endif // GUARD_ACHIEVEMENTS_H\n" % MARKER),
    ],
    "src/achievements_screen.c": [
        ("    .item_X = 8,\n",
         "    .item_X = 28, /* %s: espaco p/ o trofeu 16x16 */\n" % MARKER),
        ("static void AchievementsScreen_BuildList(void);\n",
         "static void AchievementsScreen_BuildList(void);\n"
         "static void AchievementsScreen_UpdateTrophySprites(u16 scrollOffset);\n"),
        ("EWRAM_DATA static u16 sAchievementsListRow;\n",
         "EWRAM_DATA static u16 sAchievementsListRow;\n"
         "EWRAM_DATA static u8 sAchievementsTrophySpriteIds[5] =\n"
         "    {SPRITE_NONE, SPRITE_NONE, SPRITE_NONE, SPRITE_NONE, SPRITE_NONE};"
         " /* %s */\n" % MARKER),
        ("    (void)onInit;\n    (void)list;\n",
         "    (void)onInit;\n"
         "    AchievementsScreen_UpdateTrophySprites(list->scrollOffset);"
         " /* %s */\n" % MARKER),
        ("static void AchievementsScreen_BuildTitle(void)\n{",
         "/* %s: 1 trofeu por linha visivel; dourado/cinza conforme\n"
         "   o estado da conquista daquela linha. */\n"
         "static void AchievementsScreen_UpdateTrophySprites(u16 scrollOffset)\n"
         "{\n"
         "    u8 i;\n\n"
         "    for (i = 0; i < 5; i++)\n"
         "    {\n"
         "        u16 id = scrollOffset + i;\n\n"
         "        if (id < ACHV_COUNT)\n"
         "            Achievements_SetTrophySpriteUnlocked(\n"
         "                sAchievementsTrophySpriteIds[i],\n"
         "                Achievements_IsUnlocked((u8)id));\n"
         "    }\n"
         "}\n\n"
         "static void AchievementsScreen_BuildTitle(void)\n{" % MARKER),
        ("        sAchievementsListTaskId = ListMenuInit(&gMultiuseListMenuTemplate, 0, 0);\n",
         "        sAchievementsListTaskId = ListMenuInit(&gMultiuseListMenuTemplate, 0, 0);\n"
         "        /* %s: trofeus das 5 linhas (janela em 16,24; icone\n"
         "           em x=24..40, centro 32; linha i comeca em\n"
         "           y=25+i*alturaDaFonte). */\n"
         "        {\n"
         "            u8 i;\n"
         "            u8 rowHeight = GetFontAttribute(FONT_NORMAL,\n"
         "                                            FONTATTR_MAX_LETTER_HEIGHT);\n\n"
         "            for (i = 0; i < 5; i++)\n"
         "                sAchievementsTrophySpriteIds[i] =\n"
         "                    Achievements_CreateTrophySprite(\n"
         "                        32, 33 + i * rowHeight, FALSE);\n"
         "            AchievementsScreen_UpdateTrophySprites(0);\n"
         "        }\n" % MARKER),
        ("        DestroyListMenuTask(sAchievementsListTaskId, &sAchievementsListScroll, &sAchievementsListRow);\n",
         "        DestroyListMenuTask(sAchievementsListTaskId, &sAchievementsListScroll, &sAchievementsListRow);\n"
         "        /* %s: libera os trofeus antes de voltar ao campo. */\n"
         "        {\n"
         "            u8 i;\n\n"
         "            for (i = 0; i < 5; i++)\n"
         "            {\n"
         "                Achievements_DestroyTrophySprite(sAchievementsTrophySpriteIds[i]);\n"
         "                sAchievementsTrophySpriteIds[i] = SPRITE_NONE;\n"
         "            }\n"
         "            Achievements_FreeTrophySpriteGfx();\n"
         "        }\n" % MARKER),
    ],
}


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)


def read_text(path):
    raw = read_bytes(path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz da arvore")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo.rstrip("/")

    new_fairy = base64.b64decode(NEW_FAIRY_B64)
    if hashlib.sha256(new_fairy).hexdigest() != NEW_FAIRY_SHA:
        fail("payload fairy-rosa embutido com SHA divergente")

    fairy_path = repo + "/" + FAIRY_REL
    fairy_sha = hashlib.sha256(read_bytes(fairy_path)).hexdigest()
    pal_text = read_text(repo + "/" + PAL3_REL)
    texts = {rel: read_text(repo + "/" + rel) for rel in EDITS}

    aplicado = (
        fairy_sha == NEW_FAIRY_SHA
        and pal_text.endswith(NEW_PAL_TAIL)
        and all(texts[rel].count(MARKER) >= 1 for rel in EDITS)
        and all(new in texts[rel] for rel, edits in EDITS.items()
                for _old, new in edits)
    )
    pendente = (
        fairy_sha == OLD_FAIRY_SHA
        and pal_text.endswith(OLD_PAL_TAIL)
        and all(texts[rel].count(MARKER) == 0 for rel in EDITS)
        and all(texts[rel].count(old) == 1 for rel, edits in EDITS.items()
                for old, _new in edits)
    )

    if args.check:
        if aplicado:
            print("SKIP: %s ja aplicado" % MARKER)
            return 0
        if pendente:
            print("CHECK: pendente (fairy antigo + sem trofeu)")
            return 1
        fail("estado parcial/misto -- conferir manualmente")
    if aplicado:
        print("SKIP: %s ja aplicado" % MARKER)
        return 0
    if not pendente:
        fail("estado parcial/misto (fairy sha %s...) -- nada escrito"
             % fairy_sha[:12])

    print("mudancas: fairy.png rosa vivo (idx 12/13) + move_types_3.pal"
          " idx 12/13 + trofeu Q4 no toast e na lista")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_texts = {}
    for rel, edits in EDITS.items():
        text = texts[rel]
        for old, new in edits:
            text = text.replace(old, new, 1)
        if MARKER not in text:
            fail("auto-verificacao: marcador ausente em %s" % rel)
        new_texts[rel] = text
    new_pal = pal_text[:len(pal_text) - len(OLD_PAL_TAIL)] + NEW_PAL_TAIL

    with open(fairy_path, "wb") as f:
        f.write(new_fairy)
    with open(repo + "/" + PAL3_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_pal)
    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print("APLICADO: %s" % MARKER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
