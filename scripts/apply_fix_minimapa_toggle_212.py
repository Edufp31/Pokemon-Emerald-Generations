#!/usr/bin/env python3
"""Fix 2.1.2: minimapa aparecia mesmo com Dicas de objetivo desligadas.

Causa raiz (foto do Eduardo, 2026-12-17 23:45, launcher PC 2.1.1):
TutorialHintsEnabled() em src/tutorial_objective.c lia a opcao atras
de `#ifdef OPT_ID_TUTORIAL_HINTS`. OPT_ID_TUTORIAL_HINTS e constante
de enum (include/option_menu.h), nao macro do pre-processador --
entao o #ifdef era SEMPRE falso e a funcao devolvia TRUE sempre,
independente da opcao. O gate da tarefa do minimapa, o objetivo e
o marcador do Town Map leem todos essa funcao: dicas "ligadas" para
sempre, minimapa sempre na tela (inclusive em interior), mesmo com
Desligado nas Opcoes. A investigacao da 2.0.2 conferiu o gate da
tarefa e o padrao, mas nao este #ifdef.

Conserto: ler a opcao de verdade, pelo acessor ja existente
OptionMenu_IsTutorialHintsEnabled() (option_menu.c, mesmo valor que
a tela de Opcoes mostra/grava). Save compativel: nenhum campo novo,
a escolha ja gravada passa a ser respeitada.

Padrao da cadeia: ancora exata com contagem, tudo em memoria antes
de escrever, marcador EDU_FIX_MINIMAPA_TOGGLE_212, 2a execucao
SKIPPED, estado parcial/desconhecido = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_FIX_MINIMAPA_TOGGLE_212"

EDITS = [
    ("src/tutorial_objective.c",
     "bool8 TutorialHintsEnabled(void)\n"
     "{\n"
     "#ifdef OPT_ID_TUTORIAL_HINTS\n"
     "    // Mesma leitura do Exp. All (OptionMenu_IsExpShareEnabled):\n"
     "    // OptionMenu_GetOptionValue(OPT_ID_...) == OPT_BOOL_ON.\n"
     "    return OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) == OPT_BOOL_ON;\n"
     "#else\n"
     "    // O toggle (agente de opcoes) ainda nao foi aplicado: padrao ON,\n"
     "    // como manda o design §4. O modulo compila e funciona no pin puro.\n"
     "    return TRUE;\n"
     "#endif\n"
     "}\n",
     "bool8 TutorialHintsEnabled(void)\n"
     "{\n"
     "    // EDU_FIX_MINIMAPA_TOGGLE_212 (Eduardo, 2026-12-17): sem\n"
     "    // #ifdef aqui -- OPT_ID_TUTORIAL_HINTS e constante de enum,\n"
     "    // nao macro, entao o #ifdef antigo era sempre falso e esta\n"
     "    // funcao devolvia TRUE sempre: minimapa na tela mesmo com\n"
     "    // Dicas de objetivo desligadas nas Opcoes. Ler a opcao de\n"
     "    // verdade, pelo mesmo acessor da tela de Opcoes.\n"
     "    return OptionMenu_IsTutorialHintsEnabled();\n"
     "}\n"),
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
        print(f"SKIP: fix minimapa toggle ja aplicado ({done} bloco(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
