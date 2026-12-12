#!/usr/bin/env python3
"""
apply_mega_animacao_mensagens_18.py
====================================
Mescla Mega 1.8, frente ANIMACAO + MENSAGENS (autorizacao expressa do
Eduardo em 2026-12-11 13:09 BRT). Entra na cadeia DEPOIS do passo 13
(Dragon Ascent) e antes dos sprites Soul Gold normais.

O que muda (decisoes fechadas; ver PLANO-MESCLA-MEGA.md itens 5 e 7):

1. Animacao de transformacao estilo oficial (~78 frames minimos,
   ~1,3 s; decisao do Eduardo: brilho e particulas, sem cortar para
   cena de evolucao), substituindo o flash + estrelas da 1.7.3:
   pedra (grafico GEM_1 que ja existe no jogo) + particulas douradas
   convergindo + blend eletrico/amarelo progressivo na paleta do mon
   -> flash branco -> troca/revelacao do sprite -> shake horizontal
   -> simbolo Mega (grafico 32x32 EMBUTIDO neste script como array C,
   sem asset solto) -> fumaca (GRAY_SMOKE) em espiral + estrelas.
   Arte da Soul Gold nao esta local: nenhum download, nenhuma ROM;
   sequencia oficial refeita com recursos do motor + simbolo gerado.

2. A troca de especie/tipos/stats/ability/sprite deixa de ser
   imediata: ela acontece no frame da revelacao
   (EDU_MEGA_TRANSFORM_REVEAL_FRAME), sob o flash. Antes disso o
   jogador ve a forma base com a pedra/particulas convergindo.
   A maquina de fases mora em HandleAction_UseMove (src/battle_util.c)
   e guarda especie pendente + ability antiga no BattleStruct.
   Correcao colateral necessaria: na 1.7.3 o retorno da pausa perdia
   os locais megaAbilityChanged/megaOldAbility, entao a ability de
   entrada da forma Mega (Intimidate, Drought, Trace...) nunca
   disparava; guardando no BattleStruct ela volta a disparar.

3. As tres mensagens (STRINGIDs novos 386-388):
   - "{Especie} reagiu a {Pedra}!"   (com o "a" craseado: o glifo
     existe no charmap, 0x16, e na fonte; o passo de strings
     acentuadas roda depois e nao precisa tocar aqui)
   - "{Especie} megaevoluiu\\npara Mega {Especie}{X/Y}!"
     (sufixo " X"/" Y" so Charizard/Mewtwo; resto vazio)
   - Rayquaza: "O desejo fervoroso de {jogador}\\nchegou ao Rayquaza!"
   Timing: a 1a sai no frame 0 junto com a convergencia; a 2a sai
   logo depois da revelacao, MAS so quando o controller terminou de
   imprimir a 1a (gBattleControllerExecFlags limpo) -- emitir antes
   sobrescreve o buffer A e a 2a mensagem se perde (medido em
   battle_controller_player.c: CompleteOnInactiveTextPrinter2 limpa
   a flag ao concluir). O turno so segue depois que a 2a terminou de
   imprimir e o minimo de frames passou, para a mensagem do golpe
   nao sobrescrever a da Mega. Watchdog de 240 frames: mesmo com
   velocidade de texto lenta/link, o turno nunca trava.

Nao toca: battle_controller_player.c (indicador e outra frente),
trainers/AI (outra frente), fiacao do Blaziken, bloqueio do Rayquaza
inimigo (continua so jogador), pergunta "Mega Evoluir?" + START,
40 pedras especificas, ordem Gen 6.

Uso:
    python3 apply_mega_animacao_mensagens_18.py --root <raiz-da-copia>
        [--dry-run] [--check]

Padrao do projeto: valida TODAS as ancoras antes de escrever (sem
escrita parcial), falha alto, idempotente (SKIP na 2a execucao).
--check sai 1 se a arvore mudaria, 0 se ja aplicada.
Codigo C compativel com agbcc/C89 (declaracoes no topo dos blocos).
"""

import argparse
import os
import sys

MARKER = "EDU_MEGA_ANIMACAO_18"

# ---------------------------------------------------------------------
# Simbolo Mega 32x32 (gerado aqui, embutido como array C; sem asset).
# '.'=transparente W=branco R=vermelho O=laranja Y=amarelo G=verde
# C=ciano B=azul P=roxo. Anel arco-iris + helice (DNA) no centro.
# ---------------------------------------------------------------------
SYMBOL_ROWS = [
    "................................",
    "............OOOOYYYY............",
    ".........OOOOOOOYYYYYYY.........",
    "........OOOOOOOOYYYYYYYY........",
    "......OOOOO..........YYYYY......",
    ".....OOOO..............YYYG.....",
    "....RROO................YGGG....",
    "....RRR........CCC.......GGG....",
    "...RRR......PPP..CCC......GGG...",
    "..RRR.....PPPWWWWWWCCC.....GGG..",
    "..RRR....PPP........CCC....GGG..",
    "..RR.....PPP........CCC.....GG..",
    ".RRR.....PPPWWWWWWWWCCC.....GGG.",
    ".RRR......PPP......CCC......GGG.",
    ".RRR.......PPP....CCC.......GGG.",
    ".RRR.........PPPCCC.........GGG.",
    ".RRR.........CCCPPP.........CCC.",
    ".RRR.......CCC....PPP.......CCC.",
    ".RRR......CCCWWWWWWPPP......CCC.",
    ".RRR.....CCC........PPP.....CCC.",
    "..RR.....CCC........PPP.....CC..",
    "..RRR....CCCWWWWWWWWPPP....CCC..",
    "..RRR.....CCC......PPP.....CCC..",
    "...RRR......CCC..PPP......CCC...",
    "....RRR.......CCCP.......CCC....",
    "....RRRP................BBCC....",
    ".....RPPP..............BBBB.....",
    "......PPPPP..........BBBBB......",
    "........PPPPPPPPBBBBBBBB........",
    ".........PPPPPPPBBBBBBB.........",
    "............PPPPBBBB............",
    "................................",
]
SYMBOL_INDEX = {".": 0, "W": 1, "R": 2, "O": 3, "Y": 4,
                "G": 5, "C": 6, "B": 7, "P": 8}


