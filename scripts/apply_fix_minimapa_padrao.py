#!/usr/bin/env python3
"""Fix do teste do Eduardo na 2.0.1 (2026-12-13 21:32-21:38).

1. Dicas de objetivo (minimapa) DESLIGADAS como padrao em jogo novo.
   Investigacao do toggle: o gate em si esta correto --
   Task_TutorialMinimap consulta TutorialHintsEnabled() a cada frame
   e destroi os sprites com dicas desligadas; Options_SaveFromTask
   grava a escolha no cache (sExtraOptions) e no SaveBlock2 packed.
   O que fazia o minimapa "voltar" era o padrao forcado: todo jogo
   novo comecava com dicas LIGADAS (Options_InitDefaultsIfNeeded +
   forca em Options_LoadToTask na tela de escolha), mesmo com a
   opcao desligada no save anterior. Eduardo pediu desativado como
   padrao: default OFF e sem forca na escolha. Save existente com
   escolha gravada (optionsExtraMagic) mantem o que escolheu; a
   opcao continua editavel em OPCOES (ligar traz o minimapa de volta).

2. Grade do menu Start: pitch 40 px nao cabia icone 32 + rotulo
   (~11 px): o icone da linha seguinte (trofeu das Conquistas,
   linha 2) cobria o fim do rotulo da linha acima (SALVAR).
   Novo pitch 42 px, icone no topo da celula e rotulo logo abaixo:
   icone 0..32, rotulo 31..42, proximo icone comeca em 42 -- sem
   sobreposicao. Linha 2: rotulo em 115..126, dentro da janela
   de 128 px.

3. PC do Adm: grant nao injeta mais OLD_UNOWN_B..Z (icones "?") e
   o save Adm existente e limpo ao abrir o menu Start.
4. Party Soul Gold: barra/Lv/HP 1 px abaixo, "/" do HP coincidente,
   painel do item segurado dentro da caixa, Cancelar sem a bola
   32x32 sobre o texto.
5. Freeze no warp de porta (lab do Birch, seguidor + minimapa,
   jogo acelerado): esperas da porta com teto de frames e checagem
   pela animacao (nao pelo id reutilizavel da tarefa), held
   movement concluido nao reexecuta, teto no laco de estados.
6. Resumo: rotulos graficos em pt-BR (tiles.png + icones de
   concurso), ATQ.ES/DEF.ES/VELOC. sem sobrepor numeros, descricao
   do golpe visivel e rejuntada, memo em 3 linhas.
   Estrela shiny na Dex: comportamento esperado, sem mudanca
   (ver RELATORIO.md).

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria
antes de escrever, marcador EDU_MINIMAPA_PADRAO_OFF_V1, 2a execucao
SKIPPED, estado parcial = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_MINIMAPA_PADRAO_OFF_V1"

EDITS = [
    # 1a. Padrao sem save gravado: dicas desligadas.
    ("src/option_menu.c",
     "    sExtraOptions.values[OPT_ID_TUTORIAL_HINTS]   = OPT_BOOL_ON;\n",
     "    // EDU_MINIMAPA_PADRAO_OFF_V1 (Eduardo, 2026-12-13): dicas\n"
     "    // desligadas como padrao; ligar em OPCOES traz o minimapa.\n"
     "    sExtraOptions.values[OPT_ID_TUTORIAL_HINTS]   = OPT_BOOL_OFF;\n"),
    # 1b. Tela de escolha do jogo novo nao forca mais dicas ligadas
    # (Compartilhar EXP continua forcado ligado, decisao anterior).
    ("src/option_menu.c",
     "    // EDU_TUTORIAL_HINTS_18 (Eduardo, 2026-12-11): o mesmo vale para\n"
     "    // Dicas de objetivo: um novo jogo sempre comeca com as dicas\n"
     "    // ligadas, e a opcao continua editavel depois.\n"
     "    if (sNewGameChoiceActive)\n"
     "    {\n"
     "        sExtraOptions.values[OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
     "        gTasks[taskId].data[tOptBase + OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
     "        sExtraOptions.values[OPT_ID_TUTORIAL_HINTS] = OPT_BOOL_ON;\n"
     "        gTasks[taskId].data[tOptBase + OPT_ID_TUTORIAL_HINTS] = OPT_BOOL_ON;\n"
     "    }\n",
     "    // EDU_MINIMAPA_PADRAO_OFF_V1 (Eduardo, 2026-12-13): Dicas de\n"
     "    // objetivo NAO sao mais forcadas ligadas no jogo novo -- o\n"
     "    // padrao e desligado e a tela de escolha mostra o valor\n"
     "    // gravado/padrao, editavel como sempre.\n"
     "    if (sNewGameChoiceActive)\n"
     "    {\n"
     "        sExtraOptions.values[OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
     "        gTasks[taskId].data[tOptBase + OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
     "    }\n"),
    # 2a. Grade Start: icone no topo da celula, pitch 42.
    ("src/start_menu.c",
     "        x = (s16)(winX + 3 + (i % 4) * 38 + 16);\n"
     "        y = (s16)(winY + 4 + (i / 4) * 40 + 16);\n",
     "        x = (s16)(winX + 3 + (i % 4) * 38 + 16);\n"
     "        // EDU_MINIMAPA_PADRAO_OFF_V1: pitch 42 (era 40) -- icone\n"
     "        // 32 px + rotulo nao cabiam em 40 e o icone da linha\n"
     "        // seguinte cobria o rotulo da linha acima (trofeu sobre\n"
     "        // SALVAR, foto do Eduardo 2026-12-13).\n"
     "        y = (s16)(winY + (i / 4) * 42 + 16);\n"),
    # 2b. Rotulo logo abaixo do icone, mesmo pitch.
    ("src/start_menu.c",
     "        s16 y = 37 + row * 40;\n",
     "        s16 y = 31 + row * 42; // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 3a. PC do Adm: nao injetar OLD_UNOWN_B..Z (252-276), especies
    # invalidas herdadas da Gen II cujo icone e o "?" (pokemon_icon.c).
    # Eram 25 placeholders na Caixa 9 (foto do Eduardo 2026-12-13).
    # Agora sao os 386 reais, empacotados em sequencia.
    ("src/new_game.c",
     "    // PC: every base species 1-411, level 100, all IVs 31, OT \"Adm\"\n"
     "    // (CreateBoxMon copies gSaveBlock2Ptr->playerName as the OT name\n"
     "    // and the player's trainer ID with OT_ID_PLAYER_ID; the level-up\n"
     "    // moveset to level 100 is automatic via GiveBoxMonInitialMoveset).\n"
     "    // 411 mons in 420 slots.\n"
     "    for (species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++)\n"
     "        CreateBoxMonAt((species - 1) / IN_BOX_COUNT, (species - 1) % IN_BOX_COUNT, species, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);\n",
     "    // PC: the 386 real species, level 100, all IVs 31, OT \"Adm\"\n"
     "    // (CreateBoxMon copies gSaveBlock2Ptr->playerName as the OT name\n"
     "    // and the player's trainer ID with OT_ID_PLAYER_ID; the level-up\n"
     "    // moveset to level 100 is automatic via GiveBoxMonInitialMoveset).\n"
     "    // EDU_MINIMAPA_PADRAO_OFF_V1: pula SPECIES_OLD_UNOWN_B..Z\n"
     "    // (252-276), especies invalidas cujo icone e o \"?\" -- eram os\n"
     "    // placeholders da Caixa 9 do Adm. 386 mons em 420 slots.\n"
     "    {\n"
     "        u16 slot = 0;\n"
     "        for (species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++)\n"
     "        {\n"
     "            if (species >= SPECIES_OLD_UNOWN_B && species <= SPECIES_OLD_UNOWN_Z)\n"
     "                continue;\n"
     "            CreateBoxMonAt(slot / IN_BOX_COUNT, slot % IN_BOX_COUNT, species, 100, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);\n"
     "            slot++;\n"
     "        }\n"
     "    }\n"),
    # 3b. Reparo do save Adm existente: limpa os OLD_UNOWN ja gravados
    # ao abrir o menu Start (mesmo auto-reparo da Dex). So mexe nos
    # placeholders invalidos; nenhum Pokemon real some ou duplica.
    ("src/start_menu.c",
     "#include \"pokenav.h\"\n",
     "#include \"pokenav.h\"\n"
     "#include \"pokemon_storage_system.h\" // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    ("src/start_menu.c",
     "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
     "    {\n"
     "        FlagSet(FLAG_SYS_POKEMON_GET);\n",
     "    if (FlagGet(FLAG_ADM_PROFILE_TEST))\n"
     "    {\n"
     "        // EDU_MINIMAPA_PADRAO_OFF_V1: limpa os placeholders\n"
     "        // OLD_UNOWN_B..Z que o grant antigo do Adm gravou no PC\n"
     "        // (icones \"?\" na Caixa 9). So especies invalidas; nenhum\n"
     "        // Pokemon real e tocado.\n"
     "        u8 box, pos;\n"
     "        for (box = 0; box < TOTAL_BOXES_COUNT; box++)\n"
     "        {\n"
     "            for (pos = 0; pos < IN_BOX_COUNT; pos++)\n"
     "            {\n"
     "                u16 species = GetBoxMonData(&gPokemonStoragePtr->boxes[box][pos], MON_DATA_SPECIES);\n"
     "                if (species >= SPECIES_OLD_UNOWN_B && species <= SPECIES_OLD_UNOWN_Z)\n"
     "                    ZeroBoxMonAt(box, pos);\n"
     "            }\n"
     "        }\n"
     "        FlagSet(FLAG_SYS_POKEMON_GET);\n"),
    # 4a. Party Soul Gold: barra/Lv/HP 1 px abaixo (nome nao e mais
    # coberto pela trilha) e Max HP em x=97 para a barra "/" do HP
    # atual e a do maximo coincidirem (como no vanilla: 38+15=53;
    # aqui 82+15=97 -- em 100 eram duas barras emboladas).
    ("src/party_menu.c",
     "        52, 11, 28, 8,  // Level\n"
     "        114, 0,  8, 8,  // Gender\n"
     "        82, 11, 24, 8,  // Current HP\n"
     "        100, 11, 24, 8, // Max HP\n"
     "        52, 11, 64, 0,  // HP Bar (x, y, maxWidth)\n",
     "        52, 12, 28, 8,  // Level (EDU_MINIMAPA_PADRAO_OFF_V1)\n"
     "        114, 0,  8, 8,  // Gender\n"
     "        82, 12, 24, 8,  // Current HP\n"
     "        97, 12, 24, 8,  // Max HP: \"/\" coincide com a do atual\n"
     "        52, 12, 64, 0,  // HP Bar (x, y, maxWidth)\n"),
    # 4b. Trilha da barra acompanha: topo em y=11 (base do nome em
    # y=10 fica livre), fundo 12..14 atras do preenchimento.
    ("src/party_menu.c",
     "        // Trilha da barra alinhada ao apelido (52,11,64)\n"
     "        SoulGold_FillRectClipped(windowId, divColor,    50, 10, 68, 5, cx, cy, cw, ch);\n"
     "        SoulGold_FillRectClipped(windowId, bottomColor, 51, 11, 66, 3, cx, cy, cw, ch);\n",
     "        // Trilha da barra alinhada ao apelido (52,12,64)\n"
     "        // EDU_MINIMAPA_PADRAO_OFF_V1: era y=10 e cobria a base\n"
     "        // das letras do nome (foto do Eduardo 2026-12-13).\n"
     "        SoulGold_FillRectClipped(windowId, divColor,    50, 11, 68, 4, cx, cy, cw, ch);\n"
     "        SoulGold_FillRectClipped(windowId, bottomColor, 51, 12, 66, 3, cx, cy, cw, ch);\n"),
    # 4c. Painel: caixa do item segurado mais alta e textos dentro
    # dela (rotulo e valor se sobrepunham/cortavam).
    ("src/party_menu.c",
     "    // Item segurado\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 4, 116, 88, 24);\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 9, 5, 117, 86, 11);\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 5, 128, 86, 11);\n"
     "    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 117, 0, 0, sSoulGoldTextLight, TEXT_SKIP_DRAW, sSoulGoldTextHeldItem);\n",
     "    // Item segurado (EDU_MINIMAPA_PADRAO_OFF_V1: caixa 114..139\n"
     "    // e textos em 115/127 -- antes rotulo e valor vazavam das\n"
     "    // faixas e se sobrepunham, foto do Eduardo 2026-12-13)\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 4, 114, 88, 26);\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 9, 5, 115, 86, 12);\n"
     "    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 5, 127, 86, 12);\n"
     "    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 115, 0, 0, sSoulGoldTextLight, TEXT_SKIP_DRAW, sSoulGoldTextHeldItem);\n"),
    ("src/party_menu.c",
     "    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 129, 0, 0, sSoulGoldTextDark, TEXT_SKIP_DRAW, text);\n",
     "    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 127, 0, 0, sSoulGoldTextDark, TEXT_SKIP_DRAW, text); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 4d. Botao Cancelar (single): pokebola pequena a esquerda e
    # texto deslocado para a direita -- a bola 32x32 cobria o texto.
    ("src/party_menu.c",
     "                sPartyMenuInternal->spriteIdCancelPokeball = CreatePokeballButtonSprite(198, 152);\n",
     "                // EDU_MINIMAPA_PADRAO_OFF_V1: bola pequena, igual\n"
     "                // ao chooseHalf; a 32x32 cobria \"Cancelar\".\n"
     "                sPartyMenuInternal->spriteIdCancelPokeball = CreateSmallPokeballButtonSprite(192, 152);\n"),
    ("src/party_menu.c",
     "            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset, 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextConfirm : gMenuText_Confirm);\n",
     "            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset + (gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? 11 : 0), 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextConfirm : gMenuText_Confirm); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    ("src/party_menu.c",
     "            AddTextPrinterParameterized3(cancelWindowId, FONT_SMALL, mainOffset + offset, 1, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextCancel : gText_Cancel);\n",
     "            AddTextPrinterParameterized3(cancelWindowId, FONT_SMALL, mainOffset + offset + (gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? (chooseHalf ? 11 : 8) : 0), 1, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextCancel : gText_Cancel); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 5a. Freeze warp de porta (Eduardo 2026-12-13, lab do Birch,
    # Moltres seguidor, minimapa ativo, jogo acelerado): as esperas
    # da porta nao podem travar para sempre. O id da tarefa da
    # animacao pode ser reutilizado por outra tarefa longa depois
    # que a animacao acaba (isActive continua TRUE e o warp nunca
    # avanca); usar FieldIsDoorAnimationRunning() + teto de frames
    # em cada estado. Vale em qualquer velocidade (conta frames).
    ("src/field_screen_effect.c",
     "        task->data[1] = FieldAnimateDoorOpen(*x, *y - 1);\n"
     "        task->tState = 1;\n"
     "        break;\n"
     "    case 1:\n"
     "        if (task->data[1] < 0 || gTasks[task->data[1]].isActive != TRUE)\n",
     "        task->data[1] = FieldAnimateDoorOpen(*x, *y - 1);\n"
     "        task->data[4] = 0; // EDU_MINIMAPA_PADRAO_OFF_V1: teto da espera\n"
     "        task->tState = 1;\n"
     "        break;\n"
     "    case 1:\n"
     "        if (task->data[1] < 0 || !FieldIsDoorAnimationRunning() || ++task->data[4] > 180)\n"),
    ("src/field_screen_effect.c",
     "            ObjectEventSetHeldMovement(&gObjectEvents[objEventId], MOVEMENT_ACTION_WALK_NORMAL_UP);\n"
     "            task->tState = 2;\n"
     "        }\n"
     "        break;\n"
     "    case 2:\n"
     "        if (IsPlayerStandingStill())\n",
     "            ObjectEventSetHeldMovement(&gObjectEvents[objEventId], MOVEMENT_ACTION_WALK_NORMAL_UP);\n"
     "            task->data[4] = 0; // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "            task->tState = 2;\n"
     "        }\n"
     "        break;\n"
     "    case 2:\n"
     "        if (IsPlayerStandingStill() || ++task->data[4] > 180)\n"),
    ("src/field_screen_effect.c",
     "            SetPlayerVisibility(FALSE);\n"
     "            task->tState = 3;\n"
     "        }\n"
     "        break;\n"
     "    case 3:\n"
     "        if (task->data[1] < 0 || gTasks[task->data[1]].isActive != TRUE)\n"
     "        {\n"
     "            task->tState = 4;\n",
     "            SetPlayerVisibility(FALSE);\n"
     "            task->data[4] = 0; // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "            task->tState = 3;\n"
     "        }\n"
     "        break;\n"
     "    case 3:\n"
     "        if (task->data[1] < 0 || !FieldIsDoorAnimationRunning() || ++task->data[4] > 180)\n"
     "        {\n"
     "            task->tState = 4;\n"),
    # 5b. Mesmo risco na saida pela porta (Task_ExitDoor).
    ("src/field_screen_effect.c",
     "            task->data[1] = FieldAnimateDoorClose(*x, *y);\n"
     "            objEventId = GetObjectEventIdByLocalIdAndMap(OBJ_EVENT_ID_PLAYER, 0, 0);\n"
     "            ObjectEventClearHeldMovementIfFinished(&gObjectEvents[objEventId]);\n"
     "            task->tState = 3;\n"
     "        }\n"
     "        break;\n"
     "    case 3:\n"
     "        if (task->data[1] < 0 || gTasks[task->data[1]].isActive != TRUE)\n",
     "            task->data[1] = FieldAnimateDoorClose(*x, *y);\n"
     "            objEventId = GetObjectEventIdByLocalIdAndMap(OBJ_EVENT_ID_PLAYER, 0, 0);\n"
     "            ObjectEventClearHeldMovementIfFinished(&gObjectEvents[objEventId]);\n"
     "            task->data[4] = 0; // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "            task->tState = 3;\n"
     "        }\n"
     "        break;\n"
     "    case 3:\n"
     "        if (task->data[1] < 0 || !FieldIsDoorAnimationRunning() || ++task->data[4] > 180)\n"),
    # 5c. Held movement concluido nao reexecuta o passo final todo
    # frame (ENTER_POKEBALL do seguidor na porta recarregava
    # grafica/paleta sem parar ate o warp completar).
    ("src/event_object_movement.c",
     "static void ObjectEventExecHeldMovementAction(struct ObjectEvent *objectEvent, struct Sprite *sprite)\n"
     "{\n"
     "    if (gMovementActionFuncs[objectEvent->movementActionId][sprite->sActionFuncId](objectEvent, sprite))\n"
     "        objectEvent->heldMovementFinished = TRUE;\n"
     "}\n",
     "static void ObjectEventExecHeldMovementAction(struct ObjectEvent *objectEvent, struct Sprite *sprite)\n"
     "{\n"
     "    // EDU_MINIMAPA_PADRAO_OFF_V1: ja concluido, nao reexecutar o\n"
     "    // passo final todo frame (o ENTER_POKEBALL do seguidor na\n"
     "    // porta recarregava grafica/paleta ate o warp completar).\n"
     "    if (objectEvent->heldMovementFinished)\n"
     "        return;\n"
     "    if (gMovementActionFuncs[objectEvent->movementActionId][sprite->sActionFuncId](objectEvent, sprite))\n"
     "        objectEvent->heldMovementFinished = TRUE;\n"
     "}\n"),
    # 5d. Teto no laco de estados de movimento: callback retornando
    # TRUE para sempre = freeze duro sem entrada. Estados legitimos
    # resolvem em poucos passos por frame.
    ("src/event_object_movement.c",
     "    if (ObjectEventIsHeldMovementActive(objectEvent))\n"
     "        ObjectEventExecHeldMovementAction(objectEvent, sprite);\n"
     "    else if (!objectEvent->frozen)\n"
     "        while (callback(objectEvent, sprite));\n",
     "    if (ObjectEventIsHeldMovementActive(objectEvent))\n"
     "        ObjectEventExecHeldMovementAction(objectEvent, sprite);\n"
     "    else if (!objectEvent->frozen)\n"
     "    {\n"
     "        // EDU_MINIMAPA_PADRAO_OFF_V1: teto de seguranca -- um\n"
     "        // estado de movimento retornando TRUE para sempre\n"
     "        // congelaria o jogo sem saida; os legitimos resolvem\n"
     "        // em poucos passos por frame.\n"
     "        u8 steps = 0;\n"
     "        while (steps++ < 8 && callback(objectEvent, sprite))\n"
     "            ;\n"
     "    }\n"),
    ("src/pokemon_summary_screen.c",
     "static const u8 sMovesPPLayout[] = _(\"{PP}{DYNAMIC 0}/{DYNAMIC 1}\");\n",
     "static const u8 sMovesPPLayout[] = _(\"{PP}{DYNAMIC 0}/{DYNAMIC 1}\");\n"
     "static const u8 sTextSpAtkShort[] = _(\"ATQ.ES\"); // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "static const u8 sTextSpDefShort[] = _(\"DEF.ES\"); // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "static const u8 sTextSpeedShort[] = _(\"VELOC.\"); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 6a. Resumo: rotulos da coluna direita cabendo na janela
    # (ATQ. ESP./DEF. ESP./VELOCIDADE vazavam sobre os numeros).
    # Literais locais: os gText_* globais sao reusados fora daqui.
    ("src/pokemon_summary_screen.c",
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, gText_SpAtk4, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, gText_SpAtk4, statsXPos, 1, 0, 1);\n"
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, gText_SpDef4, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, gText_SpDef4, statsXPos, 17, 0, 1);\n"
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, gText_Speed2, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, gText_Speed2, statsXPos, 33, 0, 1);\n",
     "    // EDU_MINIMAPA_PADRAO_OFF_V1: rotulos curtos locais -- os\n"
     "    // globais (45/60 px) vazavam da janela de 40 px sobre os\n"
     "    // numeros (foto do Eduardo 2026-12-13). 33 px, centrados.\n"
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, sTextSpAtkShort, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, sTextSpAtkShort, statsXPos, 1, 0, 1);\n"
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, sTextSpDefShort, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, sTextSpDefShort, statsXPos, 17, 0, 1);\n"
     "    statsXPos = 2 + GetStringCenterAlignXOffset(FONT_NORMAL, sTextSpeedShort, 36);\n"
     "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_STATS_RIGHT, sTextSpeedShort, statsXPos, 33, 0, 1);\n"),
    # 6b. Descricao do golpe: helper que rejunta as 4 linhas curtas
    # em linhas largas na fonte pequena (caixa de 32 px de altura).
    ("src/pokemon_summary_screen.c",
     "static void PrintContestMoveDescription(u8 moveSlot)\n"
     "{\n",
     "// EDU_MINIMAPA_PADRAO_OFF_V1: descricao rejuntada -- as 4 linhas\n"
     "// curtas em FONT_NORMAL nao cabiam na caixa (32 px) e a caixa\n"
     "// ficava vazia fora do modo de selecao. Fonte pequena, linhas\n"
     "// largas com quebra por palavra.\n"
     "static void PrintMoveDescriptionText(u8 windowId, const u8 *text)\n"
     "{\n"
     "    u8 buf[160];\n"
     "    u16 i, lineStart = 0, lastSpace = 0xFFFF;\n"
     "\n"
     "    StringCopy(buf, text);\n"
     "    for (i = 0; buf[i] != EOS; i++)\n"
     "    {\n"
     "        if (buf[i] == CHAR_NEWLINE)\n"
     "            buf[i] = CHAR_SPACE;\n"
     "    }\n"
     "    for (i = 0; buf[i] != EOS; i++)\n"
     "    {\n"
     "        if (buf[i] == CHAR_SPACE)\n"
     "        {\n"
     "            buf[i] = EOS;\n"
     "            if (GetStringWidth(FONT_SMALL_NARROW, buf + lineStart, 0) > 148\n"
     "                && lastSpace != 0xFFFF && lastSpace > lineStart)\n"
     "            {\n"
     "                buf[lastSpace] = CHAR_NEWLINE;\n"
     "                lineStart = lastSpace + 1;\n"
     "            }\n"
     "            buf[i] = CHAR_SPACE;\n"
     "            lastSpace = i;\n"
     "        }\n"
     "    }\n"
     "    AddTextPrinterParameterized4(windowId, FONT_SMALL_NARROW, 6, 1, 0, 0, sTextColors[0], 0, buf);\n"
     "}\n"
     "\n"
     "static void PrintContestMoveDescription(u8 moveSlot)\n"
     "{\n"),
    ("src/pokemon_summary_screen.c",
     "        u8 windowId = AddWindowFromTemplateList(sPageMovesTemplate, PSS_DATA_WINDOW_MOVE_DESCRIPTION);\n"
     "        PrintTextOnWindow(windowId, gContestEffectDescriptionPointers[gContestMoves[move].effect], 6, 1, 0, 0);\n",
     "        u8 windowId = AddWindowFromTemplateList(sPageMovesTemplate, PSS_DATA_WINDOW_MOVE_DESCRIPTION);\n"
     "        PrintMoveDescriptionText(windowId, gContestEffectDescriptionPointers[gContestMoves[move].effect]); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    ("src/pokemon_summary_screen.c",
     "            PrintMovePowerAndAccuracy(move);\n"
     "            PrintTextOnWindow(windowId, gMoveDescriptionPointers[move - 1], 6, 1, 0, 0);\n"
     "        }\n"
     "        else\n"
     "        {\n"
     "            PrintTextOnWindow(windowId, gContestEffectDescriptionPointers[gContestMoves[move].effect], 6, 1, 0, 0);\n",
     "            PrintMovePowerAndAccuracy(move);\n"
     "            PrintMoveDescriptionText(windowId, gMoveDescriptionPointers[move - 1]); // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "        }\n"
     "        else\n"
     "        {\n"
     "            PrintMoveDescriptionText(windowId, gContestEffectDescriptionPointers[gContestMoves[move].effect]); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 6c. Descricao visivel ao entrar na aba (modo normal tambem),
    # nao so depois de apertar A.
    ("src/pokemon_summary_screen.c",
     "    if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "    {\n"
     "        PrintNewMoveDetailsOrCancelText();\n"
     "        if (sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE)\n"
     "                PrintMoveDetails(sMonSummaryScreen->newMove);\n"
     "        }\n"
     "        else\n"
     "        {\n"
     "            PrintMoveDetails(sMonSummaryScreen->summary.moves[sMonSummaryScreen->firstMoveIndex]);\n"
     "        }\n"
     "    }\n"
     "}\n",
     "    if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "    {\n"
     "        PrintNewMoveDetailsOrCancelText();\n"
     "        if (sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE)\n"
     "                PrintMoveDetails(sMonSummaryScreen->newMove);\n"
     "        }\n"
     "        else\n"
     "        {\n"
     "            PrintMoveDetails(sMonSummaryScreen->summary.moves[sMonSummaryScreen->firstMoveIndex]);\n"
     "        }\n"
     "    }\n"
     "    else // EDU_MINIMAPA_PADRAO_OFF_V1: caixa nao fica vazia\n"
     "    {\n"
     "        PrintMoveDetails(sMonSummaryScreen->summary.moves[0]);\n"
     "    }\n"
     "}\n"),
    ("src/pokemon_summary_screen.c",
     "    if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "    {\n"
     "        PrintNewMoveDetailsOrCancelText();\n"
     "        PrintContestMoveDescription(sMonSummaryScreen->firstMoveIndex);\n"
     "    }\n"
     "}\n",
     "    if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "    {\n"
     "        PrintNewMoveDetailsOrCancelText();\n"
     "        PrintContestMoveDescription(sMonSummaryScreen->firstMoveIndex);\n"
     "    }\n"
     "    else // EDU_MINIMAPA_PADRAO_OFF_V1: caixa nao fica vazia\n"
     "    {\n"
     "        PrintContestMoveDescription(0);\n"
     "    }\n"
     "}\n"),
    ("src/pokemon_summary_screen.c",
     "    case 6:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES)\n"
     "                data[1] = sMonSummaryScreen->newMove;\n"
     "            else\n"
     "                data[1] = sMonSummaryScreen->summary.moves[sMonSummaryScreen->firstMoveIndex];\n"
     "        }\n"
     "        break;\n"
     "    case 7:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE || sMonSummaryScreen->firstMoveIndex != MAX_MON_MOVES)\n"
     "                PrintMoveDetails(data[1]);\n"
     "        }\n"
     "        break;\n",
     "    case 6:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES)\n"
     "                data[1] = sMonSummaryScreen->newMove;\n"
     "            else\n"
     "                data[1] = sMonSummaryScreen->summary.moves[sMonSummaryScreen->firstMoveIndex];\n"
     "        }\n"
     "        else // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "        {\n"
     "            data[1] = sMonSummaryScreen->summary.moves[0];\n"
     "        }\n"
     "        break;\n"
     "    case 7:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE || sMonSummaryScreen->firstMoveIndex != MAX_MON_MOVES)\n"
     "                PrintMoveDetails(data[1]);\n"
     "        }\n"
     "        else // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "        {\n"
     "            PrintMoveDetails(data[1]);\n"
     "        }\n"
     "        break;\n"),
    ("src/pokemon_summary_screen.c",
     "    case 6:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE || sMonSummaryScreen->firstMoveIndex != MAX_MON_MOVES)\n"
     "                PrintContestMoveDescription(sMonSummaryScreen->firstMoveIndex);\n"
     "        }\n"
     "        break;\n",
     "    case 6:\n"
     "        if (sMonSummaryScreen->mode == SUMMARY_MODE_SELECT_MOVE)\n"
     "        {\n"
     "            if (sMonSummaryScreen->newMove != MOVE_NONE || sMonSummaryScreen->firstMoveIndex != MAX_MON_MOVES)\n"
     "                PrintContestMoveDescription(sMonSummaryScreen->firstMoveIndex);\n"
     "        }\n"
     "        else // EDU_MINIMAPA_PADRAO_OFF_V1\n"
     "        {\n"
     "            PrintContestMoveDescription(0);\n"
     "        }\n"
     "        break;\n"),
    ("src/pokemon_summary_screen.c",
     "    ClearWindowTilemap(PSS_LABEL_WINDOW_PROMPT_SWITCH);\n"
     "    PutWindowTilemap(PSS_LABEL_WINDOW_PROMPT_INFO);\n"
     "    PrintMoveDetails(0);\n",
     "    ClearWindowTilemap(PSS_LABEL_WINDOW_PROMPT_SWITCH);\n"
     "    PutWindowTilemap(PSS_LABEL_WINDOW_PROMPT_INFO);\n"
     "    PrintMoveDetails(sMonSummaryScreen->summary.moves[0]); // EDU_MINIMAPA_PADRAO_OFF_V1\n"),
    # 6d. Memo do treinador: templates rejuntados em 3 linhas
    # (janela de 3; eram 5 e cortava nivel/local).
    ("src/strings.c",
     "const u8 gText_XNatureMetAtYZ[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"visto no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureMetAtYZ[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"visto no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n"),
    ("src/strings.c",
     "const u8 gText_XNatureHatchedAtYZ[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"nascido no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureHatchedAtYZ[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"nascido no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n"),
    ("src/strings.c",
     "const u8 gText_XNatureFatefulEncounter[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"obtido num encontro fatidico\\n\"\n"
     "    \"no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureFatefulEncounter[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"obtido num encontro fatidico\\n\"\n"
     "    \"no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n"),
    ("src/strings.c",
     "const u8 gText_XNatureProbablyMetAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"provavelmente visto no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureProbablyMetAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"provavelmente visto no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1},\\n\"\n"
     "    \"{DYNAMIC 0}{DYNAMIC 4}{DYNAMIC 1}.\");\n"),
    ("src/strings.c",
     "const u8 gText_XNatureMetSomewhereAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"visto em algum lugar no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureMetSomewhereAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"visto em algum lugar\\n\"\n"
     "    \"no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n"),
    ("src/strings.c",
     "const u8 gText_XNatureHatchedSomewhereAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5}\\n\"\n"
     "    \"natureza,\\n\"\n"
     "    \"nascido em algum lugar no\\n\"\n"
     "    \"{LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n",
     "const u8 gText_XNatureHatchedSomewhereAt[] = _(\n"
     "    \"{DYNAMIC 0}{DYNAMIC 2}{DYNAMIC 1}{DYNAMIC 5} natureza,\\n\"\n"
     "    \"nascido em algum lugar\\n\"\n"
     "    \"no {LV_2}{DYNAMIC 0}{DYNAMIC 3}{DYNAMIC 1}.\");\n"),
]


# --- 6e. Rotulos graficos do Resumo (tiles.png) e icones de concurso.
# PROFILE/ABILITY/etc. nao sao strings: estao desenhados em
# graphics/summary_screen/tiles.png, por isso a retraducao nunca os
# alcancou. Redesenha nos mesmos slots/paletas com os glifos da
# fonte pequena do jogo (latin_small.png), branco + sombra como o
# original. Idempotente: limpar e carimbar o mesmo texto de novo
# produz o mesmo arquivo.
SUMMARY_LABELS = [
    # (tile inicial, largura em tiles, texto pt-BR)
    (128, 9, "PERFIL"),
    (144, 9, "HABILIDADE"),
    (153, 7, "FITAS"),
    (169, 7, "ATRIB."),
    (176, 7, "ESTADO"),
    (192, 9, "GOLPES"),
    (202, 6, "EFEITO"),
    (208, 10, "DESCRIÇÃO"),
    (224, 9, "MEMO TREINADOR"),
]
CONTEST_ICONS = [
    ("contest_cool", "ESTILO"),
    ("contest_beauty", "BELEZA"),
    ("contest_cute", "FOFURA"),
    ("contest_smart", "INTEL."),
    ("contest_tough", "FIRMEZA"),
]


def _charmap(repo):
    codes = {}
    for line in (repo / "charmap.txt").read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("'") and "=" in line:
            try:
                codes[line.split("'")[1]] = int(line.rsplit("=", 1)[1].strip(), 16)
            except ValueError:
                pass
    return codes


def _stamp(img, font, codes, x, y, text, white, shadow, advance):
    cx = x
    for ch in text:
        if ch == " ":
            cx += advance - 2
            continue
        code = codes[ch]
        gx, gy = (code % 16) * 16, (code // 16) * 16
        for dy in range(16):
            for dx in range(16):
                if font.getpixel((gx + dx, gy + dy)) < 128:
                    # glifo pequeno: tinta nas linhas 3..11; ancora em y
                    px, py = cx + dx, y + dy - 3
                    if 0 <= px < img.width and 0 <= py < img.height:
                        if px + 1 < img.width and py + 1 < img.height:
                            img.putpixel((px + 1, py + 1), shadow)
                        img.putpixel((px, py), white)
        cx += advance
    return cx - x


def apply_summary_graphics(repo, check_only):
    from collections import Counter
    from PIL import Image

    codes = _charmap(repo)
    font = Image.open(repo / "graphics/fonts/latin_small.png").convert("L")

    tiles_path = repo / "graphics/summary_screen/tiles.png"
    tiles = Image.open(tiles_path)
    assert tiles.mode == "P", "tiles.png nao indexado"
    for tile, slot, text in SUMMARY_LABELS:
        x, y = (tile % 16) * 8, (tile // 16) * 8
        w = slot * 8
        rect = [tiles.getpixel((x + dx, y + dy)) for dy in range(8) for dx in range(w)]
        bg = Counter(i for i in rect if i not in (2, 6)).most_common(1)[0][0]
        for dy in range(8):
            for dx in range(w):
                if tiles.getpixel((x + dx, y + dy)) in (2, 6):
                    tiles.putpixel((x + dx, y + dy), bg)
        _stamp(tiles, font, codes, x + 1, y, text, 2, 6, 5)
    if not check_only:
        tiles.save(tiles_path)

    for name, text in CONTEST_ICONS:
        path = repo / f"graphics/types/{name}.png"
        icon = Image.open(path)
        assert icon.mode == "P", f"{name}.png nao indexado"
        interior = [icon.getpixel((dx, dy)) for dy in range(1, 11) for dx in range(1, 31)]
        bg = Counter(interior).most_common(1)[0][0]
        shadow = Counter(i for i in interior if i not in (bg, 3)).most_common(1)[0][0]
        for dy in range(1, 11):
            for dx in range(1, 31):
                icon.putpixel((dx, dy), bg)
        width = sum(4 for _ in text)
        _stamp(icon, font, codes, max(1, (32 - width) // 2), 1, text, 3, shadow, 4)
        if not check_only:
            icon.save(path)
    return len(SUMMARY_LABELS) + len(CONTEST_ICONS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending = []
    done = 0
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

    if not pending:
        n = apply_summary_graphics(repo, args.check or args.dry_run)
        print(f"SKIP: fix minimapa padrao ja aplicado ({done} bloco(s), {n} rotulos graficos conferidos)")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        n = apply_summary_graphics(repo, True)
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending} + {n} rotulos graficos")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    n = apply_summary_graphics(repo, False)
    print(f"OK: {len(EDITS)} blocos aplicados em {pending} + {n} rotulos graficos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
