#!/usr/bin/env python3
"""
apply_tutorial_objetivo_mapa_18.py - Modulo de objetivos + marcador no Town Map
(1.8, fase 1 do tutorial, item B).

Pedido do Eduardo (2026-12-11 00:48 BRT, aprovado 00:53 BRT): o jogo ficar
"redondinho" para quem esta comecando — uma seta (ou outro marcador)
indicando para onde ir. Design em
grafica-18/scratch-tutorial-seta/DESIGN-TUTORIAL-SETA.md (§3, §4, §5).
Este script faz o item B da fase 1: a tabela unica de objetivos (fonte da
verdade para os outros agentes da fase 1) + o marcador no Town Map.

O QUE FAZ (2 entregas num so script):
  1. Modulo compartilhado NOVO (dono: este script; nenhum outro agente toca):
     - include/tutorial_objective.h
     - src/tutorial_objective.c
     Interface EXATA (contrato com os outros 3 agentes da fase 1 — nao mudar
     os nomes): TUTORIAL_OBJECTIVE_NONE (0xFF), struct TutorialObjective
     { u16 mapSection; const u8 *text; }, GetCurrentObjectiveId() (0..12 ou
     NONE), GetCurrentObjective() (NULL quando none), TutorialHintsEnabled(),
     Special_TutorialGetObjective() (poe o id em VAR_RESULT 0x800D e tambem
     o devolve; uso: `specialvar VAR_RESULT, Special_TutorialGetObjective`).
     Com o toggle de dicas OFF, GetCurrentObjectiveId() devolve NONE (0xFF)
     — o Guia cai na fala generica e o marcador some. Sem o toggle aplicado
     (pin puro), TutorialHintsEnabled() devolve TRUE via #ifdef.
     A tabela percorre os 13 marcos do design §4 em ordem de prioridade,
     usando SO flags que ja existem (todas conferidas em
     include/constants/flags.h do pin) + 1 var existente
     (VAR_SKY_PILLAR_STATE, include/constants/vars.h — correcao bug A). Sem campo novo de save: o objetivo e
     derivado das flags; o unico estado e o toggle de opcoes (do agente de
     opcoes). Tabela em ROM, estado em RAM minimo (nada alem do sprite do
     marcador, em region_map.c).
  2. Marcador no Town Map (src/region_map.c, SO este arquivo de render):
     um sprite com o grafico do cursor do mapa (caixa 16x16 piscando — tile
     e icone que ja existem; NENHUMA arte nova) sobre o centro da secao de
     destino (mapSection do objetivo atual), SOMENTE quando
     TutorialHintsEnabled() for verdadeiro. O gancho fica em
     LoadRegionMapGfx (fim da inicializacao) e a limpeza em
     FreeRegionMapIconResources; nada no render existente muda.
     Cobertura (verificada no pin):
       - COBRE o Town Map principal E o mapa de parede do Centro Pokemon:
         os dois sao a MESMA tela (FieldInitRegionMap, field_region_map.c —
         o mapa de parede que o Eduardo mostrou no video da Soul Gold e o
         mesmo conceito) e passam por LoadRegionMapGfx com bgManaged == FALSE
         e sFlyMap == NULL. O gancho nao distingue os dois — e nao precisa.
       - NAO COBRE o mapa do PokeNav (pokenav_region_map.c, bgManaged ==
         TRUE), o mapa de Fly (sFlyMap != NULL — tela de escolher destino
         de voo; o marcador competiria com os icones de voo) nem a tela de
         area da Dex (pokedex_area_region_map.c, nao passa por
         LoadRegionMapGfx).

COMO O TOGGLE E LIDO (dependencia do agente de opcoes):
  TutorialHintsEnabled() le a opcao EXATAMENTE como o jogo le o Exp. All
  (ver exp-all-16/apply_edu_exp_all_default_on_16.py e o leitor em
  v16-mega/scripts/apply_edu_settings_menu.py:870-872):
      OptionMenu_GetOptionValue(OPT_ID_EXP_SHARE) == OPT_BOOL_ON
  Aqui: OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) == OPT_BOOL_ON.
  O agente do toggle cria OPT_ID_TUTORIAL_HINTS seguindo o script do XP-AL
  (entrada no enum, item no menu, padrao ON). Enquanto OPT_ID_TUTORIAL_HINTS
  nao existir no pin, o #ifdef em tutorial_objective.c faz a funcao devolver
  TRUE (padrao ON, como manda o design §4) — e o modulo compila e funciona
  no pin puro, com o marcador sempre ativo.

AJUSTES DE CONDICAO DOCUMENTADOS (tabela §4, sem mudar destinos nem ordem):
  - Marco 4 (Dewford): a condicao e !FLAG_BADGE02_GET, nao so
    !FLAG_DELIVERED_STEVEN_LETTER. A carta e o ginasio do Brawly ficam os
    dois em Dewford; com a condicao literal, um jogador que entregou a carta
    mas ainda nao tem a insignia 2 seria apontado para Slateport (errado).
  - Marco 8 (Lilycove): a condicao tem teto (!FLAG_BADGE06_GET).
    CORRECAO bug B (2026-12-11, verificacao da fase 2): sem o teto, com a
    insignia 6/7 sem Orbe o objetivo ficava preso no 7 (Esconderijo Aqua,
    ja feito) em vez de Mossdeep (8) ou NONE (lacuna Mt. Pyre).
  - Marco 9 (Mossdeep): a condicao e FLAG_BADGE06_GET && !FLAG_BADGE07_GET
    (sem a clausula do Orbe). O Orbe pode ser pego em Mt. Pyre antes do
    ginasio de Mossdeep; com a clausula literal, esse jogador seria apontado
    para Sootopolis sem ter a insignia 7 (errado).
  - Marco 10 (Sootopolis): exige FLAG_BADGE07_GET alem do Orbe, pelo mesmo
    motivo (sem a insignia 7, o destino certo ainda e Mossdeep). E exige
    VAR_SKY_PILLAR_STATE < 2. CORRECAO bug A (2026-12-11, verificacao da
    fase 2, BLOQUEANTE): FLAG_LEGENDARIES_IN_SOOTOPOLIS e LIMPA na cena do
    Rayquaza (SootopolisCity/scripts.inc:556 e :609, antes da batalha), entao
    sem a guarda da var o marco 9 voltava a casar e o objetivo ficava preso
    no 9 para sempre — os objetivos 11 (Liga) e 12 (Fronteira) ficavam
    inalcancaveis. Estados da var (conferidos no pin): 0 = Rayquaza ainda
    dormindo no Pilar do Ceu; 1 = acordado (SkyPillar_Top:132); 2/3 = cena
    do Rayquaza feita (SootopolisCity:608/:555; 2 vira 3 no proximo warp).
    O teste e `< 2` (e nao `== 0`): 0 e 1 significam "cena do Rayquaza ainda
    nao feita", e o `< 2` preserva o caso raro de acordar o Rayquaza ANTES
    da Room9 (o gatilho do topo do Pilar so checa
    VAR_SKY_PILLAR_RAYQUAZA_CRY_DONE == 0, sem trava de historia): com
    SKY=1 e sem LEGENDARIES, o destino certo continua Sootopolis — e a seta
    da fase 2 ja aponta a Room9 nessa janela (objetivo 9).
  - Marco 11 (Pilar do Ceu): (LEGENDARIES || SKY_PILLAR_STATE >= 2) &&
    !FLAG_DEFEATED_RAYQUAZA. CORRECAO bug A (mesma): depois da cena do
    Rayquaza a flag esta limpa mas a var e 2/3, entao o objetivo continua no
    10 (Pilar do Ceu) ate a batalha — e a seta da fase 2 ja trata os estados
    2/3 como Pilar do Ceu (TutorialArrow_GetRouteColumn). O teste e `>= 2`
    (e nao `!= 0`), pelo mesmo caso raro acima: com SKY=1 e sem LEGENDARIES
    o objetivo continua o 9, nao o 10.
  - Marco 12 (Liga): exige FLAG_BADGE08_GET alem de !FLAG_ENTERED_ELITE_FOUR.
    Sem essa guarda, qualquer buraco da tabela (ver abaixo) apontaria para a
    Liga — e seta errada e pior que nenhuma seta (design §3.1).
  LACUNAS CONHECIDAS (a tabela §4 nao tem marco para elas; quando nenhuma
  condicao casa, GetCurrentObjectiveId() devolve NONE e o marcador some —
  nunca aponta errado):
  - Lavaridge (insignia 4): entre o marco 6 (Monte Chimney) e o marco 7
    (Petalburg, que exige a insignia 4), nao ha marco para ir a Lavaridge.
  - Pos-Rayquaza pre-insignia 8: depois de acordar o Rayquaza no Pilar do
    Ceu e antes da insignia 8, o destino certo (ginasio de Sootopolis) nao
    tem marco. (Apos a correcao do bug A, esta lacuna EXISTE de fato — antes
    o objetivo ficava preso no 9.)
  - Insignia 7 sem Orbe: com a insignia 7 mas sem ter pego o Orbe, o destino
    certo (Mt. Pyre) nao tem marco. (Apos a correcao do bug B, esta lacuna
    EXISTE de fato — antes o objetivo ficava preso no 7.)
  - Orbe precoce (insignia 5 + Orbe, sem insignia 6): o gatilho do Orbe no
    topo do Mt. Pyre e um coord trigger puro (VAR_MT_PYRE_STATE == 0, sem
    checagem de insignia) e o acesso so exige Surf (insignia 5). O destino
    certo seria Fortree (ginasio da Winona), que nao tem marco. NAO DA para
    corrigir sem mudar ids/textos: estender o marco 8 (Mossdeep) para esse
    caso apontaria para Mossdeep um jogador que ainda precisa de Fortree
    (seta errada e pior que nenhuma seta, design §3.1). Lacuna documentada.
  Decisao para a montagem da 1.8: aceitar as lacunas (marcador some nessas
  janelas curtas) ou acrescentar marcos — mas isso muda os ids 0..12 do
  contrato, entao so com acordo dos outros 3 agentes.

PRE-CONDICOES (fail-high, tudo conferido ANTES de gravar qualquer arquivo):
  - Pin Modern Emerald (d8-verify/pristine/) com src/region_map.c,
    data/specials.inc, include/constants/flags.h e
    include/constants/region_map_sections.h intactos.
  - As 7 ancoras em src/region_map.c batem exatamente 1 vez cada.
  - data/specials.inc termina com `def_special UpdateGymLeaderRematch`.
  - Todas as flags e MAPSEC_* usados existem nos headers do pin.
  - Nao existe sistema de objetivo/quest anterior (zero ocorrencias de
    "TutorialObjective" / "GetCurrentObjective" na arvore).
  - --dry-run real, --check so valida, idempotente (2a execucao detecta o
    marcador EDU_TUTORIAL_OBJECTIVE_18 e pula sem mudar nada).
  - NAO implementa a fase 2 (seta flutuante), NAO toca no repo, NAO sobe
    nada, NAO dispara CI. O Makefile ja descobre src/*.c sozinho (wildcard);
    nenhum registro extra e preciso para o .c novo.
"""

