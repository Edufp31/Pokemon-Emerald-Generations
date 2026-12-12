#!/usr/bin/env python3
"""1.9.1: DEX e PokeNav liberados na conta ADM (pedido do Eduardo).

O perfil de teste "Adm" (FLAG_ADM_PROFILE_TEST) nascia sem
FLAG_SYS_POKEDEX_GET/FLAG_SYS_POKENAV_GET, entao DEX e POKENAV
ficavam cinza/bloqueados no menu Start.

Correcao em dois pontos, sem tocar save normal de jogador:
1. src/new_game.c (AdmProfile_Grant): perfil Adm novo ja nasce
   com as duas flags setadas.
2. src/start_menu.c (StartMenu_IsGridActionLocked): save Adm
   EXISTENTE se auto-libera ao abrir o menu (seta as duas flags
   e destrava); persiste no proximo save.

State-aware/idempotente: 2a execucao = SKIPPED.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_ADM_DEX_POKENAV_191"

NEW_GAME_OLD = """    FlagSet(FLAG_ADM_PROFILE_TEST);

    // EDU_ADM_INFINITE_MONEY_173:"""
NEW_GAME_NEW = """    FlagSet(FLAG_ADM_PROFILE_TEST);

    // EDU_ADM_DEX_POKENAV_191: DEX e PokeNav liberados na conta
    // ADM desde o nascimento (pedido do Eduardo, 1.9.1).
    FlagSet(FLAG_SYS_POKEDEX_GET);
    FlagSet(FLAG_SYS_POKENAV_GET);

    // EDU_ADM_INFINITE_MONEY_173:"""

START_MENU_OLD = """static bool8 StartMenu_IsGridActionLocked(u8 action)
{
    if (action == MENU_ACTION_POKEDEX && FlagGet(FLAG_SYS_POKEDEX_GET) != TRUE)"""
START_MENU_NEW = """static bool8 StartMenu_IsGridActionLocked(u8 action)
{
    // EDU_ADM_DEX_POKENAV_191: save Adm existente (criado antes
    // da 1.9.1) se auto-libera ao abrir o menu; persiste no save.
    if (FlagGet(FLAG_ADM_PROFILE_TEST))
    {
        FlagSet(FLAG_SYS_POKEDEX_GET);
        FlagSet(FLAG_SYS_POKENAV_GET);
        return FALSE;
    }
    if (action == MENU_ACTION_POKEDEX && FlagGet(FLAG_SYS_POKEDEX_GET) != TRUE)"""

EDITS = [
    ("src/new_game.c", NEW_GAME_OLD, NEW_GAME_NEW),
    ("src/start_menu.c", START_MENU_OLD, START_MENU_NEW),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    pending = []
    done = 0
    for rel, old, new in EDITS:
        path = repo / rel
        text = path.read_text(encoding="utf-8")
        if MARKER in text:
            done += 1
        elif old in text:
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            pending.append((path, text.replace(old, new)))
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    if not pending:
        print("SKIP: DEX/PokeNav da conta ADM ja liberados (2 blocos)")
        return 0
    if args.check:
        print(f"PENDENTE: {len(pending)} bloco(s) ADM DEX/PokeNav")
        return 0
    if not args.dry_run:
        for path, text in pending:
            path.write_text(text, encoding="utf-8")
    print(f"OK: {len(pending)} bloco(s) aplicados, {done} ja estavam "
          "(DEX + PokeNav liberados na conta ADM)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
