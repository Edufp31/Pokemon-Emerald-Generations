#!/usr/bin/env python3
"""
Aplica a Fatia 2 (Painel de detalhes e grade de icones estilo Sword/Shield)
em src/pokemon_storage_system.c.
Uso:
  python3 apply_pc_swsh_slice2.py --dry-run
  python3 apply_pc_swsh_slice2.py --target src/pokemon_storage_system.c
CORRIGIDO bug5-PC 2026-12-08 (v1.5, "PC totalmente bugado"): o painel
WIN_DISPLAY_INFO movido para a direita (20,2,10x10) colidia com 3 coisas ao
mesmo tempo — o botao CLOSE BOX (BG1 21..29 x 0..3, desenhado depois da janela
no caso 7), a barra da equipe quando aberta (faixa x 20..21) e os icones da
grade nova (cols 4-5, linhas 0-2, escondidos atras da janela opaca, BG1 pri 1
> sprite pri 2) — e o sprite do mon exibido (196,46) ficava sobre o texto do
painel. Geometria da janela e posicoes do sprite/mon exibido e do marking
combo voltaram aos valores vanilla; a grade 6x5, o cursor e os icones de item
foram mantidos (nao quebram nada).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

MARKER = "GEN_SWSH_PC_SLICE_2"

SLICE2_HELPER_BLOCK = """
// [GEN_SWSH_PC_SLICE_2] Geometria da grade 6x5 e painel lateral estilo Sword/Shield
#define SWSH_BOX_GRID_X_BASE   84
#define SWSH_BOX_GRID_Y_BASE   42
#define SWSH_BOX_GRID_X_STEP   22
#define SWSH_BOX_GRID_Y_STEP   23
#define SWSH_DISPLAY_MON_X     40
#define SWSH_DISPLAY_MON_Y     48
#define SWSH_MARKING_COMBO_X   40
#define SWSH_MARKING_COMBO_Y   150
// CORRECAO bug5-PC 2026-12-08: valores vanilla restaurados. Os valores
// anteriores (196,46) / (188,112) punham o sprite de 64x64 do mon exibido
// (prioridade 0) sobre o texto do painel lateral e sobre os icones da grade;
// o marking combo ficava deslocado junto. Com o painel de volta a geometria
// vanilla (abaixo), as posicoes vanilla voltam a ser as certas.

static inline s16 SwSh_GetBoxSlotX(u8 col)
{
    return (s16)(SWSH_BOX_GRID_X_BASE + (col * SWSH_BOX_GRID_X_STEP));
}

static inline s16 SwSh_GetBoxSlotY(u8 row)
{
    return (s16)(SWSH_BOX_GRID_Y_BASE + (row * SWSH_BOX_GRID_Y_STEP));
}

static void ApplySwShSlice2Layout(void)
{
    if (sStorage == NULL)
        return;

    if (sStorage->displayMonSprite != NULL)
    {
        sStorage->displayMonSprite->x = SWSH_DISPLAY_MON_X;
        sStorage->displayMonSprite->y = SWSH_DISPLAY_MON_Y;
    }

    if (sStorage->markingComboSprite != NULL)
    {
        sStorage->markingComboSprite->x = SWSH_MARKING_COMBO_X;
        sStorage->markingComboSprite->y = SWSH_MARKING_COMBO_Y;
    }
}
// [/GEN_SWSH_PC_SLICE_2]
"""
REPLACEMENTS: list[tuple[str, str]] = [
    (
        # CORRECAO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado PC-2):
        # a versao original ancorava o corpo INTEIRO de
        # ApplySwShBoxVisualTheme (incluindo o load do acento em BG_PLTT_ID(1)).
        # A fatia 1 corrigida removeu esse load, entao a ancora original nao
        # casa mais (bloco 1: 0 ocorrencias). A ancora curta abaixo (fim da
        # funcao + marcador de fim da fatia 1) e identica nas duas versoes
        # da fatia 1, entao esta fatia 2 funciona com a fatia 1 original
        # e com a corrigida.
        """}