import argparse
import hashlib
import os
import sys

MARKER = "EDU_TUTORIAL_OBJECTIVE_18"

HEADER_PATH = "include/tutorial_objective.h"
SOURCE_PATH = "src/tutorial_objective.c"
REGION_MAP_C = "src/region_map.c"
SPECIALS_INC = "data/specials.inc"
FLAGS_H = "include/constants/flags.h"
VARS_H = "include/constants/vars.h"
REGION_MAP_SECTIONS_H = "include/constants/region_map_sections.h"

HEADER_CONTENT = """// tutorial_objective.h - Modulo de objetivos do tutorial (1.8, fase 1).
// EDU_TUTORIAL_OBJECTIVE_18
// Dono: agente do item B (objetivo + marcador no Town Map). Nenhum outro
// agente edita estes arquivos.
//
// Contrato (nao mudar os nomes): os outros 3 agentes da fase 1 (toggle em
// OPCOES, NPC de dica, tutorial de abertura) leem o objetivo atual por
// GetCurrentObjective() / GetCurrentObjectiveId() e usam
// Special_TutorialGetObjective em scripts.
//
// O objetivo e DERIVADO das flags de progresso (design §4): nenhum campo
// novo de save, nenhum estado guardado - so a tabela em ROM e o toggle de
// opcoes (que pertence ao agente de opcoes).
#ifndef GUARD_TUTORIAL_OBJECTIVE_H
#define GUARD_TUTORIAL_OBJECTIVE_H

#include "global.h"

#define TUTORIAL_OBJECTIVE_NONE 0xFF

struct TutorialObjective
{
    u16 mapSection;   // constante MAPSEC_* (include/constants/region_map_sections.h)
    const u8 *text;   // pt-BR sem acentos, estilo das strings existentes
};

// Id do objetivo atual: 0..12 (marcos 1..13 do design §4, em ordem), ou
// TUTORIAL_OBJECTIVE_NONE quando nenhum marco se aplica.
u8 GetCurrentObjectiveId(void);

// Objetivo atual (ponteiro para a tabela em ROM), ou NULL quando none.
const struct TutorialObjective *GetCurrentObjective(void);

// TRUE quando as dicas de objetivo estao ligadas em OPCOES (padrao ON).
// Le a opcao EXATAMENTE como o jogo le o Exp. All: atraves de
// OptionMenu_GetOptionValue(OPT_ID_...) == OPT_BOOL_ON. O toggle
// (OPT_ID_TUTORIAL_HINTS) e criado pelo agente de opcoes seguindo o script
// do XP-AL; enquanto ele nao existir no pin, o padrao e ON.
bool8 TutorialHintsEnabled(void);

// Special de script: poe o id do objetivo atual em VAR_RESULT (0x800D) e
// tambem o devolve (uso: `specialvar VAR_RESULT, Special_TutorialGetObjective`).
u16 Special_TutorialGetObjective(void);

#endif // GUARD_TUTORIAL_OBJECTIVE_H
"""

