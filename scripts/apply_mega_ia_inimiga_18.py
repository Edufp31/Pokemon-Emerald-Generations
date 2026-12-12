#!/usr/bin/env python3
"""
apply_mega_ia_inimiga_18.py
============================
IA inimiga da Mega Evolucao, opcao C (decisao do Eduardo, mescla Mega
da 1.8): SO lideres de ginasio, Elite Four e Campeao megaevoluem.
Nenhum outro treinador, nenhum selvagem, nenhum parceiro NPC.

O que faz (2 arquivos, validando TODAS as ancoras antes de escrever):

1. src/battle_controller_opponent.c -- gate + hook:
   - lista explicita e auditavel de 68 IDs de treinador elegiveis
     (8 ginasios incl. Tate&Liza e as variantes Juan/Wallace do 8o,
     Elite Four e Campeao Steven/Wallace; variantes rematch _2.._5,
     _2_SINGLE e _HARD dos mesmos personagens incluidas);
   - o pedido (gBattleStruct->megaRequested[battler]) so e armado no
     ramo "default" de OpponentHandleChooseMove, isto e, quando a IA
     ja escolheu um golpe de verdade (nao em troca, item, fuga,
     watch, Palace nem selvagem), com especie+pedra validas pela
     tabela existente (GetMegaEvolutionTargetSpecies), lado ainda sem
     Mega usada (megaUsed[side]) e parceiro de dupla sem pedido
     armado (no maximo 1 pedido por lado);
   - pedidos obsoletos expiram: megaRequested do battler e limpo no
     inicio de OpponentHandleChooseAction e de
     OpponentHandleChooseMove de cada turno (alem do A-02 ja existente
     em HandleAction_UseMove para faint/ausente);
   - Rayquaza inimigo continua fora: especie explicitamente excluida
     e nenhuma pedra casa com ele na tabela (sem Dragon Ascent para
     treinador nenhum);
   - Frontier/Trainer Hill/Secret Base/e-Reader/link/gravada/safari/
     primeira batalha/roamer excluidos por flags, mesmo se um ID
     elegivel aparecesse nesses modos.
   A transformacao em si e o bloco ja existente de
   HandleAction_UseMove (src/battle_util.c), que ja trata o lado
   inimigo e o limite megaUsed[side]. Este script NAO toca
   battle_util.c, animacao, mensagens nem o controlador do jogador.

2. src/data/trainer_parties.h -- pedras especificas (as nossas 40)
   no heldItem de UMA especie ja presente e capaz em 43 parties
   elegiveis, preferindo o ace/mais tematico. Nenhuma especie, nivel
   ou golpe muda (rebalanceamento e 1.9); o item segurado anterior
   daquele mon e substituido pela pedra. Parties elegiveis sem
   especie capaz no time atual ficam sem pedra (ver relatorio).

Ordem na cadeia da 1.8: depois do passo 13 (Dragon Ascent) e antes
dos sprites Soul Gold normais (passos 14-16).

Uso:
    python3 apply_mega_ia_inimiga_18.py --root <raiz-da-copia>
        [--dry-run] [--check]

State-aware e idempotente: 2a execucao imprime SKIP e sai 0.
--check sai 1 se a arvore mudaria, 0 se ja esta aplicado.
Falha alto (sem escrita parcial) se qualquer ancora divergir.
Codigo C compativel com agbcc/C89 (declaracoes no inicio do bloco).
"""

import argparse
import os
import re
import sys

CONTROLLER_PATH = "src/battle_controller_opponent.c"
PARTIES_PATH = "src/data/trainer_parties.h"
TRAINERS_PATH = "src/data/trainers.h"
OPPONENTS_PATH = "include/constants/opponents.h"
POKEMON_PATH = "src/pokemon.c"
MARKER = "EDU_MEGA_IA_INIMIGA_18"