def symbol_c_array():
    """32x32 4bpp, tiles 8x8 em ordem de leitura, nibble baixo = px par."""
    assert len(SYMBOL_ROWS) == 32
    for row in SYMBOL_ROWS:
        assert len(row) == 32, row
    out = []
    for ty in range(4):
        for tx in range(4):
            for y in range(8):
                for x in range(0, 8, 2):
                    lo = SYMBOL_INDEX[SYMBOL_ROWS[ty * 8 + y][tx * 8 + x]]
                    hi = SYMBOL_INDEX[SYMBOL_ROWS[ty * 8 + y][tx * 8 + x + 1]]
                    out.append(lo | (hi << 4))
    assert len(out) == 512
    lines = []
    for i in range(0, 512, 16):
        lines.append("    " + ", ".join("0x%02X" % b for b in out[i:i + 16]) + ",")
    return "\n".join(lines)


# ---------------------------------------------------------------------
# Blocos C novos
# ---------------------------------------------------------------------

BATTLE_H_FIELDS_OLD = """    u8 megaTransformTimer; // EDU_MEGA_TRANSFORM_ANIM_173: contador da pausa da transformacao (0 = sem pausa); zerado por batalha (BattleStruct e AllocZeroed)
    u8 unused_2;"""
BATTLE_H_FIELDS_NEW = """    u8 megaTransformTimer; // EDU_MEGA_TRANSFORM_ANIM_173: contador da pausa da transformacao (0 = sem pausa); zerado por batalha (BattleStruct e AllocZeroed)
    u8 megaTransformPhase; // EDU_MEGA_ANIMACAO_18: fase da transformacao (0=nenhuma, 1=msg1/convergencia, 2=revelado aguardando msg2, 3=msg2 exibida)
    u16 megaPendingSpecies; // EDU_MEGA_ANIMACAO_18: especie Mega pendente ate o frame da revelacao
    u16 megaPendingOldAbility; // EDU_MEGA_ANIMACAO_18: ability da forma base (disparo da ability de entrada no fim da pausa)
    u8 unused_2;"""

BATTLE_H_DECL_OLD = "void TryMegaEvolutionAnimation(u8 battler);"
BATTLE_H_DECL_NEW = """void TryMegaEvolutionAnimation(u8 battler);

// EDU_MEGA_ANIMACAO_18: linha do tempo compartilhada entre a maquina
// de fases (src/battle_util.c) e a task visual
// (src/battle_anim_throw.c). Frame 0 = mensagem 1 + convergencia;
// revelacao (troca de especie/sprite sob o flash) no frame 34;
// o turno segue no minimo no frame 78 e so depois que a mensagem 2
// terminou de imprimir; watchdog de 240 frames garante que o turno
// nunca trava (texto lento, link, controller ocupado).
#define EDU_MEGA_TRANSFORM_REVEAL_FRAME 34
#define EDU_MEGA_TRANSFORM_MIN_FRAMES 78
#define EDU_MEGA_TRANSFORM_WATCHDOG_FRAMES 240"""

STRING_IDS_OLD = """#define STRINGID_PKMNHITLEVELCAP            385

#define BATTLESTRINGS_COUNT                 386"""
STRING_IDS_NEW = """#define STRINGID_PKMNHITLEVELCAP            385
#define STRINGID_MEGASTONEREACTED           386 // EDU_MEGA_ANIMACAO_18
#define STRINGID_MEGAEVOLVEDINTO            387 // EDU_MEGA_ANIMACAO_18
#define STRINGID_RAYQUAZAFERVENTWISH        388 // EDU_MEGA_ANIMACAO_18

#define BATTLESTRINGS_COUNT                 389"""

BATTLE_MSG_STRINGS_OLD = """static const u8 sText_PkmnHitLevelCap[] = _(
    "{B_BUFF1} atingiu o limite de level!\\p"
    "");"""
BATTLE_MSG_STRINGS_NEW = BATTLE_MSG_STRINGS_OLD + """

// EDU_MEGA_ANIMACAO_18: mensagens da Mega Evolucao (mesma traducao
// proposta no PLANO-MESCLA-MEGA.md item 7). BUFF1 = especie base
// (nome da Mega e o da base, D04); BUFF2 = pedra / sufixo " X"/" Y" /
// nome do jogador. Larguras medidas na fonte normal (limite 216 px):
// pior msg1 = KANGASKHAN/KANGASKHANITE 190 px (1 linha); pior msg2 =
// Kangaskhan 125/117 px (2 linhas); Rayquaza com nome de 7 letras =
// 159/106 px. O "a" craseado usa o glifo 0x16 do charmap, que ja
// existe na fonte antes do passo de strings acentuadas.
static const u8 sText_MegaStoneReacted[] = _(
    "{B_BUFF1} reagiu à {B_BUFF2}!");
static const u8 sText_MegaEvolvedInto[] = _(
    "{B_BUFF1} megaevoluiu\\n"
    "para Mega {B_BUFF1}{B_BUFF2}!");
static const u8 sText_RayquazaFerventWish[] = _(
    "O desejo fervoroso de {B_BUFF2}\\n"
    "chegou ao Rayquaza!");"""

BATTLE_MSG_TABLE_OLD = """    [STRINGID_PKMNHITLEVELCAP - BATTLESTRINGS_TABLE_START] = sText_PkmnHitLevelCap,
};"""
BATTLE_MSG_TABLE_NEW = """    [STRINGID_PKMNHITLEVELCAP - BATTLESTRINGS_TABLE_START] = sText_PkmnHitLevelCap,
    [STRINGID_MEGASTONEREACTED - BATTLESTRINGS_TABLE_START] = sText_MegaStoneReacted, // EDU_MEGA_ANIMACAO_18
    [STRINGID_MEGAEVOLVEDINTO - BATTLESTRINGS_TABLE_START] = sText_MegaEvolvedInto, // EDU_MEGA_ANIMACAO_18
    [STRINGID_RAYQUAZAFERVENTWISH - BATTLESTRINGS_TABLE_START] = sText_RayquazaFerventWish, // EDU_MEGA_ANIMACAO_18
};"""

BATTLE_UTIL_INCLUDE_OLD = '#include "battle_controllers.h"'
BATTLE_UTIL_INCLUDE_NEW = '#include "battle_controllers.h"\n#include "data.h" // EDU_MEGA_ANIMACAO_18: gSpeciesNames'