SOURCE_CONTENT = """// tutorial_objective.c - Tabela unica de objetivos do tutorial (1.8, fase 1).
// EDU_TUTORIAL_OBJECTIVE_18
// Fonte da verdade para as 3 formas da fase 1 (marcador no Town Map, NPC de
// dica, tutorial de abertura): todas leem ESTA tabela, nao ha uma tabela por
// forma (design §4). O objetivo e derivado das flags de progresso - nenhum
// campo novo de save, nenhum estado guardado alem do toggle de opcoes.
//
// Ordem = prioridade: o primeiro marco cuja condicao for verdadeira e o
// objetivo atual. As condicoes ja pressupoe os marcos anteriores cumpridos
// (a prioridade faz esse papel); os guardas extras de insignia existem para
// o marcador nunca apontar errado (design §3.1: seta errada e pior que
// nenhuma seta). Ver o docstring de apply_tutorial_objetivo_mapa_18.py
// para os ajustes de condicao e as lacunas conhecidas da tabela §4.
#include "global.h"
#include "event_data.h"
#include "option_menu.h"
#include "constants/flags.h"
#include "constants/region_map_sections.h"
#include "constants/vars.h"
#include "tutorial_objective.h"

static const u8 sText_TutorialObjective_0[] = _("Ajude o Prof. Birch na Rota 101!");
static const u8 sText_TutorialObjective_1[] = _("Passe em Oldale e pegue uma Potion.");
static const u8 sText_TutorialObjective_2[] = _("Leve as Mercadorias Devon para Rustboro.");
static const u8 sText_TutorialObjective_3[] = _("Entregue a carta ao Steven em Dewford.");
static const u8 sText_TutorialObjective_4[] = _("Siga para Slateport e depois Mauville.");
static const u8 sText_TutorialObjective_5[] = _("Suba o Monte Chimney.");
static const u8 sText_TutorialObjective_6[] = _("Desafie o ginasio de Petalburg.");
static const u8 sText_TutorialObjective_7[] = _("Investigue o esconderijo em Lilycove.");
static const u8 sText_TutorialObjective_8[] = _("Va para Mossdeep e depois para a Caverna Submarina.");
static const u8 sText_TutorialObjective_9[] = _("Va para Sootopolis.");
static const u8 sText_TutorialObjective_10[] = _("Acorde o Rayquaza no Pilar do Ceu.");
static const u8 sText_TutorialObjective_11[] = _("Desafie a Liga Pokemon!");
static const u8 sText_TutorialObjective_12[] = _("Explore a Fronteira ou complete a Pokedex.");

static const struct TutorialObjective sTutorialObjectives[] =
{
    {MAPSEC_ROUTE_101,        sText_TutorialObjective_0},
    {MAPSEC_OLDALE_TOWN,      sText_TutorialObjective_1},
    {MAPSEC_RUSTBORO_CITY,    sText_TutorialObjective_2},
    {MAPSEC_DEWFORD_TOWN,     sText_TutorialObjective_3},
    {MAPSEC_SLATEPORT_CITY,   sText_TutorialObjective_4},
    {MAPSEC_MT_CHIMNEY,       sText_TutorialObjective_5},
    {MAPSEC_PETALBURG_CITY,   sText_TutorialObjective_6},
    {MAPSEC_LILYCOVE_CITY,    sText_TutorialObjective_7},
    {MAPSEC_MOSSDEEP_CITY,    sText_TutorialObjective_8},
    {MAPSEC_SOOTOPOLIS_CITY,  sText_TutorialObjective_9},
    {MAPSEC_SKY_PILLAR,       sText_TutorialObjective_10},
    {MAPSEC_EVER_GRANDE_CITY, sText_TutorialObjective_11},
    {MAPSEC_BATTLE_FRONTIER,  sText_TutorialObjective_12},
};

u8 GetCurrentObjectiveId(void)
{
    // Sem dicas, sem objetivo: o toggle OFF em OPCOES faz o special
    // devolver NONE (0xFF) e o Guia cair na fala generica; o marcador no
    // Town Map ja e gated por TutorialHintsEnabled() separadamente.
    // (Correcao de integracao do coordenador: o special precisa devolver
    // 0xFF com o toggle OFF, como exige o contrato do NPC Guia.)
    if (!TutorialHintsEnabled())
        return TUTORIAL_OBJECTIVE_NONE;

    // 1 - Sem inicial.
    if (!FlagGet(FLAG_RESCUED_BIRCH))
        return 0;
    // 2 - Inicial pego, sem Potion de Oldale.
    if (!FlagGet(FLAG_RECEIVED_POTION_OLDALE))
        return 1;
    // 3 - Sem insignia 1 (Mercadorias Devon -> Rustboro).
    if (!FlagGet(FLAG_BADGE01_GET))
        return 2;
    // 4 - Carta do Steven e ginasio de Dewford: os dois ficam em Dewford,
    // por isso a condicao e a insignia 2 (e nao so a carta).
    if (!FlagGet(FLAG_BADGE02_GET))
        return 3;
    // 5 - Slateport -> Mauville (insignia 3).
    if (!FlagGet(FLAG_BADGE03_GET))
        return 4;
    // 6 - Monte Chimney (equipe maligna la em cima).
    if (!FlagGet(FLAG_DEFEATED_EVIL_TEAM_MT_CHIMNEY))
        return 5;
    // 7 - Ginasio de Petalburg (Norman, insignia 5). LACUNA: nao ha marco
    // para Lavaridge (insignia 4); entre o marco 6 e este, o objetivo e NONE.
    if (FlagGet(FLAG_BADGE04_GET) && !FlagGet(FLAG_BADGE05_GET))
        return 6;
    // 8 - Esconderijo Aqua em Lilycove (sem Orbe). Teto !BADGE06 (correcao
    // bug B, 2026-12-11): sem ele, com a insignia 6/7 sem Orbe o objetivo
    // ficava preso aqui (esconderijo ja feito) em vez de Mossdeep (8) ou
    // NONE (lacuna Mt. Pyre).
    if (FlagGet(FLAG_BADGE05_GET) && !FlagGet(FLAG_RECEIVED_RED_OR_BLUE_ORB)
        && !FlagGet(FLAG_BADGE06_GET))
        return 7;
    // 9 - Mossdeep / Centro Espacial -> Caverna Submarina. Sem clausula do
    // Orbe: ele pode ser pego em Mt. Pyre antes da insignia 7, e Mossdeep
    // continua sendo o destino certo nesse caso.
    if (FlagGet(FLAG_BADGE06_GET) && !FlagGet(FLAG_BADGE07_GET))
        return 8;
    // 10 - Sootopolis (Orbe recebido, evento das lendas nao resolvido).
    // Exige a insignia 7: sem ela, o destino certo ainda e Mossdeep. E
    // exige VAR_SKY_PILLAR_STATE < 2 (correcao bug A, 2026-12-11):
    // FLAG_LEGENDARIES_IN_SOOTOPOLIS e LIMPA na cena do Rayquaza em
    // Sootopolis (SootopolisCity/scripts.inc:556 e :609, antes da batalha),
    // entao sem essa guarda o marco voltava a casar e o objetivo ficava
    // preso no 9 para sempre (Liga e Fronteira inalcancaveis). Estados da
    // var: 0 = Rayquaza ainda dormindo; 1 = acordado; 2/3 = cena feita.
    // O teste e < 2 (e nao == 0): 0 e 1 significam "cena ainda nao feita",
    // e o < 2 preserva o caso raro de acordar o Rayquaza ANTES da Room9
    // (o gatilho do topo do Pilar so checa VAR_SKY_PILLAR_RAYQUAZA_CRY_DONE
    // == 0): com SKY=1 e sem LEGENDARIES, o destino certo continua
    // Sootopolis — e a seta da fase 2 ja aponta a Room9 nessa janela.
    if (FlagGet(FLAG_BADGE07_GET) && FlagGet(FLAG_RECEIVED_RED_OR_BLUE_ORB)
        && !FlagGet(FLAG_LEGENDARIES_IN_SOOTOPOLIS)
        && VarGet(VAR_SKY_PILLAR_STATE) < 2)
        return 9;
    // 11 - Pilar do Ceu (acordar o Rayquaza). (LEGENDARIES || SKY >= 2):
    // depois da cena do Rayquaza a flag esta limpa mas a var e 2/3, entao o
    // objetivo continua no 10 ate a batalha (correcao bug A, 2026-12-11).
    // O teste e >= 2 (e nao != 0), pelo mesmo caso raro acima: com SKY=1 e
    // sem LEGENDARIES (Rayquaza acordado antes da Room9) o objetivo
    // continua o 9, nao o 10.
    // LACUNA: depois de acordar o Rayquaza e antes da insignia 8, o destino
    // certo (ginasio de Sootopolis) nao tem marco; o objetivo e NONE nessa
    // janela.
    if ((FlagGet(FLAG_LEGENDARIES_IN_SOOTOPOLIS)
        || VarGet(VAR_SKY_PILLAR_STATE) >= 2)
        && !FlagGet(FLAG_DEFEATED_RAYQUAZA))
        return 10;
    // 12 - Liga Pokemon. Exige a insignia 8: sem ela, nenhum buraco da
    // tabela pode apontar para a Liga.
    if (FlagGet(FLAG_BADGE08_GET) && !FlagGet(FLAG_ENTERED_ELITE_FOUR))
        return 11;
    // 13 - Pos-campeao: Fronteira de Batalha / completar a Pokedex.
    if (FlagGet(FLAG_SYS_GAME_CLEAR))
        return 12;
    return TUTORIAL_OBJECTIVE_NONE;
}

const struct TutorialObjective *GetCurrentObjective(void)
{
    u8 id = GetCurrentObjectiveId();

    if (id == TUTORIAL_OBJECTIVE_NONE)
        return NULL;
    return &sTutorialObjectives[id];
}

bool8 TutorialHintsEnabled(void)
{
#ifdef OPT_ID_TUTORIAL_HINTS
    // Mesma leitura do Exp. All (OptionMenu_IsExpShareEnabled):
    // OptionMenu_GetOptionValue(OPT_ID_...) == OPT_BOOL_ON.
    return OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) == OPT_BOOL_ON;
#else
    // O toggle (agente de opcoes) ainda nao foi aplicado: padrao ON,
    // como manda o design §4. O modulo compila e funciona no pin puro.
    return TRUE;
#endif
}

u16 Special_TutorialGetObjective(void)
{
    u8 id = GetCurrentObjectiveId();

    VarSet(VAR_RESULT, id);
    return id;
}
"""

