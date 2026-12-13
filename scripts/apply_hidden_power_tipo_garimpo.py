#!/usr/bin/env python3
"""Adicao QoL (garimpo, item 4): Hidden Power mostra o tipo sempre.

Hoje o icone de tipo do Hidden Power no Resumo so mostra o tipo
real depois de FLAG_SHOW_HIDDEN_POWER, que so e setada ao capturar
todos os Unown (Cmd_trysetcaughtmondexflags). Antes disso ele
aparece como Normal (tipo listado na tabela de golpes).

Esta adicao tira a trava e mostra o tipo real em toda superficie
que ja exibe tipo de golpe de um mon conhecido, sem UI nova:

1. Helper unico em src/pokemon.c (Edu_GetHiddenPowerType /
   Edu_GetMoveTypeForMon), com a MESMA formula do
   Cmd_hiddenpowercalc da batalha: ((18-3)*typeBits)/63 + 1,
   pulando TYPE_FAIRY (Hidden Power nunca e Normal nem Fada,
   como no oficial Gen VI; decisao da Fada na 1.9 mantida).
2. Resumo (SetMoveTypeIcons): sem a trava da flag. O calculo
   inline antigo (que ja pulava a Fada) sai e entra o helper.
3. Resumo ao aprender golpe (SetNewMoveTypeIcon): o icone do
   golpe novo tambem mostra o tipo real se for Hidden Power.
4. Batalha, janela de tipo do golpe (MoveSelectionDisplayMoveType):
   nome do tipo real em vez de Normal.
5. Batalha, painel de info do golpe (EduMoveInfoCategoryIcon):
   icone fisico/especial segue o tipo real (split por tipo).
6. Cor de efetividade (nome do golpe na batalha e apelido na
   Party): o motor ganha a variante Typed e os chamadores passam
   o tipo real do dono do golpe. Antes o Hidden Power era
   avaliado como Normal (limitacao documentada no motor).
   Edu_GetPartyMonBestEffectiveness idem.

Fora de escopo, de proposito: info de TM na Bag (item_menu.c)
continua Normal, porque ali nao ha um mon dono -- o tipo depende
de quem aprender. Weather Ball continua como listado (tipo
depende do clima da batalha, nao do mon). A flag
FLAG_SHOW_HIDDEN_POWER e o CheckCaughtAllUnown ficam como estao
(save compativel; a flag so deixa de ser consultada na tela).

Padrao da cadeia: ancora exata e unica, 2a execucao = SKIPPED,
estado desconhecido = ERRO sem escrever nada.
"""
import argparse
import pathlib
import sys

EDITS = []

# --- 1. Declaracoes em include/pokemon.h ---------------------------
EDITS.append((
    "include/pokemon.h",
    """bool8 IsMonShiny(struct Pokemon *mon);
bool8 IsShinyOtIdPersonality(u32 otId, u32 personality);""",
    """bool8 IsMonShiny(struct Pokemon *mon);
bool8 IsShinyOtIdPersonality(u32 otId, u32 personality);
// EDU_HIDDEN_POWER_TIPO_GARIMPO: tipo real do Hidden Power do mon
// (mesma formula do Cmd_hiddenpowercalc; nunca Normal nem Fada) e
// tipo de exibicao de um golpe de um mon conhecido (Hidden Power
// resolve para o tipo real; os demais, o tipo da tabela).
u8 Edu_GetHiddenPowerType(struct Pokemon *mon);
u8 Edu_GetMoveTypeForMon(u16 move, struct Pokemon *mon);""",
))

