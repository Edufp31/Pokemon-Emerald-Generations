#include "global.h"
#include "decompress.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_mugshot.h"
#include "script.h"
#include "sprite.h"
#include "constants/event_objects.h"
#include "constants/field_mugshots.h"
#include "data/field_mugshots.h"

// Retratos de diálogo (1.8) — adaptados da Soul Gold.
//
// Como funciona (espelho do sistema deles, código escrito do zero para a
// nossa árvore; o .c deles não existe no nosso material — só o .gba):
//
// - AUTO (padrão): quando um script faz `faceplayer` (o NPC vira para o
//   jogador), o falante fica armado; no `message` seguinte, o retrato do
//   gráfico de overworld dele aparece — se o gráfico estiver na tabela.
//   Gráfico fora da tabela -> sem retrato, só texto (igual a eles).
// - MANUAL: `showmugshot <id>` / `showmugshotrival` / `hidemugshot` nos
//   scripts, para cutscenes com o falante fora da tela.
// - O retrato é 1 sprite OBJ 64x64 em (200, 83), prioridade 0, acima da
//   caixa (y 120-152): não cobre texto, não exige reescrever falas.
// - O retrato some quando a caixa fecha (HideFieldMessageBox /
//   StopFieldMessage) e o modo volta para AUTO.
// - Sem slot de sprite/paleta livre, ou com id inválido, o sistema só
//   não mostra o retrato — nunca trava o jogo. Nenhum dado novo no save.
//
// Desvios conscientes da Soul Gold:
// - 1 slot só, em vez do double-buffer de 2 slots deles: como só 1
//   retrato existe por vez e a troca (destruir + criar) acontece no
//   mesmo passo de script, não há frame com o retrato errado — e evita
//   o problema de 2 retratos dividirem 1 slot de paleta.
// - EMOTE_ALT existe no enum, mas nenhum retrato o usa (igual a eles).