BATTLE_UTIL_BLOCK_OLD = """/* === EDU_MEGA_TRANSFORM_ANIM_173 START === */
// Pausa da transformacao da Mega (ver TryMegaEvolutionAnimation):
// HandleAction_UseMove e re-invocada a cada frame por
// RunTurnActionsFunctions enquanto gCurrentActionFuncId nao
// avanca, entao devolver sem avancar segura o turno. O
// contador e o watchdog: mesmo que a task visual morra antes
// da hora, o golpe comeca no maximo 70 frames depois — o
// stall nao depende da task, de animEnded de sprite nem de
// nenhuma outra task (Bug 02).
#define EDU_MEGA_TRANSFORM_STALL_FRAMES 70
/* === EDU_MEGA_TRANSFORM_ANIM_173 END === */"""

BATTLE_UTIL_BLOCK_NEW = """/* === EDU_MEGA_ANIMACAO_18 START === */
// Maquina de fases da transformacao da Mega (animacao oficial +
// mensagens, mescla 1.8). HandleAction_UseMove e re-invocada a cada
// frame por RunTurnActionsFunctions enquanto gCurrentActionFuncId
// nao avanca, entao devolver sem avancar segura o turno (mesmo
// mecanismo da pausa de 70 frames da 1.7.3, Bug 02).
//
// Fase 1 (frame 0..33): mensagem 1 ("reagiu a pedra" / desejo do
//   Rayquaza) + task visual convergindo sobre a forma BASE. A
//   especie ainda nao trocou.
// Frame 34 (EDU_MEGA_TRANSFORM_REVEAL_FRAME): revelacao -- troca
//   especie/tipos/ability/stats/sprite sob o flash branco da task.
// Fase 2: espera o controller terminar de imprimir a mensagem 1
//   (gBattleControllerExecFlags limpo) para emitir a mensagem 2.
//   Emitir antes sobrescreve o buffer A e a mensagem 2 se perde:
//   CompleteOnInactiveTextPrinter2 limpa a flag ao concluir a
//   impressao da mensagem 1, descartando o comando novo.
// Fase 3: mensagem 2 ("megaevoluiu para Mega ...") impressa; o
//   turno segue quando o minimo de frames passou E a mensagem 2
//   terminou de imprimir (senao a mensagem do golpe a sobrescreve).
// Watchdog: EDU_MEGA_TRANSFORM_WATCHDOG_FRAMES -- o turno segue de
//   qualquer jeito; nada aqui depende da task visual, de animEnded
//   nem de outra task.
// A ability antiga fica guardada no BattleStruct: na 1.7.3 ela era
// local e o retorno da pausa a perdia, entao a ability de entrada
// da forma Mega nunca disparava. Agora dispara no fim da pausa,
// no bloco A-03 mais abaixo.

static void MegaTransform_ShowFirstMessage(u8 battler, u16 baseSpecies)
{
    StringCopy(gBattleTextBuff1, gSpeciesNames[baseSpecies]);
    if (baseSpecies == SPECIES_RAYQUAZA)
    {
        StringCopy(gBattleTextBuff2, gSaveBlock2Ptr->playerName);
        PrepareStringBattle(STRINGID_RAYQUAZAFERVENTWISH, battler);
    }
    else
    {
        CopyItemName(gBattleMons[battler].item, gBattleTextBuff2);
        PrepareStringBattle(STRINGID_MEGASTONEREACTED, battler);
    }
}

static void MegaTransform_ShowSecondMessage(u8 battler, u16 baseSpecies,
                                            u16 megaSpecies)
{
    StringCopy(gBattleTextBuff1, gSpeciesNames[baseSpecies]);
    if (megaSpecies == SPECIES_CHARIZARD_MEGA_X
        || megaSpecies == SPECIES_MEWTWO_MEGA_X)
        StringCopy(gBattleTextBuff2, gText_MegaSuffixX);
    else if (megaSpecies == SPECIES_CHARIZARD_MEGA_Y
             || megaSpecies == SPECIES_MEWTWO_MEGA_Y)
        StringCopy(gBattleTextBuff2, gText_MegaSuffixY);
    else
        gBattleTextBuff2[0] = EOS;
    PrepareStringBattle(STRINGID_MEGAEVOLVEDINTO, battler);
}

static void MegaTransform_Reveal(u8 battler, u16 megaSpecies)
{
    u16 baseSpecies = gBattleMons[battler].species;
    struct Pokemon tempMon;

    gBattleMons[battler].species = megaSpecies;
    gBattleMons[battler].type1 = gSpeciesInfo[megaSpecies].types[0];
    gBattleMons[battler].type2 = gSpeciesInfo[megaSpecies].types[1];
    gBattleMons[battler].ability = gSpeciesInfo[megaSpecies].abilities[0];
    gBattleMons[battler].attack = (gBattleMons[battler].attack * gSpeciesInfo[megaSpecies].baseAttack) / gSpeciesInfo[baseSpecies].baseAttack;
    gBattleMons[battler].defense = (gBattleMons[battler].defense * gSpeciesInfo[megaSpecies].baseDefense) / gSpeciesInfo[baseSpecies].baseDefense;
    gBattleMons[battler].speed = (gBattleMons[battler].speed * gSpeciesInfo[megaSpecies].baseSpeed) / gSpeciesInfo[baseSpecies].baseSpeed;
    gBattleMons[battler].spAttack = (gBattleMons[battler].spAttack * gSpeciesInfo[megaSpecies].baseSpAttack) / gSpeciesInfo[baseSpecies].baseSpAttack;
    gBattleMons[battler].spDefense = (gBattleMons[battler].spDefense * gSpeciesInfo[megaSpecies].baseSpDefense) / gSpeciesInfo[baseSpecies].baseSpDefense;

    if (GetBattlerSide(battler) == B_SIDE_PLAYER)
    {
        tempMon = gPlayerParty[gBattlerPartyIndexes[battler]];
        SetMonData(&tempMon, MON_DATA_SPECIES, &megaSpecies);
        BattleLoadPlayerMonSpriteGfx(&tempMon, battler);
    }
    else
    {
        tempMon = gEnemyParty[gBattlerPartyIndexes[battler]];
        SetMonData(&tempMon, MON_DATA_SPECIES, &megaSpecies);
        BattleLoadOpponentMonSpriteGfx(&tempMon, battler);
    }
    StartSpriteAnim(&gSprites[gBattlerSpriteIds[battler]], 0);
    PlaySE(SE_SHINY);
    PlayCry_Normal(megaSpecies,
                   (GetBattlerSide(battler) == B_SIDE_PLAYER) ? -32 : 32);
}
/* === EDU_MEGA_ANIMACAO_18 END === */"""