// [/GEN_SWSH_PC_SLICE_1]""",
        """}
// [/GEN_SWSH_PC_SLICE_1]
"""
        + SLICE2_HELPER_BLOCK.strip("\n"),
    ),
    (
        """static const struct WindowTemplate sWindowTemplates[] =
{
    // The panel below the currently displayed Pokémon
    [WIN_DISPLAY_INFO] = {
        .bg = 1,
        .tilemapLeft = 0,
        .tilemapTop = 11,
        .width = 9,
        .height = 7,
        .paletteNum = 3,
        .baseBlock = 0xC0,
    },""",
        """static const struct WindowTemplate sWindowTemplates[] =
{
    // CORRECAO bug5-PC 2026-12-08: geometria vanilla restaurada. O painel
    // lateral direito (tilemapLeft 20, tilemapTop 2, 10x10) colidia com o
    // botao CLOSE BOX (BG1 cols 21..29, linhas 0..3 — desenhado no caso 7,
    // depois da janela no caso 2, e reescrito a cada UpdateCloseBoxButton),
    // com a barra da equipe quando aberta (cols 20..21, linhas 2..11) e
    // escondia os icones da grade nova (cols 4-5, linhas 0-2) atras da
    // janela opaca em BG1 (prioridade 1 > prioridade 2 dos icones). A
    // posicao vanilla (abaixo do mon exibido, canto inferior esquerdo) e a
    // unica livre de conflitos: nao toca nos icones (x >= 84) nem no botao.
    // O painel fica 9x7 de novo, baseBlock 0xC0 inalterado.
    [WIN_DISPLAY_INFO] = {
        .bg = 1,
        .tilemapLeft = 0,
        .tilemapTop = 11,
        .width = 9,
        .height = 7,
        .paletteNum = 3,
        .baseBlock = 0xC0,
    },""",
    ),
    (
        """    ApplySwShBoxVisualTheme();
    CreateDisplayMonSprite();
    CreateMarkingComboSprite();
    CreateWaveformSprites();
    RefreshDisplayMonData();""",
        """    ApplySwShBoxVisualTheme();
    CreateDisplayMonSprite();
    CreateMarkingComboSprite();
    CreateWaveformSprites();
    ApplySwShSlice2Layout();
    RefreshDisplayMonData();""",
    ),
    (
        """    sStorage->markingComboSprite = CreateMonMarkingComboSprite(GFXTAG_MARKING_COMBO, PALTAG_MARKING_COMBO, NULL);
    sStorage->markingComboSprite->oam.priority = 1;
    sStorage->markingComboSprite->subpriority = 1;
    sStorage->markingComboSprite->x = 40;
    sStorage->markingComboSprite->y = 150;""",
        """    sStorage->markingComboSprite = CreateMonMarkingComboSprite(GFXTAG_MARKING_COMBO, PALTAG_MARKING_COMBO, NULL);
    sStorage->markingComboSprite->oam.priority = 1;
    sStorage->markingComboSprite->subpriority = 1;
    sStorage->markingComboSprite->x = SWSH_MARKING_COMBO_X;
    sStorage->markingComboSprite->y = SWSH_MARKING_COMBO_Y;""",
    ),
    (
        """        spriteId = CreateSprite(&template, 40, 48, 0);""",
        """        spriteId = CreateSprite(&template, SWSH_DISPLAY_MON_X, SWSH_DISPLAY_MON_Y, 0);""",
    ),
    (
        """static void SetPartySlotTilemap(u8 partyId, bool8 hasMon)
{
    u16 i, j, index;
    const u16 *data;

    if (hasMon)
        data = sPartySlotFilled_Tilemap;
    else
        data = sPartySlotEmpty_Tilemap;

    index = 3 * (3 * (partyId - 1) + 1);
    index *= 4;
    index += 7;
    for (i = 0; i < 3; i++)
    {
        for (j = 0; j < 4; j++)
            sStorage->partyMenuTilemapBuffer[index + j] = data[j];

        data += 4;
        index += 12;
    }
}""",
        """static void SetPartySlotTilemap(u8 partyId, bool8 hasMon)
{
    u16 i, j, index;
    const u16 *data;

    // [GEN_SWSH_PC_SLICE_2] Ajuste de cards na barra da equipe estilo Sword/Shield
    if (hasMon)
        data = sPartySlotFilled_Tilemap;
    else
        data = sPartySlotEmpty_Tilemap;

    index = (3 * (3 * (partyId - 1) + 1) * 4) + 7;
    for (i = 0; i < 3; i++)
    {
        for (j = 0; j < 4; j++)
            sStorage->partyMenuTilemapBuffer[index + j] = (u16)(data[j] | (1u << 12));

        data += 4;
        index += 12;
    }
}""",
    ),
    (
        """            if (species != SPECIES_NONE)
            {
                personality = GetBoxMonDataAt(boxId, boxPosition, MON_DATA_PERSONALITY);
                sStorage->boxMonsSprites[count] = CreateMonIconSprite(species, personality, 8 * (3 * j) + 100, 8 * (3 * i) + 44, 2, 19 - j);
            }""",
        """            if (species != SPECIES_NONE)
            {
                personality = GetBoxMonDataAt(boxId, boxPosition, MON_DATA_PERSONALITY);
                sStorage->boxMonsSprites[count] = CreateMonIconSprite(species, personality, SwSh_GetBoxSlotX((u8)j), SwSh_GetBoxSlotY((u8)i), 2, 19 - j);
            }""",
    ),
    (
        """    if (species != SPECIES_NONE)
    {
        s16 x = 8 * (3 * (boxPosition % IN_BOX_COLUMNS)) + 100;
        s16 y = 8 * (3 * (boxPosition / IN_BOX_COLUMNS)) + 44;
        u32 personality = GetCurrentBoxMonData(boxPosition, MON_DATA_PERSONALITY);""",
        """    if (species != SPECIES_NONE)
    {
        s16 x = SwSh_GetBoxSlotX((u8)(boxPosition % IN_BOX_COLUMNS));
        s16 y = SwSh_GetBoxSlotY((u8)(boxPosition / IN_BOX_COLUMNS));
        u32 personality = GetCurrentBoxMonData(boxPosition, MON_DATA_PERSONALITY);""",
    ),
    (
        """    s32 i;
    u16 y = 44;
    s16 xDest = 8 * (3 * column) + 100;
    u16 x = xDest - ((distance + 1) * speed);""",
        """    s32 i;
    u16 y = (u16)SwSh_GetBoxSlotY(0);
    s16 xDest = SwSh_GetBoxSlotX(column);
    u16 x = (u16)(xDest - ((distance + 1) * speed));""",
    ),
    (
        """                    sStorage->boxMonsSprites[boxPosition]->callback = SpriteCB_BoxMonIconScrollIn;
                    iconsCreated++;
                }
            }
            boxPosition += IN_BOX_COLUMNS;
            y += 24;
        }
    }
    else
    {
        // Separate case for Move Items mode is used
        // to create the icons with the proper blend
        for (i = 0; i < IN_BOX_ROWS; i++)
        {
            if (sStorage->boxSpecies[boxPosition] != SPECIES_NONE)
            {
                sStorage->boxMonsSprites[boxPosition] = CreateMonIconSprite(sStorage->boxSpecies[boxPosition],
                                                                                        sStorage->boxPersonalities[boxPosition],
                                                                                        x, y, 2, subpriority);
                if (sStorage->boxMonsSprites[boxPosition] != NULL)
                {
                    sStorage->boxMonsSprites[boxPosition]->sDistance = distance;
                    sStorage->boxMonsSprites[boxPosition]->sSpeed = speed;
                    sStorage->boxMonsSprites[boxPosition]->sScrollInDestX = xDest;
                    sStorage->boxMonsSprites[boxPosition]->callback = SpriteCB_BoxMonIconScrollIn;
                    if (GetBoxMonDataAt(sStorage->incomingBoxId, boxPosition, MON_DATA_HELD_ITEM) == ITEM_NONE)
                        sStorage->boxMonsSprites[boxPosition]->oam.objMode = ST_OAM_OBJ_BLEND;
                    iconsCreated++;
                }
            }
            boxPosition += IN_BOX_COLUMNS;
            y += 24;""",
        """                    sStorage->boxMonsSprites[boxPosition]->callback = SpriteCB_BoxMonIconScrollIn;
                    iconsCreated++;
                }
            }
            boxPosition += IN_BOX_COLUMNS;
            y += (u16)SWSH_BOX_GRID_Y_STEP;
        }
    }
    else
    {
        // Separate case for Move Items mode is used
        // to create the icons with the proper blend
        for (i = 0; i < IN_BOX_ROWS; i++)
        {
            if (sStorage->boxSpecies[boxPosition] != SPECIES_NONE)
            {
                sStorage->boxMonsSprites[boxPosition] = CreateMonIconSprite(sStorage->boxSpecies[boxPosition],
                                                                                        sStorage->boxPersonalities[boxPosition],
                                                                                        x, y, 2, subpriority);
                if (sStorage->boxMonsSprites[boxPosition] != NULL)
                {
                    sStorage->boxMonsSprites[boxPosition]->sDistance = distance;
                    sStorage->boxMonsSprites[boxPosition]->sSpeed = speed;
                    sStorage->boxMonsSprites[boxPosition]->sScrollInDestX = xDest;
                    sStorage->boxMonsSprites[boxPosition]->callback = SpriteCB_BoxMonIconScrollIn;
                    if (GetBoxMonDataAt(sStorage->incomingBoxId, boxPosition, MON_DATA_HELD_ITEM) == ITEM_NONE)
                        sStorage->boxMonsSprites[boxPosition]->oam.objMode = ST_OAM_OBJ_BLEND;
                    iconsCreated++;
                }
            }
            boxPosition += IN_BOX_COLUMNS;
            y += (u16)SWSH_BOX_GRID_Y_STEP;""",
    ),
    (
        """    case CURSOR_AREA_IN_BOX:
        *x = (cursorPosition % IN_BOX_COLUMNS) * 24 + 100;
        *y = (cursorPosition / IN_BOX_COLUMNS) * 24 +  32;
        break;""",
        """    case CURSOR_AREA_IN_BOX:
        *x = (u16)SwSh_GetBoxSlotX((u8)(cursorPosition % IN_BOX_COLUMNS));
        *y = (u16)(SwSh_GetBoxSlotY((u8)(cursorPosition / IN_BOX_COLUMNS)) - 12);
        break;""",
    ),
    (
        """static const struct WindowTemplate sWindowTemplate_MultiMove =
{
    .bg = 0,
    .tilemapLeft = 10,
    .tilemapTop = 3,
    .width = 20,
    .height = 18,
    .paletteNum = 9,
    .baseBlock = 0xA,
};""",
        """static const struct WindowTemplate sWindowTemplate_MultiMove =
{
    .bg = 0,
    .tilemapLeft = 10,
    .tilemapTop = 2,
    .width = 20,
    .height = 18,
    .paletteNum = 9,
    .baseBlock = 0xA,
};""",
    ),
    (
        """    case CURSOR_AREA_IN_BOX:
        x = cursorPos % IN_BOX_COLUMNS;
        y = cursorPos / IN_BOX_COLUMNS;
        sStorage->itemIcons[id].sprite->x = (24 * x) + 112;
        sStorage->itemIcons[id].sprite->y = (24 * y) + 56;
        sStorage->itemIcons[id].sprite->oam.priority = 2;
        break;""",
        """    case CURSOR_AREA_IN_BOX:
        x = (u8)(cursorPos % IN_BOX_COLUMNS);
        y = (u8)(cursorPos / IN_BOX_COLUMNS);
        sStorage->itemIcons[id].sprite->x = (s16)(SwSh_GetBoxSlotX(x) + 10);
        sStorage->itemIcons[id].sprite->y = (s16)(SwSh_GetBoxSlotY(y) + 10);
        sStorage->itemIcons[id].sprite->oam.priority = 2;
        break;""",
    ),
]