# ---------------------------------------------------------------------------
# Edicoes em src/region_map.c (7 ancoras, todas fail-high com contagem exata)
# ---------------------------------------------------------------------------

# A1 - include do modulo.
OLD_INCLUDE = (
    "#include \"fldeff.h\"\n"
    "#include \"region_map.h\"\n"
)
NEW_INCLUDE = (
    "#include \"fldeff.h\"\n"
    "#include \"region_map.h\"\n"
    "#include \"tutorial_objective.h\"\n"
)

# A2 - tag propria do sprite do marcador (nao colide: no mapa de campo as
# tags em uso sao 0 (icone do jogador) e 1 (cursor); no mapa de Fly, 0..2;
# no PokeNav, 4/5/9/10 — e o marcador so e criado no mapa de campo).
OLD_TAGS = (
    "enum {\n"
    "    TAG_CURSOR,\n"
    "    TAG_PLAYER_ICON,\n"
    "    TAG_FLY_ICON,\n"
    "};\n"
)
NEW_TAGS = (
    "enum {\n"
    "    TAG_CURSOR,\n"
    "    TAG_PLAYER_ICON,\n"
    "    TAG_FLY_ICON,\n"
    "    TAG_OBJECTIVE_MARKER,\n"
    "};\n"
)

# A3 - prototipos das funcoes estaticas do marcador.
OLD_PROTO = "static void SpriteCB_PlayerIcon(struct Sprite *sprite);\n"
NEW_PROTO = (
    "static void SpriteCB_PlayerIcon(struct Sprite *sprite);\n"
    "static void SpriteCB_ObjectiveMarker(struct Sprite *sprite);\n"
    "static void CreateRegionMapObjectiveMarker(void);\n"
    "static void FreeRegionMapObjectiveMarker(void);\n"
)

