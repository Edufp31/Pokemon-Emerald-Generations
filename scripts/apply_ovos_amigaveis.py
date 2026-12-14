#!/usr/bin/env python3
"""Ovos amigaveis (Eduardo aprovou em 2026-12-13 21:59 BRT).

1. CORPO CHAMA (ABILITY_FLAME_BODY=49) / ESCUDO MAGMA
   (ABILITY_MAGMA_ARMOR=40) aceleram o chocar: JA EXISTIA na base
   (comportamento oficial desde o Emerald) em
   src/egg_hatch.c:GetEggCyclesToSubtract(), chamado por
   TryProduceOrHatchEgg() (src/daycare.c) a cada ciclo de 256
   passos: com um portador nao-ovo no grupo, cada ovo perde 2
   ciclos em vez de 1 (metade dos passos). Nao empilha (retorna 2
   no primeiro portador). Desmaiado CONTA (sem checagem de HP,
   igual ao oficial/vanilla -- decisao registrada nas notas).
   O que faltava era o jogador SABER: as descricoes das
   habilidades agora dizem que aceleram/chocam ovos, e a funcao
   ganha comentario com o marcador desta adicao.

2. INDICADOR DE OVO NO DAY CARE: icone de ovo flutuando sobre o
   velho do Day Care (Rota 117, localId 3) enquanto
   FLAG_PENDING_DAYCARE_EGG estiver ligada -- sem precisar falar
   com ele para descobrir. Tarefa de campo nova
   (src/daycare_egg_indicator.c) no padrao provado da tarefa do
   minimapa (tutorial_minimap.c): criada em SetUpFieldTasks(),
   so cria sprite com tiles contiguos E slot de paleta livres
   (nunca desespawna selvagem), some em script/menu/batalha,
   destroi e libera tiles/paleta fora da Rota 117 ou sem ovo
   esperando. Arte: graphics/battle_anims/sprites/fresh_egg.png
   (16x16, ovo do proprio jogo) embutida como bytes gerados
   deste PNG na aplicacao -- nenhuma arte nova. Posicao igual a
   do balao de emote/icone de treinador (trainer_see.c:
   x do NPC, y do NPC - 16, x2/y2 copiados, coordOffset ligado),
   com balanco vertical suave de +-2 px. Sem mudanca de save:
   a flag ja existe e ja e ligada/desligada pelo fluxo vanilla
   (TriggerPendingDaycareEgg liga; receber/recusar desliga).

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria
antes de escrever, marcador EDU_OVOS_AMIGAVEIS_V1, 2a execucao
SKIPPED, estado parcial = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_OVOS_AMIGAVEIS_V1"

EDITS = [
    # 1a. Descricao do ESCUDO MAGMA passa a contar o efeito nos ovos.
    ("src/data/text/abilities.h",
     'static const u8 sMagmaArmorDescription[] = _("Não congela, resiste água.");\n',
     '// EDU_OVOS_AMIGAVEIS_V1: descricao conta que acelera os ovos.\n'
     'static const u8 sMagmaArmorDescription[] = _("Não congela e acelera ovos.");\n'),
    # 1b. Descricao do CORPO CHAMA idem.
    ("src/data/text/abilities.h",
     'static const u8 sFlameBodyDescription[] = _("Queima o oponente em contato.");\n',
     '// EDU_OVOS_AMIGAVEIS_V1: descricao conta que choca ovos.\n'
     'static const u8 sFlameBodyDescription[] = _("Queima em contato, choca ovos.");\n'),
    # 1c. Comentario registrando a regra na funcao que ja acelerava.
    ("src/egg_hatch.c",
     "u8 GetEggCyclesToSubtract(void)\n"
     "{\n",
     "// EDU_OVOS_AMIGAVEIS_V1 (Eduardo, 2026-12-13): CORPO CHAMA /\n"
     "// ESCUDO MAGMA no grupo fazem cada ovo perder 2 ciclos por\n"
     "// ciclo de passos (metade dos passos para chocar, padrao\n"
     "// oficial). Nao empilha com dois portadores; portador\n"
     "// desmaiado conta (igual ao vanilla); ovo nao conta.\n"
     "u8 GetEggCyclesToSubtract(void)\n"
     "{\n"),
    # 2a. Include da tarefa do indicador em field_tasks.c.
    ("src/field_tasks.c",
     '#include "tutorial_minimap.h" // EDU_MINIMAPA_TUTORIAL_181\n',
     '#include "tutorial_minimap.h" // EDU_MINIMAPA_TUTORIAL_181\n'
     '#include "daycare_egg_indicator.h" // EDU_OVOS_AMIGAVEIS_V1\n'),
    # 2b. Criacao da tarefa junto das demais tarefas de campo.
    ("src/field_tasks.c",
     "    // EDU_MINIMAPA_TUTORIAL_181: minimapa do tutorial (padrao do jogo, destino piscando).\n"
     "    if (!FuncIsActiveTask(Task_TutorialMinimap))\n"
     "        CreateTask(Task_TutorialMinimap, 80);\n",
     "    // EDU_MINIMAPA_TUTORIAL_181: minimapa do tutorial (padrao do jogo, destino piscando).\n"
     "    if (!FuncIsActiveTask(Task_TutorialMinimap))\n"
     "        CreateTask(Task_TutorialMinimap, 80);\n"
     "\n"
     "    // EDU_OVOS_AMIGAVEIS_V1: ovo sobre o velho do Day Care\n"
     "    // (Rota 117) quando ha ovo esperando.\n"
     "    if (!FuncIsActiveTask(Task_DaycareEggIndicator))\n"
     "        CreateTask(Task_DaycareEggIndicator, 80);\n"),
]

HEADER = """// daycare_egg_indicator.h - Indicador de ovo do Day Care.
// EDU_OVOS_AMIGAVEIS_V1 (Eduardo, 2026-12-13)
#ifndef GUARD_DAYCARE_EGG_INDICATOR_H
#define GUARD_DAYCARE_EGG_INDICATOR_H

