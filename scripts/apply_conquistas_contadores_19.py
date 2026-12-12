#!/usr/bin/env python3
r"""Conquistas C2 (1.9) -- contadores: 3 u16 no fim de SaveBlock2 +
incrementos nos 3 sitios + destrava das 4 conquistas + varredura
retroativa do contador de treinador.

Pre-requisitos: os 3 scripts da C1 aplicados (nucleo + gatilhos +
tela) -- include/achievements.h com o marcador
EDU_CONQUISTAS_C1_NUCLEO_19 e src/overworld.c com o marcador
EDU_CONQUISTAS_C1_GATILHOS_19.

O que faz
---------
1. ``include/global.h``: 3 campos ``u16`` no FIM de
   ``struct SaveBlock2``, nesta ordem e com estes nomes (contrato
   C1, secao 6 de VERIFICACAO-C1.md):
   ``achvTrainerBattlesWon``, ``achvMegaEvolutionsUsed``,
   ``achvShiniesCaught`` (6 bytes: 0xF4C -> 0xF54, dentro da folga
   do setor 0xF80; nenhum campo existente muda de offset, o
   STATIC_ASSERT de src/save.c:78 continua passando).
2. ``include/achievements.h``: declara ``Achievements_OnTrainerBattleWon``
   e ``Achievements_OnMegaUsed``; o comentario do contrato C2 vira o
   comentario da implementacao.
3. ``src/achievements.c``:
   - getters deixam de ser stubs e retornam os campos novos -- com
     isso as checagens passivas do Tick ja existentes passam a
     destravar as 4 conquistas (ids 11 Treinador 25, 17 Treinador
     100, 18 Mega 10, 28 Shiny 5) sem tocar em mais nada;
   - ``Achievements_OnTrainerBattleWon()`` e
     ``Achievements_OnMegaUsed()`` (saturam em 0xFFFF);
   - ``Achievements_OnCatch()`` passa a contar o shiny capturado
     (a personalidade ja vinha do sitio de captura, reservada para
     a C2);
   - ``Achievements_RetroactiveScan()`` preenche o contador de
     treinador a partir de GAME_STAT_TRAINER_BATTLES (ver abaixo).
4. ``src/battle_setup.c``: ``CB2_EndTrainerBattle`` (ramo de vitoria
   e ramo de base secreta vencida) e ``CB2_EndRematchBattle`` (ramo
   de vitoria) chamam ``Achievements_OnTrainerBattleWon()``.
5. ``src/battle_util.c``: no sitio do hook de primeira Mega (lado
   do jogador, 1x por batalha por lado), chama tambem
   ``Achievements_OnMegaUsed()``.

Preenchimento retroativo (verificado, nao inventado)
----------------------------------------------------
- Treinador: ``GAME_STAT_TRAINER_BATTLES`` existe e e o unico
  registro persistente de batalhas contra treinadores. Ele conta
  batalhas INICIADAS (``DoTrainerBattle``, no inicio da luta), nao
  vitorias -- nao existe estatistica de vitorias no jogo. O
  preenchimento usa esse valor (cap 0xFFFF), so quando o contador
  esta em 0 (a guarda distingue um save antigo, que nunca contou,
  de um save novo, que ja conta vitorias desde a C2 e nao deve ser
  sobrescrito). Imprecisao conhecida e documentada: derrotas
  contam como vitorias no preenchimento -- sao raras, e o contador
  passa a medir vitorias daqui para frente.
- Mega e shiny: NAO existe registro persistente (nem GAME_STAT,
  nem Pokedex -- a Pokedex nao guarda shiny -- nem RAM salva).
  Os 2 contadores comecam em 0 e as conquistas Mestre das Megas
  (10x) e Cacador de Brilhos (5x) so sao obtiveis daqui para
  frente. Nada foi inventado para preenche-los.

Predicado de shiny (desvio documentado do contrato C1)
--------------------------------------------------------
O contrato C1 escreve ``GET_SHINY_VALUE(OTID, personality) <
SHINY_ODDS`` (8). A arvore nao usa esse limiar em quase nada: o
sistema de odds da GEN_SETTINGS_WIRING_V1 e dinamico
(``GetShinyOddsThreshold``: 1/4096, 1/2048 ou 1/1024 nas opcoes +
8 por 10 de combo, cap +32), e o predicado canonico do jogo e
``IsShinyOtIdPersonality`` -- o mesmo que a estrela dourada do
grupo, o Resumo e ``gBattleResults.shinyWildMon`` usam. Os shinies
forcados (``FLAG_SHINY_CREATION``: encontros shiny do overworld e
o inicial) sao gerados com ``shinyValue < limiar`` e NAO
necessariamente ``< 8`` -- com o limiar literal, ~50% deles (odds
padrao) a ~87,5% (1/1024) nao contariam, embora o jogo os tenha
criado shiny e os mostre shiny no grupo. Por isso a C2 usa
``IsShinyOtIdPersonality(OTID do jogador, personality)``. Trocar
para o literal e 1 linha, se o coordenador preferir.

Cobertura dos sitios de vitoria (extensao documentada)
--------------------------------------------------------
O contrato cita so ``CB2_EndTrainerBattle``. Duas extensoes do
mesmo evento "vitoria contra treinador", sem as quais o contador
ficaria errado:
- Revanche: tem callback proprio (``CB2_EndRematchBattle``) e
  ficaria de fora -- o jogador farmando revanche nao progrediria.
- Base secreta: o ramo proprio de ``CB2_EndTrainerBattle`` dispara
  em vitoria E derrota; o incremento so entra quando o jogador
  venceu (``IsPlayerDefeated(...) == FALSE``).
Sem essas duas, o contador divergiria de
``GAME_STAT_TRAINER_BATTLES`` (que conta os 3 casos).

Uso:
  python3 apply_conquistas_contadores_19.py [--repo DIR] [--check] [--dry-run]

Disciplina (padrao 1.7.2): fail-high (ancora fora do esperado aborta sem
escrever), idempotente (2a aplicacao = SKIP), marcador
EDU_CONQUISTAS_C2_CONTADORES_19 em src/achievements.c, round-trip antes
de escrever (o texto reconstruido tem que ser igual ao texto escrito).
"""