# A4 - estado em RAM do marcador (só um ponteiro de sprite + a posicao do
# destino em tiles do mapa; nada de buffer novo).
OLD_STATE = "static EWRAM_DATA struct RegionMap *sRegionMap = NULL;\n"
NEW_STATE = (
    "static EWRAM_DATA struct RegionMap *sRegionMap = NULL;\n"
    "\n"
    "// " + MARKER + ": estado do marcador de destino (só existe enquanto o\n"
    "// Town Map principal / mapa de parede esta aberto).\n"
    "static EWRAM_DATA struct Sprite *sRegionMapObjectiveMarkerSprite = NULL;\n"
    "static EWRAM_DATA u16 sRegionMapObjectiveMarkerPosX = 0;\n"
    "static EWRAM_DATA u16 sRegionMapObjectiveMarkerPosY = 0;\n"
)

# A5 - gancho de criacao no fim da inicializacao do mapa (case 7).
OLD_CASE7 = (
    "    case 7:\n"
    "        GetPositionOfCursorWithinMapSec();\n"
    "        UpdateRegionMapVideoRegs();\n"
    "        sRegionMap->cursorSprite = NULL;\n"
    "        sRegionMap->playerIconSprite = NULL;\n"
    "        sRegionMap->cursorMovementFrameCounter = 0;\n"
    "        sRegionMap->blinkPlayerIcon = FALSE;\n"
)
NEW_CASE7 = (
    "    case 7:\n"
    "        GetPositionOfCursorWithinMapSec();\n"
    "        UpdateRegionMapVideoRegs();\n"
    "        sRegionMap->cursorSprite = NULL;\n"
    "        sRegionMap->playerIconSprite = NULL;\n"
    "        sRegionMap->cursorMovementFrameCounter = 0;\n"
    "        sRegionMap->blinkPlayerIcon = FALSE;\n"
    "        CreateRegionMapObjectiveMarker();\n"
)