#include "global.h"

// Tarefa de campo (criada em SetUpFieldTasks, field_tasks.c) que
// mostra um icone de ovo flutuando sobre o velho do Day Care na
// Rota 117 enquanto FLAG_PENDING_DAYCARE_EGG estiver ligada, para
// o jogador ver que ha ovo esperando sem falar com ele. Some em
// script/menu/batalha e libera tiles/paleta fora da Rota 117 ou
// sem ovo esperando. Sem mudanca de save (a flag ja existia).
// Ver apply_ovos_amigaveis.py.
void Task_DaycareEggIndicator(u8 taskId);

#endif // GUARD_DAYCARE_EGG_INDICATOR_H
"""

C_TEMPLATE = """// daycare_egg_indicator.c - Indicador de ovo do Day Care.
// EDU_OVOS_AMIGAVEIS_V1 (Eduardo, 2026-12-13)
//
// Icone de ovo (16x16, arte do proprio jogo:
// graphics/battle_anims/sprites/fresh_egg.png, bytes gerados
// desse PNG na aplicacao) flutuando sobre o velho do Day Care
// (Rota 117, localId 3) enquanto FLAG_PENDING_DAYCARE_EGG
// estiver ligada. A flag ja era ligada por
// TriggerPendingDaycareEgg() e desligada ao receber/recusar o
// ovo; o vanilla so mudava o velho de lugar (47,4 -> 47,6), um
// sinal facil de nao perceber. Agora o ovo aparece/some com o
// estado, inclusive se ficar pronto com o jogador na rota.
//
// Padrao da tarefa do minimapa (tutorial_minimap.c): so cria o
// sprite com tiles contiguos E um slot de paleta LIVRES (nunca
// desespawna selvagem visivel para abrir vaga); sem folga, tenta
// de novo a cada 30 frames. Some fora do overworld, em script ou
// com controles travados; destroi e libera tiles/paleta fora da
// Rota 117 ou sem ovo esperando. Posicao igual a do icone de
// treinador/emote (trainer_see.c SpriteCB_TrainerIcons): x do
// NPC, y do NPC - 16, x2/y2 copiados, coordOffset ligado, com
// balanco vertical suave de ate 2 px. Custo: 1 sprite + 4 tiles
// OBJ + 1 slot de paleta, so enquanto o ovo espera na Rota 117.
#include "global.h"
#include "daycare_egg_indicator.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "main.h"
#include "overworld.h"
#include "script.h"
#include "sprite.h"
#include "task.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/rgb.h"