# ---------------------------------------------------------------- gate
# IDs elegiveis (opcao C). Agrupados por personagem; variantes
# rematch/hard dos mesmos personagens entram no gate mesmo quando a
# party atual nao tem especie capaz (sem pedra = sem efeito).
ELIGIBLE_TRAINERS = [
    # Lideres de ginasio (1a luta, rematches _2.._5 e _HARD)
    "TRAINER_ROXANNE_1", "TRAINER_ROXANNE_2", "TRAINER_ROXANNE_3",
    "TRAINER_ROXANNE_4", "TRAINER_ROXANNE_5", "TRAINER_ROXANNE_HARD",
    "TRAINER_BRAWLY_1", "TRAINER_BRAWLY_1_2", "TRAINER_BRAWLY_1_3",
    "TRAINER_BRAWLY_2", "TRAINER_BRAWLY_3", "TRAINER_BRAWLY_4",
    "TRAINER_BRAWLY_5", "TRAINER_BRAWLY_HARD",
    "TRAINER_WATTSON_1", "TRAINER_WATTSON_2", "TRAINER_WATTSON_3",
    "TRAINER_WATTSON_4", "TRAINER_WATTSON_5", "TRAINER_WATTSON_HARD",
    "TRAINER_FLANNERY_1", "TRAINER_FLANNERY_2", "TRAINER_FLANNERY_3",
    "TRAINER_FLANNERY_4", "TRAINER_FLANNERY_5", "TRAINER_FLANNERY_HARD",
    "TRAINER_NORMAN_1", "TRAINER_NORMAN_2", "TRAINER_NORMAN_3",
    "TRAINER_NORMAN_4", "TRAINER_NORMAN_5", "TRAINER_NORMAN_HARD",
    "TRAINER_WINONA_1", "TRAINER_WINONA_2", "TRAINER_WINONA_3",
    "TRAINER_WINONA_4", "TRAINER_WINONA_5", "TRAINER_WINONA_HARD",
    "TRAINER_TATE_AND_LIZA_1", "TRAINER_TATE_AND_LIZA_2",
    "TRAINER_TATE_AND_LIZA_3", "TRAINER_TATE_AND_LIZA_4",
    "TRAINER_TATE_AND_LIZA_5", "TRAINER_TATE_AND_LIZA_HARD",
    # 8o ginasio: Juan e Wallace_1 (variantes do mesmo posto)
    "TRAINER_JUAN_1", "TRAINER_JUAN_2", "TRAINER_JUAN_3",
    "TRAINER_JUAN_4", "TRAINER_JUAN_5", "TRAINER_JUAN_HARD",
    "TRAINER_WALLACE_1",
    # Elite Four (1a luta, rematch _2/_2_SINGLE e _HARD)
    "TRAINER_SIDNEY", "TRAINER_SIDNEY_2", "TRAINER_SIDNEY_2_SINGLE",
    "TRAINER_SIDNEY_HARD",
    "TRAINER_PHOEBE", "TRAINER_PHOEBE_2", "TRAINER_PHOEBE_2_SINGLE",
    "TRAINER_PHOEBE_HARD",
    "TRAINER_GLACIA", "TRAINER_GLACIA_2", "TRAINER_GLACIA_HARD",
    "TRAINER_DRAKE", "TRAINER_DRAKE_2", "TRAINER_DRAKE_HARD",
    # Campeao: Steven_1 (Liga), Wallace_2 (rematch de Campeao) e
    # Steven_2 (pos-jogo, Meteor Falls; mesmo personagem)
    "TRAINER_STEVEN_1", "TRAINER_WALLACE_2", "TRAINER_STEVEN_2",
]