# Sufixos X/Y: strings curtas proprias (evita depender de texto alheio).
BATTLE_UTIL_SUFFIX_ANCHOR = "/* === EDU_MEGA_ANIMACAO_18 START === */"
BATTLE_UTIL_SUFFIX = """/* === EDU_MEGA_ANIMACAO_18 START === */
static const u8 gText_MegaSuffixX[] = _(" X");
static const u8 gText_MegaSuffixY[] = _(" Y");"""

BATTLE_UTIL_STALL_OLD = """    // EDU_MEGA_TRANSFORM_ANIM_173: pausa da transformacao. O
    // contador so e armado dentro do bloco da Mega (abaixo);
    // fora dele este teste nunca dispara e o fluxo nao muda.
    if (gBattleStruct->megaTransformTimer != 0)
    {
        if (++gBattleStruct->megaTransformTimer >= EDU_MEGA_TRANSFORM_STALL_FRAMES)
            gBattleStruct->megaTransformTimer = 0;
        else
            return;
    }"""

BATTLE_UTIL_STALL_NEW = """    // EDU_MEGA_ANIMACAO_18: maquina de fases da transformacao (ver
    // o bloco EDU_MEGA_ANIMACAO_18 acima de HandleAction_UseMove).
    // Fora da transformacao o timer e 0 e o fluxo nao muda.
    if (gBattleStruct->megaTransformTimer != 0)
    {
        gBattleStruct->megaTransformTimer++;

        if (gBattleStruct->megaTransformPhase == 1
            && gBattleStruct->megaTransformTimer >= EDU_MEGA_TRANSFORM_REVEAL_FRAME)
        {
            MegaTransform_Reveal(gBattlerAttacker,
                                 gBattleStruct->megaPendingSpecies);
            gBattleStruct->megaTransformPhase = 2;
        }

        if (gBattleStruct->megaTransformPhase == 2
            && !(gBattleControllerExecFlags & gBitTable[gBattlerAttacker]))
        {
            // Especie base = a que estava em campo antes da revelacao;
            // o nome da Mega e o da base (D04), entao o nome atual
            // serve para os dois lados da mensagem 2.
            MegaTransform_ShowSecondMessage(
                gBattlerAttacker, gBattleMons[gBattlerAttacker].species,
                gBattleStruct->megaPendingSpecies);
            gBattleStruct->megaTransformPhase = 3;
        }

        if ((gBattleStruct->megaTransformTimer >= EDU_MEGA_TRANSFORM_MIN_FRAMES
             && gBattleStruct->megaTransformPhase == 3
             && !(gBattleControllerExecFlags & gBitTable[gBattlerAttacker]))
            || gBattleStruct->megaTransformTimer >= EDU_MEGA_TRANSFORM_WATCHDOG_FRAMES)
        {
            // Fim da pausa: entrega a ability antiga ao bloco A-03
            // (disparo da ability de entrada) e segue o turno.
            megaAbilityChanged = TRUE;
            megaOldAbility = gBattleStruct->megaPendingOldAbility;
            gBattleStruct->megaTransformTimer = 0;
            gBattleStruct->megaTransformPhase = 0;
            gBattleStruct->megaPendingSpecies = SPECIES_NONE;
        }
        else
        {
            return;
        }
    }"""

# Regiao substituida no bloco da Mega (validada por substrings).
BATTLE_UTIL_REGION_START = """        gBattleStruct->megaRequested[gBattlerAttacker] = FALSE;
        if (megaSpecies != SPECIES_NONE && !(gBattleStruct->megaUsed[side]))
        {"""
BATTLE_UTIL_REGION_END = """            gBattleStruct->megaTransformTimer = 1;
            return;
        }
    }
"""
BATTLE_UTIL_REGION_MUST = [
    "gBattleStruct->megaUsed[side] = TRUE;",
    "BattleLoadPlayerMonSpriteGfx(&tempMon, gBattlerAttacker);",
    "BattleLoadOpponentMonSpriteGfx(&tempMon, gBattlerAttacker);",
    "TryMegaEvolutionAnimation(gBattlerAttacker);",
    "PlaySE(SE_SHINY);",
]
BATTLE_UTIL_REGION_NEW = """        gBattleStruct->megaRequested[gBattlerAttacker] = FALSE;
        if (megaSpecies != SPECIES_NONE && !(gBattleStruct->megaUsed[side]))
        {
            // EDU_MEGA_ANIMACAO_18: nao troca nada ainda. Arma a
            // maquina de fases: mensagem 1 + convergencia sobre a
            // forma base; a troca acontece na revelacao (frame
            // EDU_MEGA_TRANSFORM_REVEAL_FRAME), sob o flash.
            gBattleStruct->megaUsed[side] = TRUE;
            gBattleStruct->megaPendingSpecies = megaSpecies;
            gBattleStruct->megaPendingOldAbility =
                gBattleMons[gBattlerAttacker].ability;
            MegaTransform_ShowFirstMessage(gBattlerAttacker, baseSpecies);
            TryMegaEvolutionAnimation(gBattlerAttacker);
            PlaySE(SE_M_CHARGE);
            gBattleStruct->megaTransformPhase = 1;
            gBattleStruct->megaTransformTimer = 1;
            return;
        }
    }
"""

# ---------------------------------------------------------------------
# battle_anim_throw.c
# ---------------------------------------------------------------------

ANIM_DECL_OLD = """static void Task_MegaTransform(u8);
static void Task_MegaTransform_Wait(u8);"""
ANIM_TRY_START = "void TryMegaEvolutionAnimation(u8 battler)\n{"
ANIM_TRY_END = "\n}\n\nstatic void Task_ShinyStars(u8 taskId)"
ANIM_TRY_MUST = [
    "ANIM_TAG_GOLD_STARS",
    "CreateTask(Task_MegaTransform, 10)",
]
ANIM_TRY_NEW = """void TryMegaEvolutionAnimation(u8 battler)
{
    u8 taskId;

    if (IsBattlerSpriteVisible(battler))
    {
        // EDU_MEGA_ANIMACAO_18: carrega as tags da fase de
        // convergencia (estrelas douradas, pedra, eletricidade).
        // Fumaca e simbolo so carregam na revelacao, dentro da
        // task, para nao estourar as 16 paletas OBJ em duplas:
        // pico de 3 paletas extras por fase. O bitmask do que ESTA
        // chamada carregou vai na task, que libera no fim so o que
        // carregou (tag pre-existente de outra animacao nao e
        // liberada aqui).
        taskId = CreateTask(Task_MegaTransform, 10);
        gTasks[taskId].tBattler = battler;
        gTasks[taskId].tStarTimer = 0;
        gTasks[taskId].tStarIdx = 0;
        gTasks[taskId].tNumStars = 0;
        gTasks[taskId].tTimer = 0;
        gTasks[taskId].data[14] = 0;
        gTasks[taskId].data[14] |= MegaTransform_LoadTag(ANIM_TAG_GOLD_STARS, 1);
        gTasks[taskId].data[14] |= MegaTransform_LoadTag(ANIM_TAG_GEM_1, 2);
        gTasks[taskId].data[14] |= MegaTransform_LoadTag(ANIM_TAG_ELECTRICITY, 4);
    }
}"""

