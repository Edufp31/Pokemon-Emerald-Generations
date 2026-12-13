#!/usr/bin/env python3
"""C-05 (P3, varredura 1.9): minimapa do tutorial so tentava criar
aos 60 frames, nao aos 30.

CAUSA: a condicao `tFrames < 30 || tFrames % 60 != 0` so abre em
multiplos de 60 -- a primeira tentativa era aos 60f, contra o
desenho documentado no cabecalho do arquivo ("espera 30 frames...
senao tenta de novo a cada 60 frames"). Efeito: minimapa aparecia
~0,5 s mais tarde a cada troca de mapa (e a cada religar da dica).

CORRECAO: primeira tentativa aos 30f, retentativas a cada 60f
(30, 90, 150...). Uma linha, sem mudar design.

Uso: --repo (padrao "."), --dry-run, --check. Idempotente.
"""
import argparse
import pathlib
import sys

EDITS = [
    ("src/tutorial_minimap.c",
     "        // Espera os object events/seguidor nascerem e tenta a cada 60f.\n"
     "        if (gTasks[taskId].tFrames < 30 || (gTasks[taskId].tFrames % 60) != 0)\n",
     "        // EDU_MINIMAPA_30F_P2P3 (C-05): primeira tentativa aos 30f\n"
     "        // (antes a condicao so abria aos 60f); depois a cada 60f.\n"
     "        if (gTasks[taskId].tFrames < 30 || ((gTasks[taskId].tFrames - 30) % 60) != 0)\n"),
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
        print(f"SKIP: minimapa 30f ja aplicado ({done} bloco(s))")
        return 0
    if args.check:
        print(f"PENDENTE: minimapa 30f em {len(pending)} arquivo(s)")
        return 0
    if not args.dry_run:
        for rel in pending:
            (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: minimapa 30f aplicado em {len(pending)} arquivo(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