# A6 - gancho de limpeza (o mapa de campo chama FreeRegionMapIconResources
# ao fechar; o PokeNav e o Fly nunca criam o marcador, e o free e guardado
# por NULL — nada muda para eles).
OLD_FREE = (
    "    if (sRegionMap->playerIconSprite != NULL)\n"
    "    {\n"
    "        DestroySprite(sRegionMap->playerIconSprite);\n"
    "        FreeSpriteTilesByTag(sRegionMap->playerIconTileTag);\n"
    "        FreeSpritePaletteByTag(sRegionMap->playerIconPaletteTag);\n"
    "    }\n"
    "}\n"
)
NEW_FREE = (
    "    if (sRegionMap->playerIconSprite != NULL)\n"
    "    {\n"
    "        DestroySprite(sRegionMap->playerIconSprite);\n"
    "        FreeSpriteTilesByTag(sRegionMap->playerIconTileTag);\n"
    "        FreeSpritePaletteByTag(sRegionMap->playerIconPaletteTag);\n"
    "    }\n"
    "    FreeRegionMapObjectiveMarker();\n"
    "}\n"
)

# A7 - as funcoes do marcador, logo apos FreeRegionMapCursorSprite.
OLD_CURSOR_FREE = (
    "static void FreeRegionMapCursorSprite(void)\n"
    "{\n"
    "    if (sRegionMap->cursorSprite != NULL)\n"
    "    {\n"
    "        DestroySprite(sRegionMap->cursorSprite);\n"
    "        FreeSpriteTilesByTag(sRegionMap->cursorTileTag);\n"
    "        FreeSpritePaletteByTag(sRegionMap->cursorPaletteTag);\n"
    "    }\n"
    "}\n"
)

MARKER_FUNCTIONS = """
// """ + MARKER + """ (tutorial 1.8, fase 1, item B): marcador de destino no
// Town Map. Reusa o grafico do cursor do mapa (caixa 16x16 que pisca,
// sRegionMapCursorOam / sRegionMapCursorAnimTable) - nenhuma arte nova.
// O marcador e um sprite separado do cursor: quando o cursor do jogador
// estiver sobre o destino, as duas caixas se sobrepoem (limitacao conhecida,
// sem arte nova para distinguir).
//
// Cobertura (só este arquivo; ver CreateRegionMapObjectiveMarker):
//   - COBRE o Town Map principal e o mapa de parede do Centro Pokemon: os
//     dois sao a MESMA tela (FieldInitRegionMap, field_region_map.c - o mapa
//     de parede que o Eduardo mostrou no video da Soul Gold e o mesmo
//     conceito) e passam por LoadRegionMapGfx com bgManaged == FALSE e
//     sFlyMap == NULL. O gancho nao distingue os dois - e nao precisa.
//   - NAO COBRE o mapa do PokeNav (pokenav_region_map.c, bgManaged == TRUE),
//     o mapa de Fly (sFlyMap != NULL - tela de escolher destino de voo; o
//     marcador competiria com os icones de voo) nem a tela de area da Dex
//     (pokedex_area_region_map.c, nao passa por LoadRegionMapGfx).
static void SpriteCB_ObjectiveMarker(struct Sprite *sprite)
{
    if (sRegionMap->zoomed == TRUE)
    {
        // As telas cobertas nao tem zoom; este ramo e so defesa, espelhando
        // o posicionamento do icone do jogador em mapa com zoom.
        sprite->x = sRegionMapObjectiveMarkerPosX * 16 - 0x30;
        sprite->y = sRegionMapObjectiveMarkerPosY * 16 - 0x42;
        sprite->x2 = -2 * sRegionMap->scrollX;
        sprite->y2 = -2 * sRegionMap->scrollY;
        if (sprite->x + sprite->x2 + sprite->centerToCornerVecX < -8
            || sprite->x + sprite->x2 + sprite->centerToCornerVecX > DISPLAY_WIDTH + 8
            || sprite->y + sprite->y2 + sprite->centerToCornerVecY < -8
            || sprite->y + sprite->y2 + sprite->centerToCornerVecY > DISPLAY_HEIGHT + 8)
            sprite->invisible = TRUE;
        else
            sprite->invisible = FALSE;
    }
    else
    {
        sprite->x = sRegionMapObjectiveMarkerPosX * 8 + 4;
        sprite->y = sRegionMapObjectiveMarkerPosY * 8 + 4;
        sprite->x2 = 0;
        sprite->y2 = 0;
        sprite->invisible = FALSE;
    }
}

static void CreateRegionMapObjectiveMarker(void)
{
    const struct TutorialObjective *objective;
    u8 spriteId;
    struct SpriteSheet sheet;
    struct SpritePalette palette;
    struct SpriteTemplate template;

    sRegionMapObjectiveMarkerSprite = NULL;
    // So no Town Map principal / mapa de parede: bgManaged == FALSE e sem
    // mapa de Fly ativo. O mapa do PokeNav usa bgManaged == TRUE.
    if (sRegionMap->bgManaged == TRUE || sFlyMap != NULL || sRegionMap->zoomed == TRUE)
        return;
    if (!TutorialHintsEnabled())
        return;
    objective = GetCurrentObjective();
    if (objective == NULL || objective->mapSection >= MAPSEC_NONE)
        return;
    sRegionMapObjectiveMarkerPosX = gRegionMapEntries[objective->mapSection].x
        + gRegionMapEntries[objective->mapSection].width / 2;
    sRegionMapObjectiveMarkerPosY = gRegionMapEntries[objective->mapSection].y
        + gRegionMapEntries[objective->mapSection].height / 2;
    sheet.tag = TAG_OBJECTIVE_MARKER;
    sheet.data = sRegionMap->cursorSmallImage;
    sheet.size = sizeof(sRegionMap->cursorSmallImage);
    palette = sRegionMapCursorSpritePalette;
    palette.tag = TAG_OBJECTIVE_MARKER;
    template.tileTag = TAG_OBJECTIVE_MARKER;
    template.paletteTag = TAG_OBJECTIVE_MARKER;
    template.oam = &sRegionMapCursorOam;
    template.anims = sRegionMapCursorAnimTable;
    template.images = NULL;
    template.affineAnims = gDummySpriteAffineAnimTable;
    template.callback = SpriteCB_ObjectiveMarker;
    LoadSpriteSheet(&sheet);
    LoadSpritePalette(&palette);
    spriteId = CreateSprite(&template, 0, 0, 0);
    if (spriteId != MAX_SPRITES)
    {
        sRegionMapObjectiveMarkerSprite = &gSprites[spriteId];
        sRegionMapObjectiveMarkerSprite->oam.size = SPRITE_SIZE(16x16);
        sRegionMapObjectiveMarkerSprite->x = sRegionMapObjectiveMarkerPosX * 8 + 4;
        sRegionMapObjectiveMarkerSprite->y = sRegionMapObjectiveMarkerPosY * 8 + 4;
    }
}

static void FreeRegionMapObjectiveMarker(void)
{
    if (sRegionMapObjectiveMarkerSprite != NULL)
    {
        DestroySprite(sRegionMapObjectiveMarkerSprite);
        FreeSpriteTilesByTag(TAG_OBJECTIVE_MARKER);
        FreeSpritePaletteByTag(TAG_OBJECTIVE_MARKER);
        sRegionMapObjectiveMarkerSprite = NULL;
    }
}
"""