def apply_patch(file_path: Path, dry_run: bool) -> int:
    if not file_path.exists():
        print(f"[ERRO] Arquivo nao encontrado: {file_path}", file=sys.stderr)
        return 1

    content = file_path.read_text(encoding="utf-8")

    if MARKER in content:
        print(f"[OK] {file_path} ja possui {MARKER}. Nenhuma alteracao aplicada.")
        return 0

    updated = content
    for idx, (old_snippet, new_snippet) in enumerate(REPLACEMENTS, start=1):
        occurrences = updated.count(old_snippet)
        if occurrences != 1:
            print(
                f"[ERRO] Bloco {idx} esperado exatamente 1 vez, encontrado {occurrences} em {file_path}.",
                file=sys.stderr,
            )
            return 1
        updated = updated.replace(old_snippet, new_snippet, 1)

    if dry_run:
        print(f"[DRY-RUN] {len(REPLACEMENTS)} blocos seriam aplicados em: {file_path}")
        print("  + Adicionados helpers SwSh_GetBoxSlotX/Y e ApplySwShSlice2Layout()")
        print("  + Reposicionados WIN_DISPLAY_INFO, displayMonSprite e markingComboSprite")
        print("  + Ajustada grade 6x5 (IN_BOX_COLUMNS x IN_BOX_ROWS), cursor, itens e partyMenuTilemapBuffer")
        return 0

    file_path.write_text(updated, encoding="utf-8")
    print(f"[SUCESSO] Fatia 2 aplicada em: {file_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 2 do PC estilo Sword/Shield (Pokemon Emerald: Generations)"
    )
    parser.add_argument(
        "--target",
        default="src/pokemon_storage_system.c",
        help="Caminho para pokemon_storage_system.c (padrao: src/pokemon_storage_system.c)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida ancoras e exibe o plano sem alterar o arquivo no disco",
    )
    args = parser.parse_args()
    return apply_patch(Path(args.target), args.dry_run)


if __name__ == "__main__":
    sys.exit(main())