# --- 2. Helper em src/pokemon.c ------------------------------------
EDITS.append((
    "src/pokemon.c",
    """bool8 IsShinyOtIdPersonality(u32 otId, u32 personality)
{""",
    """// EDU_HIDDEN_POWER_TIPO_GARIMPO: tipo real do Hidden Power deste
// mon, sempre visivel (sem a trava de capturar todos os Unown).
// Formula identica a do Cmd_hiddenpowercalc (batalha): os bits
// baixos dos IVs geram 1..16 e o resultado pula TYPE_FAIRY, entao
// o Hidden Power nunca e Normal nem Fada (oficial Gen VI).
u8 Edu_GetHiddenPowerType(struct Pokemon *mon)
{
    u8 typeBits = ((GetMonData(mon, MON_DATA_HP_IV) & 1) << 0)
                | ((GetMonData(mon, MON_DATA_ATK_IV) & 1) << 1)
                | ((GetMonData(mon, MON_DATA_DEF_IV) & 1) << 2)
                | ((GetMonData(mon, MON_DATA_SPEED_IV) & 1) << 3)
                | ((GetMonData(mon, MON_DATA_SPATK_IV) & 1) << 4)
                | ((GetMonData(mon, MON_DATA_SPDEF_IV) & 1) << 5);
    u8 type = ((NUMBER_OF_MON_TYPES - 3) * typeBits) / 63 + 1;

    if (type >= TYPE_FAIRY)
        type++;
    return type;
}

// EDU_HIDDEN_POWER_TIPO_GARIMPO: tipo para EXIBICAO de um golpe de
// um mon conhecido. So o Hidden Power difere da tabela; sem mon
// (NULL) vale o tipo listado.
u8 Edu_GetMoveTypeForMon(u16 move, struct Pokemon *mon)
{
    if (move == MOVE_HIDDEN_POWER && mon != NULL)
        return Edu_GetHiddenPowerType(mon);
    return gBattleMoves[move].type;
}

bool8 IsShinyOtIdPersonality(u32 otId, u32 personality)
{""",
))

# --- 3. Resumo: icones de tipo sem a trava da flag -----------------
EDITS.append((
    "src/pokemon_summary_screen.c",
    """static void SetMoveTypeIcons(void)
{
    u8 i;
    struct PokeSummary *summary = &sMonSummaryScreen->summary;
    struct Pokemon *mon = &sMonSummaryScreen->currentMon;
    u16 species = GetMonData(mon, MON_DATA_SPECIES);

    if (!FlagGet(FLAG_SHOW_HIDDEN_POWER))
    {
        for (i = 0; i < MAX_MON_MOVES; i++)
        {
            if (summary->moves[i] != MOVE_NONE)
                SetTypeSpritePosAndPal(gBattleMoves[summary->moves[i]].type, 85, 32 + (i * 16), i + SPRITE_ARR_ID_TYPE);
            else
                SetSpriteInvisibility(i + SPRITE_ARR_ID_TYPE, TRUE);
        }
    }
    else
    {
        for (i = 0; i < MAX_MON_MOVES; i++)
        {
            if (summary->moves[i] != MOVE_NONE) {
                if (summary->moves[i] == MOVE_HIDDEN_POWER) {
                    u8 typeBits  = ((GetMonData(mon, MON_DATA_HP_IV) & 1) << 0)
                        | ((GetMonData(mon, MON_DATA_ATK_IV) & 1) << 1)
                        | ((GetMonData(mon, MON_DATA_DEF_IV) & 1) << 2)
                        | ((GetMonData(mon, MON_DATA_SPEED_IV) & 1) << 3)
                        | ((GetMonData(mon, MON_DATA_SPATK_IV) & 1) << 4)
                        | ((GetMonData(mon, MON_DATA_SPDEF_IV) & 1) << 5);

                    u8 type = (15 * typeBits) / 63 + 1;
                    if (type >= TYPE_FAIRY)
                        type++;
                    type |= 0xC0;
                    SetTypeSpritePosAndPal(type & 0x3F, 85, 32 + (i * 16), i + SPRITE_ARR_ID_TYPE);
                } else {
                    SetTypeSpritePosAndPal(gBattleMoves[summary->moves[i]].type, 85, 32 + (i * 16), i + SPRITE_ARR_ID_TYPE);
                }
            }
            else
                SetSpriteInvisibility(i + SPRITE_ARR_ID_TYPE, TRUE);
        }
    }
}""",
    """static void SetMoveTypeIcons(void)
{
    u8 i;
    struct PokeSummary *summary = &sMonSummaryScreen->summary;
    struct Pokemon *mon = &sMonSummaryScreen->currentMon;

    // EDU_HIDDEN_POWER_TIPO_GARIMPO: o tipo real do Hidden Power
    // aparece sempre, sem esperar FLAG_SHOW_HIDDEN_POWER (capturar
    // todos os Unown). Edu_GetMoveTypeForMon resolve o Hidden
    // Power pelos IVs e devolve o tipo da tabela para os demais.
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        if (summary->moves[i] != MOVE_NONE)
            SetTypeSpritePosAndPal(Edu_GetMoveTypeForMon(summary->moves[i], mon), 85, 32 + (i * 16), i + SPRITE_ARR_ID_TYPE);
        else
            SetSpriteInvisibility(i + SPRITE_ARR_ID_TYPE, TRUE);
    }
}""",
))