# ---------------------------------------------------------------------------
# Registro do special (data/specials.inc — append no fim, apos o ultimo)
# ---------------------------------------------------------------------------
SPECIALS_ANCHOR = "\tdef_special UpdateGymLeaderRematch\n"
SPECIALS_APPEND = "\tdef_special Special_TutorialGetObjective\n"

FLAGS_USED = [
    "FLAG_RESCUED_BIRCH",
    "FLAG_RECEIVED_POTION_OLDALE",
    "FLAG_BADGE01_GET",
    "FLAG_BADGE02_GET",
    "FLAG_BADGE03_GET",
    "FLAG_BADGE04_GET",
    "FLAG_BADGE05_GET",
    "FLAG_BADGE06_GET",
    "FLAG_BADGE07_GET",
    "FLAG_BADGE08_GET",
    "FLAG_DEFEATED_EVIL_TEAM_MT_CHIMNEY",
    "FLAG_RECEIVED_RED_OR_BLUE_ORB",
    "FLAG_LEGENDARIES_IN_SOOTOPOLIS",
    "FLAG_DEFEATED_RAYQUAZA",
    "FLAG_ENTERED_ELITE_FOUR",
    "FLAG_SYS_GAME_CLEAR",
]

# Vars lidas pela tabela (correcao bug A, 2026-12-11: VAR_SKY_PILLAR_STATE
# distingue "Rayquaza ainda dormindo" (0) de "cena do Rayquaza feita"
# (2/3), porque FLAG_LEGENDARIES_IN_SOOTOPOLIS e limpa na cena).
VARS_USED = [
    "VAR_SKY_PILLAR_STATE",
]

MAPSECS_USED = [
    "MAPSEC_ROUTE_101",
    "MAPSEC_OLDALE_TOWN",
    "MAPSEC_RUSTBORO_CITY",
    "MAPSEC_DEWFORD_TOWN",
    "MAPSEC_SLATEPORT_CITY",
    "MAPSEC_MT_CHIMNEY",
    "MAPSEC_PETALBURG_CITY",
    "MAPSEC_LILYCOVE_CITY",
    "MAPSEC_MOSSDEEP_CITY",
    "MAPSEC_SOOTOPOLIS_CITY",
    "MAPSEC_SKY_PILLAR",
    "MAPSEC_EVER_GRANDE_CITY",
    "MAPSEC_BATTLE_FRONTIER",
]