ANIM_BLOCK_START = "/* === EDU_MEGA_TRANSFORM_ANIM_173 START === */"
ANIM_BLOCK_END = "/* === EDU_MEGA_TRANSFORM_ANIM_173 END === */"
ANIM_BLOCK_MUST = [
    "EDU_MEGA_TRANSFORM_FLASH_HOLD",
    "Task_MegaTransform_Wait",
    "finishedShinyMonAnim = TRUE",
]


def anim_block_new():
    return """/* === EDU_MEGA_ANIMACAO_18 START === */
// Animacao de transformacao da Mega Evolucao estilo oficial
// (mescla 1.8; decisao do Eduardo 2026-12-08: brilho e particulas,
// ~1 s, sem cortar a cena). Sequencia (frames da task, sincronizada
// com a maquina de fases de src/battle_util.c pelo frame de
// revelacao EDU_MEGA_TRANSFORM_REVEAL_FRAME = 34):
//   0      pedra (GEM_1, grafico que ja existe no jogo) aparece
//          sobre o mon e sobe devagar; 8 particulas douradas nascem
//          num anel de raio 42 e convergem para o centro;
//   6/14/22 pulsos de eletricidade (ELECTRICITY) sobre o mon;
//   16/22/28 blend amarelo progressivo na paleta do mon
//          (coeficientes 5/9/13) -- o "carregamento" oficial;
//   33-35  flash branco total (a troca de especie/sprite acontece
//          no frame 34 em battle_util.c, sob o flash; repetir o
//          blend nos 3 frames cobre qualquer ordem task/main);
//   34     pedra/particulas somem (revelacao);
//   36     simbolo Mega (32x32 embutido abaixo) surge acima do mon
//          e sobe; fumaca (GRAY_SMOKE) em espiral ao redor;
//          estrelas douradas em circulo;
//   36-47  shake horizontal do sprite revelado (+3/-3/+2/-2/+1/-1);
//   42     fade da paleta de volta ao normal (16 passos);
//   60     simbolo some; fumaca/estrelas terminam sozinhas;
//   ~78    fim (a task se destroi quando os sprites acabam e o
//          timer passou de 70; watchdog proprio em 110 frames).
// Terreno-independente: so paleta OBJ do combatente e sprites --
// nenhum BG nem paleta de terreno (vale nos 10 terrenos). Shiny:
// a paleta shiny e a do sprite carregado na revelacao; o blend e
// sobre ela, sem arte nova. Termino garantido: contador de frames
// puro, cada sprite se autodestroi pelo proprio callback e a task
// tem watchdog; nada le animEnded nem espera outra task. As tags
// carregadas por esta animacao sao liberadas no fim (bitmask em
// data[14]); tag que ja existia nao e liberada.

#define EDU_MEGA_TAG_SYMBOL 0xE100

static const u8 sMegaSymbolGfx[] = {
__SYMBOL_ARRAY__
};

static const u16 sMegaSymbolPal[] = {
    RGB(0, 0, 0),       // transparente
    RGB(31, 31, 31),    // W branco
    RGB(31, 4, 4),      // R vermelho
    RGB(31, 16, 2),     // O laranja
    RGB(31, 27, 4),     // Y amarelo
    RGB(8, 28, 8),      // G verde
    RGB(6, 24, 31),     // C ciano
    RGB(6, 10, 31),     // B azul
    RGB(24, 8, 28),     // P roxo
    RGB(0, 0, 0), RGB(0, 0, 0), RGB(0, 0, 0), RGB(0, 0, 0),
    RGB(0, 0, 0), RGB(0, 0, 0), RGB(0, 0, 0),
};

static const struct SpriteSheet sMegaSymbolSheet = {
    sMegaSymbolGfx, sizeof(sMegaSymbolGfx), EDU_MEGA_TAG_SYMBOL
};
static const struct SpritePalette sMegaSymbolPalette = {
    sMegaSymbolPal, EDU_MEGA_TAG_SYMBOL
};

static const union AnimCmd sAnim_MegaElectric[] = {
    ANIMCMD_FRAME(0, 3),
    ANIMCMD_FRAME(16, 3),
    ANIMCMD_FRAME(32, 3),
    ANIMCMD_FRAME(48, 3),
    ANIMCMD_END,
};
static const union AnimCmd *const sAnims_MegaElectric[] = {
    sAnim_MegaElectric,
};

static const union AnimCmd sAnim_MegaSmoke[] = {
    ANIMCMD_FRAME(0, 4),
    ANIMCMD_FRAME(16, 4),
    ANIMCMD_FRAME(32, 4),
    ANIMCMD_FRAME(48, 4),
    ANIMCMD_FRAME(64, 4),
    ANIMCMD_END,
};
static const union AnimCmd *const sAnims_MegaSmoke[] = {
    sAnim_MegaSmoke,
};

static void SpriteCB_MegaParticle(struct Sprite *sprite);
static void SpriteCB_MegaStone(struct Sprite *sprite);
static void SpriteCB_MegaSymbol(struct Sprite *sprite);
static void SpriteCB_MegaSmoke(struct Sprite *sprite);
static void SpriteCB_MegaTimed(struct Sprite *sprite);

static const struct SpriteTemplate sMegaStoneTemplate = {
    .tileTag = ANIM_TAG_GEM_1,
    .paletteTag = ANIM_TAG_GEM_1,
    .oam = &gOamData_AffineOff_ObjNormal_32x32,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_MegaStone,
};

static const struct SpriteTemplate sMegaElectricTemplate = {
    .tileTag = ANIM_TAG_ELECTRICITY,
    .paletteTag = ANIM_TAG_ELECTRICITY,
    .oam = &gOamData_AffineOff_ObjNormal_32x32,
    .anims = sAnims_MegaElectric,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_MegaTimed,
};

static const struct SpriteTemplate sMegaSmokeTemplate = {
    .tileTag = ANIM_TAG_GRAY_SMOKE,
    .paletteTag = ANIM_TAG_GRAY_SMOKE,
    .oam = &gOamData_AffineOff_ObjNormal_32x32,
    .anims = sAnims_MegaSmoke,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_MegaSmoke,
};

static const struct SpriteTemplate sMegaSymbolTemplate = {
    .tileTag = EDU_MEGA_TAG_SYMBOL,
    .paletteTag = EDU_MEGA_TAG_SYMBOL,
    .oam = &gOamData_AffineOff_ObjNormal_32x32,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_MegaSymbol,
};

// data[] dos sprites desta animacao (sTaskId/sPhase/sTimer ja
// definidos acima para as estrelas do shiny: data[0]/data[1]).
#define sMegaLife data[2]
#define sMegaAngle data[3]

// Carrega tiles+paleta de uma tag de battle anim se ainda nao
// estiverem carregados; devolve o bit se carregou (para liberar
// no fim so o que esta animacao carregou).
static u8 MegaTransform_LoadTag(u16 tag, u8 bit)
{
    u8 loaded = 0;

    if (GetSpriteTileStartByTag(tag) == 0xFFFF)
    {
        LoadCompressedSpriteSheetUsingHeap(
            &gBattleAnimPicTable[tag - ANIM_SPRITES_START]);
        loaded = bit;
    }
    if (IndexOfSpritePaletteTag(tag) == 0xFF)
    {
        LoadCompressedSpritePaletteUsingHeap(
            &gBattleAnimPaletteTable[tag - ANIM_SPRITES_START]);
        loaded = bit;
    }
    return loaded;
}

static void MegaTransform_FreeTag(u16 tag)
{
    FreeSpriteTilesByTag(tag);
    FreeSpritePaletteByTag(tag);
}

// Cria sprite so se tiles e paleta existem de verdade (paleta OBJ
// cheia em duplas nao pode gerar OAM com paletteNum 0xFF).
static u8 MegaTransform_CreateSprite(const struct SpriteTemplate *template,
                                     s16 x, s16 y, u8 taskId, s16 life)
{
    u8 spriteId;

    if (GetSpriteTileStartByTag(template->tileTag) == 0xFFFF
        || IndexOfSpritePaletteTag(template->paletteTag) == 0xFF)
        return MAX_SPRITES;
    spriteId = CreateSprite(template, x, y, 5);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].sTaskId = taskId;
        gSprites[spriteId].sTimer = 0;
        gSprites[spriteId].sMegaLife = life;
        gTasks[taskId].tNumStars++;
    }
    return spriteId;
}

static void MegaTransform_DestroySprite(struct Sprite *sprite)
{
    gTasks[sprite->sTaskId].tNumStars--;
    FreeSpriteOamMatrix(sprite);
    DestroySprite(sprite);
}

// Particula dourada convergindo: nasce no anel (raio 42) e chega
// ao centro no frame da revelacao.
static void SpriteCB_MegaParticle(struct Sprite *sprite)
{
    s16 radius;

    sprite->sTimer++;
    radius = 42 - (sprite->sTimer * 42) / EDU_MEGA_TRANSFORM_REVEAL_FRAME;
    if (radius < 0)
        radius = 0;
    sprite->x2 = Sin(sprite->sMegaAngle, radius);
    sprite->y2 = Cos(sprite->sMegaAngle, radius) / 2;
    if (sprite->sTimer >= EDU_MEGA_TRANSFORM_REVEAL_FRAME)
        MegaTransform_DestroySprite(sprite);
}

// Pedra: flutua subindo devagar ate a revelacao.
static void SpriteCB_MegaStone(struct Sprite *sprite)
{
    sprite->sTimer++;
    sprite->y2 = -(sprite->sTimer / 3);
    if (sprite->sTimer >= EDU_MEGA_TRANSFORM_REVEAL_FRAME)
        MegaTransform_DestroySprite(sprite);
}

// Simbolo Mega: surge acima do mon, sobe e some apos a vida util.
static void SpriteCB_MegaSymbol(struct Sprite *sprite)
{
    sprite->sTimer++;
    sprite->y2 = -(sprite->sTimer / 2);
    if (sprite->sTimer >= sprite->sMegaLife)
        MegaTransform_DestroySprite(sprite);
}

// Fumaca em espiral ao redor do mon revelado.
static void SpriteCB_MegaSmoke(struct Sprite *sprite)
{
    sprite->sTimer++;
    sprite->sMegaAngle += 10;
    sprite->x2 = Sin(sprite->sMegaAngle, 26);
    sprite->y2 = Cos(sprite->sMegaAngle, 14) - sprite->sTimer / 4;
    if (sprite->sTimer >= sprite->sMegaLife)
        MegaTransform_DestroySprite(sprite);
}

// Sprite com vida util fixa (eletricidade).
static void SpriteCB_MegaTimed(struct Sprite *sprite)
{
    sprite->sTimer++;
    if (sprite->sTimer >= sprite->sMegaLife)
        MegaTransform_DestroySprite(sprite);
}

static void Task_MegaTransform(u8 taskId)
{
    u8 battler;
    u8 x, y;
    u8 spriteId;
    u16 timer;
    s16 i;
    u32 palMask;

    timer = gTasks[taskId].tTimer++;
    battler = gTasks[taskId].tBattler;
    x = GetBattlerSpriteCoord(battler, BATTLER_COORD_X);
    y = GetBattlerSpriteCoord(battler, BATTLER_COORD_Y);
    palMask = 0x10000 << gSprites[gBattlerSpriteIds[battler]].oam.paletteNum;

    if (timer == 0)
    {
        // Pedra sobre o mon + anel de particulas convergindo.
        MegaTransform_CreateSprite(&sMegaStoneTemplate, x, y - 28,
                                   taskId, EDU_MEGA_TRANSFORM_REVEAL_FRAME);
        for (i = 0; i < 8; i++)
        {
            spriteId = MegaTransform_CreateSprite(
                &gMiniTwinklingStarSpriteTemplate, x, y, taskId,
                EDU_MEGA_TRANSFORM_REVEAL_FRAME);
            if (spriteId != MAX_SPRITES)
            {
                gSprites[spriteId].callback = SpriteCB_MegaParticle;
                gSprites[spriteId].sMegaAngle = i * 32;
                if (i % 2 == 0)
                    gSprites[spriteId].oam.tileNum += 4;
                else
                    gSprites[spriteId].oam.tileNum += 5;
            }
        }
    }

    if (timer == 6 || timer == 14 || timer == 22)
        MegaTransform_CreateSprite(&sMegaElectricTemplate, x, y,
                                   taskId, 12);

    // Blend eletrico/amarelo progressivo (carregamento).
    if (timer == 16)
        BlendPalettes(palMask, 5, RGB(31, 27, 4));
    else if (timer == 22)
        BlendPalettes(palMask, 9, RGB(31, 27, 4));
    else if (timer == 28)
        BlendPalettes(palMask, 13, RGB(31, 27, 4));

    // Flash branco cobrindo a revelacao (frame 34 em battle_util.c).
    if (timer >= EDU_MEGA_TRANSFORM_REVEAL_FRAME - 1
        && timer <= EDU_MEGA_TRANSFORM_REVEAL_FRAME + 1)
        BlendPalettes(palMask, 16, RGB_WHITE);

    if (timer == EDU_MEGA_TRANSFORM_REVEAL_FRAME + 2)
    {
        // Libera a fase de convergencia (2 frames depois da
        // revelacao, quando pedra/particulas ja se destruiram) e
        // carrega fumaca + simbolo: pico de paletas OBJ controlado
        // (ver cabecalho).
        if (gTasks[taskId].data[14] & 2)
            MegaTransform_FreeTag(ANIM_TAG_GEM_1);
        if (gTasks[taskId].data[14] & 4)
            MegaTransform_FreeTag(ANIM_TAG_ELECTRICITY);
        gTasks[taskId].data[14] &= ~6;
        gTasks[taskId].data[14] |=
            MegaTransform_LoadTag(ANIM_TAG_GRAY_SMOKE, 8);
        if (GetSpriteTileStartByTag(EDU_MEGA_TAG_SYMBOL) == 0xFFFF)
        {
            LoadSpriteSheet(&sMegaSymbolSheet);
            gTasks[taskId].data[14] |= 16;
        }
        if (IndexOfSpritePaletteTag(EDU_MEGA_TAG_SYMBOL) == 0xFF)
        {
            LoadSpritePalette(&sMegaSymbolPalette);
            gTasks[taskId].data[14] |= 16;
        }

        MegaTransform_CreateSprite(&sMegaSymbolTemplate, x, y - 36,
                                   taskId, 24);
        for (i = 0; i < 3; i++)
        {
            spriteId = MegaTransform_CreateSprite(
                &sMegaSmokeTemplate, x, y + 8, taskId, 36);
            if (spriteId != MAX_SPRITES)
                gSprites[spriteId].sMegaAngle = i * 85;
        }
        // Estrelas douradas em circulo sobre o mon revelado.
        for (i = 0; i < 5; i++)
        {
            spriteId = MegaTransform_CreateSprite(
                &gMiniTwinklingStarSpriteTemplate, x, y, taskId, 40);
            if (spriteId != MAX_SPRITES)
            {
                gSprites[spriteId].callback = SpriteCB_ShinyStars_Encircle;
                gSprites[spriteId].sPhase = i * 51;
                gSprites[spriteId].oam.tileNum += 4;
            }
        }
        spriteId = MegaTransform_CreateSprite(
            &gWishStarSpriteTemplate, x, y, taskId, 40);
        if (spriteId != MAX_SPRITES)
            gSprites[spriteId].callback = SpriteCB_ShinyStars_Encircle;
    }

    // Shake horizontal do sprite revelado.
    if (timer >= EDU_MEGA_TRANSFORM_REVEAL_FRAME + 2
        && timer < EDU_MEGA_TRANSFORM_REVEAL_FRAME + 14)
    {
        static const s8 sShake[] = {3, -3, 3, -3, 2, -2, 2, -2, 1, -1, 1, 0};
        gSprites[gBattlerSpriteIds[battler]].x2 =
            sShake[timer - (EDU_MEGA_TRANSFORM_REVEAL_FRAME + 2)];
    }

    if (timer == EDU_MEGA_TRANSFORM_REVEAL_FRAME + 8)
        BeginNormalPaletteFade(palMask, 1, 16, 0, RGB_WHITE);

    if (timer >= 70)
        gTasks[taskId].func = Task_MegaTransform_Wait;
}

static void Task_MegaTransform_Wait(u8 taskId)
{
    u8 battler;

    // Watchdog proprio: mesmo se algum sprite nao se destruir, a
    // task termina e libera o que carregou.
    if (gTasks[taskId].tNumStars == 0 || gTasks[taskId].tTimer++ >= 110)
    {
        battler = gTasks[taskId].tBattler;
        gSprites[gBattlerSpriteIds[battler]].x2 = 0;
        if (gTasks[taskId].data[14] & 1)
            MegaTransform_FreeTag(ANIM_TAG_GOLD_STARS);
        if (gTasks[taskId].data[14] & 2)
            MegaTransform_FreeTag(ANIM_TAG_GEM_1);
        if (gTasks[taskId].data[14] & 4)
            MegaTransform_FreeTag(ANIM_TAG_ELECTRICITY);
        if (gTasks[taskId].data[14] & 8)
            MegaTransform_FreeTag(ANIM_TAG_GRAY_SMOKE);
        if (gTasks[taskId].data[14] & 16)
            MegaTransform_FreeTag(EDU_MEGA_TAG_SYMBOL);
        // Mesma invariante do shiny: terminou, marca pronto.
        gBattleSpritesDataPtr->healthBoxesData[battler].finishedShinyMonAnim = TRUE;
        DestroyTask(taskId);
    }
}

#undef sMegaLife
#undef sMegaAngle
/* === EDU_MEGA_ANIMACAO_18 END === */""".replace(
        "__SYMBOL_ARRAY__", symbol_c_array())


