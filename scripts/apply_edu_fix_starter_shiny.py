#!/usr/bin/env python3
"""Force every starter Pokemon to be shiny (Generations v1.6, item 1 da
lista de correcoes pos-teste v1.5).

Decisao do Eduardo (2026-12-08, teste mGBA da build #74): todos os 9
iniciais tem que ser shiny. Hoje NAO e garantido: o preview usa a
chance normal e o mon entregue tambem.

Causa raiz (verificada contra o upstream limpo, pin Modern Emerald
ff218fcf18679e87e61a2b2523c83aa9e3f0df69):

1. Preview (src/starter_choose.c, CreatePokemonFrontSprite):
   `CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, ...)` passa
   otId = 8 e personality = 0. A paleta do sprite vem de
   GetMonSpritePalFromSpeciesAndPersonality (src/pokemon.c), que usa
   GET_SHINY_VALUE(otId, personality) = HIHALF(otId) ^ LOHALF(otId) ^
   HIHALF(personality) ^ LOHALF(personality) = 0 ^ 8 ^ 0 ^ 0 = 8.
   Shiny exige valor < SHINY_ODDS (8): 8 < 8 e falso, entao o preview
   NUNCA e shiny no vanilla. (Na arvore com o wiring de settings, o
   limiar vira 16/32/64 e o preview ficaria shiny por acidente - 8 <
   16 - mas isso e fragil e nao cobre o mon entregue.)

2. Entrega (src/battle_setup.c, CB2_GiveStarter): o mon real e criado
   por `ScriptGiveMon(starterMon, 5, ITEM_NONE, 0, 0, 0)`, que chama
   CreateMon(..., OT_ID_PLAYER_ID, 0) -> CreateBoxMon. A personality
   e Random32() e a chance de shiny e a normal (1/8192 no vanilla;
   1/4096 / 1/2048 / 1/1024 com o wiring de settings). Nada forca
   shiny.

Sao DOIS pontos de criacao (preview + entrega) e nenhum script do
repo cobre nenhum dos dois: a linha do preview e codigo vanilla
(apply_edu_starter_v12.py e apply_edu_fix_starter_blackscreen.py
mexem em starter_choose.c mas nao tocam nela) e nenhum script toca
em CB2_GiveStarter. Por isso este e um script novo, no padrao dos
outros fix-scripts (apply_edu_fix_starter_blackscreen.py etc.), e
nao uma extensao do starter_v12 (que documenta "Files patched:
src/starter_choose.c only" e e o script de design da v1.2).

Correcao (usa so mecanismos que ja existem no vanilla):

1. Preview: otId 0 + personality 0 no CreateMonPicSprite_Affine.
   GET_SHINY_VALUE(0, 0) = 0, menor que SHINY_ODDS (8) e menor que
   qualquer limiar do wiring de settings (16/32/64), entao a paleta
   shiny e escolhida em qualquer ordem de aplicacao dos scripts. A
   personality so afeta o sprite em Deoxys (forma) e Unown (letra);
   nenhum dos 9 iniciais e afetado. O mesmo helper cria o sprite do
   preview na lista e o sprite grande da confirmacao, entao os dois
   ficam shiny.

2. Entrega: FlagSet(FLAG_SHINY_CREATION) antes do ScriptGiveMon em
   CB2_GiveStarter. CreateBoxMon (caso OT_ID_PLAYER_ID, o do
   ScriptGiveMon) ve a flag, rola uma personality shiny para o OTID
   do jogador mantendo a nature, e limpa a flag logo depois - entao
   so este mon e afetado. E o mesmo mecanismo que o jogo usa para
   encontros shiny no overworld (src/wild_encounter_ow.c). Com o
   wiring de settings, o rolamento forcado e a checagem usam o mesmo
   limiar (GetShinyOddsThreshold), entao o mon continua shiny em
   qualquer modo de taxa. O bloco do Shiny Charm em CreateBoxMon e
   `#ifdef ITEM_SHINY_CHARM`, e ITEM_SHINY_CHARM nao existe neste
   pin - alem disso o jogador esta com a mochila vazia na entrega -,
   entao nada desfaz o shiny forcado. battle_setup.c ja inclui
   event_data.h (FlagSet) e global.h -> constants/flags.h
   (FLAG_SHINY_CREATION, 0x4C2); nenhum include novo e necessario.

Files patched: src/starter_choose.c, src/battle_setup.c. Nenhum
estatico com inicializador em escopo de arquivo (regra do .data da
build #72): nada de novo em escopo de arquivo, so duas linhas de
codigo dentro de funcoes. Sem acentos nos comentarios adicionados.
Idempotente: um marcador por arquivo; a 2a execucao nao muda nada.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER_STARTER = "// Generations (v1.6, fix-starter-shiny): preview do inicial sempre shiny (otId 0 + personality 0 => paleta shiny)."
MARKER_BATTLE = "// Generations (v1.6, fix-starter-shiny): inicial escolhido sempre shiny (FLAG_SHINY_CREATION na entrega)."
REPORT_NAME = "edu_fix_starter_shiny_report.txt"

# --- Preview: a unica chamada a CreateMonPicSprite_Affine em
# starter_choose.c (vanilla, mantida igual pelo fix do blackscreen).
PREVIEW_OLD = "    spriteId = CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);"
PREVIEW_NEW = """    // Generations (v1.6, fix-starter-shiny): o preview mostra o
    // inicial sempre shiny. otId 0 + personality 0 =>
    // GET_SHINY_VALUE = 0, menor que SHINY_ODDS (8) e que o limiar
    // do wiring de settings (16/32/64), entao
    // GetMonSpritePalFromSpeciesAndPersonality devolve a paleta
    // shiny. O mon entregue usa FLAG_SHINY_CREATION (ver
    // CB2_GiveStarter em battle_setup.c).
    spriteId = CreateMonPicSprite_Affine(species, 0, 0, MON_PIC_AFFINE_FRONT, x, y, 14, TAG_NONE);"""

# --- Entrega: o unico ScriptGiveMon do inicial, em CB2_GiveStarter.
GIVE_OLD = """    *GetVarPointer(VAR_STARTER_MON) = gSpecialVar_Result;
    starterMon = GetStarterPokemon(gSpecialVar_Result);
    ScriptGiveMon(starterMon, 5, ITEM_NONE, 0, 0, 0);"""
GIVE_NEW = """    *GetVarPointer(VAR_STARTER_MON) = gSpecialVar_Result;
    starterMon = GetStarterPokemon(gSpecialVar_Result);
    // Generations (v1.6, fix-starter-shiny): o inicial escolhido e
    // sempre shiny. FLAG_SHINY_CREATION faz CreateBoxMon rolar uma
    // personality shiny para o OTID do jogador (mantendo a nature)
    // e limpar a flag logo depois, entao so este mon e afetado. E o
    // mesmo mecanismo que o jogo usa para encontros shiny no
    // overworld (wild_encounter_ow.c).
    FlagSet(FLAG_SHINY_CREATION);
    ScriptGiveMon(starterMon, 5, ITEM_NONE, 0, 0, 0);"""


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - iniciais sempre shiny (v1.6, item 1)",
        "Script: scripts/apply_edu_fix_starter_shiny.py",
        "Files patched: src/starter_choose.c, src/battle_setup.c",
        "",
        "Causa raiz:",
        "- Preview: CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, ...)",
        "  => GET_SHINY_VALUE(8, 0) = 8, e 8 < SHINY_ODDS (8) e falso:",
        "  o preview nunca e shiny no vanilla.",
        "- Entrega: CB2_GiveStarter -> ScriptGiveMon -> CreateBoxMon com",
        "  personality aleatoria: chance normal de shiny, nada forcado.",
        "",
        "Defects fixed:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Verify in mGBA: na tela de escolha, o preview dos 9 iniciais",
            "(Kanto, Johto e Hoenn) mostra a paleta shiny; ao confirmar,",
            "o mon entregue vem shiny (estrela + paleta shiny na primeira",
            "batalha e na tela do grupo) e os proximos selvagens seguem",
            "com a chance normal - a flag e limpa dentro do CreateBoxMon.",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_starter_shiny(root: Path, dry_run: bool) -> str:
    changes: list[str] = []

    # --- 1. Preview em src/starter_choose.c. -------------------------
    starter_path = "src/starter_choose.c"
    starter = read_text(root, starter_path)
    if MARKER_STARTER in starter:
        if PREVIEW_NEW not in starter:
            raise SystemExit(
                "Inconsistent state in src/starter_choose.c: shiny marker "
                "present but the shiny preview call is missing. Refusing "
                "to patch."
            )
        print("SKIPPED src/starter_choose.c: shiny preview already applied.")
    else:
        starter = replace_exact(
            starter,
            "static u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y)\n{",
            MARKER_STARTER + "\nstatic u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y)\n{",
            1,
            "shiny marker before CreatePokemonFrontSprite",
        )
        starter = replace_exact(
            starter, PREVIEW_OLD, PREVIEW_NEW, 1, "shiny preview call"
        )
        changes.append(
            "CreatePokemonFrontSprite: CreateMonPicSprite_Affine(species, "
            "0, 0, ...) em vez de (species, SHINY_ODDS, 0, ...): "
            "GET_SHINY_VALUE(0, 0) = 0, sempre shiny no vanilla e com "
            "qualquer limiar do wiring de settings. Cobre o preview da "
            "lista e o sprite grande da confirmacao (mesmo helper)."
        )

    # --- 2. Entrega em src/battle_setup.c. ---------------------------
    battle_path = "src/battle_setup.c"
    battle = read_text(root, battle_path)
    if MARKER_BATTLE in battle:
        if GIVE_NEW not in battle:
            raise SystemExit(
                "Inconsistent state in src/battle_setup.c: shiny marker "
                "present but the FlagSet(FLAG_SHINY_CREATION) delivery is "
                "missing. Refusing to patch."
            )
        print("SKIPPED src/battle_setup.c: shiny delivery already applied.")
    else:
        battle = replace_exact(
            battle,
            "static void CB2_GiveStarter(void)\n{",
            MARKER_BATTLE + "\nstatic void CB2_GiveStarter(void)\n{",
            1,
            "shiny marker before CB2_GiveStarter",
        )
        battle = replace_exact(
            battle, GIVE_OLD, GIVE_NEW, 1, "shiny starter delivery"
        )
        changes.append(
            "CB2_GiveStarter: FlagSet(FLAG_SHINY_CREATION) antes do "
            "ScriptGiveMon - CreateBoxMon rola uma personality shiny "
            "para o OTID do jogador (mantendo a nature) e limpa a flag; "
            "so o inicial e afetado. battle_setup.c ja inclui "
            "event_data.h e constants/flags.h; nenhum include novo."
        )

    if not changes:
        return (
            "SKIPPED: marker already present in both files, "
            "fix-starter-shiny already applied; no changes made."
        )

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, starter_path, starter)
    write_text(root, battle_path, battle)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print("Applied shiny starter fix (v1.6, item 1) to src/starter_choose.c and src/battle_setup.c.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Force every starter Pokemon to be shiny (v1.6, item 1).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_starter_shiny(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations shiny starter fix (v1.6, item 1) successfully.")


if __name__ == "__main__":
    main()