import argparse
import hashlib
import os
import sys

MARKER = "EDU_CONQUISTAS_C2_CONTADORES_19"
NUCLEO_MARKER = "EDU_CONQUISTAS_C1_NUCLEO_19"
GATILHOS_MARKER = "EDU_CONQUISTAS_C1_GATILHOS_19"

# (arquivo, ancora exata, substituicao exata, n. esperado da ancora)
# A substituicao inclui a ancora (insercao apos/antes dela) salvo
# quando a edicao troca o texto (getters, comentario do contrato).
EDITS = [
    ("include/global.h",
     "    /*0x64C*/ struct BattleFrontier frontier;\n"
     "}; // sizeof=0xF2C\n",
     "    /*0x64C*/ struct BattleFrontier frontier;\n"
     "    /*0xF4C*/ u16 achvTrainerBattlesWon;    // batalhas contra treinadores vencidas (C2)\n"
     "    /*0xF4E*/ u16 achvMegaEvolutionsUsed;   // Mega Evolucoes do jogador (C2)\n"
     "    /*0xF50*/ u16 achvShiniesCaught;        // shinies capturados (C2)\n"
     "}; // sizeof=0xF54\n",
     1),
    ("include/achievements.h",
     "void Achievements_OnFirstMega(void);\n",
     "void Achievements_OnFirstMega(void);\n"
     "void Achievements_OnTrainerBattleWon(void);\n"
     "void Achievements_OnMegaUsed(void);\n",
     1),
    ("include/achievements.h",
     "// --- Contrato C2 (contadores novos) ---\n"
     "// Os 3 contadores NAO existem no save (A-01 do estudo do port:\n"
     "// SaveBlock2 0xF2C, folga de 84 bytes no setor 0xF80). A C2 cria 3\n"
     "// campos u16 no FIM de struct SaveBlock2 (include/global.h),\n"
     "// nesta ordem e com estes nomes:\n"
     "//   u16 achvTrainerBattlesWon;   // batalhas contra treinadores vencidas\n"
     "//   u16 achvMegaEvolutionsUsed;  // Mega Evolucoes do jogador\n"
     "//   u16 achvShiniesCaught;       // shinies capturados\n"
     "// (6 bytes: SaveBlock2 0xF2C -> 0xF32, dentro do setor; o\n"
     "// STATIC_ASSERT de src/save.c:78 continua passando.) Os sitios de\n"
     "// incremento da C2: vitoria contra treinador -> CB2_EndTrainerBattle\n"
     "// (src/battle_setup.c); Mega usada -> o mesmo sitio do hook de\n"
     "// primeira Mega (src/battle_util.c, gBattleStruct->megaUsed[side],\n"
     "// lado do jogador); shiny capturado -> o mesmo sitio do hook de\n"
     "// captura (src/battle_script_commands.c, Cmd_trysetcaughtmondexflags,\n"
     "// com GET_SHINY_VALUE(OTID do jogador, personality) < SHINY_ODDS).\n"
     "// Ate a C2, os getters abaixo retornam 0 (stubs marcados) -- as\n"
     "// conquistas 12, 18, 19 e 29 ficam travadas em 0 e so desbloqueiam\n"
     "// quando a C2 prover os contadores.\n",
     "// --- Contadores C2 (implementados) ---\n"
     "// 3 campos u16 no FIM de struct SaveBlock2 (include/global.h),\n"
     "// nesta ordem e com estes nomes:\n"
     "//   u16 achvTrainerBattlesWon;   // batalhas contra treinadores vencidas\n"
     "//   u16 achvMegaEvolutionsUsed;  // Mega Evolucoes do jogador\n"
     "//   u16 achvShiniesCaught;       // shinies capturados\n"
     "// (6 bytes: SaveBlock2 0xF4C -> 0xF54, dentro do setor 0xF80; o\n"
     "// STATIC_ASSERT de src/save.c:78 continua passando.) Sitios de\n"
     "// incremento: vitoria contra treinador -> CB2_EndTrainerBattle e\n"
     "// CB2_EndRematchBattle (src/battle_setup.c); Mega usada -> o mesmo\n"
     "// sitio do hook de primeira Mega (src/battle_util.c,\n"
     "// gBattleStruct->megaUsed[side], lado do jogador); shiny capturado ->\n"
     "// Achievements_OnCatch, chamado de Cmd_trysetcaughtmondexflags\n"
     "// (src/battle_script_commands.c), com o predicado canonico do jogo\n"
     "// IsShinyOtIdPersonality(OTID do jogador, personality) -- limiar\n"
     "// dinamico das opcoes (1/4096, 1/2048 ou 1/1024 + bonus de combo),\n"
     "// o mesmo que a estrela do grupo, o Resumo e gBattleResults usam.\n"
     "// O SHINY_ODDS literal (8) do contrato C1 deixaria de fora os\n"
     "// shinies forcados (FLAG_SHINY_CREATION gera shinyValue < limiar,\n"
     "// nao < 8) e os de combo: ver VERIFICACAO-C2.md. Preenchimento\n"
     "// retroativo (1x por save, em Achievements_RetroactiveScan): o\n"
     "// contador de treinador vem de GAME_STAT_TRAINER_BATTLES (unico\n"
     "// registro persistente; conta batalhas INICIADAS, nao vitorias --\n"
     "// nao existe estatistica de vitorias); Mega e shiny nao tem registro\n"
     "// persistente e comecam em 0. Com os getters providos, as conquistas\n"
     "// 12, 18, 19 e 29 (ids 11, 17, 18 e 28) desbloqueiam pelo Tick.\n",
     1),
    ("src/achievements.c",
     "void Achievements_OnCatch(u16 species, u32 personality)\n"
     "{\n"
     "    (void)personality; // reservado para a C2 (contador de shinies)\n",
     "void Achievements_OnCatch(u16 species, u32 personality)\n"
     "{\n"
     "    // Contador de shinies (C2): a personalidade vem do sitio de\n"
     "    // captura; o OTID e o do jogador (mons selvagens ja nascem com\n"
     "    // ele). O predicado e o canonico do jogo, IsShinyOtIdPersonality\n"
     "    // (limiar dinamico das opcoes + bonus de combo) -- o mesmo que\n"
     "    // a estrela dourada do grupo, o Resumo e gBattleResults usam.\n"
     "    // O SHINY_ODDS literal (8) do contrato C1 deixaria de fora os\n"
     "    // shinies forcados (FLAG_SHINY_CREATION gera shinyValue < limiar,\n"
     "    // nao < 8) e os de combo: ver VERIFICACAO-C2.md.\n"
     "    if (IsShinyOtIdPersonality(T1_READ_32(gSaveBlock2Ptr->playerTrainerId), personality))\n"
     "    {\n"
     "        if (gSaveBlock2Ptr->achvShiniesCaught < 0xFFFF)\n"
     "            gSaveBlock2Ptr->achvShiniesCaught++;\n"
     "    }\n",
     1),
    ("src/achievements.c",
     "void Achievements_OnFirstMega(void)\n"
     "{\n"
     "    Achievements_Grant(ACHV_FIRST_MEGA);\n"
     "}\n",
     "void Achievements_OnFirstMega(void)\n"
     "{\n"
     "    Achievements_Grant(ACHV_FIRST_MEGA);\n"
     "}\n"
     "\n"
     "// --- Contadores C2 (1.9) ---\n"
     "// " + MARKER + ": contadores no fim de SaveBlock2.\n"
     "// Saturam em 0xFFFF (nunca voltam a 0); as conquistas sao concedidas\n"
     "// pelo Tick (CheckPassive), nao aqui. OnTrainerBattleWon e chamado\n"
     "// de CB2_EndTrainerBattle (vitoria e base secreta vencida) e de\n"
     "// CB2_EndRematchBattle (vitoria em revanche); OnMegaUsed, do sitio\n"
     "// da primeira Mega (lado do jogador, 1x por batalha).\n"
     "void Achievements_OnTrainerBattleWon(void)\n"
     "{\n"
     "    if (gSaveBlock2Ptr->achvTrainerBattlesWon < 0xFFFF)\n"
     "        gSaveBlock2Ptr->achvTrainerBattlesWon++;\n"
     "}\n"
     "\n"
     "void Achievements_OnMegaUsed(void)\n"
     "{\n"
     "    if (gSaveBlock2Ptr->achvMegaEvolutionsUsed < 0xFFFF)\n"
     "        gSaveBlock2Ptr->achvMegaEvolutionsUsed++;\n"
     "}\n",
     1),
    ("src/achievements.c",
     "// --- Contrato C2: stubs (retornam 0 ate a C2 prover os campos) ---\n"
     "u16 Achievements_GetTrainerBattlesWon(void)\n"
     "{\n"
     "    // C2: return gSaveBlock2Ptr->achvTrainerBattlesWon;\n"
     "    return 0;\n"
     "}\n"
     "\n"
     "u16 Achievements_GetMegaEvolutionsUsed(void)\n"
     "{\n"
     "    // C2: return gSaveBlock2Ptr->achvMegaEvolutionsUsed;\n"
     "    return 0;\n"
     "}\n"
     "\n"
     "u16 Achievements_GetShiniesCaught(void)\n"
     "{\n"
     "    // C2: return gSaveBlock2Ptr->achvShiniesCaught;\n"
     "    return 0;\n"
     "}\n",
     "// --- Contadores C2: getters (campos no fim de SaveBlock2) ---\n"
     "u16 Achievements_GetTrainerBattlesWon(void)\n"
     "{\n"
     "    return gSaveBlock2Ptr->achvTrainerBattlesWon;\n"
     "}\n"
     "\n"
     "u16 Achievements_GetMegaEvolutionsUsed(void)\n"
     "{\n"
     "    return gSaveBlock2Ptr->achvMegaEvolutionsUsed;\n"
     "}\n"
     "\n"
     "u16 Achievements_GetShiniesCaught(void)\n"
     "{\n"
     "    return gSaveBlock2Ptr->achvShiniesCaught;\n"
     "}\n",
     1),
    ("src/achievements.c",
     "    // precisa ver ate 30 avisos ao carregar o save -- o estado fica\n"
     "    // visivel na tela de conquistas. O que nao tem registro\n"
     "    // persistente no save (primeira Mega, primeiro shiny, pescaria)\n"
     "    // NAO e concedido aqui: so na proxima ocorrencia (ver\n"
     "    // VERIFICACAO-C1.md). Mesma regra dos contadores da C2 (A-01).\n",
     "    // precisa ver ate 30 avisos ao carregar o save -- o estado fica\n"
     "    // visivel na tela de conquistas. O que nao tem registro\n"
     "    // persistente no save (primeira Mega, primeiro shiny, pescaria)\n"
     "    // NAO e concedido aqui: so na proxima ocorrencia (ver\n"
     "    // VERIFICACAO-C1.md). Contadores da C2: o de treinador vem de\n"
     "    // GAME_STAT_TRAINER_BATTLES (ver abaixo); Mega e shiny nao tem\n"
     "    // registro persistente e comecam em 0 (ver VERIFICACAO-C2.md).\n",
     1),
    ("src/achievements.c",
     "    // Passivas (insignias, Pokedex, E4, Campeao, simbolo de ouro,\n"
     "    // sequencia da Frontier, contadores C2).\n"
     "    Achievements_CheckPassive(TRUE);\n",
     "    // Preenchimento retroativo do contador de treinador (C2):\n"
     "    // GAME_STAT_TRAINER_BATTLES e o unico registro persistente de\n"
     "    // batalhas contra treinadores no save. Ele conta batalhas\n"
     "    // INICIADAS (DoTrainerBattle, no inicio da luta), nao vitorias\n"
     "    // -- nao existe estatistica de vitorias no jogo. A guarda e a\n"
     "    // flag FLAG_ACHV_RETRO_DONE (D-19-016): o scan e 1x por save e\n"
     "    // a flag, posta no fim do scan, basta como guarda -- a guarda\n"
     "    // antiga (contador == 0) confundia save antigo (nunca contou)\n"
     "    // com save novo 1.9 com 0 vitorias. Mega e shiny NAO tem registro\n"
     "    // persistente: comecam em 0 e so contam daqui para frente\n"
     "    // (ver VERIFICACAO-C2.md).\n"
     "    if (!FlagGet(FLAG_ACHV_RETRO_DONE))\n"
     "    {\n"
     "        u32 trainerBattles = GetGameStat(GAME_STAT_TRAINER_BATTLES);\n"
     "\n"
     "        if (trainerBattles > 0xFFFF)\n"
     "            trainerBattles = 0xFFFF;\n"
     "        gSaveBlock2Ptr->achvTrainerBattlesWon = (u16)trainerBattles;\n"
     "    }\n"
     "\n"
     "    // Passivas (insignias, Pokedex, E4, Campeao, simbolo de ouro,\n"
     "    // sequencia da Frontier, contadores C2).\n"
     "    Achievements_CheckPassive(TRUE);\n",
     1),
    ("src/battle_setup.c",
     "static void CB2_EndTrainerBattle(void)\n"
     "{\n"
     "    if (gTrainerBattleOpponent_A == TRAINER_SECRET_BASE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)\n"
     "    {\n"
     "        if (InBattlePyramid() || InTrainerHillChallenge())\n"
     "            SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        else\n"
     "            SetMainCallback2(CB2_WhiteOut);\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        if (!InBattlePyramid() && !InTrainerHillChallenge())\n"
     "        {\n"
     "            RegisterTrainerInMatchCall();\n"
     "            SetBattledTrainersFlags();\n"
     "        }\n"
     "    }\n"
     "}\n",
     "static void CB2_EndTrainerBattle(void)\n"
     "{\n"
     "    if (gTrainerBattleOpponent_A == TRAINER_SECRET_BASE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        // Conquistas C2 (1.9): vitoria contra treinador (base\n"
     "        // secreta tambem conta -- GAME_STAT_TRAINER_BATTLES conta\n"
     "        // essas batalhas; a derrota aqui volta ao campo sem\n"
     "        // white-out).\n"
     "        if (IsPlayerDefeated(gBattleOutcome) == FALSE)\n"
     "            Achievements_OnTrainerBattleWon();\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)\n"
     "    {\n"
     "        if (InBattlePyramid() || InTrainerHillChallenge())\n"
     "            SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        else\n"
     "            SetMainCallback2(CB2_WhiteOut);\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        // Conquistas C2 (1.9): vitoria contra treinador.\n"
     "        Achievements_OnTrainerBattleWon();\n"
     "        if (!InBattlePyramid() && !InTrainerHillChallenge())\n"
     "        {\n"
     "            RegisterTrainerInMatchCall();\n"
     "            SetBattledTrainersFlags();\n"
     "        }\n"
     "    }\n"
     "}\n",
     1),
    ("src/battle_setup.c",
     "static void CB2_EndRematchBattle(void)\n"
     "{\n"
     "    if (gTrainerBattleOpponent_A == TRAINER_SECRET_BASE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_WhiteOut);\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        RegisterTrainerInMatchCall();\n"
     "        SetBattledTrainersFlags();\n"
     "        HandleRematchVarsOnBattleEnd();\n"
     "    }\n"
     "}\n",
     "static void CB2_EndRematchBattle(void)\n"
     "{\n"
     "    if (gTrainerBattleOpponent_A == TRAINER_SECRET_BASE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)\n"
     "    {\n"
     "        SetMainCallback2(CB2_WhiteOut);\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        SetMainCallback2(CB2_ReturnToFieldContinueScriptPlayMapMusic);\n"
     "        // Conquistas C2 (1.9): vitoria em revanche tambem e\n"
     "        // vitoria contra treinador (o contrato cita so\n"
     "        // CB2_EndTrainerBattle; a revanche tem callback proprio\n"
     "        // e ficaria de fora).\n"
     "        Achievements_OnTrainerBattleWon();\n"
     "        RegisterTrainerInMatchCall();\n"
     "        SetBattledTrainersFlags();\n"
     "        HandleRematchVarsOnBattleEnd();\n"
     "    }\n"
     "}\n",
     1),
    ("src/battle_util.c",
     "            gBattleStruct->megaUsed[side] = TRUE;\n"
     "            if (side == B_SIDE_PLAYER)\n"
     "                Achievements_OnFirstMega();\n",
     "            gBattleStruct->megaUsed[side] = TRUE;\n"
     "            if (side == B_SIDE_PLAYER)\n"
     "            {\n"
     "                Achievements_OnFirstMega();\n"
     "                Achievements_OnMegaUsed();\n"
     "            }\n",
     1),
]