def fail(msg):
    sys.exit("ERRO: " + msg)


def replace_once(text, old, new, path, what):
    n = text.count(old)
    if n != 1:
        fail("ancora %s em %s: esperado 1 ocorrencia, achei %d"
             % (what, path, n))
    return text.replace(old, new, 1)


def replace_region(text, start, end, must, new, path, what):
    i = text.find(start)
    if i < 0 or text.find(start, i + 1) >= 0:
        fail("inicio de regiao %s em %s nao encontrado ou duplicado"
             % (what, path))
    j = text.find(end, i)
    if j < 0:
        fail("fim de regiao %s em %s nao encontrado" % (what, path))
    region = text[i:j + len(end)]
    for s in must:
        if s not in region:
            fail("regiao %s em %s nao contem %r (estado inesperado)"
                 % (what, path, s))
    return text[:i] + new + text[j + len(end):]


def build_new_contents(root):
    """Le tudo, valida todas as ancoras, devolve {path: novo_texto}."""
    files = {}

    def read(rel):
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            fail("arquivo ausente: %s" % rel)
        with open(p, encoding="utf-8", errors="strict") as f:
            return f.read()

    # Pre-checagens de estado (fail-high, sem escrever nada).
    charmap = read("charmap.txt")
    if "'\u00e0'" not in charmap:
        fail("charmap.txt sem o glifo do a craseado (mensagem 1)")
    anim_tags = read("include/constants/battle_anim.h")
    for tag in ("ANIM_TAG_GOLD_STARS", "ANIM_TAG_GEM_1",
                "ANIM_TAG_ELECTRICITY", "ANIM_TAG_GRAY_SMOKE"):
        if tag not in anim_tags:
            fail("%s ausente em include/constants/battle_anim.h" % tag)
    species_h = read("include/constants/species.h")
    for sp in ("SPECIES_CHARIZARD_MEGA_X", "SPECIES_CHARIZARD_MEGA_Y",
               "SPECIES_MEWTWO_MEGA_X", "SPECIES_MEWTWO_MEGA_Y",
               "SPECIES_RAYQUAZA"):
        if sp not in species_h:
            fail("%s ausente (Fatias Mega nao aplicadas?)" % sp)

    # include/battle.h
    rel = "include/battle.h"
    t = read(rel)
    if "megaTransformTimer" not in t:
        fail("megaTransformTimer ausente em %s (1.7.3 nao aplicada?)" % rel)
    t = replace_once(t, BATTLE_H_FIELDS_OLD, BATTLE_H_FIELDS_NEW, rel,
                     "campos BattleStruct")
    t = replace_once(t, BATTLE_H_DECL_OLD, BATTLE_H_DECL_NEW, rel,
                     "declaracao TryMegaEvolutionAnimation")
    files[rel] = t

    # include/constants/battle_string_ids.h
    rel = "include/constants/battle_string_ids.h"
    t = read(rel)
    t = replace_once(t, STRING_IDS_OLD, STRING_IDS_NEW, rel,
                     "STRINGIDs 386-388")
    files[rel] = t

    # src/battle_message.c
    rel = "src/battle_message.c"
    t = read(rel)
    t = replace_once(t, BATTLE_MSG_STRINGS_OLD, BATTLE_MSG_STRINGS_NEW,
                     rel, "strings Mega")
    t = replace_once(t, BATTLE_MSG_TABLE_OLD, BATTLE_MSG_TABLE_NEW,
                     rel, "tabela de strings Mega")
    files[rel] = t

    # src/battle_util.c
    rel = "src/battle_util.c"
    t = read(rel)
    t = replace_once(t, BATTLE_UTIL_INCLUDE_OLD, BATTLE_UTIL_INCLUDE_NEW,
                     rel, "include data.h")
    block_new = BATTLE_UTIL_BLOCK_NEW.replace(
        BATTLE_UTIL_SUFFIX_ANCHOR, BATTLE_UTIL_SUFFIX, 1)
    t = replace_once(t, BATTLE_UTIL_BLOCK_OLD, block_new, rel,
                     "bloco maquina de fases")
    t = replace_once(t, BATTLE_UTIL_STALL_OLD, BATTLE_UTIL_STALL_NEW,
                     rel, "stall/fases em HandleAction_UseMove")
    t = replace_region(t, BATTLE_UTIL_REGION_START, BATTLE_UTIL_REGION_END,
                       BATTLE_UTIL_REGION_MUST, BATTLE_UTIL_REGION_NEW,
                       rel, "bloco da Mega em HandleAction_UseMove")
    files[rel] = t

    # src/battle_anim_throw.c
    rel = "src/battle_anim_throw.c"
    t = read(rel)
    # Declaracoes antecipadas: a task usa MegaTransform_LoadTag, que e
    # definida no bloco novo (depois de TryMegaEvolutionAnimation).
    t = replace_once(
        t, ANIM_DECL_OLD,
        ANIM_DECL_OLD + "\nstatic u8 MegaTransform_LoadTag(u16, u8);"
        " // EDU_MEGA_ANIMACAO_18",
        rel, "forward decl MegaTransform_LoadTag")
    t = replace_region(t, ANIM_TRY_START, ANIM_TRY_END, ANIM_TRY_MUST,
                       ANIM_TRY_NEW + "\n\nstatic void Task_ShinyStars(u8 taskId)",
                       rel, "TryMegaEvolutionAnimation")
    t = replace_region(t, ANIM_BLOCK_START, ANIM_BLOCK_END, ANIM_BLOCK_MUST,
                       anim_block_new(), rel, "bloco Task_MegaTransform")
    files[rel] = t

    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="raiz da COPIA da arvore do jogo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = args.root
    if not os.path.isdir(root):
        fail("raiz nao existe: %s" % root)

    # Idempotencia: marcador presente em todos os arquivos tocados.
    touched = ["include/battle.h",
               "include/constants/battle_string_ids.h",
               "src/battle_message.c",
               "src/battle_util.c",
               "src/battle_anim_throw.c"]
    present = []
    for rel in touched:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            fail("arquivo ausente: %s" % rel)
        with open(p, encoding="utf-8", errors="strict") as f:
            present.append(MARKER in f.read())
    if all(present):
        print("SKIP: animacao + mensagens da Mega ja aplicadas (%s)."
              % MARKER)
        return
    if any(present):
        fail("aplicacao parcial detectada (%s em parte dos arquivos); "
             "revisar manualmente, nada foi escrito" % MARKER)

    files = build_new_contents(root)  # valida tudo antes de escrever
    for rel in touched:
        print("WRITE: %s" % rel)
    if args.check:
        print("CHECK: a arvore mudaria (%d arquivos)." % len(files))
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito.")
        return
    for rel, text in files.items():
        with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
            f.write(text)
    print("Aplicado em %s" % root)


if __name__ == "__main__":
    main()