static const struct OamData sOamData_FieldMugshot =
{
    .y = 0,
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

static const struct SpriteTemplate sSpriteTemplate_FieldMugshot =
{
    .tileTag = TAG_MUGSHOT,
    .paletteTag = TAG_MUGSHOT_PAL,
    .oam = &sOamData_FieldMugshot,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

// Tudo EWRAM com valor inicial 0 = estado seguro (desligado / sem
// retrato / modo AUTO), então não há função de init: o boot já deixa
// o sistema no estado certo.
static EWRAM_DATA bool8 sFieldMugshotActive;
static EWRAM_DATA u8 sFieldMugshotSpriteId;
static EWRAM_DATA u8 sFieldMugshotCurrentId;
static EWRAM_DATA u8 sFieldMugshotMode; // FIELD_MUGSHOT_AUTO == 0
static EWRAM_DATA bool8 sFieldMugshotAutoSuppressed;
static EWRAM_DATA bool8 sFieldMugshotManual;
static EWRAM_DATA bool8 sFieldMugshotArmed;
static EWRAM_DATA u8 sFieldMugshotArmedObjectEventId;

u8 GetFieldMugshotIdByObjectGraphicsId(u16 graphicsId)
{
    switch (graphicsId)
    {
    case OBJ_EVENT_GFX_PROF_BIRCH:
        return MUGSHOT_BIRCH;
    case OBJ_EVENT_GFX_BRENDAN_NORMAL:
    case OBJ_EVENT_GFX_BRENDAN_MACH_BIKE:
    case OBJ_EVENT_GFX_BRENDAN_ACRO_BIKE:
    case OBJ_EVENT_GFX_BRENDAN_SURFING:
    case OBJ_EVENT_GFX_BRENDAN_FIELD_MOVE:
    case OBJ_EVENT_GFX_RIVAL_BRENDAN_NORMAL:
    case OBJ_EVENT_GFX_RIVAL_BRENDAN_MACH_BIKE:
    case OBJ_EVENT_GFX_RIVAL_BRENDAN_ACRO_BIKE:
    case OBJ_EVENT_GFX_RIVAL_BRENDAN_SURFING:
    case OBJ_EVENT_GFX_RIVAL_BRENDAN_FIELD_MOVE:
        return MUGSHOT_BRENDAN;
    case OBJ_EVENT_GFX_MAY_NORMAL:
    case OBJ_EVENT_GFX_MAY_MACH_BIKE:
    case OBJ_EVENT_GFX_MAY_ACRO_BIKE:
    case OBJ_EVENT_GFX_MAY_SURFING:
    case OBJ_EVENT_GFX_MAY_FIELD_MOVE:
    case OBJ_EVENT_GFX_RIVAL_MAY_NORMAL:
    case OBJ_EVENT_GFX_RIVAL_MAY_MACH_BIKE:
    case OBJ_EVENT_GFX_RIVAL_MAY_ACRO_BIKE:
    case OBJ_EVENT_GFX_RIVAL_MAY_SURFING:
    case OBJ_EVENT_GFX_RIVAL_MAY_FIELD_MOVE:
        return MUGSHOT_MAY;
    case OBJ_EVENT_GFX_WALLY:
        return MUGSHOT_WALLY;
    case OBJ_EVENT_GFX_ROXANNE:
        return MUGSHOT_ROXANNE;
    case OBJ_EVENT_GFX_BRAWLY:
        return MUGSHOT_BRAWLY;
    case OBJ_EVENT_GFX_WATTSON:
        return MUGSHOT_WATTSON;
    case OBJ_EVENT_GFX_FLANNERY:
        return MUGSHOT_FLANNERY;
    case OBJ_EVENT_GFX_NORMAN:
        return MUGSHOT_NORMAN;
    case OBJ_EVENT_GFX_WINONA:
        return MUGSHOT_WINONA;
    case OBJ_EVENT_GFX_TATE:
        return MUGSHOT_TATE;
    case OBJ_EVENT_GFX_LIZA:
        return MUGSHOT_LIZA;
    case OBJ_EVENT_GFX_WALLACE:
        return MUGSHOT_WALLACE;
    case OBJ_EVENT_GFX_STEVEN:
        return MUGSHOT_STEVEN;
    case OBJ_EVENT_GFX_ARCHIE:
        return MUGSHOT_ARCHIE;
    case OBJ_EVENT_GFX_MAXIE:
        return MUGSHOT_MAXIE;
    default:
        return MUGSHOT_NONE;
    }
}

static void FieldMugshot_FreeResources(void)
{
    FreeSpriteTilesByTag(TAG_MUGSHOT);
    FreeSpritePaletteByTag(TAG_MUGSHOT_PAL);
}

void RemoveFieldMugshot(void)
{
    if (!sFieldMugshotActive)
        return;
    if (sFieldMugshotSpriteId < MAX_SPRITES)
        DestroySprite(&gSprites[sFieldMugshotSpriteId]);
    FieldMugshot_FreeResources();
    sFieldMugshotActive = FALSE;
    sFieldMugshotSpriteId = MAX_SPRITES;
    sFieldMugshotCurrentId = MUGSHOT_NONE;
    sFieldMugshotManual = FALSE;
    sFieldMugshotMode = FIELD_MUGSHOT_AUTO;
}

static bool8 CreateFieldMugshotInternal(u8 mugshotId, u8 emote, bool8 manual)
{
    struct CompressedSpriteSheet sheet;
    struct CompressedSpritePalette pal;

    if (sFieldMugshotMode == FIELD_MUGSHOT_NONE)
        return FALSE;
    if (mugshotId == MUGSHOT_NONE || mugshotId >= MUGSHOT_COUNT)
        return FALSE;
    if (emote != EMOTE_NORMAL)
        emote = EMOTE_NORMAL;

    RemoveFieldMugshot();

    sheet.data = sFieldMugshotData[mugshotId].gfx;
    sheet.size = FIELD_MUGSHOT_GFX_SIZE;
    sheet.tag = TAG_MUGSHOT;
    pal.data = sFieldMugshotData[mugshotId].pal;
    pal.tag = TAG_MUGSHOT_PAL;

    if (!LoadCompressedSpriteSheetUsingHeap(&sheet))
        return FALSE;
    if (!LoadCompressedSpritePaletteUsingHeap(&pal))
    {
        FreeSpriteTilesByTag(TAG_MUGSHOT);
        return FALSE;
    }

    sFieldMugshotSpriteId = CreateSprite(&sSpriteTemplate_FieldMugshot, MUGSHOT_X, MUGSHOT_Y, 0);
    if (sFieldMugshotSpriteId == MAX_SPRITES)
    {
        FieldMugshot_FreeResources();
        return FALSE;
    }

    // Nasce invisível, como na Soul Gold; ShowFieldMugshot() revela.
    gSprites[sFieldMugshotSpriteId].data[0] = FALSE;
    gSprites[sFieldMugshotSpriteId].invisible = TRUE;
    sFieldMugshotActive = TRUE;
    sFieldMugshotCurrentId = mugshotId;
    sFieldMugshotManual = manual;
    sFieldMugshotMode = manual ? FIELD_MUGSHOT_MANUAL : FIELD_MUGSHOT_AUTO;
    return TRUE;
}

bool8 CreateFieldMugshot(u8 mugshotId, u8 emote)
{
    return CreateFieldMugshotInternal(mugshotId, emote, TRUE);
}

bool8 CreateFieldMugshotRival(void)
{
    if (gSaveBlock2Ptr->playerGender == MALE)
        return CreateFieldMugshot(MUGSHOT_MAY, EMOTE_NORMAL);
    else
        return CreateFieldMugshot(MUGSHOT_BRENDAN, EMOTE_NORMAL);
}

void ShowFieldMugshot(void)
{
    if (!sFieldMugshotActive || sFieldMugshotSpriteId >= MAX_SPRITES)
        return;
    gSprites[sFieldMugshotSpriteId].data[0] = TRUE;
    gSprites[sFieldMugshotSpriteId].invisible = FALSE;
}

void FieldMugshot_ArmSpeaker(u8 objectEventId)
{
    if (objectEventId >= OBJECT_EVENTS_COUNT)
        return;
    sFieldMugshotArmed = TRUE;
    sFieldMugshotArmedObjectEventId = objectEventId;
}

void FieldMugshot_DisarmSpeaker(void)
{
    sFieldMugshotArmed = FALSE;
    sFieldMugshotArmedObjectEventId = OBJECT_EVENTS_COUNT;
}

void TryCreateFieldMugshotFromObjectEventSource(void)
{
    u16 graphicsId;
    u8 mugshotId;

    if (sFieldMugshotMode != FIELD_MUGSHOT_AUTO)
        return;
    if (sFieldMugshotAutoSuppressed)
        return;
    if (sFieldMugshotManual && sFieldMugshotActive)
        return;
    if (!sFieldMugshotArmed)
        return;
    if (sFieldMugshotArmedObjectEventId >= OBJECT_EVENTS_COUNT)
        return;
    if (!gObjectEvents[sFieldMugshotArmedObjectEventId].active)
        return;
    if (gObjectEvents[sFieldMugshotArmedObjectEventId].localId == OBJ_EVENT_ID_PLAYER)
        return;

    graphicsId = gObjectEvents[sFieldMugshotArmedObjectEventId].graphicsId;
    mugshotId = GetFieldMugshotIdByObjectGraphicsId(graphicsId);
    if (mugshotId == MUGSHOT_NONE)
        return;
    if (mugshotId == sFieldMugshotCurrentId && sFieldMugshotActive)
        return;
    if (CreateFieldMugshotInternal(mugshotId, EMOTE_NORMAL, FALSE))
        ShowFieldMugshot();
}

void BeginSuppressingAutoFieldMugshots(void)
{
    sFieldMugshotAutoSuppressed = TRUE;
}

void EndSuppressingAutoFieldMugshots(void)
{
    sFieldMugshotAutoSuppressed = FALSE;
}

void SetFieldMugshotMode(u8 mode)
{
    if (mode <= FIELD_MUGSHOT_NONE)
        sFieldMugshotMode = mode;
}

u8 GetFieldMugshotMode(void)
{
    return sFieldMugshotMode;
}

bool8 ScrFunc_CreateFieldMugshot(struct ScriptContext *ctx)
{
    u16 mugshotId = ScriptReadHalfword(ctx);

    if (CreateFieldMugshot((u8)mugshotId, EMOTE_NORMAL))
        ShowFieldMugshot();
    return FALSE;
}

bool8 ScrFunc_CreateFieldMugshotRival(struct ScriptContext *ctx)
{
    if (CreateFieldMugshotRival())
        ShowFieldMugshot();
    return FALSE;
}

bool8 ScrFunc_RemoveFieldMugshot(struct ScriptContext *ctx)
{
    RemoveFieldMugshot();
    return FALSE;
}

bool8 ScrFunc_BeginSuppressingAutoFieldMugshots(struct ScriptContext *ctx)
{
    BeginSuppressingAutoFieldMugshots();
    return FALSE;
}

bool8 ScrFunc_EndSuppressingAutoFieldMugshots(struct ScriptContext *ctx)
{
    EndSuppressingAutoFieldMugshots();
    return FALSE;
}

bool8 ScrFunc_SetFieldMugshotMode(struct ScriptContext *ctx)
{
    u16 mode = ScriptReadHalfword(ctx);

    SetFieldMugshotMode((u8)mode);
    return FALSE;
}
