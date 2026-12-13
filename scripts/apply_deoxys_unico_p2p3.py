#!/usr/bin/env python3
"""C-01 (P2, varredura 1.9): Deoxys duplicavel entre Space Center e
Birth Island.

CAUSA: o Deoxys fixo do Space Center (D4, 1.9) usa a flag nova
FLAG_CAUGHT_DEOXYS; o de Birth Island (vanilla) usa
FLAG_BATTLED_DEOXYS. Nenhum dos dois checa/seta a flag do outro:
capturar num lugar nao barra o outro (o addobject de Birth Island
nem checa a flag do template). Mew/Lugia/Ho-Oh nao duplicam porque
os dois lugares compartilham a MESMA FLAG_CAUGHT_*.

CORRECAO (padrao Mew/Lugia/Ho-Oh, sem flag nova, sem mudar save):
1. FLAG_CAUGHT_DEOXYS vira a flag de captura compartilhada: capturar
   em Birth Island tambem seta FLAG_CAUGHT_DEOXYS (o Space Center ja
   setava). Capturar no Space Center NAO seta FLAG_BATTLED_DEOXYS de
   proposito: essa flag tambem tranca o Aurora Ticket do Mystery
   Gift (gift_aurora_ticket.inc) -- seta-la impediria pegar o ticket
   e visitar Birth Island. Em vez disso:
2. Checagem cruzada nas transicoes dos dois mapas (cobre SAVE
   EXISTENTE com so uma das flags): Birth Island esconde o puzzle se
   FLAG_CAUGHT_DEOXYS; Space Center esconde o Deoxys se
   FLAG_BATTLED_DEOXYS. Os TryShow ganham a mesma guarda para nao
   reabrir o que a transicao escondeu (visitou antes, capturou no
   outro lugar, voltou).
3. FLAG_DEFEATED_DEOXYS (ja compartilhada, limpa no Hall da Fama =
   respawn) tambem esconde ativamente nas transicoes: sem isso, quem
   visitou um lugar antes de derrotar no outro via o Deoxys/puzzle
   de volta sem passar pela Elite.
4. Cozmo (troca de forma): passa a aceitar FLAG_CAUGHT_DEOXYS, senao
   quem capturou no Space Center nunca destravava a troca de forma
   (ele so aceitava BATTLED/DEFEATED).

SAVE EXISTENTE: nenhuma flag nova, nenhum formato muda. So CAUGHT ->
Birth barra; so BATTLED -> Space barra; as duas (ja duplicou) -> os
dois escondidos, nada quebra; nenhuma -> os dois disponiveis e a
primeira captura barra o outro.

Uso: --repo (padrao "."), --dry-run, --check. Idempotente por bloco:
2a execucao = SKIPPED; ancora ausente = ERRO sem escrever nada.
"""
import argparse
import pathlib
import sys

SPACE = "data/maps/MossdeepCity_SpaceCenter_2F/scripts.inc"
BIRTH = "data/maps/BirthIsland_Exterior/scripts.inc"
COZMO = "data/maps/FallarborTown_CozmosHouse/scripts.inc"

