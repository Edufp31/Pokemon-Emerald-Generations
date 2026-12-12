#!/usr/bin/env python3
r"""Conquistas C1 (1.9) — nucleo: flags 0x290-0x2AD + motor.

O que faz
---------
1. ``include/constants/flags.h``: as 30 flags ``FLAG_UNUSED_0x290`` ..
   ``FLAG_UNUSED_0x2AD`` viram ``FLAG_ACHV_*`` (uma por conquista,
   na ordem da tabela do design), e a ``FLAG_UNUSED_0x2AE`` vira
   ``FLAG_ACHV_RETRO_DONE`` (marca a varredura retroativa unica por
   save). O bloco 0x290-0x2AD foi medido livre na arvore (204
   ``FLAG_UNUSED_*``; o perfil Adm usa so a 0x28F).
2. Cria ``include/achievements.h`` (API publica + contrato C2).
3. Cria ``src/achievements.c`` (motor): tabela das 30 conquistas
   (nome, 2 linhas de descricao, nivel), Grant com gate do Adm
   (o Adm ganha a flag mas nao ve o aviso), checagens passivas
   (insignias, Pokedex, E4, Campeao, simbolo de ouro, sequencia da
   Frontier, contadores C2 via stubs), aviso (toast) pos-batalha,
   ``Achievements_Tick`` (dreno do toast + passivas a cada 30 frames)
   e varredura retroativa unica por save.

O que NAO faz (outros scripts da fatia)
----------------------------------------
- Gatilhos (script 2): os hooks nos sitios medidos.
- Tela de lista + entrada no Start menu (script 3).
- Contadores novos (C2): aqui so os stubs + o contrato exato.

Precondicoes (fail-high, nada escrito se falhar)
--------------------------------------------------
- ``include/constants/flags.h`` existe, UTF-8, LF, e contem as 31
  linhas ``FLAG_UNUSED_0x290`` .. ``FLAG_UNUSED_0x2AE`` exatamente
  no estado da cadeia (ou: a fatia ja esta aplicada — marcador
  presente + 31 defines ``FLAG_ACHV_*`` + os 2 arquivos novos).
- ``include/achievements.h`` / ``src/achievements.c`` nao existem
  (ou existem com o marcador proprio e conteudo identico).
- ``charmap.txt`` e ``src/fonts.c`` existem (o script mede os nomes
  e as descricoes com a tabela real e aborta se alguma linha passar
  do orcamento: nome <= 130 px, linha de descricao <= 190 px,
  FONT_NORMAL — a janela de descricao tem 208 px uteis).

Uso: apply_conquistas_nucleo_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela de larguras e o resumo, sai 0 sem
    modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, fatia C1. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_CONQUISTAS_C1_NUCLEO_19"
ACHV_COUNT = 30
FLAGS_REL = "include/constants/flags.h"
HEADER_REL = "include/achievements.h"
SOURCE_REL = "src/achievements.c"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# (nome da flag, valor, nome da conquista) — ordem = ids 0..29.
FLAGS = [
    ("FLAG_ACHV_FIRST_STEPS",    0x290, "Primeiros Passos"),
    ("FLAG_ACHV_BADGE_1",        0x291, "Primeira Insígnia"),
    ("FLAG_ACHV_BADGE_2",        0x292, "Segunda Insígnia"),
    ("FLAG_ACHV_BADGE_3",        0x293, "Terceira Insígnia"),
    ("FLAG_ACHV_BADGE_4",        0x294, "Quarta Insígnia"),
    ("FLAG_ACHV_BADGE_5",        0x295, "Quinta Insígnia"),
    ("FLAG_ACHV_BADGE_6",        0x296, "Sexta Insígnia"),
    ("FLAG_ACHV_BADGE_7",        0x297, "Sétima Insígnia"),
    ("FLAG_ACHV_BADGE_8",        0x298, "Oitava Insígnia"),
    ("FLAG_ACHV_FIRST_EVO",      0x299, "Primeira Evolução"),
    ("FLAG_ACHV_DEX_25",         0x29A, "Colecionador Iniciante"),
    ("FLAG_ACHV_TRAINER_25",     0x29B, "Treinador Iniciante"),
    ("FLAG_ACHV_FIRST_MEGA",     0x29C, "Primeira Mega"),
    ("FLAG_ACHV_FIRST_SHINY",    0x29D, "Primeiro Shiny"),
    ("FLAG_ACHV_FISHER",         0x29E, "Pescador"),
    ("FLAG_ACHV_HATCHER",        0x29F, "Chocador"),
    ("FLAG_ACHV_DEX_100",        0x2A0, "Colecionador Experiente"),
    ("FLAG_ACHV_TRAINER_100",    0x2A1, "Treinador Experiente"),
    ("FLAG_ACHV_MEGA_10",        0x2A2, "Mestre das Megas"),
    ("FLAG_ACHV_FRONTIER_7",     0x2A3, "Rei da Fronteira"),
    ("FLAG_ACHV_LEGEND_HOENN",   0x2A4, "Lendário de Hoenn"),
    ("FLAG_ACHV_SKY_GUARDIAN",   0x2A5, "Guardião do Céu"),
    ("FLAG_ACHV_LEVEL_100",      0x2A6, "Nível Máximo"),
    ("FLAG_ACHV_CONTEST_MASTER", 0x2A7, "Mestre dos Concursos"),
    ("FLAG_ACHV_DEX_250",        0x2A8, "Colecionador Mestre"),
    ("FLAG_ACHV_E4",             0x2A9, "Lenda Viva"),
    ("FLAG_ACHV_CHAMPION",       0x2AA, "Campeão de Hoenn"),
    ("FLAG_ACHV_GOLD_SYMBOL",    0x2AB, "Símbolo Dourado"),
    ("FLAG_ACHV_SHINY_5",        0x2AC, "Caçador de Brilhos"),
    ("FLAG_ACHV_PLATINUM",       0x2AD, "Mestre POKÉMON"),
]

# (nome, descricao linha 1, descricao linha 2, nivel)
# Nomes e descricoes em pt-BR COM acento (padrao da 1.8+;
# corrigido pela Frente 2 — ex.: "Vença", "Insígnia", "POKÉMON").
# Niveis: 0 Bronze, 1 Prata, 2 Ouro, 3 Platina.
ACHIEVEMENTS = [
    ("Primeiros Passos",        "Pegue seu primeiro",      "POKÉMON inicial.",      0),
    ("Primeira Insígnia",       "Vença Roxanne, líder",    "de Rustboro.",          0),
    ("Segunda Insígnia",        "Vença Brawly, líder",     "de Dewford.",           0),
    ("Terceira Insígnia",       "Vença Wattson, líder",    "de Mauville.",          0),
    ("Quarta Insígnia",         "Vença Flannery, líder",   "de Lavaridge.",         0),
    ("Quinta Insígnia",         "Vença Norman, líder",     "de Petalburg.",         0),
    ("Sexta Insígnia",          "Vença Winona, líder",     "de Fortree.",           0),
    ("Sétima Insígnia",         "Vença Tate e Liza,",      "líderes de Mossdeep.",  0),
    ("Oitava Insígnia",         "Vença Juan, líder",    "de Sootopolis.",        0),
    ("Primeira Evolução",       "Evolua um POKÉMON",       "pela primeira vez.",    0),
    ("Colecionador Iniciante",  "Capture 25 espécies",     "diferentes.",           0),
    ("Treinador Iniciante",     "Vença 25 batalhas",       "contra treinadores.",   0),
    ("Primeira Mega",           "Mega evolua um POKÉMON",  "pela primeira vez.",    0),
    ("Primeiro Shiny",          "Encontre um POKÉMON",     "shiny selvagem.",       0),
    ("Pescador",                "Pesque um POKÉMON",       "com a vara de pescar.", 0),
    ("Chocador",                "Choque um ovo.",          "",                      0),
    ("Colecionador Experiente", "Capture 100 espécies",    "diferentes.",           1),
    ("Treinador Experiente",    "Vença 100 batalhas",      "contra treinadores.",   1),
    ("Mestre das Megas",        "Mega evolua",             "10 vezes.",             1),
    ("Rei da Fronteira",        "Vença 7 batalhas seguidas", "numa instalação da Frontier.", 1),
    ("Lendário de Hoenn",       "Capture Kyogre",          "ou Groudon.",           1),
    ("Guardião do Céu",         "Capture Rayquaza.",       "",                      1),
    ("Nível Máximo",            "Leve um POKÉMON",         "ao nível 100.",         1),
    ("Mestre dos Concursos",    "Vença um concurso",       "de Rank Master.",       1),
    ("Colecionador Mestre",     "Capture 250 espécies",    "diferentes.",           2),
    ("Lenda Viva",              "Vença a Elite Four.",     "",                      2),
    ("Campeão de Hoenn",        "Derrote o Campeão.",      "",                      2),
    ("Símbolo Dourado",         "Conquiste um símbolo",    "de ouro na Frontier.",  2),
    ("Caçador de Brilhos",      "Capture 5 POKÉMON",       "shiny.",                2),
    ("Mestre POKÉMON",          "Desbloqueie todas",       "as outras conquistas.", 3),
]

NAME_BUDGET_PX = 130   # nome cru, FONT_NORMAL (a tela soma prefixo/sufixo)
DESC_BUDGET_PX = 190   # cada linha de descricao, FONT_NORMAL

CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)
UNUSED_RE = re.compile(r"^#define FLAG_UNUSED_0x([0-9A-F]{3})\s+0x\1 // Unused Flag$", re.M)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def load_widths(repo):
    try:
        charmap_text = read_bytes(repo + "/" + CHARMAP_REL).decode("utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap = {}
    for line in charmap_text.splitlines():
        m = CHARMAP_RE.match(line.strip())
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = read_bytes(repo + "/" + FONTS_REL).decode("utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")
    m = WIDTHS_RE.search(fonts_text)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail("tabela de larguras com %d entradas (esperava >= 256)"
             % len(widths))

    def width(s):
        total = 0
        for ch in s:
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
        return total

    return width


HEADER_CONTENT = r'''/* === CONQUISTAS C1 (1.9) -- NUCLEO === */
/* EDU_CONQUISTAS_C1_NUCLEO_19: sistema de conquistas (30 trofeus,
   design conquistas-19/DESIGN.md). Flags 0x290-0x2AD (uma por
   conquista) + 0x2AE (varredura retroativa feita). O motor mora em
   src/achievements.c; a tela de lista em src/achievements_screen.c;
   os gatilhos sao hooks nos sitios medidos (script 2 da fatia).
   Regras decididas que este header carrega: o perfil Adm NAO comeca
   com as conquistas liberadas e, se alguma for concedida a ele, NAO
   aparece aviso na tela (so dentro da tela de conquistas); as 8
   insignias sao 8 trofeus separados; o som do aviso reutiliza um SE
   existente (SE_SUCCESS, som de moeda -- ver src/achievements.c).
   Sem SaveBlock novo: so flags (espaco FLAG_UNUSED_* ja livre). */
#ifndef GUARD_ACHIEVEMENTS_H
#define GUARD_ACHIEVEMENTS_H

#define ACHV_COUNT 30
#define ACHV_FLAG_BASE 0x290

#define ACHV_TIER_BRONZE   0
#define ACHV_TIER_SILVER   1
#define ACHV_TIER_GOLD     2
#define ACHV_TIER_PLATINUM 3

enum
{
    ACHV_FIRST_STEPS = 0,
    ACHV_BADGE_1,
    ACHV_BADGE_2,
    ACHV_BADGE_3,
    ACHV_BADGE_4,
    ACHV_BADGE_5,
    ACHV_BADGE_6,
    ACHV_BADGE_7,
    ACHV_BADGE_8,
    ACHV_FIRST_EVO,
    ACHV_DEX_25,
    ACHV_TRAINER_25,
    ACHV_FIRST_MEGA,
    ACHV_FIRST_SHINY,
    ACHV_FISHER,
    ACHV_HATCHER,
    ACHV_DEX_100,
    ACHV_TRAINER_100,
    ACHV_MEGA_10,
    ACHV_FRONTIER_7,
    ACHV_LEGEND_HOENN,
    ACHV_SKY_GUARDIAN,
    ACHV_LEVEL_100,
    ACHV_CONTEST_MASTER,
    ACHV_DEX_250,
    ACHV_E4,
    ACHV_CHAMPION,
    ACHV_GOLD_SYMBOL,
    ACHV_SHINY_5,
    ACHV_PLATINUM,
};

// Concede a conquista (idempotente: se a flag ja esta ligada, nao
// faz nada). Enfileira o aviso (toast) salvo se for o perfil Adm --
// o Adm ganha a flag, mas nao ve o aviso na tela.
void Achievements_Grant(u8 id);
bool8 Achievements_IsUnlocked(u8 id);
u8 Achievements_GetUnlockedCount(void);
const u8 *Achievements_GetName(u8 id);
const u8 *Achievements_GetDescriptionLine(u8 id, u8 line);
const u8 *Achievements_GetTierName(u8 tier);
u8 Achievements_GetTier(u8 id);

// Motor: chamado de CB2_Overworld (dreno do aviso + checagens
// passivas a cada 30 frames) e de CB2_ContinueSavedGame (varredura
// retroativa unica por save). OnReturnToField so limpa o estado
// transitorio da batalha de pesca.
void Achievements_Tick(void);
void Achievements_RetroactiveScan(void);
void Achievements_OnReturnToField(void);

// Gatilhos (chamados nos sitios medidos pelo script 2 da fatia).
void Achievements_OnStarterChosen(void);
void Achievements_OnFirstEvolution(void);
void Achievements_OnFirstMega(void);
void Achievements_OnShinyEncounter(void);
void Achievements_OnCatch(u16 species, u32 personality);
void Achievements_OnFishingBattleStart(void);
void Achievements_OnEggHatched(void);
void Achievements_OnLevel100(void);
void Achievements_OnContestMasterWin(void);

// --- Contrato C2 (contadores novos) ---
// Os 3 contadores NAO existem no save (A-01 do estudo do port:
// SaveBlock2 0xF2C, folga de 84 bytes no setor 0xF80). A C2 cria 3
// campos u16 no FIM de struct SaveBlock2 (include/global.h),
// nesta ordem e com estes nomes:
//   u16 achvTrainerBattlesWon;   // batalhas contra treinadores vencidas
//   u16 achvMegaEvolutionsUsed;  // Mega Evolucoes do jogador
//   u16 achvShiniesCaught;       // shinies capturados
// (6 bytes: SaveBlock2 0xF2C -> 0xF32, dentro do setor; o
// STATIC_ASSERT de src/save.c:78 continua passando.) Os sitios de
// incremento da C2: vitoria contra treinador -> CB2_EndTrainerBattle
// (src/battle_setup.c); Mega usada -> o mesmo sitio do hook de
// primeira Mega (src/battle_util.c, gBattleStruct->megaUsed[side],
// lado do jogador); shiny capturado -> o mesmo sitio do hook de
// captura (src/battle_script_commands.c, Cmd_trysetcaughtmondexflags,
// com GET_SHINY_VALUE(OTID do jogador, personality) < SHINY_ODDS).
// Ate a C2, os getters abaixo retornam 0 (stubs marcados) -- as
// conquistas 12, 18, 19 e 29 ficam travadas em 0 e so desbloqueiam
// quando a C2 prover os contadores.
u16 Achievements_GetTrainerBattlesWon(void);
u16 Achievements_GetMegaEvolutionsUsed(void);
u16 Achievements_GetShiniesCaught(void);

#endif // GUARD_ACHIEVEMENTS_H
'''

SOURCE_CONTENT = r'''/* === CONQUISTAS C1 (1.9) -- NUCLEO === */
/* EDU_CONQUISTAS_C1_NUCLEO_19: motor das conquistas (30 trofeus).
   Tabela de nomes/descricoes/niveis (design conquistas-19/DESIGN.md;
   textos em pt-BR sem acento, convencao do projeto). Grant
   idempotente; o aviso (toast) e enfileirado e mostrado SO no
   overworld parado -- nunca no meio de batalha nem de dialogo -- por
   uma task que cria uma janela na base da tela, toca SE_SUCCESS
   (SE existente, som de moeda) e some sozinha apos ~3 s. Se o aviso
   for interrompido (menu/dialogo/batalha), a janela e sempre limpa
   antes de sair (D1, fix 2026-12-10: o RemoveWindow nao apaga as
   entradas do tilemap). O perfil
   Adm ganha a flag mas nao ve o aviso (decisao 2026-12-09 20:53
   BRT). A varredura retroativa roda uma unica vez por save, fora
   de load_save.c (em CB2_ContinueSavedGame), e concede em silencio
   o que o save ja cumpre -- sem refazer nada. Sem SaveBlock novo:
   so as flags 0x290-0x2AD (+ 0x2AE de controle). */
#include "global.h"
#include "achievements.h"
#include "event_data.h"
#include "main.h"
#include "menu.h"
#include "overworld.h"
#include "palette.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "script.h"
#include "sound.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/battle_frontier.h"
#include "constants/contest.h"
#include "constants/game_stat.h"
#include "constants/pokemon.h"
#include "constants/songs.h"

struct AchievementDef
{
    // Arrays (nao ponteiros): o _() do projeto e {x}, feito para
    // inicializar array -- em campo ponteiro o agbcc avisa e o
    // -Werror derruba o build. Tamanhos com folga (maior nome 23,
    // maior linha 28 caracteres); estourar vira erro de compilacao.
    const u8 name[32];
    const u8 descLine1[40];
    const u8 descLine2[40];
    u8 tier;
};

static const struct AchievementDef sAchievements[ACHV_COUNT] =
{
    [ACHV_FIRST_STEPS]    = { _("Primeiros Passos"),        _("Pegue seu primeiro"),       _("POKÉMON inicial."),       ACHV_TIER_BRONZE },
    [ACHV_BADGE_1]         = { _("Primeira Insígnia"),       _("Vença Roxanne, líder"),    _("de Rustboro."),           ACHV_TIER_BRONZE },
    [ACHV_BADGE_2]         = { _("Segunda Insígnia"),        _("Vença Brawly, líder"),     _("de Dewford."),            ACHV_TIER_BRONZE },
    [ACHV_BADGE_3]         = { _("Terceira Insígnia"),       _("Vença Wattson, líder"),    _("de Mauville."),           ACHV_TIER_BRONZE },
    [ACHV_BADGE_4]         = { _("Quarta Insígnia"),         _("Vença Flannery, líder"),   _("de Lavaridge."),          ACHV_TIER_BRONZE },
    [ACHV_BADGE_5]         = { _("Quinta Insígnia"),         _("Vença Norman, líder"),     _("de Petalburg."),          ACHV_TIER_BRONZE },
    [ACHV_BADGE_6]         = { _("Sexta Insígnia"),          _("Vença Winona, líder"),     _("de Fortree."),            ACHV_TIER_BRONZE },
    [ACHV_BADGE_7]         = { _("Sétima Insígnia"),         _("Vença Tate e Liza,"),      _("líderes de Mossdeep."),   ACHV_TIER_BRONZE },
    [ACHV_BADGE_8]         = { _("Oitava Insígnia"),         _("Vença Juan, líder"),    _("de Sootopolis."),         ACHV_TIER_BRONZE },
    [ACHV_FIRST_EVO]       = { _("Primeira Evolução"),       _("Evolua um POKÉMON"),       _("pela primeira vez."),     ACHV_TIER_BRONZE },
    [ACHV_DEX_25]          = { _("Colecionador Iniciante"),  _("Capture 25 espécies"),    _("diferentes."),            ACHV_TIER_BRONZE },
    [ACHV_TRAINER_25]      = { _("Treinador Iniciante"),     _("Vença 25 batalhas"),      _("contra treinadores."),    ACHV_TIER_BRONZE },
    [ACHV_FIRST_MEGA]      = { _("Primeira Mega"),           _("Mega evolua um POKÉMON"), _("pela primeira vez."),     ACHV_TIER_BRONZE },
    [ACHV_FIRST_SHINY]     = { _("Primeiro Shiny"),          _("Encontre um POKÉMON"),    _("shiny selvagem."),        ACHV_TIER_BRONZE },
    [ACHV_FISHER]          = { _("Pescador"),                _("Pesque um POKÉMON"),      _("com a vara de pescar."),  ACHV_TIER_BRONZE },
    [ACHV_HATCHER]         = { _("Chocador"),                _("Choque um ovo."),         _(""),                        ACHV_TIER_BRONZE },
    [ACHV_DEX_100]         = { _("Colecionador Experiente"), _("Capture 100 espécies"),   _("diferentes."),            ACHV_TIER_SILVER },
    [ACHV_TRAINER_100]     = { _("Treinador Experiente"),    _("Vença 100 batalhas"),     _("contra treinadores."),    ACHV_TIER_SILVER },
    [ACHV_MEGA_10]         = { _("Mestre das Megas"),        _("Mega evolua"),            _("10 vezes."),              ACHV_TIER_SILVER },
    [ACHV_FRONTIER_7]      = { _("Rei da Fronteira"),        _("Vença 7 batalhas seguidas"), _("numa instalação da Frontier."), ACHV_TIER_SILVER },
    [ACHV_LEGEND_HOENN]    = { _("Lendário de Hoenn"),       _("Capture Kyogre"),         _("ou Groudon."),            ACHV_TIER_SILVER },
    [ACHV_SKY_GUARDIAN]    = { _("Guardião do Céu"),         _("Capture Rayquaza."),      _(""),                        ACHV_TIER_SILVER },
    [ACHV_LEVEL_100]       = { _("Nível Máximo"),            _("Leve um POKÉMON"),        _("ao nível 100."),          ACHV_TIER_SILVER },
    [ACHV_CONTEST_MASTER]  = { _("Mestre dos Concursos"),    _("Vença um concurso"),      _("de Rank Master."),        ACHV_TIER_SILVER },
    [ACHV_DEX_250]         = { _("Colecionador Mestre"),     _("Capture 250 espécies"),   _("diferentes."),            ACHV_TIER_GOLD },
    [ACHV_E4]              = { _("Lenda Viva"),              _("Vença a Elite Four."),    _(""),                        ACHV_TIER_GOLD },
    [ACHV_CHAMPION]        = { _("Campeão de Hoenn"),        _("Derrote o Campeão."),     _(""),                        ACHV_TIER_GOLD },
    [ACHV_GOLD_SYMBOL]     = { _("Símbolo Dourado"),         _("Conquiste um símbolo"),   _("de ouro na Frontier."),   ACHV_TIER_GOLD },
    [ACHV_SHINY_5]         = { _("Caçador de Brilhos"),      _("Capture 5 POKÉMON"),      _("shiny."),                 ACHV_TIER_GOLD },
    [ACHV_PLATINUM]        = { _("Mestre POKÉMON"),          _("Desbloqueie todas"),      _("as outras conquistas."),  ACHV_TIER_PLATINUM },
};

static const u16 sAchvFlags[ACHV_COUNT] =
{
    FLAG_ACHV_FIRST_STEPS,
    FLAG_ACHV_BADGE_1,
    FLAG_ACHV_BADGE_2,
    FLAG_ACHV_BADGE_3,
    FLAG_ACHV_BADGE_4,
    FLAG_ACHV_BADGE_5,
    FLAG_ACHV_BADGE_6,
    FLAG_ACHV_BADGE_7,
    FLAG_ACHV_BADGE_8,
    FLAG_ACHV_FIRST_EVO,
    FLAG_ACHV_DEX_25,
    FLAG_ACHV_TRAINER_25,
    FLAG_ACHV_FIRST_MEGA,
    FLAG_ACHV_FIRST_SHINY,
    FLAG_ACHV_FISHER,
    FLAG_ACHV_HATCHER,
    FLAG_ACHV_DEX_100,
    FLAG_ACHV_TRAINER_100,
    FLAG_ACHV_MEGA_10,
    FLAG_ACHV_FRONTIER_7,
    FLAG_ACHV_LEGEND_HOENN,
    FLAG_ACHV_SKY_GUARDIAN,
    FLAG_ACHV_LEVEL_100,
    FLAG_ACHV_CONTEST_MASTER,
    FLAG_ACHV_DEX_250,
    FLAG_ACHV_E4,
    FLAG_ACHV_CHAMPION,
    FLAG_ACHV_GOLD_SYMBOL,
    FLAG_ACHV_SHINY_5,
    FLAG_ACHV_PLATINUM,
};

static const u16 sBadgeFlags[NUM_BADGES] =
{
    FLAG_BADGE01_GET,
    FLAG_BADGE02_GET,
    FLAG_BADGE03_GET,
    FLAG_BADGE04_GET,
    FLAG_BADGE05_GET,
    FLAG_BADGE06_GET,
    FLAG_BADGE07_GET,
    FLAG_BADGE08_GET,
};

static const u8 sTierNames[4][8] =
{
    [ACHV_TIER_BRONZE]   = _("Bronze"),
    [ACHV_TIER_SILVER]   = _("Prata"),
    [ACHV_TIER_GOLD]     = _("Ouro"),
    [ACHV_TIER_PLATINUM] = _("Platina"),
};

// Fila de avisos pendentes (1 bit por conquista) + estado transitorio.
EWRAM_DATA static u32 sPendingToastFlags = 0;
EWRAM_DATA static u16 sTickFrameCounter = 0;
EWRAM_DATA static bool8 sFishingBattle = FALSE;

static void Achievements_GrantInternal(u8 id, bool8 silent);
static void Achievements_CheckPlatinum(bool8 silent);
static void Achievements_CheckPassive(bool8 silent);
static bool8 Achievements_CheckFrontierStreak(void);
static void Achievements_TryShowPendingToast(void);
static void Task_AchievementsToast(u8 taskId);

// Toast: janela na base da tela (linhas 15-18, como a caixa de
// dialogo, que esta escondida quando o aviso aparece). baseBlock
// 0x36D: depois da janela do Start menu (0x21D + 336 tiles = 0x36D),
// 28x4 = 112 tiles -> ate 0x3DC, dentro do tilemap 0x400; nada
// mais usa essa faixa no overworld (medido: maior baseBlock em
// uso no campo e 0x21D).
static const struct WindowTemplate sAchievementsToastWindowTemplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 15,
    .width = 28,
    .height = 4,
    .paletteNum = 15,
    .baseBlock = 0x36D
};

static const u8 sToastTitle[] = _("Conquista desbloqueada!");

#define ACHV_TOAST_FRAMES 180  // ~3 s a 60 fps
#define ACHV_TICK_PERIOD 30     // passivas a cada 30 frames (~0,5 s)

#define tToastState    data[0]
#define tToastTimer    data[1]
#define tToastWindowId data[2]
#define tToastAchvId   data[3]

bool8 Achievements_IsUnlocked(u8 id)
{
    if (id >= ACHV_COUNT)
        return FALSE;
    return FlagGet(sAchvFlags[id]);
}

u8 Achievements_GetUnlockedCount(void)
{
    u8 i, count = 0;

    for (i = 0; i < ACHV_COUNT; i++)
    {
        if (FlagGet(sAchvFlags[i]))
            count++;
    }
    return count;
}

const u8 *Achievements_GetName(u8 id)
{
    if (id >= ACHV_COUNT)
        return sAchievements[0].name;
    return sAchievements[id].name;
}

const u8 *Achievements_GetDescriptionLine(u8 id, u8 line)
{
    if (id >= ACHV_COUNT)
        return sAchievements[0].descLine1;
    return (line == 0) ? sAchievements[id].descLine1 : sAchievements[id].descLine2;
}

const u8 *Achievements_GetTierName(u8 tier)
{
    if (tier > ACHV_TIER_PLATINUM)
        return sTierNames[ACHV_TIER_BRONZE];
    return sTierNames[tier];
}

u8 Achievements_GetTier(u8 id)
{
    if (id >= ACHV_COUNT)
        return ACHV_TIER_BRONZE;
    return sAchievements[id].tier;
}

static void Achievements_CheckPlatinum(bool8 silent)
{
    u8 i;

    if (Achievements_IsUnlocked(ACHV_PLATINUM))
        return;
    for (i = 0; i < ACHV_PLATINUM; i++)
    {
        if (!FlagGet(sAchvFlags[i]))
            return;
    }
    Achievements_GrantInternal(ACHV_PLATINUM, silent);
}

static void Achievements_GrantInternal(u8 id, bool8 silent)
{
    if (id >= ACHV_COUNT)
        return;
    if (FlagGet(sAchvFlags[id]))
        return;
    FlagSet(sAchvFlags[id]);
    // Perfil Adm: ganha a flag, mas nao ve o aviso na tela
    // (decisao 2026-12-09 20:53 BRT).
    if (!silent && !FlagGet(FLAG_ADM_PROFILE_TEST))
        sPendingToastFlags |= (1u << id);
    if (id != ACHV_PLATINUM)
        Achievements_CheckPlatinum(silent);
}

void Achievements_Grant(u8 id)
{
    Achievements_GrantInternal(id, FALSE);
}

static bool8 Achievements_CheckFrontierStreak(void)
{
    u8 i, j;

    // Sequencia atual por instalacao (nao o recorde): o trofeu e
    // "7 vitorias seguidas numa instalacao". Dimensoes copiadas de
    // struct BattleFrontier (include/global.h).
    for (i = 0; i < 4; i++)
    {
        for (j = 0; j < FRONTIER_LVL_MODE_COUNT; j++)
        {
            if (gSaveBlock2Ptr->frontier.towerWinStreaks[i][j] >= 7)
                return TRUE;
        }
    }
    for (i = 0; i < 2; i++)
    {
        for (j = 0; j < FRONTIER_LVL_MODE_COUNT; j++)
        {
            if (gSaveBlock2Ptr->frontier.domeWinStreaks[i][j] >= 7)
                return TRUE;
            if (gSaveBlock2Ptr->frontier.palaceWinStreaks[i][j] >= 7)
                return TRUE;
            if (gSaveBlock2Ptr->frontier.factoryWinStreaks[i][j] >= 7)
                return TRUE;
        }
    }
    for (j = 0; j < FRONTIER_LVL_MODE_COUNT; j++)
    {
        if (gSaveBlock2Ptr->frontier.arenaWinStreaks[j] >= 7)
            return TRUE;
        if (gSaveBlock2Ptr->frontier.pikeWinStreaks[j] >= 7)
            return TRUE;
        if (gSaveBlock2Ptr->frontier.pyramidWinStreaks[j] >= 7)
            return TRUE;
    }
    return FALSE;
}

static void Achievements_CheckPassive(bool8 silent)
{
    u8 i;
    u16 dexCount;

    for (i = 0; i < NUM_BADGES; i++)
    {
        if (FlagGet(sBadgeFlags[i]))
            Achievements_GrantInternal(ACHV_BADGE_1 + i, silent);
    }

    dexCount = GetNationalPokedexCount(FLAG_GET_CAUGHT);
    if (dexCount >= 25)
        Achievements_GrantInternal(ACHV_DEX_25, silent);
    if (dexCount >= 100)
        Achievements_GrantInternal(ACHV_DEX_100, silent);
    if (dexCount >= 250)
        Achievements_GrantInternal(ACHV_DEX_250, silent);

    if (FlagGet(FLAG_DEFEATED_ELITE_4_SIDNEY)
     && FlagGet(FLAG_DEFEATED_ELITE_4_PHOEBE)
     && FlagGet(FLAG_DEFEATED_ELITE_4_GLACIA)
     && FlagGet(FLAG_DEFEATED_ELITE_4_DRAKE))
        Achievements_GrantInternal(ACHV_E4, silent);

    if (FlagGet(FLAG_SYS_GAME_CLEAR))
        Achievements_GrantInternal(ACHV_CHAMPION, silent);

    // Simbolo de ouro: FLAG_SYS_TOWER_GOLD + instalacao * 2
    // (instalacoes 0..6, FRONTIER_FACILITY_TOWER..PYRAMID).
    for (i = 0; i < 7; i++)
    {
        if (FlagGet(FLAG_SYS_TOWER_GOLD + i * 2))
        {
            Achievements_GrantInternal(ACHV_GOLD_SYMBOL, silent);
            break;
        }
    }

    if (Achievements_CheckFrontierStreak())
        Achievements_GrantInternal(ACHV_FRONTIER_7, silent);

    // Contadores da C2 (stubs: 0 ate a C2 prover os campos).
    if (Achievements_GetTrainerBattlesWon() >= 25)
        Achievements_GrantInternal(ACHV_TRAINER_25, silent);
    if (Achievements_GetTrainerBattlesWon() >= 100)
        Achievements_GrantInternal(ACHV_TRAINER_100, silent);
    if (Achievements_GetMegaEvolutionsUsed() >= 10)
        Achievements_GrantInternal(ACHV_MEGA_10, silent);
    if (Achievements_GetShiniesCaught() >= 5)
        Achievements_GrantInternal(ACHV_SHINY_5, silent);

    Achievements_CheckPlatinum(silent);
}

void Achievements_Tick(void)
{
    if (++sTickFrameCounter >= ACHV_TICK_PERIOD)
    {
        sTickFrameCounter = 0;
        Achievements_CheckPassive(FALSE);
    }
    Achievements_TryShowPendingToast();
}

void Achievements_OnReturnToField(void)
{
    sFishingBattle = FALSE;
}

void Achievements_RetroactiveScan(void)
{
    u8 i, j;

    if (FlagGet(FLAG_ACHV_RETRO_DONE))
        return;

    // Tudo aqui concede em silencio (sem toast): o jogador nao
    // precisa ver ate 30 avisos ao carregar o save -- o estado fica
    // visivel na tela de conquistas. O que nao tem registro
    // persistente no save (primeira Mega, primeiro shiny, pescaria)
    // NAO e concedido aqui: so na proxima ocorrencia (ver
    // VERIFICACAO-C1.md). Mesma regra dos contadores da C2 (A-01).
    if (FlagGet(FLAG_SYS_POKEMON_GET))
        Achievements_GrantInternal(ACHV_FIRST_STEPS, TRUE);

    if (GetGameStat(GAME_STAT_EVOLVED_POKEMON) > 0)
        Achievements_GrantInternal(ACHV_FIRST_EVO, TRUE);

    if (GetGameStat(GAME_STAT_HATCHED_EGGS) > 0)
        Achievements_GrantInternal(ACHV_HATCHER, TRUE);

    // Nivel 100: varre o grupo e as caixas do PC.
    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gPlayerParty[i], MON_DATA_SANITY_HAS_SPECIES)
         && !GetMonData(&gPlayerParty[i], MON_DATA_IS_EGG)
         && GetMonData(&gPlayerParty[i], MON_DATA_LEVEL) == MAX_LEVEL)
        {
            Achievements_GrantInternal(ACHV_LEVEL_100, TRUE);
            break;
        }
    }
    if (!Achievements_IsUnlocked(ACHV_LEVEL_100))
    {
        for (i = 0; i < TOTAL_BOXES_COUNT; i++)
        {
            for (j = 0; j < IN_BOX_COUNT; j++)
            {
                struct BoxPokemon *boxMon = &gPokemonStoragePtr->boxes[i][j];

                if (GetBoxMonData(boxMon, MON_DATA_SANITY_HAS_SPECIES)
                 && GetBoxMonData(boxMon, MON_DATA_LEVEL) == MAX_LEVEL)
                {
                    Achievements_GrantInternal(ACHV_LEVEL_100, TRUE);
                    break;
                }
            }
            if (Achievements_IsUnlocked(ACHV_LEVEL_100))
                break;
        }
    }

    // Lendarios: flags da Pokedex (captura registrada).
    if (GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_KYOGRE), FLAG_GET_CAUGHT)
     || GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_GROUDON), FLAG_GET_CAUGHT))
        Achievements_GrantInternal(ACHV_LEGEND_HOENN, TRUE);
    if (GetSetPokedexFlag(SpeciesToNationalPokedexNum(SPECIES_RAYQUAZA), FLAG_GET_CAUGHT))
        Achievements_GrantInternal(ACHV_SKY_GUARDIAN, TRUE);

    // Concurso Master: a lista de vencedores do salao (6 quadros)
    // guarda o rank; so vale se o vencedor for o jogador (o OT id
    // do quadro tem que ser o do save).
    for (i = 0; i < NUM_CONTEST_HALL_WINNERS; i++)
    {
        if (gSaveBlock1Ptr->contestWinners[i].contestRank == CONTEST_RANK_MASTER
         && gSaveBlock1Ptr->contestWinners[i].trainerId == T1_READ_32(gSaveBlock2Ptr->playerTrainerId))
        {
            Achievements_GrantInternal(ACHV_CONTEST_MASTER, TRUE);
            break;
        }
    }

    // Passivas (insignias, Pokedex, E4, Campeao, simbolo de ouro,
    // sequencia da Frontier, contadores C2).
    Achievements_CheckPassive(TRUE);

    FlagSet(FLAG_ACHV_RETRO_DONE);
}

static void Achievements_TryShowPendingToast(void)
{
    u8 id, taskId;

    if (sPendingToastFlags == 0)
        return;
    if (FindTaskIdByFunc(Task_AchievementsToast) != TASK_NONE)
        return;
    // So no overworld parado: sem fade, sem script (dialogo/evento),
    // sem impressor de texto ativo (caixa de mensagem) e sem o Start
    // menu aberto. Batalha nem chega aqui (o Tick so roda em
    // CB2_Overworld).
    if (gPaletteFade.active)
        return;
    if (ScriptContext_IsEnabled())
        return;
    if (IsTextPrinterActive(0))
        return;
    if (GetStartMenuWindowId() != WINDOW_NONE)
        return;

    for (id = 0; id < ACHV_COUNT; id++)
    {
        if (sPendingToastFlags & (1u << id))
        {
            sPendingToastFlags &= ~(1u << id);
            taskId = CreateTask(Task_AchievementsToast, 10);
            gTasks[taskId].tToastState = 0;
            gTasks[taskId].tToastTimer = 0;
            gTasks[taskId].tToastWindowId = WINDOW_NONE;
            gTasks[taskId].tToastAchvId = id;
            return;
        }
    }
}

static void Task_AchievementsToast(u8 taskId)
{
    switch (gTasks[taskId].tToastState)
    {
    case 0:
    {
        u8 windowId = AddWindow(&sAchievementsToastWindowTemplate);

        if (windowId == WINDOW_NONE)
        {
            DestroyTask(taskId);
            return;
        }
        gTasks[taskId].tToastWindowId = windowId;
        FillWindowPixelBuffer(windowId, PIXEL_FILL(1));
        DrawStdWindowFrame(windowId, FALSE);
        // Nome em y=16 (nao 18): o glifo FONT_NORMAL tem 15 linhas e a
        // janela tem 32 px -- em y=18 a ultima linha era cortada e os
        // descendentes (p/q/g/y/j) perdiam a pontinha da cauda (O2, fix
        // 2026-12-10). Em y=16 o glifo cabe inteiro (16+15=31) e nao
        // colide com o titulo (a tinta do titulo vai ate y=16 e as
        // maiusculas do nome comecam em y=19).
        AddTextPrinterParameterized(windowId, FONT_NORMAL, sToastTitle, 8, 2, TEXT_SKIP_DRAW, NULL);
        AddTextPrinterParameterized(windowId, FONT_NORMAL, Achievements_GetName(gTasks[taskId].tToastAchvId), 8, 16, TEXT_SKIP_DRAW, NULL);
        PutWindowTilemap(windowId);
        CopyWindowToVram(windowId, COPYWIN_FULL);
        // SE existente com som de moeda (decisao 2026-12-09 20:53
        // BRT: reutilizar um SE do jogo, estilo Sonic; trocar e 1
        // linha -- SE_SUCCESS e o sino de acerto do jogo).
        PlaySE(SE_SUCCESS);
        gTasks[taskId].tToastState = 1;
        gTasks[taskId].tToastTimer = 0;
        break;
    }
    case 1:
        // Se um dialogo, o Start menu ou uma batalha comecar no meio
        // do aviso, some. A limpeza no case 2 pula a VRAM se ha batalha: o
        // RemoveWindow nao apaga as entradas do tilemap e a janela
        // nova so reescreve o proprio retangulo -- sem limpar, sobram
        // restos do quadro do toast (menu: linha 18 + laterais das
        // linhas 15-17; dialogo: coluna x=1). Limpar e seguro: os
        // tiles do toast (0x36D-0x3DC) sao disjuntos dos da caixa de
        // dialogo (0x194-0x1FF) e do menu (0x21D-0x36C). (D1, fix
        // 2026-12-10: antes o case 1 punha tToastClear = FALSE e o
        // case 2 pulava a limpeza, com a premissa incorreta de que a
        // janela nova ja tinha reescrito esses tiles.)
        if (ScriptContext_IsEnabled()
         || GetStartMenuWindowId() != WINDOW_NONE
         || IsTextPrinterActive(0)
         || gMain.inBattle)
        {
            gTasks[taskId].tToastState = 2;
        }
        else if (++gTasks[taskId].tToastTimer >= ACHV_TOAST_FRAMES)
        {
            gTasks[taskId].tToastState = 2;
        }
        break;
    case 2:
    default:
    {
        u8 windowId = gTasks[taskId].tToastWindowId;

        if (windowId != WINDOW_NONE)
        {
            // D-19-013: com batalha a comecar nao tocar na VRAM --
            // a batalha e dona dos tiles (0x36D-0x3DC) e recarrega
            // o tilemap; basta remover a janela.
            if (!gMain.inBattle)
            {
                ClearStdWindowAndFrameToTransparent(windowId, FALSE);
                CopyWindowToVram(windowId, COPYWIN_GFX);
            }
            RemoveWindow(windowId);
        }
        DestroyTask(taskId);
        break;
    }
    }
}

// --- Gatilhos ---

void Achievements_OnStarterChosen(void)
{
    Achievements_Grant(ACHV_FIRST_STEPS);
}

void Achievements_OnFirstEvolution(void)
{
    Achievements_Grant(ACHV_FIRST_EVO);
}

void Achievements_OnFirstMega(void)
{
    Achievements_Grant(ACHV_FIRST_MEGA);
}

void Achievements_OnShinyEncounter(void)
{
    Achievements_Grant(ACHV_FIRST_SHINY);
}

void Achievements_OnCatch(u16 species, u32 personality)
{
    (void)personality; // reservado para a C2 (contador de shinies)
    if (sFishingBattle)
    {
        Achievements_Grant(ACHV_FISHER);
        sFishingBattle = FALSE;
    }
    if (species == SPECIES_KYOGRE || species == SPECIES_GROUDON)
        Achievements_Grant(ACHV_LEGEND_HOENN);
    else if (species == SPECIES_RAYQUAZA)
        Achievements_Grant(ACHV_SKY_GUARDIAN);
    // Contagem da Pokedex (25/100/250): checagem passiva do Tick.
}

void Achievements_OnFishingBattleStart(void)
{
    sFishingBattle = TRUE;
}

void Achievements_OnEggHatched(void)
{
    Achievements_Grant(ACHV_HATCHER);
}

void Achievements_OnLevel100(void)
{
    Achievements_Grant(ACHV_LEVEL_100);
}

void Achievements_OnContestMasterWin(void)
{
    Achievements_Grant(ACHV_CONTEST_MASTER);
}

// --- Contrato C2: stubs (retornam 0 ate a C2 prover os campos) ---
u16 Achievements_GetTrainerBattlesWon(void)
{
    // C2: return gSaveBlock2Ptr->achvTrainerBattlesWon;
    return 0;
}

u16 Achievements_GetMegaEvolutionsUsed(void)
{
    // C2: return gSaveBlock2Ptr->achvMegaEvolutionsUsed;
    return 0;
}

u16 Achievements_GetShiniesCaught(void)
{
    // C2: return gSaveBlock2Ptr->achvShiniesCaught;
    return 0;
}

#undef tToastState
#undef tToastTimer
#undef tToastWindowId
#undef tToastAchvId
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    if len(FLAGS) != ACHV_COUNT:
        fail("tabela FLAGS com %d entradas (esperava %d)" % (len(FLAGS), ACHV_COUNT))
    if len(ACHIEVEMENTS) != ACHV_COUNT:
        fail("tabela ACHIEVEMENTS com %d entradas (esperava %d)"
             % (len(ACHIEVEMENTS), ACHV_COUNT))
    for (flag, _val, name), (aname, _d1, _d2, _tier) in zip(FLAGS, ACHIEVEMENTS):
        if name != aname:
            fail("nome divergente: flag %s diz %r, tabela diz %r"
                 % (flag, name, aname))
    for i, (_flag, val, _name) in enumerate(FLAGS):
        if val != 0x290 + i:
            fail("flag %s fora de ordem: 0x%X (esperava 0x%X)"
                 % (_flag, val, 0x290 + i))

    flags_path = repo + "/" + FLAGS_REL
    try:
        raw = read_bytes(flags_path)
    except OSError:
        fail("arquivo nao existe: %s" % flags_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % FLAGS_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % FLAGS_REL)

    # --- estado atual ---
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes em %s" % (MARKER, marker_count, FLAGS_REL))
    achv_defines = sum(1 for (flag, _v, _n) in FLAGS if text.count("#define " + flag + " ") == 1)
    retro_define = text.count("#define FLAG_ACHV_RETRO_DONE ") == 1
    unused_lines = UNUSED_RE.findall(text)
    unused_block = [int(h, 16) for h in unused_lines]
    unused_290_2ae = [v for v in unused_block if 0x290 <= v <= 0x2AE]

    header_path = repo + "/" + HEADER_REL
    source_path = repo + "/" + SOURCE_REL
    header_exists = False
    source_exists = False
    try:
        header_raw = read_bytes(header_path)
        header_exists = True
    except OSError:
        header_raw = b""
    try:
        source_raw = read_bytes(source_path)
        source_exists = True
    except OSError:
        source_raw = b""

    if marker_count == 1:
        if achv_defines != ACHV_COUNT or not retro_define:
            fail("estado parcial: marcador presente mas %d/30 defines "
                 "FLAG_ACHV_* e retro=%s" % (achv_defines, retro_define))
        if not header_exists or MARKER not in header_raw.decode("utf-8", "replace"):
            fail("estado parcial: marcador presente mas %s ausente ou sem marcador" % HEADER_REL)
        if not source_exists or MARKER not in source_raw.decode("utf-8", "replace"):
            fail("estado parcial: marcador presente mas %s ausente ou sem marcador" % SOURCE_REL)
        # Frente1: a C2 (passo posterior) edita achievements.h/.c
        # (declara OnTrainerBattleWon/OnMegaUsed, implementa os
        # contadores). Aceitar o estado sucessor assinado pela C2 em
        # vez de exigir o conteudo exato do nucleo.
        _hdr = header_raw.decode("utf-8")
        _src = source_raw.decode("utf-8")
        _c2 = ("EDU_CONQUISTAS_C2_CONTADORES_19" in _src
               and "void Achievements_OnTrainerBattleWon(void);" in _hdr
               and "void Achievements_OnMegaUsed(void);" in _hdr)
        if _hdr != HEADER_CONTENT and not _c2:
            fail("estado parcial: %s difere do conteudo esperado" % HEADER_REL)
        if _src != SOURCE_CONTENT and not _c2:
            fail("estado parcial: %s difere do conteudo esperado" % SOURCE_REL)
        print("SKIP: nucleo C1 ja aplicado (marcador presente, 30 flags + retro + 2 arquivos)")
        return 0

    # Marcador ausente: pendente; o estado antigo tem que ser o da cadeia.
    if achv_defines != 0 or retro_define:
        fail("estado parcial: marcador ausente mas %d define(s) FLAG_ACHV_* ja existem"
             % (achv_defines + (1 if retro_define else 0)))
    if header_exists or source_exists:
        fail("estado parcial: marcador ausente mas %s existe"
             % (HEADER_REL if header_exists else SOURCE_REL))
    if len(unused_290_2ae) != 31:
        fail("bloco 0x290-0x2AE: %d linhas FLAG_UNUSED_* (esperava 31) — "
             "estado diferente da cadeia 1.7.2?" % len(unused_290_2ae))
    if sorted(unused_290_2ae) != list(range(0x290, 0x2AF)):
        fail("bloco 0x290-0x2AE incompleto ou fora de ordem — estado diferente da cadeia?")

    # --- mede as larguras com a tabela real da arvore ---
    width = load_widths(repo)
    print("larguras medidas (tabela da arvore, FONT_NORMAL):")
    worst_name = 0
    worst_desc = 0
    for (name, d1, d2, _tier) in ACHIEVEMENTS:
        w = width(name)
        worst_name = max(worst_name, w)
        if w > NAME_BUDGET_PX:
            fail("nome %r tem %d px (orcamento: %d px)" % (name, w, NAME_BUDGET_PX))
        for d in (d1, d2):
            if d == "":
                continue
            wd = width(d)
            worst_desc = max(worst_desc, wd)
            if wd > DESC_BUDGET_PX:
                fail("descricao %r tem %d px (orcamento: %d px)" % (d, wd, DESC_BUDGET_PX))
    print("  nome mais largo: %d px (orcamento: %d px)" % (worst_name, NAME_BUDGET_PX))
    print("  descricao mais larga: %d px (orcamento: %d px)" % (worst_desc, DESC_BUDGET_PX))
    print("  nomes/descricoes acentuados (pt-BR da 1.8+, Frente 2)")

    print("mudanca: %s: 31 linhas FLAG_UNUSED_* -> FLAG_ACHV_* + marcador" % FLAGS_REL)
    print("mudanca: cria %s (%d linhas)" % (HEADER_REL, HEADER_CONTENT.count("\n")))
    print("mudanca: cria %s (%d linhas)" % (SOURCE_REL, SOURCE_CONTENT.count("\n")))
    print("sha256 antes (%s): %s" % (FLAGS_REL, sha256_bytes(raw)))

    if args.check:
        print("CHECK: pendente (marcador ausente, bloco 0x290-0x2AE intacto)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao ---
    new_text = text
    for (flag, val, name) in FLAGS:
        old_line = "#define FLAG_UNUSED_0x%03X  0x%03X // Unused Flag" % (val, val)
        new_line = "#define %-24s 0x%03X // Conquistas C1 (1.9): %s" % (flag, val, name)
        if new_text.count(old_line) != 1:
            fail("auto-verificacao: linha antiga de %s != 1" % flag)
        new_text = new_text.replace(old_line, new_line, 1)
    old_retro = "#define FLAG_UNUSED_0x2AE  0x2AE // Unused Flag"
    new_retro = ("#define FLAG_ACHV_RETRO_DONE   0x2AE // Conquistas C1 (1.9): varredura retroativa feita\n"
                 "// %s: 30 flags 0x290-0x2AD (uma por conquista) + 0x2AE (retro feita). "
                 "O Adm usa so a 0x28F; o bloco 0x290-0x2AD foi medido livre." % MARKER)
    if new_text.count(old_retro) != 1:
        fail("auto-verificacao: linha antiga da 0x2AE != 1")
    new_text = new_text.replace(old_retro, new_retro, 1)

    # --- auto-verificacao antes de escrever ---
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    for (flag, _val, _name) in FLAGS:
        if new_text.count("#define " + flag + " ") != 1:
            fail("auto-verificacao: define %s != 1 apos a reescrita" % flag)
    if new_text.count("#define FLAG_ACHV_RETRO_DONE ") != 1:
        fail("auto-verificacao: define FLAG_ACHV_RETRO_DONE != 1 apos a reescrita")
    if UNUSED_RE.search(new_text) and any(0x290 <= int(h, 16) <= 0x2AE for h in UNUSED_RE.findall(new_text)):
        fail("auto-verificacao: ainda ha FLAG_UNUSED_* em 0x290-0x2AE")
    # Round-trip: voltar as 31 linhas ao texto antigo reproduz o original.
    roundtrip = new_text
    for (flag, val, _name) in FLAGS:
        new_line = "#define %-24s 0x%03X // Conquistas C1 (1.9): %s" % (flag, val, _name)
        old_line = "#define FLAG_UNUSED_0x%03X  0x%03X // Unused Flag" % (val, val)
        if roundtrip.count(new_line) != 1:
            fail("auto-verificacao: linha nova de %s != 1 no round-trip" % flag)
        roundtrip = roundtrip.replace(new_line, old_line, 1)
    roundtrip = roundtrip.replace(new_retro, old_retro, 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(flags_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    with open(header_path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_CONTENT)
    with open(source_path, "w", encoding="utf-8", newline="") as f:
        f.write(SOURCE_CONTENT)
    print("sha256 depois (%s): %s" % (FLAGS_REL, sha256_bytes(new_text.encode("utf-8"))))
    print("sha256 (%s): %s" % (HEADER_REL, sha256_bytes(HEADER_CONTENT.encode("utf-8"))))
    print("sha256 (%s): %s" % (SOURCE_REL, sha256_bytes(SOURCE_CONTENT.encode("utf-8"))))
    print("APLICADO: nucleo C1 (30 flags + retro + achievements.h/.c)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