# --------------------------------------------------------------- pedras
# (rotulo, party, indice do mon na party, especie, item atual, pedra)
# Medido na base pos-1.7.4 + 19 passos da 1.8 (tree2). Uma pedra por
# party; especie ja presente e capaz; ace/mais tematico.
STONES = [
    ("Roxanne rematch 4", "sParty_Roxanne4", 0, "SPECIES_TYRANITAR",
     "ITEM_QUICK_CLAW", "ITEM_TYRANITARITE"),
    ("Roxanne rematch 5", "sParty_Roxanne5", 0, "SPECIES_TYRANITAR",
     "ITEM_CHOICE_BAND", "ITEM_TYRANITARITE"),
    ("Brawly rematch 4", "sParty_Brawly4", 2, "SPECIES_MEDICHAM",
     "ITEM_BLACK_BELT", "ITEM_MEDICHAMITE"),
    ("Brawly rematch 5", "sParty_Brawly5", 3, "SPECIES_MEDICHAM",
     "ITEM_CHOICE_BAND", "ITEM_MEDICHAMITE"),
    ("Brawly hard", "sParty_BrawlyHard", 1, "SPECIES_MEDICHAM",
     "ITEM_NONE", "ITEM_MEDICHAMITE"),
    ("Wattson 1", "sParty_Wattson1", 3, "SPECIES_MANECTRIC",
     "ITEM_LUM_BERRY", "ITEM_MANECTITE"),
    ("Wattson rematch 2", "sParty_Wattson2", 4, "SPECIES_MANECTRIC",
     "ITEM_MAGNET", "ITEM_MANECTITE"),
    ("Wattson rematch 3", "sParty_Wattson3", 4, "SPECIES_MANECTRIC",
     "ITEM_MAGNET", "ITEM_MANECTITE"),
    ("Wattson rematch 4", "sParty_Wattson4", 5, "SPECIES_MANECTRIC",
     "ITEM_MAGNET", "ITEM_MANECTITE"),
    ("Wattson rematch 5", "sParty_Wattson5", 5, "SPECIES_MANECTRIC",
     "ITEM_MAGNET", "ITEM_MANECTITE"),
    ("Wattson hard", "sParty_WattsonHard", 2, "SPECIES_MANECTRIC",
     "ITEM_NONE", "ITEM_MANECTITE"),
    ("Flannery 1", "sParty_Flannery1", 2, "SPECIES_CAMERUPT",
     "ITEM_NONE", "ITEM_CAMERUPTITE"),
    ("Flannery rematch 3", "sParty_Flannery3", 2, "SPECIES_CAMERUPT",
     "ITEM_WHITE_HERB", "ITEM_CAMERUPTITE"),
    ("Flannery rematch 4", "sParty_Flannery4", 1, "SPECIES_CAMERUPT",
     "ITEM_QUICK_CLAW", "ITEM_CAMERUPTITE"),
    ("Flannery rematch 5", "sParty_Flannery5", 3, "SPECIES_BLAZIKEN",
     "ITEM_BLACK_BELT", "ITEM_BLAZIKENITE"),
    ("Flannery hard", "sParty_FlanneryHard", 1, "SPECIES_CAMERUPT",
     "ITEM_NONE", "ITEM_CAMERUPTITE"),
    ("Winona 1", "sParty_Winona1", 4, "SPECIES_ALTARIA",
     "ITEM_LUM_BERRY", "ITEM_ALTARIANITE"),
    ("Winona rematch 2", "sParty_Winona2", 5, "SPECIES_ALTARIA",
     "ITEM_LUM_BERRY", "ITEM_ALTARIANITE"),
    ("Winona rematch 3", "sParty_Winona3", 5, "SPECIES_ALTARIA",
     "ITEM_CHOICE_BAND", "ITEM_ALTARIANITE"),
    ("Winona rematch 4", "sParty_Winona4", 5, "SPECIES_ALTARIA",
     "ITEM_CHOICE_BAND", "ITEM_ALTARIANITE"),
    ("Winona rematch 5", "sParty_Winona5", 5, "SPECIES_ALTARIA",
     "ITEM_LUM_BERRY", "ITEM_ALTARIANITE"),
    ("Winona hard", "sParty_WinonaHard", 3, "SPECIES_ALTARIA",
     "ITEM_NONE", "ITEM_ALTARIANITE"),
    ("Tate&Liza 1", "sParty_TateAndLiza1", 2, "SPECIES_MEDICHAM",
     "ITEM_NONE", "ITEM_MEDICHAMITE"),
    ("Tate&Liza rematch 3", "sParty_TateAndLiza3", 2, "SPECIES_GARDEVOIR",
     "ITEM_TWISTED_SPOON", "ITEM_GARDEVOIRITE"),
    ("Tate&Liza rematch 4", "sParty_TateAndLiza4", 3, "SPECIES_ALAKAZAM",
     "ITEM_CHOICE_BAND", "ITEM_ALAKAZITE"),
    ("Tate&Liza rematch 5", "sParty_TateAndLiza5", 5, "SPECIES_METAGROSS",
     "ITEM_WIKI_BERRY", "ITEM_METAGROSSITE"),
    ("Tate&Liza hard", "sParty_TateAndLizaHard", 3, "SPECIES_METAGROSS",
     "ITEM_NONE", "ITEM_METAGROSSITE"),
    ("Juan rematch 5", "sParty_Juan5", 4, "SPECIES_BLASTOISE",
     "ITEM_MYSTIC_WATER", "ITEM_BLASTOISINITE"),
    ("Wallace Campeao rematch", "sParty_Wallace2", 4, "SPECIES_GYARADOS",
     "ITEM_LUM_BERRY", "ITEM_GYARADOSITE"),
    ("Sidney 1", "sParty_Sidney", 4, "SPECIES_ABSOL",
     "ITEM_FIGY_BERRY", "ITEM_ABSOLITE"),
    ("Sidney rematch 2", "sParty_Sidney2", 5, "SPECIES_ABSOL",
     "ITEM_CHOICE_BAND", "ITEM_ABSOLITE"),
    ("Sidney hard", "sParty_SidneyHard", 3, "SPECIES_ABSOL",
     "ITEM_NONE", "ITEM_ABSOLITE"),
    ("Phoebe 1", "sParty_Phoebe", 0, "SPECIES_SABLEYE",
     "ITEM_SITRUS_BERRY", "ITEM_SABLEYNITE"),
    ("Phoebe rematch 2", "sParty_Phoebe2", 4, "SPECIES_GENGAR",
     "ITEM_SPELL_TAG", "ITEM_GENGARITE"),
    ("Phoebe hard", "sParty_PhoebeHard", 1, "SPECIES_SABLEYE",
     "ITEM_NONE", "ITEM_SABLEYNITE"),
    ("Glacia 1", "sParty_Glacia", 0, "SPECIES_GLALIE",
     "ITEM_NONE", "ITEM_GLALITITE"),
    ("Glacia rematch 2", "sParty_Glacia2", 2, "SPECIES_GLALIE",
     "ITEM_NEVER_MELT_ICE", "ITEM_GLALITITE"),
    # dois Glalie na party hard: pedra no de maior nivel (idx 2, lvl 64)
    ("Glacia hard", "sParty_GlaciaHard", 2, "SPECIES_GLALIE",
     "ITEM_NONE", "ITEM_GLALITITE"),
    ("Drake 1", "sParty_Drake", 4, "SPECIES_SALAMENCE",
     "ITEM_LEFTOVERS", "ITEM_SALAMENCITE"),
    ("Drake rematch 2", "sParty_Drake2", 5, "SPECIES_SALAMENCE",
     "ITEM_LUM_BERRY", "ITEM_SALAMENCITE"),
    ("Drake hard", "sParty_DrakeHard", 4, "SPECIES_SALAMENCE",
     "ITEM_NONE", "ITEM_SALAMENCITE"),
    ("Steven Campeao", "sParty_Steven1", 5, "SPECIES_METAGROSS",
     "ITEM_LUM_BERRY", "ITEM_METAGROSSITE"),
    ("Steven pos-jogo", "sParty_Steven2", 5, "SPECIES_METAGROSS",
     "ITEM_LUM_BERRY", "ITEM_METAGROSSITE"),
]

