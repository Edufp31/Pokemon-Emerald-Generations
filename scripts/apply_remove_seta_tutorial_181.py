#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_remove_seta_tutorial_181.py - Remove a seta flutuante do tutorial (1.8.1).

Pedido do Eduardo (2026-12-11 22:44 BRT): tirar a seta flutuante do
tutorial (nao gostou); o destino passa a ser indicado por minimapa
(outra frente). O NPC Guia, o marcador no Town Map, o toggle em OPCOES
e o resto do tutorial FICAM.

ONDE A SETA VIVE NA 1.8 (passo 164/185 do workflow,
scripts/apply_tutorial_seta_18.py):
  - include/tutorial_arrow.h          (novo, marcador EDU_TUTORIAL_SETA_18)
  - src/tutorial_arrow.c              (motor Task_TutorialArrow; cria o
                                       sprite via CreateWarpArrowSprite)
  - src/tutorial_arrow_routes.c       (tabelas de distancia geradas, ROM)
  - src/field_tasks.c                 (UNICO gancho: #include +
                                       CreateTask(Task_TutorialArrow, 80)
                                       em SetUpFieldTasks())
  Nao ha flag/var/save proprios da seta: ela so LE o objetivo atual
  (GetCurrentObjectiveId(), modulo da fase 1) e flags de progresso/HM.
  A arte e a seta de warp vanilla (field_effect_helpers.c), sem asset novo.

O QUE ESTE SCRIPT FAZ (remocao minima e reversivel, de proposito):
  Edita SO src/field_tasks.c: remove o #include "tutorial_arrow.h" e o
  bloco CreateTask(Task_TutorialArrow, 80), deixando um comentario com o
  marcador EDU_REMOVE_SETA_181. Sem a tarefa, Task_TutorialArrow nunca
  roda, CreateWarpArrowSprite nunca e chamado para a seta e nenhum
  sprite/OAM e criado - nao ha sprite orfao nem OAM vazando (a tarefa
  nem nasce; tarefas/sprites nao vivem no save, entao save da 1.8
  continua compativel).
  O motor e as tabelas de rota ficam DORMENTES na arvore (compilam,
  ninguem chama): sao exatamente o que a frente do minimapa pode reusar
  (coluna de rota por objetivo + distancias por mapa/tabela de HM), e
  reverter e restaurar 4 linhas. Apagar os 3 arquivos agora forcaria a
  frente do minimapa a regenerar as tabelas e aumentaria o diff/risco
  da 1.8.1 sem ganho de gameplay; a limpeza definitiva (apagar arquivos
  mortos, ~24 KB de ROM) pode ir numa versao posterior, quando o
  minimapa fechar o desenho. Ver RELATORIO-REMOVE-SETA.md.
  Alternativa equivalente p/ o coordenador: retirar o passo 164
  (apply_tutorial_seta_18.py) do workflow da 1.8.1 - ai nem os arquivos
  dormentes entram. Este script existe para a cadeia "1.8 + fixes",
  sem mexer nos passos ja provados da 1.8.

ORDEM NA CADEIA: depois de apply_tutorial_seta_18.py (passo 164) e
antes do Compile. Independente dos outros fixes da 1.8.1.

STATE-AWARE / FAIL-HIGH (tudo conferido ANTES de gravar):
  - Pos-1.8 (gancho presente exatamente 1x, 3 arquivos da seta com o
    marcador, modulo de objetivos presente, nenhum outro arquivo
    referenciando Task_TutorialArrow): aplica.
  - Ja removida (marcador EDU_REMOVE_SETA_181, sem gancho/include):
    SKIPPED, nao muda nada (idempotente).
  - Qualquer outro estado (pre-1.8, parcial, gancho duplicado, outro
    spawn desconhecido): ERRO exit 1, nao grava nada.