# --- 4. Resumo: icone do golpe novo ao aprender --------------------
EDITS.append((
    "src/pokemon_summary_screen.c",
    """        if (sMonSummaryScreen->currPageIndex == PSS_PAGE_BATTLE_MOVES)
            SetTypeSpritePosAndPal(gBattleMoves[sMonSummaryScreen->newMove].type, 85, 96, SPRITE_ARR_ID_TYPE + 4);""",
    """        if (sMonSummaryScreen->currPageIndex == PSS_PAGE_BATTLE_MOVES)
            // EDU_HIDDEN_POWER_TIPO_GARIMPO: golpe novo Hidden Power
            // ja mostra o tipo real deste mon ao aprender.
            SetTypeSpritePosAndPal(Edu_GetMoveTypeForMon(sMonSummaryScreen->newMove, &sMonSummaryScreen->currentMon), 85, 96, SPRITE_ARR_ID_TYPE + 4);""",
))

# --- 5. Motor de efetividade: declaracao da variante Typed ---------
EDITS.append((
    "include/battle_util.h",
    """u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler);""",
    """u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler);
// EDU_HIDDEN_POWER_TIPO_GARIMPO: variante com o tipo ja resolvido
// pelo chamador (Hidden Power do dono do golpe).
u8 Edu_GetMoveEffectivenessVsBattlerTyped(u8 moveType, u8 targetBattler);""",
))

# --- 6a. Motor: comentario da limitacao atualizado -----------------
EDITS.append((
    "src/battle_util.c",
    """// - Hidden Power / Weather Ball mostram o tipo LISTADO (Normal):
//   o tipo real so existe em execucao (dynamicMoveType). Limitacao
//   conhecida da v1, documentada no DESIGN sec. 7.""",
    """// - Hidden Power: quem conhece o dono do golpe chama a variante
//   Typed com Edu_GetMoveTypeForMon (tipo real pelos IVs, sempre
//   visivel). Weather Ball continua no tipo LISTADO (Normal): o
//   tipo real depende do clima, nao do mon.""",
))

# --- 6b. Motor: nucleo Typed + wrapper -----------------------------
EDITS.append((
    "src/battle_util.c",
    """u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler)
{
    u8 moveType = gBattleMoves[move].type;""",
    """u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler)
{
    return Edu_GetMoveEffectivenessVsBattlerTyped(gBattleMoves[move].type, targetBattler);
}

// EDU_HIDDEN_POWER_TIPO_GARIMPO: mesmo calculo, com o tipo ja
// resolvido pelo chamador (Hidden Power do dono do golpe).
u8 Edu_GetMoveEffectivenessVsBattlerTyped(u8 moveType, u8 targetBattler)
{""",
))

# --- 6c. Motor: melhor golpe da party com tipo real ----------------
EDITS.append((
    "src/battle_util.c",
    """        effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);
        if (effectiveness > best)""",
    """        effectiveness = Edu_GetMoveEffectivenessVsBattlerTyped(Edu_GetMoveTypeForMon(move, &gPlayerParty[partyIndex]), targetBattler);
        if (effectiveness > best)""",
))