EDITS = [
    # Space Center: transicao esconde tambem por BATTLED/DEFEATED.
    (SPACE,
     "\tcall_if_set FLAG_CAUGHT_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\tcall_if_unset FLAG_SYS_GAME_CLEAR, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\tcall_if_unset FLAG_CAUGHT_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_TryShowDeoxys\n",
     "\tcall_if_set FLAG_CAUGHT_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\t@ EDU_DEOXYS_UNICO_P2P3 (C-01): capturado em Birth Island (ou\n"
     "\t@ derrotado em qualquer lugar) tambem esconde aqui.\n"
     "\tcall_if_set FLAG_BATTLED_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\tcall_if_set FLAG_DEFEATED_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\tcall_if_unset FLAG_SYS_GAME_CLEAR, MossdeepCity_SpaceCenter_2F_EventScript_HideDeoxys\n"
     "\tcall_if_unset FLAG_CAUGHT_DEOXYS, MossdeepCity_SpaceCenter_2F_EventScript_TryShowDeoxys\n"),
    # Space Center: TryShow nao reabre se capturou em Birth Island.
    (SPACE,
     "MossdeepCity_SpaceCenter_2F_EventScript_TryShowDeoxys::\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, Common_EventScript_NopReturn\n",
     "MossdeepCity_SpaceCenter_2F_EventScript_TryShowDeoxys::\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, Common_EventScript_NopReturn\n"
     "\tgoto_if_set FLAG_BATTLED_DEOXYS, Common_EventScript_NopReturn\n"
     "\tgoto_if_set FLAG_CAUGHT_DEOXYS, Common_EventScript_NopReturn\n"),
    # Birth Island: transicao esconde puzzle por CAUGHT/DEFEATED.
    (BIRTH,
     "\tcall_if_set FLAG_BATTLED_DEOXYS, BirthIsland_Exterior_EventScript_HideDeoxysAndPuzzle\n"
     "\tcall_if_unset FLAG_BATTLED_DEOXYS, BirthIsland_Exterior_EventScript_TryShowDeoxysPuzzle\n",
     "\tcall_if_set FLAG_BATTLED_DEOXYS, BirthIsland_Exterior_EventScript_HideDeoxysAndPuzzle\n"
     "\t@ EDU_DEOXYS_UNICO_P2P3 (C-01): capturado no Space Center (ou\n"
     "\t@ derrotado em qualquer lugar) tambem esconde o puzzle aqui.\n"
     "\tcall_if_set FLAG_CAUGHT_DEOXYS, BirthIsland_Exterior_EventScript_HideDeoxysAndPuzzle\n"
     "\tcall_if_set FLAG_DEFEATED_DEOXYS, BirthIsland_Exterior_EventScript_HideDeoxysAndPuzzle\n"
     "\tcall_if_unset FLAG_BATTLED_DEOXYS, BirthIsland_Exterior_EventScript_TryShowDeoxysPuzzle\n"),
    # Birth Island: TryShow nao reabre o puzzle.
    (BIRTH,
     "BirthIsland_Exterior_EventScript_TryShowDeoxysPuzzle::\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, Common_EventScript_NopReturn\n",
     "BirthIsland_Exterior_EventScript_TryShowDeoxysPuzzle::\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, Common_EventScript_NopReturn\n"
     "\tgoto_if_set FLAG_CAUGHT_DEOXYS, Common_EventScript_NopReturn\n"
     "\tgoto_if_set FLAG_BATTLED_DEOXYS, Common_EventScript_NopReturn\n"),
    # Birth Island: capturar seta a flag compartilhada.
    (BIRTH,
     "\tsetflag FLAG_BATTLED_DEOXYS\n"
     "\trelease\n",
     "\tsetflag FLAG_BATTLED_DEOXYS\n"
     "\tsetflag FLAG_CAUGHT_DEOXYS\n"
     "\trelease\n"),
    # Cozmo: troca de forma aceita captura no Space Center.
    (COZMO,
     "\tgoto_if_set FLAG_BATTLED_DEOXYS, FallarborTown_CozmosHouse_EventScript_ChangeDeoxysForm\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, FallarborTown_CozmosHouse_EventScript_ChangeDeoxysForm\n",
     "\tgoto_if_set FLAG_BATTLED_DEOXYS, FallarborTown_CozmosHouse_EventScript_ChangeDeoxysForm\n"
     "\tgoto_if_set FLAG_CAUGHT_DEOXYS, FallarborTown_CozmosHouse_EventScript_ChangeDeoxysForm\n"
     "\tgoto_if_set FLAG_DEFEATED_DEOXYS, FallarborTown_CozmosHouse_EventScript_ChangeDeoxysForm\n"),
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
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    if not pending:
        print(f"SKIP: Deoxys unico ja aplicado ({done} blocos)")
        return 0
    if args.check:
        print(f"PENDENTE: Deoxys unico em {len(pending)} arquivo(s), {done} bloco(s) ja ok")
        return 0
    if not args.dry_run:
        for rel in pending:
            (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: Deoxys unico aplicado em {len(pending)} arquivo(s) "
          f"({len(EDITS) - done} bloco(s) novos, {done} ja estavam)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