Uso: --repo (padrao "."), --dry-run, --check (so valida).
"""
import argparse
import os
import sys

MARKER = "EDU_REMOVE_SETA_181"
SETA_MARKER = "EDU_TUTORIAL_SETA_18"
OBJECTIVE_MARKER = "EDU_TUTORIAL_OBJECTIVE_18"

FIELD_TASKS = "src/field_tasks.c"
SETA_FILES = ("include/tutorial_arrow.h", "src/tutorial_arrow.c",
              "src/tutorial_arrow_routes.c")
OBJECTIVE_FILES = ("include/tutorial_objective.h", "src/tutorial_objective.c")

INCLUDE_OLD = '#include "tutorial_arrow.h"\n'
HOOK_OLD = (
    "\n"
    "    // EDU_TUTORIAL_SETA_18: seta flutuante do tutorial (fase 2, formas A + F).\n"
    "    if (!FuncIsActiveTask(Task_TutorialArrow))\n"
    "        CreateTask(Task_TutorialArrow, 80);\n"
)
HOOK_NEW = (
    "\n"
    "    // EDU_REMOVE_SETA_181: seta flutuante removida (Eduardo,\n"
    "    // 2026-12-11); destino passa ao minimapa. Motor/tabelas da\n"
    "    // seta ficam dormentes (tutorial_arrow.*) para reuso.\n"
)
# As 3 tarefas de campo originais tem que sobreviver intactas.
KEEP_TASKS = ("Task_RunPerStepCallback", "Task_MuddySlope",
              "Task_RunTimeBasedEvents")


def fail(msg):
    print("ERRO: %s" % msg, file=sys.stderr)
    return 1


def read(repo, rel):
    path = os.path.join(repo, rel)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def other_spawn_refs(repo):
    """Arquivos (fora do motor e do gancho) que citam Task_TutorialArrow."""
    hits = []
    for sub in ("src", "include"):
        base = os.path.join(repo, sub)
        for dp, _dns, fns in os.walk(base):
            for fn in sorted(fns):
                if not fn.endswith((".c", ".h")):
                    continue
                rel = os.path.relpath(os.path.join(dp, fn), repo)
                if rel in SETA_FILES or rel == FIELD_TASKS:
                    continue
                text = read(repo, rel) or ""
                if "Task_TutorialArrow" in text:
                    hits.append(rel)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo
    dry = args.dry_run or args.check

    src = read(repo, FIELD_TASKS)
    if src is None:
        return fail("%s nao existe (repo errado?)" % FIELD_TASKS)

    # Estado ja removido: idempotente, mesmo se um dia apagarem os
    # arquivos dormentes da seta.
    if MARKER in src:
        if "CreateTask(Task_TutorialArrow" in src or INCLUDE_OLD in src:
            return fail("estado parcial: marcador %s presente mas o "
                        "gancho da seta tambem; nao gravo nada" % MARKER)
        print("SKIPPED: seta ja removida (%s em %s)" % (MARKER, FIELD_TASKS))
        return 0

    # Pre-condicoes do estado pos-1.8.
    for rel in OBJECTIVE_FILES:
        text = read(repo, rel)
        if text is None or OBJECTIVE_MARKER not in text:
            return fail("modulo de objetivos ausente (%s): base nao e "
                        "pos-1.8; nao gravo nada" % rel)
    for rel in SETA_FILES:
        text = read(repo, rel)
        if text is None or SETA_MARKER not in text:
            return fail("arquivo da seta ausente/sem marcador (%s): "
                        "passo 164 nao aplicado ou estado parcial; "
                        "nao gravo nada" % rel)
    if src.count(INCLUDE_OLD) != 1:
        return fail('esperava exatamente 1x %r em %s, achei %d'
                    % (INCLUDE_OLD, FIELD_TASKS, src.count(INCLUDE_OLD)))
    if src.count(HOOK_OLD) != 1:
        return fail("bloco CreateTask(Task_TutorialArrow) nao casa "
                    "exatamente 1x em %s (achei %d); nao gravo nada"
                    % (FIELD_TASKS, src.count(HOOK_OLD)))
    if src.count("Task_TutorialArrow") != 2:
        return fail("esperava 2 mencoes a Task_TutorialArrow em %s "
                    "(FuncIsActiveTask + CreateTask), achei %d"
                    % (FIELD_TASKS, src.count("Task_TutorialArrow")))
    for task in KEEP_TASKS:
        if src.count("CreateTask(%s" % task) != 1:
            return fail("tarefa de campo %s nao esta intacta em %s; "
                        "nao gravo nada" % (task, FIELD_TASKS))
    refs = other_spawn_refs(repo)
    if refs:
        return fail("outro(s) arquivo(s) referenciam Task_TutorialArrow "
                    "(spawn desconhecido): %s; nao gravo nada"
                    % ", ".join(refs))

    new = src.replace(INCLUDE_OLD, "", 1).replace(HOOK_OLD, HOOK_NEW, 1)

    # Pos-condicoes conferidas em memoria, antes de gravar.
    assert new.count(MARKER) == 1
    assert "Task_TutorialArrow" not in new
    assert "tutorial_arrow.h" not in new
    for task in KEEP_TASKS:
        assert new.count("CreateTask(%s" % task) == 1
    assert "void SetUpFieldTasks(void)" in new

    if dry:
        print("DRY-RUN: removeria o gancho da seta de %s "
              "(include + CreateTask(Task_TutorialArrow, 80)); "
              "motor/tabelas ficam dormentes" % FIELD_TASKS)
        return 0
    with open(os.path.join(repo, FIELD_TASKS), "w",
              encoding="utf-8", newline="") as f:
        f.write(new)
    print("APLICADO: seta flutuante removida (%s: sem include, sem "
          "CreateTask(Task_TutorialArrow)); tutorial/Guia/marcador "
          "intactos" % FIELD_TASKS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
