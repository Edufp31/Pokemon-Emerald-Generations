#!/usr/bin/env python3
"""Adicoes QoL aprovadas pelo Eduardo em 2026-12-13 21:59 BRT
("todos eu aceito"), preparadas sobre a pos-2.0.2. Nada sobe sem
o ok dele.

1. REPELENTE INTELIGENTE: ja existia na cadeia
   (ENHANCED_REPEL_PROMPT_V1, src/wild_encounter.c): ao acabar,
   prompt Sim/Nao oferecendo o MESMO tipo se houver na mochila
   (VAR_REPEL_LAST_USED), senao o proximo disponivel; recusar/B
   segue o jogo. So dispara por passo no overworld
   (TryStartStepBasedScript, depois de warp/coord event), nunca
   em batalha/cutscene. Este pacote so melhora o prompt para
   NOMEAR o item oferecido ("Usar outro SUPER REPELENTE?"),
   importante quando o fallback e outro tipo.

2. SEGUIDOR INTERAGE: falar com o seguidor (botao A virado para
   ele -- L/R ja sao velocidade do overworld / auto-run e bike,
   nao conflitar) ja disparava reacao/emote (EventScript_Follower
   + ScrFunc_getfolloweraction). Novo: 10% de chance de ele achar
   um item comum (bola, pocoes, curas de status, repelente), com
   cooldown de 1000 passos (var reaproveitada, save compativel).
   Sem tarefa nova nem espera: tudo dentro do script de conversa
   existente, nada perto do warp de porta do freeze da 2.0.1.

3. REVANCHE DE TREINADORES COMUNS (estilo VS Seeker, sem item
   novo): falar de novo com treinador comum ja vencido (batalha
   simples) oferece revanche apos cooldown global de 500 passos.
   Time escalado: nivel original +3, com piso perto do teto de
   level por insignias (cap-12) e teto cap-2 -- treino util sem
   passar do cap nem quebrar a dificuldade fixa. Fora: lideres,
   Elite, campeao, rivais, equipes Aqua/Magma (historia),
   entrevistadores e quem ja tem revanche do Match Call.
   Duplas ficam de fora (dois oponentes/textos), reportado.

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria
antes de escrever, marcador EDU_ADICOES_QOL_V1, 2a execucao
SKIPPED, estado parcial = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_ADICOES_QOL_V1"

EDITS = [
    # Vars reaproveitadas (marcadas "Unused Var", sem nenhum uso):
    # cooldowns por passos, save compativel (0 = nunca).
    ("include/constants/vars.h",
     "#define VAR_DEWFORD_TOWN_STATE                           0x4052 // Unused Var\n",
     "#define VAR_FOLLOWER_ITEM_COOLDOWN                       0x4052 // EDU_ADICOES_QOL_V1: was unused VAR_DEWFORD_TOWN_STATE\n"),
    ("include/constants/vars.h",
     "#define VAR_PACIFIDLOG_TOWN_STATE                        0x4056 // Unused Var\n",
     "#define VAR_VSSEEKER_COOLDOWN                            0x4056 // EDU_ADICOES_QOL_V1: was unused VAR_PACIFIDLOG_TOWN_STATE\n"),
    ("include/constants/vars.h",
     "#define VAR_FORTREE_CITY_STATE                           0x405B // Unused Var\n",
     "#define VAR_VSSEEKER_LAST_TRAINER                        0x405B // EDU_ADICOES_QOL_V1: was unused VAR_FORTREE_CITY_STATE\n"),

    # 1. Prompt do repelente nomeando o item oferecido.
    ("src/wild_encounter.c",
     'static const u8 sText_RepelWoreOffAskAnother[] = _("O efeito do REPELENTE acabou.\\nDeseja usar outro?");\n',
     'static const u8 sText_RepelWoreOffAskAnother[] = _("O efeito do repelente acabou.\\nUsar outro {STR_VAR_2}?"); // EDU_ADICOES_QOL_V1\n'),
    ("src/wild_encounter.c",
     "                gTextFlags.canABSpeedUpPrint = TRUE;\n"
     "                AddTextPrinterParameterized2(0, FONT_NORMAL, sText_RepelWoreOffAskAnother, GetPlayerTextSpeedDelay(), NULL, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY);\n",
     "                gTextFlags.canABSpeedUpPrint = TRUE;\n"
     "                CopyItemName(nextRepel, gStringVar2); // EDU_ADICOES_QOL_V1\n"
     "                StringExpandPlaceholders(gStringVar4, sText_RepelWoreOffAskAnother);\n"
     "                AddTextPrinterParameterized2(0, FONT_NORMAL, gStringVar4, GetPlayerTextSpeedDelay(), NULL, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY);\n"),

    # 3a. Declaracoes da revanche.
    ("include/battle_setup.h",
     "u8 GetBadgeLevelCap(void);\n",
     "u8 GetBadgeLevelCap(void);\n"
     "// EDU_ADICOES_QOL_V1: revanche de treinadores comuns (VS Seeker sem item)\n"
     "bool8 VsSeeker_CanRematch(void);\n"
     "void VsSeeker_StartRematch(void);\n"
     "u8 VsSeeker_ScaledLevel(u16 trainerNum, u8 level);\n"),

    # 3b. Includes + implementacao no fim de battle_setup.c
    # (ancora: levelCappedBadge, ultima funcao do arquivo).
    ("src/battle_setup.c",
     '#include "constants/trainers.h"\n',
     '#include "constants/trainers.h"\n'
     '#include "constants/vars.h" // EDU_ADICOES_QOL_V1\n'),
    ("src/battle_setup.c",
     "bool8 levelCappedBadge(u8 level)\n"
     "{\n"
     "    return level >= GetBadgeLevelCap();\n"
     "}\n",
     "bool8 levelCappedBadge(u8 level)\n"
     "{\n"
     "    return level >= GetBadgeLevelCap();\n"
     "}\n"
     "\n"
     "// EDU_ADICOES_QOL_V1 (Eduardo, 2026-12-13): revanche de treinadores\n"
     "// comuns estilo VS Seeker, sem item novo -- falar de novo com um\n"
     "// treinador comum ja vencido oferece a revanche. Cooldown global de\n"
     "// 500 passos entre revanchas (conta passos, robusto a 120fps e no\n"
     "// padrao). Fora: lideres/Elite/campeao/rivais/equipes (historia),\n"
     "// entrevistadores e quem ja tem revanche do Match Call. So batalha\n"
     "// simples (duplas ficam de fora). Save compativel: vars reaproveitadas.\n"
     "#define VSSEEKER_COOLDOWN_STEPS 500\n"
     "static EWRAM_DATA u16 sVsSeekerTrainer = 0;\n"
     "\n"
     "static bool8 VsSeeker_CooldownReady(void)\n"
     "{\n"
     "    u16 stamp = VarGet(VAR_VSSEEKER_COOLDOWN);\n"
     "    u16 now = (u16)GetGameStat(GAME_STAT_STEPS);\n"
     "\n"
     "    if (stamp == 0)\n"
     "        return TRUE;\n"
     "    return (u16)(now - (stamp - 1)) >= VSSEEKER_COOLDOWN_STEPS;\n"
     "}\n"
     "\n"
     "bool8 VsSeeker_CanRematch(void)\n"
     "{\n"
     "    u16 trainerId = gTrainerBattleOpponent_A;\n"
     "    u8 trainerClass;\n"
     "    s32 i;\n"
     "\n"
     "    if (sTrainerBattleMode != TRAINER_BATTLE_SINGLE)\n"
     "        return FALSE;\n"
     "    if (trainerId == 0 || !HasTrainerBeenFought(trainerId))\n"
     "        return FALSE;\n"
     "    trainerClass = gTrainers[trainerId].trainerClass;\n"
     "    switch (trainerClass)\n"
     "    {\n"
     "    case TRAINER_CLASS_LEADER:\n"
     "    case TRAINER_CLASS_ELITE_FOUR:\n"
     "    case TRAINER_CLASS_CHAMPION:\n"
     "    case TRAINER_CLASS_CHAMPION_STEVEN:\n"
     "    case TRAINER_CLASS_RIVAL:\n"
     "    case TRAINER_CLASS_WALLY:\n"
     "    case TRAINER_CLASS_RS_PROTAG:\n"
     "    case TRAINER_CLASS_TEAM_AQUA:\n"
     "    case TRAINER_CLASS_TEAM_MAGMA:\n"
     "    case TRAINER_CLASS_AQUA_ADMIN:\n"
     "    case TRAINER_CLASS_AQUA_LEADER:\n"
     "    case TRAINER_CLASS_MAGMA_ADMIN:\n"
     "    case TRAINER_CLASS_MAGMA_LEADER:\n"
     "    case TRAINER_CLASS_INTERVIEWER:\n"
     "    case TRAINER_CLASS_SALON_MAIDEN:\n"
     "    case TRAINER_CLASS_DOME_ACE:\n"
     "    case TRAINER_CLASS_PALACE_MAVEN:\n"
     "    case TRAINER_CLASS_ARENA_TYCOON:\n"
     "    case TRAINER_CLASS_FACTORY_HEAD:\n"
     "    case TRAINER_CLASS_PIKE_QUEEN:\n"
     "    case TRAINER_CLASS_PYRAMID_KING:\n"
     "        return FALSE;\n"
     "    default:\n"
     "        break;\n"
     "    }\n"
     "    for (i = 0; i < REMATCH_TABLE_ENTRIES; i++)\n"
     "    {\n"
     "        if (gRematchTable[i].trainerIds[0] == trainerId)\n"
     "            return FALSE; // ja tem revanche do Match Call\n"
     "    }\n"
     "    return VsSeeker_CooldownReady();\n"
     "}\n"
     "\n"
     "void VsSeeker_StartRematch(void)\n"
     "{\n"
     "    sVsSeekerTrainer = gTrainerBattleOpponent_A;\n"
     "    VarSet(VAR_VSSEEKER_LAST_TRAINER, sVsSeekerTrainer);\n"
     "    VarSet(VAR_VSSEEKER_COOLDOWN, (u16)GetGameStat(GAME_STAT_STEPS) + 1);\n"
     "}\n"
     "\n"
     "// Nivel da revanche: original +3, piso perto do teto por insignias\n"
     "// (cap-12) para o treino valer a pena ao voltar numa rota antiga, e\n"
     "// teto cap-2 para nunca passar do level cap do jogador. Pos-jogo\n"
     "// (cap 100): piso 70, teto 85.\n"
     "u8 VsSeeker_ScaledLevel(u16 trainerNum, u8 level)\n"
     "{\n"
     "    u8 cap;\n"
     "    u8 floorLevel;\n"
     "    u8 ceilLevel;\n"
     "    u16 scaled;\n"
     "\n"
     "    if (trainerNum == 0 || trainerNum != sVsSeekerTrainer)\n"
     "        return level;\n"
     "    cap = GetBadgeLevelCap();\n"
     "    if (cap >= 100)\n"
     "    {\n"
     "        floorLevel = 70;\n"
     "        ceilLevel = 85;\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        floorLevel = cap > 12 ? cap - 12 : 1;\n"
     "        ceilLevel = cap > 2 ? cap - 2 : cap;\n"
     "    }\n"
     "    scaled = level + 3;\n"
     "    if (scaled < floorLevel)\n"
     "        scaled = floorLevel;\n"
     "    if (scaled > ceilLevel)\n"
     "        scaled = ceilLevel;\n"
     "    return (u8)scaled;\n"
     "}\n"),

    # 3c. Specials novos (fim da tabela).
    ("data/specials.inc",
     "\tdef_special Special_ShowItemPopup\n",
     "\tdef_special Special_ShowItemPopup\n"
     "\tdef_special VsSeeker_CanRematch\n"
     "\tdef_special VsSeeker_StartRematch\n"),

    # 3d. Prompt de revanche no caminho "ja vencido" da batalha simples.
    ("data/scripts/trainer_battle.inc",
     "EventScript_NoNormalTrainerBattle::\n"
     "\tgotopostbattlescript\n",
     "EventScript_NoNormalTrainerBattle::\n"
     "\tspecialvar VAR_RESULT, VsSeeker_CanRematch\n"
     "\tgoto_if_eq VAR_RESULT, FALSE, EventScript_NoNormalTrainerBattleDefeated\n"
     "\tmsgbox gText_VsSeekerAskRematch, MSGBOX_YESNO\n"
     "\tgoto_if_eq VAR_RESULT, NO, EventScript_NoNormalTrainerBattleDefeated\n"
     "\tspecial VsSeeker_StartRematch\n"
     "\tspecial PlayTrainerEncounterMusic\n"
     "\tspecial SetTrainerFacingDirection\n"
     "\tgoto EventScript_ShowTrainerIntroMsg\n"
     "\n"
     "EventScript_NoNormalTrainerBattleDefeated::\n"
     "\tgotopostbattlescript\n"
     "\n"
     "gText_VsSeekerAskRematch::\n"
     "\t.string \"Quer uma revanche?$\"\n"),

    # 3e. Nivel escalado ao montar o time inimigo.
    ("src/battle_main.c",
     "            fixedIV = partyData[i].iv;\n",
     "            fixedIV = partyData[i].iv;\n"
     "            level = VsSeeker_ScaledLevel(trainerNum, partyData[i].lvl); // EDU_ADICOES_QOL_V1\n"),
    ("src/battle_main.c",
     "                CreateMonWithGenderNatureLetter(&party[i], partyData[i].species, partyData[i].lvl, fixedIV, gender, partyData[i].nature, 0, partyData[i].shiny ? OT_ID_SHINY : OT_ID_RANDOM_NO_SHINY);\n",
     "                CreateMonWithGenderNatureLetter(&party[i], partyData[i].species, level, fixedIV, gender, partyData[i].nature, 0, partyData[i].shiny ? OT_ID_SHINY : OT_ID_RANDOM_NO_SHINY);\n"),
    ("src/battle_main.c",
     "                CreateMon(&party[i], partyData[i].species, partyData[i].lvl, fixedIV, TRUE, personalityValue, partyData[i].shiny ? OT_ID_SHINY : OT_ID_RANDOM_NO_SHINY, 0);\n",
     "                CreateMon(&party[i], partyData[i].species, level, fixedIV, TRUE, personalityValue, partyData[i].shiny ? OT_ID_SHINY : OT_ID_RANDOM_NO_SHINY, 0);\n"),

    # 2a. Seguidor acha item: includes + funcoes em scrcmd.c.
    ("src/scrcmd.c",
     '#include "constants/items.h"\n',
     '#include "constants/items.h"\n'
     '#include "constants/game_stat.h" // EDU_ADICOES_QOL_V1\n'
     '#include "constants/vars.h" // EDU_ADICOES_QOL_V1\n'),
    ("src/scrcmd.c",
     "bool8 ScrFunc_bufferlivemonnickname(struct ScriptContext *ctx)\n"
     "{\n"
     "    u8 stringVarIndex = ScriptReadByte(ctx);\n"
     "\n"
     "    GetMonData(GetFirstLiveMon(), MON_DATA_NICKNAME, sScriptStringVars[stringVarIndex]);\n"
     "    StringGet_Nickname(sScriptStringVars[stringVarIndex]);\n"
     "    return FALSE;\n"
     "}\n",
     "bool8 ScrFunc_bufferlivemonnickname(struct ScriptContext *ctx)\n"
     "{\n"
     "    u8 stringVarIndex = ScriptReadByte(ctx);\n"
     "\n"
     "    GetMonData(GetFirstLiveMon(), MON_DATA_NICKNAME, sScriptStringVars[stringVarIndex]);\n"
     "    StringGet_Nickname(sScriptStringVars[stringVarIndex]);\n"
     "    return FALSE;\n"
     "}\n"
     "\n"
     "// EDU_ADICOES_QOL_V1 (Eduardo, 2026-12-13): ao falar com o seguidor\n"
     "// (botao A, reacao/emote ja existiam), 10% de chance de ele achar um\n"
     "// item comum, com cooldown de 1000 passos anti-farm. Tudo dentro do\n"
     "// script de conversa existente -- nenhuma tarefa nova, nenhuma espera,\n"
     "// nada perto do warp de porta. VAR_RESULT = item achado ou 0.\n"
     "#define FOLLOWER_ITEM_COOLDOWN_STEPS 1000\n"
     "bool8 ScrFunc_followerfinditem(struct ScriptContext *ctx)\n"
     "{\n"
     "    static const u16 sFollowerItems[] = {\n"
     "        ITEM_POKE_BALL, ITEM_POKE_BALL, ITEM_POTION, ITEM_POTION,\n"
     "        ITEM_SUPER_POTION, ITEM_ANTIDOTE, ITEM_PARALYZE_HEAL,\n"
     "        ITEM_AWAKENING, ITEM_BURN_HEAL, ITEM_ICE_HEAL, ITEM_REPEL,\n"
     "    };\n"
     "    u16 stamp = VarGet(VAR_FOLLOWER_ITEM_COOLDOWN);\n"
     "    u16 now = (u16)GetGameStat(GAME_STAT_STEPS);\n"
     "\n"
     "    gSpecialVar_Result = 0;\n"
     "    if (GetFollowerObject() == NULL || GetFirstLiveMon() == NULL)\n"
     "        return FALSE;\n"
     "    if (stamp != 0 && (u16)(now - (stamp - 1)) < FOLLOWER_ITEM_COOLDOWN_STEPS)\n"
     "        return FALSE;\n"
     "    if ((Random() % 100) >= 10)\n"
     "        return FALSE;\n"
     "    gSpecialVar_Result = sFollowerItems[Random() % ARRAY_COUNT(sFollowerItems)];\n"
     "    return FALSE;\n"
     "}\n"
     "\n"
     "// Chamado pelo script so depois do item entrar na mochila: com a\n"
     "// mochila cheia o cooldown nao e consumido.\n"
     "bool8 ScrFunc_followeritemtaken(struct ScriptContext *ctx)\n"
     "{\n"
     "    VarSet(VAR_FOLLOWER_ITEM_COOLDOWN, (u16)GetGameStat(GAME_STAT_STEPS) + 1);\n"
     "    return FALSE;\n"
     "}\n"),

    # 2b. Fluxo da conversa com o seguidor + script do item achado.
    ("data/scripts/follower.inc",
     "EventScript_Follower::\n"
     "\tlock\n"
     "\tbufferlivemonnickname 0\n"
     "\tplayfirstmoncry\n"
     "\tcallfunc ScrFunc_getfolloweraction\n",
     "EventScript_Follower::\n"
     "\tlock\n"
     "\tbufferlivemonnickname 0\n"
     "\tplayfirstmoncry\n"
     "\tcallfunc ScrFunc_followerfinditem\n"
     "\tgoto_if_ne VAR_RESULT, 0, EventScript_FollowerFoundItem\n"
     "\tcallfunc ScrFunc_getfolloweraction\n"),
    ("data/scripts/follower.inc",
     "EventScript_FollowerEnd::\n"
     "\twaitfieldeffect FLDEFF_EMOTE\n"
     "\trelease\n"
     "\tend\n",
     "EventScript_FollowerEnd::\n"
     "\twaitfieldeffect FLDEFF_EMOTE\n"
     "\trelease\n"
     "\tend\n"
     "\n"
     "@ EDU_ADICOES_QOL_V1: seguidor achou um item comum (VAR_RESULT = item)\n"
     "EventScript_FollowerFoundItem::\n"
     "\temote OBJ_EVENT_ID_FOLLOWER, 7\n"
     "\tbufferitemname 1, VAR_RESULT\n"
     "\tmsgbox gText_FollowerFoundItem, MSGBOX_DEFAULT\n"
     "\tgiveitem VAR_RESULT\n"
     "\tgoto_if_eq VAR_RESULT, FALSE, EventScript_FollowerBagFull\n"
     "\tcallfunc ScrFunc_followeritemtaken\n"
     "\trelease\n"
     "\tend\n"
     "\n"
     "EventScript_FollowerBagFull::\n"
     "\tmsgbox gText_FollowerBagFull, MSGBOX_DEFAULT\n"
     "\trelease\n"
     "\tend\n"
     "\n"
     "gText_FollowerFoundItem::\n"
     "\t.string \"{STR_VAR_1} achou um item!\\n\"\n"
     "\t.string \"Era {STR_VAR_2}!$\"\n"
     "\n"
     "gText_FollowerBagFull::\n"
     "\t.string \"Mas a mochila esta cheia…$\"\n"),
]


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
            assert text.count(old) == 1, f"ancora nao unica em {rel}: {old[:60]!r}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}: {old[:60]!r}",
                  file=sys.stderr)
            return 1

    if not pending:
        print(f"SKIPPED: adicoes QoL ja aplicadas ({done} bloco(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