# ------------------------------------------------------------- ancoras C
INCLUDE_ANCHOR = '#include "constants/moves.h"\n'
INCLUDE_NEW = ('#include "constants/moves.h"\n'
               '#include "constants/opponents.h" /* %s */\n' % MARKER)

CHOOSE_ACTION_ANCHOR = (
    "static void OpponentHandleChooseAction(void)\n"
    "{\n"
    "    AI_TrySwitchOrUseItem();\n"
)


def trainer_list_c():
    lines = []
    for i in range(0, len(ELIGIBLE_TRAINERS), 3):
        lines.append("    " + ", ".join(ELIGIBLE_TRAINERS[i:i + 3]) + ",")
    return "\n".join(lines)


HELPER_BLOCK = """/* === EDU_MEGA_IA_INIMIGA_18 START === */
// IA inimiga da Mega (opcao C): SO lideres de ginasio, Elite Four e
// Campeao megaevoluem. Gate por ID explicito de treinador (nunca por
// classe: classe vazaria para treinadores genericos). O pedido so e
// armado quando a IA ja escolheu um golpe (ramo default de
// OpponentHandleChooseMove); a transformacao e o bloco existente de
// HandleAction_UseMove, que impoe megaUsed[side] (1 Mega por lado).
static const u16 sMegaIaInimigaTrainers[] =
{
%s
};

static bool8 IsMegaIaInimigaTrainer(u16 trainerId)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sMegaIaInimigaTrainers); i++)
    {
        if (sMegaIaInimigaTrainers[i] == trainerId)
            return TRUE;
    }
    return FALSE;
}

static u16 GetMegaIaInimigaTrainerId(u8 battler)
{
    // Em dupla de dois oponentes, o battler da esquerda e o treinador
    // A e o da direita e o B (mesmo criterio de
    // OpponentHandleDrawTrainerPic). Fora disso, so existe o A:
    // Tate&Liza sao um treinador so controlando os dois battlers.
    if ((gBattleTypeFlags & BATTLE_TYPE_TWO_OPPONENTS)
        && GetBattlerPosition(battler) != B_POSITION_OPPONENT_LEFT)
        return gTrainerBattleOpponent_B;
    return gTrainerBattleOpponent_A;
}

static void TryArmMegaIaInimiga(void)
{
    u8 side;
    u8 partner;

    // So batalha de treinador comum: nada de selvagem, Frontier,
    // Trainer Hill, Secret Base, e-Reader, link, gravada, safari,
    // primeira batalha ou roamer, mesmo com ID elegivel nesses modos.
    if (!(gBattleTypeFlags & BATTLE_TYPE_TRAINER))
        return;
    if (gBattleTypeFlags & (BATTLE_TYPE_LINK | BATTLE_TYPE_FRONTIER
        | BATTLE_TYPE_TRAINER_HILL | BATTLE_TYPE_SECRET_BASE
        | BATTLE_TYPE_EREADER_TRAINER | BATTLE_TYPE_RECORDED
        | BATTLE_TYPE_RECORDED_LINK | BATTLE_TYPE_SAFARI
        | BATTLE_TYPE_FIRST_BATTLE | BATTLE_TYPE_ROAMER))
        return;
    side = GetBattlerSide(gActiveBattler);
    if (side != B_SIDE_OPPONENT)
        return;
    if (gBattleMons[gActiveBattler].hp == 0)
        return;
    if (gBattleStruct->megaUsed[side])
        return;
    // Dupla: no maximo um pedido armado por lado. Quem escolhe
    // primeiro arma; o parceiro so arma num turno em que o outro nao
    // tiver pedido (ex.: trocou, desmaiou ou ja megaevoluiu e o
    // megaUsed acima barra).
    if (IsDoubleBattle())
    {
        partner = gActiveBattler ^ 2;
        if (gBattleStruct->megaRequested[partner])
            return;
    }
    if (!IsMegaIaInimigaTrainer(GetMegaIaInimigaTrainerId(gActiveBattler)))
        return;
    // Rayquaza inimigo fica fora (sem Dragon Ascent para treinador);
    // a tabela de pedras tambem nao casa nenhuma pedra com ele.
    if (gBattleMons[gActiveBattler].species == SPECIES_RAYQUAZA)
        return;
    if (GetMegaEvolutionTargetSpecies(gBattleMons[gActiveBattler].species,
                                      gBattleMons[gActiveBattler].item)
        == SPECIES_NONE)
        return;
    gBattleStruct->megaRequested[gActiveBattler] = TRUE;
}
/* === EDU_MEGA_IA_INIMIGA_18 END === */

""" % trainer_list_c()