def _fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def read_text(path):
    if not os.path.exists(path):
        _fail(f"Arquivo obrigatorio nao encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def require_count(src, needle, expected, where):
    found = src.count(needle)
    if found != expected:
        _fail(
            f"Ancora em {where}: esperava {expected} ocorrencia(s) de "
            f"{needle[:60]!r}..., achou {found}"
        )


def build_all_checks():
    """Pre-validacao em memoria. Devolve (erros, ja_aplicado). Nada e gravado."""
    errors = []
    applied = {"header": False, "source": False, "region_map": False, "specials": False}

    # 1. Arquivos novos: nao podem existir com conteudo estranho.
    for path, key in ((HEADER_PATH, "header"), (SOURCE_PATH, "source")):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            if MARKER in text:
                applied[key] = True
            else:
                errors.append(
                    f"[FAIL] {path} ja existe sem o marcador {MARKER} "
                    "(conteudo estranho — nao vou sobrescrever)"
                )

    # 2. Nao pode haver outro sistema de objetivo/quest anterior (o design
    # §3 verificou zero ocorrencias de "objective"/"quest" no pin). Varre
    # src/ e include/ por qualquer mencao aos nomes do contrato.
    for top in ("src", "include"):
        for root, _dirs, files in os.walk(top):
            for name in files:
                if not name.endswith((".c", ".h", ".inc")):
                    continue
                path = os.path.join(root, name)
                if path in (HEADER_PATH, SOURCE_PATH):
                    continue
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                if MARKER in text:
                    continue  # ja patchado por este script: nao e colisao
                if "TutorialObjective" in text or "GetCurrentObjective" in text:
                    errors.append(
                        f"[FAIL] Sistema de objetivo ja mencionado em {path} "
                        "(outro agente? estado parcial?)"
                    )


    # 3. region_map.c: ancoras + idempotencia.
    region_map = read_text(REGION_MAP_C)
    if MARKER in region_map:
        applied["region_map"] = True
    else:
        for needle, name in (
            (OLD_INCLUDE, "include"),
            (OLD_TAGS, "tags"),
            (OLD_PROTO, "prototipos"),
            (OLD_STATE, "estado"),
            (OLD_CASE7, "case 7"),
            (OLD_FREE, "free"),
            (OLD_CURSOR_FREE, "funcoes"),
        ):
            if region_map.count(needle) != 1:
                errors.append(
                    f"[FAIL] Ancora '{name}' em {REGION_MAP_C}: esperava 1 "
                    f"ocorrencia, achou {region_map.count(needle)}"
                )
        if "GetCurrentObjective" in region_map or "TutorialObjective" in region_map:
            errors.append(
                f"[FAIL] {REGION_MAP_C} ja menciona objetivo sem o marcador "
                f"{MARKER} (estado parcial?)"
            )

    # 4. specials.inc: ancora do fim + idempotencia.
    specials = read_text(SPECIALS_INC)
    if "Special_TutorialGetObjective" in specials:
        applied["specials"] = True
    else:
        if SPECIALS_ANCHOR not in specials:
            errors.append(
                f"[FAIL] Ancora ausente em {SPECIALS_INC}: {SPECIALS_ANCHOR!r}"
            )
        if not specials.endswith("\n"):
            errors.append(f"[FAIL] {SPECIALS_INC} nao termina com newline")

    # 5. Todas as flags e MAPSEC_* usados existem nos headers do pin.
    flags_h = read_text(FLAGS_H)
    for flag in FLAGS_USED:
        if f"#define {flag}" not in flags_h:
            errors.append(f"[FAIL] Flag inexistente em {FLAGS_H}: {flag}")
    vars_h = read_text(VARS_H)
    for var in VARS_USED:
        if f"#define {var}" not in vars_h:
            errors.append(f"[FAIL] Var inexistente em {VARS_H}: {var}")
    sections_h = read_text(REGION_MAP_SECTIONS_H)
    for sec in MAPSECS_USED:
        if f"#define {sec}" not in sections_h:
            errors.append(f"[FAIL] MAPSEC inexistente em {REGION_MAP_SECTIONS_H}: {sec}")

    return errors, applied


def patch_region_map_c(dry_run=False):
    src = read_text(REGION_MAP_C)
    if MARKER in src:
        print(f"[SKIP] {REGION_MAP_C} (marcador ja aplicado)")
        return False
    for old, new, name in (
        (OLD_INCLUDE, NEW_INCLUDE, "include"),
        (OLD_TAGS, NEW_TAGS, "tags"),
        (OLD_PROTO, NEW_PROTO, "prototipos"),
        (OLD_STATE, NEW_STATE, "estado"),
        (OLD_CASE7, NEW_CASE7, "case 7"),
        (OLD_FREE, NEW_FREE, "free"),
    ):
        require_count(src, old, 1, REGION_MAP_C)
        src = src.replace(old, new, 1)
    require_count(src, OLD_CURSOR_FREE, 1, REGION_MAP_C)
    src = src.replace(OLD_CURSOR_FREE, OLD_CURSOR_FREE + MARKER_FUNCTIONS, 1)
    if dry_run:
        print(f"[DRY-RUN] {REGION_MAP_C}: aplicaria 7 edicoes (marcador)")
    else:
        with open(REGION_MAP_C, "w", encoding="utf-8") as f:
            f.write(src)
        print(f"[OK] {REGION_MAP_C}: 7 edicoes aplicadas (marcador)")
    return True


def patch_specials_inc(dry_run=False):
    src = read_text(SPECIALS_INC)
    if "Special_TutorialGetObjective" in src:
        print(f"[SKIP] {SPECIALS_INC} (special ja registrado)")
        return False
    if SPECIALS_ANCHOR not in src:
        _fail(f"Ancora ausente em {SPECIALS_INC}: {SPECIALS_ANCHOR!r}")
    if dry_run:
        print(f"[DRY-RUN] {SPECIALS_INC}: registraria Special_TutorialGetObjective")
    else:
        with open(SPECIALS_INC, "a", encoding="utf-8") as f:
            f.write(SPECIALS_APPEND)
        print(f"[OK] {SPECIALS_INC}: Special_TutorialGetObjective registrado")
    return True


def write_new_file(path, content, key, applied, dry_run=False):
    if applied[key]:
        print(f"[SKIP] {path} (ja existe com o marcador)")
        return False
    if dry_run:
        print(f"[DRY-RUN] {path}: criaria ({len(content)} bytes)")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[OK] {path}: criado ({len(content)} bytes)")
    return True


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Modulo de objetivos + marcador no Town Map (tutorial 1.8, item B)."
    )
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simula alteracoes sem gravar arquivos.")
    parser.add_argument("--check", action="store_true",
                        help="So roda a pre-validacao, sem gravar nada.")
    args = parser.parse_args()

    os.chdir(args.repo)

    errors, applied = build_all_checks()
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        print("[ABORT] Falha na pre-validacao: nenhum arquivo foi gravado.",
              file=sys.stderr)
        sys.exit(1)

    if args.check:
        print("[CHECK-OK] Todas as ancoras conferem (ou ja aplicadas).")
        print(f"  ja aplicados: {[k for k, v in applied.items() if v] or 'nenhum'}")
        sys.exit(0)

    write_new_file(HEADER_PATH, HEADER_CONTENT, "header", applied,
                   dry_run=args.dry_run)
    write_new_file(SOURCE_PATH, SOURCE_CONTENT, "source", applied,
                   dry_run=args.dry_run)
    patch_region_map_c(dry_run=args.dry_run)
    patch_specials_inc(dry_run=args.dry_run)

    if not args.dry_run:
        print("[OK] Aplicacao concluida. SHAs:")
        for path in (HEADER_PATH, SOURCE_PATH, REGION_MAP_C, SPECIALS_INC):
            print(f"  {sha256_file(path)[:12]}  {path}")


if __name__ == "__main__":
    main()