# --- 7a. Batalha: categoria fisico/especial pelo tipo real ---------
EDITS.append((
    "src/battle_controller_player.c",
    """    if (gBattleMoves[move].power == 0)
        return sEduMoveInfoIconStatus;
    switch (gBattleMoves[move].type)
    {""",
    """    if (gBattleMoves[move].power == 0)
        return sEduMoveInfoIconStatus;
    // EDU_HIDDEN_POWER_TIPO_GARIMPO: categoria pelo tipo real do
    // Hidden Power do battler ativo (split por tipo), nao Normal.
    switch (Edu_GetMoveTypeForMon(move, &gPlayerParty[gBattlerPartyIndexes[gActiveBattler]]))
    {""",
))

# --- 7b. Batalha: cor de efetividade pelo tipo real ----------------
EDITS.append((
    "src/battle_controller_player.c",
    """            u8 effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);""",
    """            // EDU_HIDDEN_POWER_TIPO_GARIMPO: cor pelo tipo real do
            // Hidden Power do battler ativo.
            u8 effectiveness = Edu_GetMoveEffectivenessVsBattlerTyped(Edu_GetMoveTypeForMon(move, &gPlayerParty[gBattlerPartyIndexes[gActiveBattler]]), targetBattler);""",
))

# --- 7c. Batalha: janela de tipo com o tipo real -------------------
EDITS.append((
    "src/battle_controller_player.c",
    """    StringCopy(txtPtr, gTypeNames[gBattleMoves[moveInfo->moves[gMoveSelectionCursor[gActiveBattler]]].type]);
    BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_MOVE_TYPE);""",
    """    // EDU_HIDDEN_POWER_TIPO_GARIMPO: janela de tipo mostra o tipo
    // real do Hidden Power do battler ativo, nao Normal.
    StringCopy(txtPtr, gTypeNames[Edu_GetMoveTypeForMon(moveInfo->moves[gMoveSelectionCursor[gActiveBattler]], &gPlayerParty[gBattlerPartyIndexes[gActiveBattler]])]);
    BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_MOVE_TYPE);""",
))

# --- 8. Party: cor do apelido pelo tipo real -----------------------
EDITS.append((
    "src/party_menu.c",
    """        hasDamagingMove = TRUE;
        effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);""",
    """        hasDamagingMove = TRUE;
        // EDU_HIDDEN_POWER_TIPO_GARIMPO: cor pelo tipo real do
        // Hidden Power deste mon da party.
        effectiveness = Edu_GetMoveEffectivenessVsBattlerTyped(Edu_GetMoveTypeForMon(move, mon), targetBattler);""",
))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending_files = set()
    done = 0
    for rel, old, new in EDITS:
        if rel not in texts:
            path = repo / rel
            if not path.is_file():
                print(f"ERRO: arquivo nao encontrado: {rel}", file=sys.stderr)
                return 1
            texts[rel] = path.read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            if text.count(new) != 1:
                print(f"ERRO: bloco aplicado duplicado em {rel}", file=sys.stderr)
                return 1
            done += 1
        elif old in text:
            if text.count(old) != 1:
                print(f"ERRO: ancora nao unica em {rel}", file=sys.stderr)
                return 1
            texts[rel] = text.replace(old, new)
            pending_files.add(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel} "
                  "(estado desconhecido, nada escrito)", file=sys.stderr)
            return 1

    if not pending_files:
        print(f"SKIP: Hidden Power com tipo sempre ja aplicado ({done} blocos)")
        return 0
    if args.check:
        print(f"PENDENTE: {len(EDITS) - done} bloco(s) de Hidden Power")
        return 0
    if not args.dry_run:
        for rel in sorted(pending_files):
            (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS) - done} bloco(s) aplicados, {done} ja estavam "
          "(Hidden Power mostra o tipo sempre)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