CHOOSE_ACTION_NEW = (
    HELPER_BLOCK +
    "static void OpponentHandleChooseAction(void)\n"
    "{\n"
    "    // EDU_MEGA_IA_INIMIGA_18: pedido de turno anterior expira aqui;\n"
    "    // so volta a armar se a IA escolher golpe neste turno. Sem\n"
    "    // isto, troca/faint/forced switch deixaria pedido obsoleto\n"
    "    // para o substituto do mesmo indice de battler.\n"
    "    gBattleStruct->megaRequested[gActiveBattler] = FALSE;\n"
    "    AI_TrySwitchOrUseItem();\n"
)

CHOOSE_MOVE_ANCHOR = (
    "static void OpponentHandleChooseMove(void)\n"
    "{\n"
    "    if (gBattleTypeFlags & BATTLE_TYPE_PALACE)\n"
)
CHOOSE_MOVE_NEW = (
    "static void OpponentHandleChooseMove(void)\n"
    "{\n"
    "    // EDU_MEGA_IA_INIMIGA_18: idem ChooseAction; Palace, selvagem,\n"
    "    // fuga e watch nao armam (so o ramo default abaixo arma).\n"
    "    gBattleStruct->megaRequested[gActiveBattler] = FALSE;\n"
    "    if (gBattleTypeFlags & BATTLE_TYPE_PALACE)\n"
)

