#!/usr/bin/env python3
"""Fix do softlock ao entrar em batalha com OWE (Pokemon Emerald:
Generations, 1.6.5, apos o commit c494ebd).

Bug (Eduardo, teste no mGBA 2026-12-09 ~02:57 BRT, Rota 101):
o jogo trava com o jogador preso no mapa quando ele anda em direcao
a um Pokemon selvagem visivel para batalhar. Os selvagens visiveis
continuam se mexendo na tela -- e um SOFTLOCK, nao um freeze total:
o gatilho do encontro comecou (jogador travado) mas a transicao para
a batalha nunca completou. Intermitente: o Eduardo ja tinha batalhado
antes (logo depois de escolher o inicial) e a entrada em batalha
funciona em geral.

Causa (medida em src/wild_encounter_ow.c, arvore da cadeia 1.6.5):
o script InteractWithOverworldWildEncounter (data/scripts/
wild_encounter.inc) faz `lock` e chama OWEApproachForBattle, que cria
Task_OWEApproachForBattle e para o script (ScriptContext_Stop). A
tarefa so termina quando o OWE fica ao lado do jogador ou do seguidor
(IsOWENextToPlayer / IsOWENextToObject). Ela NAO TEM limite: se o OWE
nunca alcanca o jogador, o script fica parado para sempre, o jogador
travado, e o mundo continua animando -- exatamente o sintoma.

Como o OWE pode nunca alcancar o jogador (tudo no pin
ff218fcf18679e87e61a2b2523c83aa9e3f0df69, nada disso e da 1.6.5 em si):
- A propria tarefa cria um obstaculo permanente: quando o caminho do
  OWE e bloqueado pelo seguidor, ela manda o seguidor para a pokebola
  (MOVEMENT_ACTION_ENTER_POKEBALL -> invisible = TRUE, mas active
  continua TRUE). GetObjectObjectCollidesWith/DoesObjectCollideWith-
  ObjectAt nao olham `invisible`, entao o seguidor invisivel continua
  solido no tile dele para o resto da aproximacao.
- Com 6 OWEs (item 3 da 1.6.5, era 3) ha mais corpos vagando para
  encurralar o OWE que se aproxima, junto com terreno (arvores,
  ribanceiras) e NPCs parados. A tarefa so desvia para o lado
  (DirectionOfOWEToPlayerFromCollision); num bolso, ela anda no lugar
  para sempre.
- O OWE pode ainda ser removido no meio da tarefa: DespawnOWEDueTo-
  NPCCollision nao consulta IsOWEInteractionLocked (os outros caminhos
  de despawn consultam). Um NPC que anda para cima do tile do OWE o
  apaga; a tarefa passa a esperar um movimento de um object event
  inativo, que nunca executa.

Fix (2 edicoes em src/wild_encounter_ow.c, sem mudar mais nada):
1. Timeout na tarefa: contador de frames em data[1] (data[0] e
   tObjectId; CreateTask zera data[]). Apos 300 frames (~5 s) sem
   alcancar o jogador, libera o script (ScriptContext_Enable) e
   destroi a tarefa; a batalha comeca mesmo assim (o OWE some no
   inicio da batalha via DespawnOWEOnBattleStart). Uma aproximacao
   normal leva 1-3 passos (<= ~100 frames ate para especie lenta),
   entao 300 nao corta nenhuma aproximacao legitima. O contador fica
   ANTES do portao ObjectEventClearHeldMovementIfFinished, entao
   dispara ate se o OWE foi removido ou o movimento nunca termina.
2. Guarda em DespawnOWEDueToNPCCollision: nunca remover o OWE com o
   qual o jogador esta interagindo (mesma guarda que
   GetOldestActiveOWESlot ja usa).

Seguranca: nao mexe em save, nao cria statics, nao muda assinatura;
ScriptContext_Enable/DestroyTask/IsOWEInteractionLocked ja sao usados
neste mesmo arquivo. O `if` novo vem depois de todas as declaracoes
do bloco, entao continua C89 valido (agbcc).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// EDU_OWE_APPROACH_SOFTLOCK_165"

# --- src/wild_encounter_ow.c ----------------------------------------
# 1. Timeout na tarefa de aproximacao.
TASK_OLD = """    u32 collidingObject;

    // Let the mon continue to take steps until right next to the player.
    if (ObjectEventClearHeldMovementIfFinished(OWE))"""
TASK_NEW = """    u32 collidingObject;

    // Generations 1.6.5 fix (softlock ao entrar em batalha com OWE):
    // esta tarefa so termina quando o OWE fica ao lado do jogador ou
    // do seguidor. Sem limite, um OWE encurralado (seguidor invisivel
    // na pokebola, terreno, outros OWEs) ou removido no meio da
    // aproximacao deixa o jogador travado para sempre com o mundo
    // animando (o script fica parado em ScriptContext_Stop). Contador
    // de frames em data[1] (data[0] e tObjectId; CreateTask zera
    // data[]): apos ~5 s sem alcancar o jogador, libera o script e
    // destroi a tarefa; a batalha comeca mesmo assim.
    if (++gTasks[taskId].data[1] > 300)
    {
        ScriptContext_Enable();
        DestroyTask(taskId);
        return;
    }

    // Let the mon continue to take steps until right next to the player.
    if (ObjectEventClearHeldMovementIfFinished(OWE))"""

# 2. Guarda de interacao no despawn por colisao com NPC.
NPC_OLD = """    if (!IsOverworldWildEncounter(obstacle, OWE_GENERATED))
        return FALSE;

    RemoveObjectEvent(obstacle);
    return TRUE;
}"""
NPC_NEW = """    if (!IsOverworldWildEncounter(obstacle, OWE_GENERATED))
        return FALSE;

    // Generations 1.6.5 fix: nunca remover o OWE com o qual o jogador
    // esta interagindo (a tarefa de aproximacao depende dele; sem
    // isso o jogador trava com o mundo animando). Mesma guarda que
    // GetOldestActiveOWESlot ja usa.
    if (IsOWEInteractionLocked(obstacle))
        return FALSE;

    RemoveObjectEvent(obstacle);
    return TRUE;
}"""


def parse_args(argv: list[str] | None = None) -> tuple[Path, bool, bool]:
    parser = argparse.ArgumentParser(
        description="Fix do softlock na aproximacao do OWE para batalha (1.6.5)."
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Repository root (positional, same as --repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any file",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 only if every change is already applied (no writes)",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    repo_arg = args.repo or args.repo_path
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run), bool(args.check)


def _replace_once(path: Path, old: str, new: str, label: str, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return f"[SKIP] {label}: already applied in {path.name}"
    if old not in text:
        raise SystemExit(
            f"[FAIL] {label}: anchor not found in {path} "
            "(tree differs from the pinned upstream?)"
        )
    if text.count(old) != 1:
        raise SystemExit(
            f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1"
        )
    if dry_run:
        return f"[DRY-RUN] {label}: would change {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return f"[OK] {label}: applied to {path.name}"


def _check_only(root: Path) -> int:
    source = root / "src" / "wild_encounter_ow.c"
    if not source.is_file():
        print(f"[FAIL] missing file: {source}")
        return 1
    text = source.read_text(encoding="utf-8")
    checks = [
        ("timeout na Task_OWEApproachForBattle", "++gTasks[taskId].data[1] > 300"),
        ("guarda IsOWEInteractionLocked em DespawnOWEDueToNPCCollision",
         "if (IsOWEInteractionLocked(obstacle))"),
    ]
    missing = 0
    for label, needle in checks:
        ok = needle in text
        print(f"[CHECK] {label}: {'applied' if ok else 'MISSING'}")
        if not ok:
            missing += 1
    if missing:
        print(f"[CHECK] {missing} change(s) missing")
        return 1
    print("[CHECK] all changes applied")
    return 0


def main(argv: list[str] | None = None) -> int:
    root, dry_run, check = parse_args(argv)

    source = root / "src" / "wild_encounter_ow.c"
    if not source.is_file():
        raise SystemExit(f"[FAIL] missing file: {source}")

    if check:
        return _check_only(root)

    results = []
    results.append(
        _replace_once(
            source, TASK_OLD, TASK_NEW,
            "timeout na Task_OWEApproachForBattle", dry_run,
        )
    )
    results.append(
        _replace_once(
            source, NPC_OLD, NPC_NEW,
            "guarda IsOWEInteractionLocked em DespawnOWEDueToNPCCollision",
            dry_run,
        )
    )

    for line in results:
        print(line)
    if dry_run:
        print("[DRY-RUN] Simulation complete; disk was not modified.")
    else:
        print("[OK] All changes applied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
