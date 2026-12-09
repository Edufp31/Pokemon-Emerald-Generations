#!/usr/bin/env python3
"""
apply_mega_fatia2_v4.py - Fatia 2 (v4) do sistema de Mega Evolucao (Gatilho de Batalha + Acerto de Coords).

Correcao da v4 (bug M6 da Etapa 1 do polimento da 1.8):
- Guarda de dependencia da Fatia 1: antes de aplicar qualquer coisa (inclusive
  em --dry-run), confere os marcadores que a F1 deixa na arvore:
  * include/constants/species.h: "#define SPECIES_BLAZIKEN_MEGA 416"
  * src/pokemon.c: "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)"
  Se algum faltar, sai com erro (exit 1) nomeando o pre-requisito (Fatia 1)
  e SEM escrever nada na arvore. Os marcadores existem na F1 v3 e na F1 v4
  (a v4 so muda o ID da Blazikenite, 378 -> 379, e as ancoras da base 1.6.5)
  e NAO existem no pin pristino nem na base 1.6.5 sem Mega.
- Fora a guarda, identica a v3 (mesmos 9 patches, mesmas ancoras).

Correcoes da v3 (apos revisao do Muzi):
- Ancora de MoveSelectionDisplayMoveNames atualizada para StringCopy(txtPtr, gMoveNames[move]); (pos-item 5).
- Removida redeclaracao de u8 side dentro do if em HandleAction_UseMove.

Correcoes mantidas da v2:
1. Ancora unica em include/battle.h usando battlerPartyOrders + runTries + caughtMonNick na struct BattleStruct.
2. Recarrega o sprite do battler na transformacao em HandleAction_UseMove usando copia local (stack)
   do struct Pokemon com MON_DATA_SPECIES = megaSpecies, chamando BattleLoadPlayerMonSpriteGfx /
   BattleLoadOpponentMonSpriteGfx e StartSpriteAnim (sem tocar gPlayerParty nem o save).
3. Indicador visual na tela de escolha de golpe (MoveSelectionDisplayMoveNames) mostrando "(START:MEGA)"
   quando disponivel e "[MEGA]" quando armada, atualizado ao pressionar START_BUTTON em HandleInputChooseMove.

Suporta --dry-run, fail-high em ancoras ausentes/duplicadas e idempotencia (SKIP se ja aplicado).
"""

import argparse
import os
import sys


# Marcadores da Fatia 1 (v3 ou v4) na arvore-alvo. A F2 depende deles: o codigo
# que ela insere chama GetMegaEvolutionTargetSpecies() e referencia
# SPECIES_BLAZIKEN_MEGA (definida pela F1 como especie 416). Ambos existem
# apos a F1 v3 e apos a F1 v4 (a v4 so muda o ID da Blazikenite, 378 -> 379,
# e as ancoras da base 1.6.5) e NAO existem no pin pristino nem na base 1.6.5
# sem Mega. Sem eles, a F2 aplicaria codigo que so quebra na compilacao.
FATIA1_MARKERS = [
    ("include/constants/species.h", "#define SPECIES_BLAZIKEN_MEGA 416"),
    ("src/pokemon.c", "u16 GetMegaEvolutionTargetSpecies(u16 species, u16 heldItem)"),
]


def check_fatia1_applied():
    """Guarda de dependencia (bug M6): aborta sem escrever nada se a F1 nao foi aplicada."""
    missing = []
    for path, marker in FATIA1_MARKERS:
        if not os.path.exists(path):
            missing.append(f"{path} (arquivo nao encontrado)")
            continue
        with open(path, "r", encoding="utf-8") as f:
            if marker not in f.read():
                missing.append(f"{path} (sem {marker!r})")
    if missing:
        print("[FAIL] Pre-requisito ausente: a Fatia 1 (dados Mega Blaziken) nao foi aplicada nesta arvore.", file=sys.stderr)
        for item in missing:
            print(f"       faltando: {item}", file=sys.stderr)
        print("       Aplique primeiro a Fatia 1 (apply_mega_fatia1_v4.py ou v3) antes da Fatia 2.", file=sys.stderr)
        print("       Nada foi alterado.", file=sys.stderr)
        sys.exit(1)
    print("[OK] Pre-requisito presente: Fatia 1 aplicada (SPECIES_BLAZIKEN_MEGA 416 + GetMegaEvolutionTargetSpecies).")


def patch_file(path, marker, anchor, replacement, dry_run=False, count_expected=1):
    if not os.path.exists(path):
        print(f"[FAIL] Arquivo nao encontrado: {path}", file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if marker in content:
        print(f"[SKIP] {path} (ja aplicado: {marker})")
        return False

    occurrences = content.count(anchor)
    if occurrences != count_expected:
        print(
            f"[FAIL] Ancora em {path} encontrada {occurrences} vez(es), esperado {count_expected}.\n"
            f"Ancora:\n{anchor}",
            file=sys.stderr,
        )
        sys.exit(1)

    new_content = content.replace(anchor, replacement, 1)
    if dry_run:
        print(f"[DRY-RUN] {path}: aplicaria patch ({marker})")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"[OK] {path}: aplicado ({marker})")
    return True