DEFAULT_ANCHOR = (
    "            default:\n"
    "                if (gBattleMoves[moveInfo->moves[chosenMoveId]].target"
    " & (MOVE_TARGET_USER_OR_SELECTED | MOVE_TARGET_USER))\n"
)
DEFAULT_NEW = (
    "            default:\n"
    "                // EDU_MEGA_IA_INIMIGA_18: a IA escolheu um golpe de\n"
    "                // verdade; armar a Mega (gate dentro da funcao).\n"
    "                TryArmMegaIaInimiga();\n"
    "                if (gBattleMoves[moveInfo->moves[chosenMoveId]].target"
    " & (MOVE_TARGET_USER_OR_SELECTED | MOVE_TARGET_USER))\n"
)


def fail(msg):
    sys.exit("ERRO: " + msg)


def read(root, rel):
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        fail("arquivo ausente: %s" % rel)
    with open(path) as f:
        return f.read()


def parse_parties(text):
    """party -> (inicio, fim, [(especie, item, ini_item, fim_item)])"""
    parties = {}
    for m in re.finditer(
            r"static const struct TrainerMon (sParty_\w+)\[\] = \{"
            r"(.*?)\n\};", text, re.S):
        body_start = m.start(2)
        mons = []
        for blk in re.finditer(r"\{(.*?)\n    \},?", m.group(2), re.S):
            b = blk.group(1)
            sp = re.search(r"\.species = (\w+)", b)
            if not sp:
                continue
            it = re.search(r"\.heldItem = (\w+)", b)
            if not it:
                mons.append((sp.group(1), None, -1, -1))
            else:
                start = body_start + blk.start(1) + it.start(1)
                mons.append((sp.group(1), it.group(1),
                             start, start + len(it.group(1))))
        parties[m.group(1)] = mons
    return parties