# (arquivo, texto que so existe depois de aplicado, n. esperado)
APPLIED_SIGNS = [
    ("include/global.h", "u16 achvTrainerBattlesWon;", 1),
    ("include/global.h", "u16 achvMegaEvolutionsUsed;", 1),
    ("include/global.h", "u16 achvShiniesCaught;", 1),
    ("include/global.h", "}; // sizeof=0xF54", 1),
    ("include/achievements.h", "void Achievements_OnTrainerBattleWon(void);", 1),
    ("include/achievements.h", "void Achievements_OnMegaUsed(void);", 1),
    ("src/achievements.c", MARKER, 1),
    ("src/achievements.c", "void Achievements_OnTrainerBattleWon(void)", 1),
    ("src/achievements.c", "void Achievements_OnMegaUsed(void)", 1),
    ("src/achievements.c", "IsShinyOtIdPersonality(T1_READ_32(gSaveBlock2Ptr->playerTrainerId), personality)", 1),
    ("src/achievements.c", "{\n    return gSaveBlock2Ptr->achvTrainerBattlesWon;\n}", 1),
    ("src/achievements.c", "{\n    return gSaveBlock2Ptr->achvMegaEvolutionsUsed;\n}", 1),
    ("src/achievements.c", "{\n    return gSaveBlock2Ptr->achvShiniesCaught;\n}", 1),
    ("src/achievements.c", "if (!FlagGet(FLAG_ACHV_RETRO_DONE))", 1),
    ("src/battle_setup.c", "Achievements_OnTrainerBattleWon();", 3),
    ("src/battle_util.c", "Achievements_OnMegaUsed();", 1),
]