def main():
    parser = argparse.ArgumentParser(description="Aplica Fatia 2 (v3) da Mega Evolucao (Gatilho de Batalha).")
    parser.add_argument("--dry-run", action="store_true", help="Simula as alteracoes sem gravar arquivos.")
    args = parser.parse_args()

    # Guarda de dependencia (bug M6): roda antes de qualquer patch, tambem em --dry-run.
    check_fatia1_applied()

    # 1. Acerto pendente da Fatia 1: coords e footprint
    patch_file(
        "src/data/pokemon_graphics/front_pic_coordinates.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        "    [SPECIES_BLAZIKEN]    = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },",
        "    [SPECIES_BLAZIKEN]    = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },\n    [SPECIES_BLAZIKEN_MEGA] = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },",
        dry_run=args.dry_run,
    )

    patch_file(
        "src/data/pokemon_graphics/back_pic_coordinates.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        "    [SPECIES_BLAZIKEN]    = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },",
        "    [SPECIES_BLAZIKEN]    = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },\n    [SPECIES_BLAZIKEN_MEGA] = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 },",
        dry_run=args.dry_run,
    )

    patch_file(
        "src/data/pokemon_graphics/footprint_table.h",
        "[SPECIES_BLAZIKEN_MEGA]",
        "    [SPECIES_BLAZIKEN] = gMonFootprint_Blaziken,",
        "    [SPECIES_BLAZIKEN] = gMonFootprint_Blaziken,\n    [SPECIES_BLAZIKEN_MEGA] = gMonFootprint_Blaziken,",
        dry_run=args.dry_run,
    )

    # 2. include/battle.h: ancora unica na struct BattleStruct + prototipo de animacao
    battle_struct_anchor = """    u8 battlerPartyOrders[MAX_BATTLERS_COUNT][PARTY_SIZE / 2];
    u8 runTries;
    u8 caughtMonNick[POKEMON_NAME_LENGTH + 1];"""
    battle_struct_mega = battle_struct_anchor + """
    u8 megaUsed[NUM_BATTLE_SIDES];
    u8 megaRequested[MAX_BATTLERS_COUNT];"""

    patch_file(
        "include/battle.h",
        "megaUsed[NUM_BATTLE_SIDES]",
        battle_struct_anchor,
        battle_struct_mega,
        dry_run=args.dry_run,
    )

    patch_file(
        "include/battle.h",
        "TryMegaEvolutionAnimation",
        "#endif // GUARD_BATTLE_H",
        "void TryMegaEvolutionAnimation(u8 battler);\n\n#endif // GUARD_BATTLE_H",
        dry_run=args.dry_run,
    )

    # 3. src/battle_anim_throw.c: TryMegaEvolutionAnimation (baseada em TryShinyAnimation)
    shiny_anchor = """    gBattleSpritesDataPtr->healthBoxesData[battler].finishedShinyMonAnim = TRUE;
}"""
    mega_anim_func = shiny_anchor + """

void TryMegaEvolutionAnimation(u8 battler)
{
    u8 taskCirc, taskDgnl;

    if (IsBattlerSpriteVisible(battler))
    {
        if (GetSpriteTileStartByTag(ANIM_TAG_GOLD_STARS) == 0xFFFF)
        {
            LoadCompressedSpriteSheetUsingHeap(&gBattleAnimPicTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
            LoadCompressedSpritePaletteUsingHeap(&gBattleAnimPaletteTable[ANIM_TAG_GOLD_STARS - ANIM_SPRITES_START]);
        }

        taskCirc = CreateTask(Task_ShinyStars, 10);
        taskDgnl = CreateTask(Task_ShinyStars, 10);
        gTasks[taskCirc].tBattler = battler;
        gTasks[taskDgnl].tBattler = battler;
        gTasks[taskCirc].tStarMove = SHINY_STAR_ENCIRCLE;
        gTasks[taskDgnl].tStarMove = SHINY_STAR_DIAGONAL;
    }
}"""
    patch_file(
        "src/battle_anim_throw.c",
        "void TryMegaEvolutionAnimation",
        shiny_anchor,
        mega_anim_func,
        dry_run=args.dry_run,
    )

    # 4. src/battle_controller_player.c: toggle com START_BUTTON + indicador visual em MoveSelectionDisplayMoveNames
    choose_move_anchor = """    if (JOY_NEW(A_BUTTON) && !sDescriptionSubmenu)"""
    choose_move_mega = """    if (JOY_NEW(START_BUTTON) && !sDescriptionSubmenu)
    {
        u16 megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
        if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))
        {
            gBattleStruct->megaRequested[gActiveBattler] ^= 1;
            MoveSelectionDisplayMoveNames();
            PlaySE(SE_SELECT);
        }
        else
        {
            PlaySE(SE_FAILURE);
        }
    }

    if (JOY_NEW(A_BUTTON) && !sDescriptionSubmenu)"""

    patch_file(
        "src/battle_controller_player.c",
        "megaRequested[gActiveBattler]",
        choose_move_anchor,
        choose_move_mega,
        dry_run=args.dry_run,
    )

    display_moves_anchor = """        StringCopy(txtPtr, gMoveNames[move]);"""
    display_moves_mega = """        StringCopy(txtPtr, gMoveNames[move]);
        if (i == 0)
        {
            u16 megaTarget = GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species, gBattleMons[gActiveBattler].item);
            if (megaTarget != SPECIES_NONE && !(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] & gBitTable[gActiveBattler]))
            {
                if (gBattleStruct->megaRequested[gActiveBattler])
                {
                    static const u8 sText_MegaArmed[] = _(" [MEGA]");
                    StringAppend(txtPtr, sText_MegaArmed);
                }
                else
                {
                    static const u8 sText_MegaHint[] = _(" (START)");
                    StringAppend(txtPtr, sText_MegaHint);
                }
            }
        }"""

    patch_file(
        "src/battle_controller_player.c",
        "sText_MegaArmed",
        display_moves_anchor,
        display_moves_mega,
        dry_run=args.dry_run,
    )

    # 5. src/battle_util.c: transformacao + recarregamento do sprite no inicio de HandleAction_UseMove
    use_move_anchor = """    if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])
    {
        gCurrentActionFuncId = B_ACTION_FINISHED;
        return;
    }"""

    use_move_mega = use_move_anchor + """

    if (gBattleStruct->megaRequested[gBattlerAttacker])
    {
        u16 baseSpecies = gBattleMons[gBattlerAttacker].species;
        u16 megaSpecies = GetMegaEvolutionTargetSpecies(baseSpecies, gBattleMons[gBattlerAttacker].item);
        side = GetBattlerSide(gBattlerAttacker);

        gBattleStruct->megaRequested[gBattlerAttacker] = FALSE;
        if (megaSpecies != SPECIES_NONE && !(gBattleStruct->megaUsed[side] & gBitTable[gBattlerAttacker]))
        {
            struct Pokemon tempMon;

            gBattleStruct->megaUsed[side] |= gBitTable[gBattlerAttacker];
            gBattleMons[gBattlerAttacker].species = megaSpecies;
            gBattleMons[gBattlerAttacker].type1 = gSpeciesInfo[megaSpecies].types[0];
            gBattleMons[gBattlerAttacker].type2 = gSpeciesInfo[megaSpecies].types[1];
            gBattleMons[gBattlerAttacker].ability = gSpeciesInfo[megaSpecies].abilities[0];
            gBattleMons[gBattlerAttacker].attack = (gBattleMons[gBattlerAttacker].attack * gSpeciesInfo[megaSpecies].baseAttack) / gSpeciesInfo[baseSpecies].baseAttack;
            gBattleMons[gBattlerAttacker].defense = (gBattleMons[gBattlerAttacker].defense * gSpeciesInfo[megaSpecies].baseDefense) / gSpeciesInfo[baseSpecies].baseDefense;
            gBattleMons[gBattlerAttacker].speed = (gBattleMons[gBattlerAttacker].speed * gSpeciesInfo[megaSpecies].baseSpeed) / gSpeciesInfo[baseSpecies].baseSpeed;
            gBattleMons[gBattlerAttacker].spAttack = (gBattleMons[gBattlerAttacker].spAttack * gSpeciesInfo[megaSpecies].baseSpAttack) / gSpeciesInfo[baseSpecies].baseSpAttack;
            gBattleMons[gBattlerAttacker].spDefense = (gBattleMons[gBattlerAttacker].spDefense * gSpeciesInfo[megaSpecies].baseSpDefense) / gSpeciesInfo[baseSpecies].baseSpDefense;

            if (side == B_SIDE_PLAYER)
            {
                tempMon = gPlayerParty[gBattlerPartyIndexes[gBattlerAttacker]];
                SetMonData(&tempMon, MON_DATA_SPECIES, &megaSpecies);
                BattleLoadPlayerMonSpriteGfx(&tempMon, gBattlerAttacker);
            }
            else
            {
                tempMon = gEnemyParty[gBattlerPartyIndexes[gBattlerAttacker]];
                SetMonData(&tempMon, MON_DATA_SPECIES, &megaSpecies);
                BattleLoadOpponentMonSpriteGfx(&tempMon, gBattlerAttacker);
            }
            StartSpriteAnim(&gSprites[gBattlerSpriteIds[gBattlerAttacker]], 0);

            TryMegaEvolutionAnimation(gBattlerAttacker);
            PlaySE(SE_SHINY);
        }
    }"""

    patch_file(
        "src/battle_util.c",
        "gBattleStruct->megaRequested[gBattlerAttacker]",
        use_move_anchor,
        use_move_mega,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