def party_users(trainers_text):
    """party -> [trainerIds que a usam em gTrainers]"""
    headers = [(m.start(), m.group(1)) for m in re.finditer(
        r"\[(TRAINER_\w+)\] =\s*\{", trainers_text)]
    users = {}
    for m in re.finditer(r"TRAINER_MON\((sParty_\w+)\)", trainers_text):
        owner = None
        for pos, name in headers:
            if pos > m.start():
                break
            owner = name
        users.setdefault(m.group(1), []).append(owner)
    return users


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

    controller = read(root, CONTROLLER_PATH)
    parties_text = read(root, PARTIES_PATH)
    trainers_text = read(root, TRAINERS_PATH)
    opponents_text = read(root, OPPONENTS_PATH)
    pokemon_text = read(root, POKEMON_PATH)

    # ---- pre-checagens globais (nada e escrito antes de tudo passar)
    for tid in ELIGIBLE_TRAINERS:
        if not re.search(r"#define %s\s+\d+" % tid, opponents_text):
            fail("treinador elegivel nao existe em %s: %s"
                 % (OPPONENTS_PATH, tid))
    if len(set(ELIGIBLE_TRAINERS)) != len(ELIGIBLE_TRAINERS):
        fail("lista de elegiveis tem ID duplicado")
    mega_pairs = set(re.findall(
        r"\{ (ITEM_\w+), (SPECIES_\w+), (SPECIES_\w+) \}", pokemon_text))
    mega_pairs = set((item, species) for item, species, _ in mega_pairs)
    if len(mega_pairs) < 40:
        fail("gMegaEvolutionTable nao encontrada/completa em %s "
             "(%d pares)" % (POKEMON_PATH, len(mega_pairs)))
    if "megaRequested" not in read(root, "include/battle.h"):
        fail("megaRequested nao existe em include/battle.h "
             "(sistema Mega base ausente)")

    # ---- controlador: estado atual
    controller_done = MARKER in controller
    if controller_done:
        for piece in (INCLUDE_NEW, HELPER_BLOCK, CHOOSE_MOVE_NEW,
                      DEFAULT_NEW):
            if piece not in controller:
                fail("marcador %s presente mas peca ausente em %s; "
                     "estado parcial, revisar manualmente"
                     % (MARKER, CONTROLLER_PATH))
        new_controller = controller
    else:
        for anchor in (INCLUDE_ANCHOR, CHOOSE_ACTION_ANCHOR,
                       CHOOSE_MOVE_ANCHOR, DEFAULT_ANCHOR):
            if controller.count(anchor) != 1:
                fail("ancora nao unica/ausente em %s: %r (count=%d)"
                     % (CONTROLLER_PATH, anchor[:60],
                        controller.count(anchor)))
        new_controller = controller.replace(INCLUDE_ANCHOR, INCLUDE_NEW, 1)
        new_controller = new_controller.replace(
            CHOOSE_ACTION_ANCHOR, CHOOSE_ACTION_NEW, 1)
        new_controller = new_controller.replace(
            CHOOSE_MOVE_ANCHOR, CHOOSE_MOVE_NEW, 1)
        new_controller = new_controller.replace(
            DEFAULT_ANCHOR, DEFAULT_NEW, 1)

    # ---- parties: validar cada pedra antes de escrever
    parties = parse_parties(parties_text)
    users = party_users(trainers_text)
    eligible = set(ELIGIBLE_TRAINERS)
    edits = []      # (inicio, fim, pedra, rotulo)
    already = 0
    seen_parties = set()
    for label, party, idx, species, old_item, stone in STONES:
        if party in seen_parties:
            fail("party repetida na tabela de pedras: %s" % party)
        seen_parties.add(party)
        if (stone, species) not in mega_pairs:
            fail("%s: pedra %s nao casa com %s na gMegaEvolutionTable"
                 % (label, stone, species))
        if species == "SPECIES_RAYQUAZA":
            fail("%s: Rayquaza inimigo esta fora do escopo" % label)
        owners = users.get(party, [])
        if not owners:
            fail("%s: party %s nao e usada por nenhum treinador"
                 % (label, party))
        for owner in owners:
            if owner not in eligible:
                fail("%s: party %s tambem e usada por treinador nao "
                     "elegivel %s; pedra vazaria" % (label, party, owner))
        mons = parties.get(party)
        if mons is None:
            fail("%s: party %s nao encontrada em %s"
                 % (label, party, PARTIES_PATH))
        if idx >= len(mons):
            fail("%s: indice %d fora da party %s (%d mons)"
                 % (label, idx, party, len(mons)))
        cur_species, cur_item, start, end = mons[idx]
        if cur_species != species:
            fail("%s: %s[%d] e %s, esperado %s"
                 % (label, party, idx, cur_species, species))
        if cur_item == stone:
            already += 1
        elif cur_item == old_item:
            edits.append((start, end, stone, label))
        else:
            fail("%s: %s[%d] segura %s, esperado %s (ou %s ja aplicado)"
                 % (label, party, idx, cur_item, old_item, stone))

    # nenhuma outra party pode ja segurar pedra Mega fora da tabela
    # (sinal de aplicacao parcial de outra origem / vazamento)
    stone_items = set(item for item, _ in mega_pairs)
    planned = set((p, i) for _, p, i, _, _, _ in STONES)
    for party, mons in parties.items():
        for idx, (species, item, _, _) in enumerate(mons):
            if item in stone_items and (party, idx) not in planned:
                fail("pedra Mega fora da tabela: %s[%d] %s com %s"
                     % (party, idx, species, item))

    new_parties_text = parties_text
    for start, end, stone, _label in sorted(edits, reverse=True):
        new_parties_text = (new_parties_text[:start] + stone
                            + new_parties_text[end:])

    changed = []
    if new_controller != controller:
        changed.append(CONTROLLER_PATH)
    if new_parties_text != parties_text:
        changed.append(PARTIES_PATH)

    print("Elegiveis no gate: %d treinadores" % len(ELIGIBLE_TRAINERS))
    print("Parties com pedra: %d (%d ja aplicadas, %d a aplicar)"
          % (len(STONES), already, len(edits)))
    for _s, _e, stone, label in edits:
        print("WRITE: %s -> %s" % (label, stone))
    if not changed:
        print("SKIP: IA inimiga da Mega ja aplicada.")
        return
    if args.check:
        print("CHECK: a arvore mudaria (%s)." % ", ".join(changed))
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito (%s mudaria)."
              % ", ".join(changed))
        return
    if CONTROLLER_PATH in changed:
        with open(os.path.join(root, CONTROLLER_PATH), "w") as f:
            f.write(new_controller)
    if PARTIES_PATH in changed:
        with open(os.path.join(root, PARTIES_PATH), "w") as f:
            f.write(new_parties_text)
    print("Aplicado em %s (%s)" % (root, ", ".join(changed)))


if __name__ == "__main__":
    main()