#define TAG_DAYCARE_EGG 0x9020
#define TAG_DAYCARE_EGG_PAL 0x9021
#define DAYCARE_MAN_LOCAL_ID 3 // LOCALID_DAYCARE_MAN (Route117)

#define tSpriteId data[0]
#define tInit     data[1]
#define tFrames   data[2]
#define tCreated  data[3]

// Tiles 0..3: ovo 16x16 (fresh_egg.png, 2x2 tiles).
static const u8 sDaycareEggGfx[4 * TILE_SIZE_4BPP] =
{
__GFX_BYTES__
};

static const u16 sDaycareEggPal[16] =
{
__PAL_ENTRIES__
};

static const struct OamData sDaycareEggOam =
{
    .shape = SPRITE_SHAPE(16x16),
    .size = SPRITE_SIZE(16x16),
    .priority = 1 // igual ao icone de treinador/emote
};

static void DaycareEggIndicator_Destroy(u8 taskId)
{
    if (!gTasks[taskId].tCreated)
        return;
    DestroySprite(&gSprites[gTasks[taskId].tSpriteId]);
    FreeSpriteTilesByTag(TAG_DAYCARE_EGG);
    FreeSpritePaletteByTag(TAG_DAYCARE_EGG_PAL);
    gTasks[taskId].tSpriteId = MAX_SPRITES;
    gTasks[taskId].tCreated = FALSE;
}

static bool8 DaycareEggIndicator_TryCreate(u8 taskId)
{
    struct SpriteSheet sheet;
    struct SpritePalette palette;
    struct SpriteTemplate template;
    u8 spriteId;

    if (!CanAllocSpriteTiles(4))
        return FALSE;
    if (IndexOfSpritePaletteTag(TAG_NONE) == 0xFF)
        return FALSE;

    sheet.data = sDaycareEggGfx;
    sheet.size = sizeof(sDaycareEggGfx);
    sheet.tag = TAG_DAYCARE_EGG;
    LoadSpriteSheet(&sheet);

    palette.data = sDaycareEggPal;
    palette.tag = TAG_DAYCARE_EGG_PAL;
    if (LoadSpritePalette(&palette) == 0xFF)
    {
        FreeSpriteTilesByTag(TAG_DAYCARE_EGG);
        return FALSE;
    }

    template.tileTag = TAG_DAYCARE_EGG;
    template.paletteTag = TAG_DAYCARE_EGG_PAL;
    template.oam = &sDaycareEggOam;
    template.anims = gDummySpriteAnimTable;
    template.images = NULL;
    template.affineAnims = gDummySpriteAffineAnimTable;
    template.callback = SpriteCallbackDummy;

    spriteId = CreateSprite(&template, 0, 0, 0x53);
    if (spriteId == MAX_SPRITES)
    {
        FreeSpriteTilesByTag(TAG_DAYCARE_EGG);
        FreeSpritePaletteByTag(TAG_DAYCARE_EGG_PAL);
        return FALSE;
    }
    gSprites[spriteId].coordOffsetEnabled = TRUE;
    gSprites[spriteId].invisible = TRUE; // posicao vem no mesmo frame
    gTasks[taskId].tSpriteId = spriteId;
    gTasks[taskId].tCreated = TRUE;
    return TRUE;
}