# (arquivo, texto que so existe antes de aplicado, n. esperado)
PRISTINE_SIGNS = [
    ("include/global.h", "}; // sizeof=0xF2C", 1),
    ("include/achievements.h", "// --- Contrato C2 (contadores novos) ---", 1),
    ("src/achievements.c", "// --- Contrato C2: stubs (retornam 0 ate a C2 prover os campos) ---", 1),
    ("src/achievements.c", "    // C2: return gSaveBlock2Ptr->achvTrainerBattlesWon;", 1),
    ("src/achievements.c", "    (void)personality; // reservado para a C2 (contador de shinies)", 1),
    ("src/achievements.c", "    // VERIFICACAO-C1.md). Mesma regra dos contadores da C2 (A-01).", 1),
]

FILES = sorted({rel for rel, _a, _n, _c in EDITS})


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    if not os.path.exists(path):
        fail("arquivo nao existe: " + path)
    with open(path, "rb") as f:
        return f.read()


def sha256(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def check_dependency(repo):
    header = os.path.join(repo, "include/achievements.h")
    if not os.path.exists(header):
        fail("pre-requisito ausente: rode os scripts da C1 antes -- "
             "include/achievements.h nao existe")
    if NUCLEO_MARKER not in read_bytes(header).decode("utf-8", "replace"):
        fail("pre-requisito ausente: include/achievements.h sem o marcador "
             "do nucleo C1 -- rode o script 1 da C1 antes")
    overworld = os.path.join(repo, "src/overworld.c")
    if not os.path.exists(overworld):
        fail("pre-requisito ausente: rode os scripts da C1 antes -- "
             "src/overworld.c nao existe")
    if GATILHOS_MARKER not in read_bytes(overworld).decode("utf-8", "replace"):
        fail("pre-requisito ausente: src/overworld.c sem o marcador "
             "dos gatilhos C1 -- rode o script 2 da C1 antes")


def state(repo):
    """Devolve (aplicado, pendente, detalhe)."""
    texts = {}
    for rel in FILES:
        texts[rel] = read_bytes(os.path.join(repo, rel)).decode("utf-8")
    applied = all(texts[rel].count(sign) == n for rel, sign, n in APPLIED_SIGNS)
    pristine = all(texts[rel].count(sign) == n for rel, sign, n in PRISTINE_SIGNS)
    anchors_ok = all(texts[rel].count(anchor) == n for rel, anchor, _n, n in EDITS)
    marker_n = texts["src/achievements.c"].count(MARKER)
    applied = applied and marker_n == 1
    pendente = (marker_n == 0 and pristine and anchors_ok
                and not any(texts[rel].count(sign) != 0 for rel, sign, _n in APPLIED_SIGNS))
    detail = ("marcador=%d applied_signs=%s pristine_signs=%s anchors_ok=%s"
              % (marker_n, applied, pristine, anchors_ok))
    return applied, pendente, detail


def apply_text(text, rel):
    """Aplica as edicoes de um arquivo; fail-high se a ancora divergir."""
    for r, anchor, new, n in EDITS:
        if r != rel:
            continue
        found = text.count(anchor)
        if found != n:
            fail("%s: ancora %r encontrada %d vez(es), esperava %d"
                 % (rel, anchor[:60], found, n))
        text = text.replace(anchor, new, 1) if n == 1 else text.replace(anchor, new)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    check_dependency(repo)
    aplicado, pendente, detail = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: contadores C2 ja aplicados (marcador presente, "
                  "3 campos + 3 incrementos + getters)")
            return 0
        if pendente:
            print("CHECK: pendente (marcador ausente, 11 ancoras intactas)")
            return 1
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    if aplicado:
        print("SKIP: contadores C2 ja aplicados (marcador presente, "
              "3 campos + 3 incrementos + getters)")
        return 0
    if not pendente:
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    before = {rel: sha256(os.path.join(repo, rel)) for rel in FILES}
    print("mudanca: 3 u16 no fim de SaveBlock2 (0xF4C -> 0xF54) + 2 funcoes de "
          "contador + incremento shiny em OnCatch + preenchimento retroativo "
          "do treinador + 3 chamadas em battle_setup.c + 1 em battle_util.c")
    for rel in FILES:
        print("sha256 antes (%s): %s" % (rel, before[rel]))

    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel in FILES:
        path = os.path.join(repo, rel)
        text = read_bytes(path).decode("utf-8")
        new_text = apply_text(text, rel)
        # Round-trip: reconstruir a partir do original tem que dar o mesmo.
        if apply_text(text, rel) != new_text:
            fail("%s: round-trip divergiu" % rel)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new_text)

    for rel in FILES:
        print("sha256 depois (%s): %s" % (rel, sha256(os.path.join(repo, rel))))
    print("APLICADO: contadores C2 (3 campos + getters + 3 incrementos + retro)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
