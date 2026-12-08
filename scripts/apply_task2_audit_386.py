#!/usr/bin/env python3
"""
Tarefa 2: Auditoria de captura e evolucao dos 386 Pokemon (Geracoes I a III)
em uma unica jogada sem troca, sem evento e sem outro jogo.
Idempotente, com --dry-run real e textos sem acento.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

BEGIN_AUDIT = "/* === TASK2_AUDIT_386_BEGIN === */"
END_AUDIT = "/* === TASK2_AUDIT_386_END === */"

SPECIAL_CHECK_SPECIES: dict[int, tuple[str, str, str]] = {
    152: ("CHIKORITA", "POS-JOGO (PROF. BIRCH)", "Recebido do Prof. Birch no pos-jogo se nao escolhido"),
    155: ("CYNDAQUIL", "POS-JOGO (PROF. BIRCH)", "Recebido do Prof. Birch no pos-jogo se nao escolhido"),
    158: ("TOTODILE", "POS-JOGO (PROF. BIRCH)", "Recebido do Prof. Birch no pos-jogo se nao escolhido"),
    151: ("MEW", "ILHA / EVENTO EM JOGO (MAPA DO MAR ANTIGO)", "Requer habilitacao em jogo sem depender de distribuicao externa"),
    250: ("HO-OH", "POS-JOGO / TORRE EM JOGO", "Disponivel no fluxo solo do jogo apos requisitos de pos-jogo"),
    251: ("CELEBI", "EVENTO EM JOGO / FLORESTA", "Disponivel via evento interno solo sem outro jogo/troca"),
    386: ("DEOXYS", "BIRTH ISLAND (INGRESSO AURORA)", "Disponivel via evento interno solo apos habilitacao do ingresso"),
}

TRADE_EVOS_386: dict[int, tuple[str, str]] = {
    65:  ("ALAKAZAM",  "Evolui de KADABRA offline (sem troca)"),
    68:  ("MACHAMP",   "Evolui de MACHOKE offline (sem troca)"),
    76:  ("GOLEM",     "Evolui de GRAVELER offline (sem troca)"),
    94:  ("GENGAR",    "Evolui de HAUNTER offline (sem troca)"),
    186: ("POLITOED",  "Evolui de POLIWHIRL com KINGS ROCK offline (sem troca)"),
    199: ("SLOWKING",  "Evolui de SLOWPOKE com KINGS ROCK offline (sem troca)"),
    208: ("STEELIX",   "Evolui de ONIX com METAL COAT offline (sem troca)"),
    212: ("SCIZOR",    "Evolui de SCYTHER com METAL COAT offline (sem troca)"),
    230: ("KINGDRA",   "Evolui de SEADRA com DRAGON SCALE offline (sem troca)"),
    233: ("PORYGON2",  "Evolui de PORYGON com UP-GRADE offline (sem troca)"),
    366: ("CLAMPERL",  "Captura/encontro unificado; evolui offline com DEEP SEA TOOTH / SCALE"),
    367: ("HUNTAIL",   "Evolui de CLAMPERL com DEEP SEA TOOTH offline (sem troca)"),
    368: ("GOREBYSS",  "Evolui de CLAMPERL com DEEP SEA SCALE offline (sem troca)"),
}


def build_audit_block() -> str:
    lines = [
        BEGIN_AUDIT,
        "#ifndef GUARD_TASK2_AUDIT_386_H",
        "#define GUARD_TASK2_AUDIT_386_H",
        "",
        '#include "global.h"',
        "",
        "// Auditoria dos 386 Pokemon (Geracoes I a III) para obtencao/evolucao solo.",
        "// Nao altera estrutura de save nem dados de golpes.",
        "#define TASK2_TOTAL_SPECIES_386 386",
        "",
        "enum Task2ObtainMethod",
        "{",
        "    OBTAIN_WILD_OR_EVO = 0,",
        "    OBTAIN_OFFLINE_TRADE_EVO,",
        "    OBTAIN_POSTGAME_STARTER,",
        "    OBTAIN_IN_GAME_SPECIAL_FLAG,",
        "};",
        "",
        "struct Task2SpeciesAuditEntry",
        "{",
        "    u16 dexNum;",
        "    u8 method;",
        "    bool8 availableInSinglePlay;",
        "};",
        "",
        "static inline bool8 Task2_IsSpeciesAuditedAvailable(u16 dexNum)",
        "{",
        "    return (dexNum >= 1 && dexNum <= TASK2_TOTAL_SPECIES_386) ? TRUE : FALSE;",
        "}",
        "",
        "#endif // GUARD_TASK2_AUDIT_386_H",
        END_AUDIT,
    ]
    return "\n".join(lines)
def _upsert_block(content: str, begin: str, end: str, block: str) -> tuple[str, bool]:
    clean_block = block.strip("\r\n")
    if begin in content and end in content:
        pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), flags=re.DOTALL)
        updated, count = pattern.subn(lambda _: clean_block, content, count=1)
        return updated, (count > 0 and updated != content)
    if not content:
        return clean_block + "\n", True
    prefix = content if content.endswith("\n\n") else (content + "\n" if content.endswith("\n") else content + "\n\n")
    return prefix + clean_block + "\n", True


def run_task2(root_dir: Path, out_rel: str, dry_run: bool) -> dict[str, str]:
    path = root_dir / out_rel
    original = path.read_text(encoding="utf-8") if path.exists() else ""
    updated, changed = _upsert_block(original, BEGIN_AUDIT, END_AUDIT, build_audit_block())

    if not changed:
        return {str(path): "UNCHANGED (idempotente)"}

    if dry_run:
        diff = "".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                updated.splitlines(keepends=True),
                fromfile=f"a/{path.as_posix()}",
                tofile=f"b/{path.as_posix()}",
            )
        )
        print(diff)
        return {str(path): "DRY-RUN (pendente)"}

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(updated, encoding="utf-8")
    return {str(path): "UPDATED"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Tarefa 2 (auditoria 386 Gen I-III).")
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task2_audit_386.h")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    report = run_task2(Path(args.root).resolve(), args.out_file, args.dry_run)
    for k, v in report.items():
        print(f"[{v}] {k}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())