void Task_DaycareEggIndicator(u8 taskId)
{
    u8 objEventId;
    struct Sprite *npcSprite;
    struct Sprite *eggSprite;
    static const s8 sBob[4] = {0, -1, -2, -1};

    // A tarefa nasce zerada a cada troca de mapa (ResetTasks em
    // ResumeMap, que tambem reseta sprites e paletas).
    if (gTasks[taskId].tInit == 0)
    {
        gTasks[taskId].tSpriteId = MAX_SPRITES;
        gTasks[taskId].tFrames = 0;
        gTasks[taskId].tCreated = FALSE;
        gTasks[taskId].tInit = 1;
    }
    if (gTasks[taskId].tFrames < 0x3FFF)
        gTasks[taskId].tFrames++;

    // So na Rota 117 e com ovo esperando; fora disso, nada preso.
    if (((gSaveBlock1Ptr->location.mapGroup << 8)
         | gSaveBlock1Ptr->location.mapNum) != MAP_ROUTE117
        || !FlagGet(FLAG_PENDING_DAYCARE_EGG))
    {
        DaycareEggIndicator_Destroy(taskId);
        return;
    }

    // Fora do overworld, em script (dialogo com o velho) ou com
    // controles travados (Start, Bag): some, sem destruir.
    if (gMain.callback2 != CB2_Overworld || ScriptContext_IsEnabled()
        || ArePlayerFieldControlsLocked())
    {
        if (gTasks[taskId].tCreated)
            gSprites[gTasks[taskId].tSpriteId].invisible = TRUE;
        return;
    }

    if (!gTasks[taskId].tCreated)
    {
        if ((gTasks[taskId].tFrames % 30) != 0)
            return;
        if (!DaycareEggIndicator_TryCreate(taskId))
            return;
    }

    eggSprite = &gSprites[gTasks[taskId].tSpriteId];

    // TryGet... devolve TRUE quando NAO encontra (nome invertido
    // do vanilla). Sem o velho spawnado/visivel, sem icone.
    if (TryGetObjectEventIdByLocalIdAndMap(DAYCARE_MAN_LOCAL_ID,
            MAP_NUM(ROUTE117), MAP_GROUP(ROUTE117), &objEventId)
        || gObjectEvents[objEventId].invisible
        || gObjectEvents[objEventId].offScreen)
    {
        eggSprite->invisible = TRUE;
        return;
    }

    npcSprite = &gSprites[gObjectEvents[objEventId].spriteId];
    eggSprite->invisible = npcSprite->invisible;
    eggSprite->x = npcSprite->x;
    eggSprite->y = npcSprite->y - 16
        + sBob[(gTasks[taskId].tFrames >> 4) & 3];
    eggSprite->x2 = npcSprite->x2;
    eggSprite->y2 = npcSprite->y2;
}
"""


def build_c_file(repo):
    """Gera o .c com os bytes do fresh_egg.png do proprio repo."""
    from PIL import Image

    path = repo / "graphics/battle_anims/sprites/fresh_egg.png"
    im = Image.open(path)
    assert im.size == (16, 16) and im.mode == "P", \
        f"fresh_egg.png inesperado: {im.size} {im.mode}"
    pal = im.getpalette()
    assert pal, "fresh_egg.png sem paleta"

    # Tiles 4bpp 2x2 (ordem do sprite 16x16), nibble baixo = pixel par.
    data = bytearray()
    for ty in range(2):
        for tx in range(2):
            for y in range(8):
                for x in range(0, 8, 2):
                    lo = im.getpixel((tx * 8 + x, ty * 8 + y)) & 0xF
                    hi = im.getpixel((tx * 8 + x + 1, ty * 8 + y)) & 0xF
                    data.append(lo | (hi << 4))
    assert len(data) == 4 * 32
    lines = []
    for i in range(0, len(data), 16):
        lines.append("    " + ", ".join(f"0x{b:02X}" for b in data[i:i + 16]) + ",")
    gfx = "\n".join(lines)

    entries = []
    for i in range(16):
        r, g, b = pal[i * 3:i * 3 + 3]
        entries.append(f"    RGB({r >> 3}, {g >> 3}, {b >> 3}), // {i}")
    return C_TEMPLATE.replace("__GFX_BYTES__", gfx) \
                     .replace("__PAL_ENTRIES__", "\n".join(entries))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    files = {
        "include/daycare_egg_indicator.h": HEADER,
        "src/daycare_egg_indicator.c": build_c_file(repo),
    }

    texts = {}
    pending = []
    done = 0
    total = len(EDITS) + len(files)
    for rel, old, new in EDITS:
        if rel not in texts:
            texts[rel] = (repo / rel).read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            assert text.count(new) == 1, f"bloco novo duplicado em {rel}"
            done += 1
        elif old in text:
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    new_files = []
    for rel, content in files.items():
        path = repo / rel
        if path.exists():
            if path.read_text(encoding="utf-8") == content:
                done += 1
            else:
                print(f"ERRO: {rel} existe com conteudo diferente",
                      file=sys.stderr)
                return 1
        else:
            new_files.append(rel)

    if not pending and not new_files:
        print(f"SKIP: ovos amigaveis ja aplicado ({done} bloco(s)/arquivo(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{total} ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos em {pending} + "
              f"{len(new_files)} arquivos novos {new_files}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    for rel in new_files:
        (repo / rel).write_text(files[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending} + "
          f"{len(new_files)} arquivos novos {new_files}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
