#!/usr/bin/env python3
"""
apply_fix_mega_switchin_ability_17.py - 1.7: habilidades de entrada
disparam ao mega-evoluir (achado A-03 da caca a bugs da 1.7).

CAUSA RAIZ (RELATORIO.md, A-03; evidencias em work/mega/ACHADOS.md, A3):
o bloco de transformacao em `HandleAction_UseMove`
(`apply_mega_fatia2_v4.py`, linhas 253-290) so faz
`gBattleMons[gBattlerAttacker].ability =
gSpeciesInfo[megaSpecies].abilities[0]` e recarrega o sprite; nao ha
nenhuma chamada a `AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, …)`.
No jogo oficial, mega-evoluir dispara a habilidade de entrada da forma
Mega. Efeito pratico por forma (conferido contra a tabela da Fatia 4):
Mega Charizard Y (Blaze -> Drought) nao invoca o sol; Mega Manectric
(Static/Lightning Rod -> Intimidate) nao baixa o ATQ do oponente; Mega
Gardevoir e Mega Alakazam (Synchronize -> Trace) nao copiam a habilidade
do oponente quando a base nao tinha Trace. Sem efeito visivel quando a
habilidade nao muda (Mega Tyranitar, Mega Gyarados, Mega Salamence)
nem para habilidades de fim de turno (Speed Boost do Mega Blaziken
funciona, porque o check de fim de turno le o campo `ability`).

CORRECAO (mesmo caminho do motor quando um mon entra em campo):
- No bloco de transformacao, guardar a habilidade antiga
  (`megaOldAbility`) e marcar `megaAbilityChanged = TRUE` (locais de
  `HandleAction_UseMove` — mesma funcao, sem tocar `BattleStruct`).
- No fim de `HandleAction_UseMove`, DEPOIS de o script do golpe ja ter
  sido escolhido (`gBattlescriptCurrInstr = gBattleScriptsForMoveEffects
  [...]` / ramo do Palace) e ANTES de `gCurrentActionFuncId =
  B_ACTION_EXEC_SCRIPT`, se a habilidade mudou, disparar na ordem do
  motor (`TryDoEventsBeforeFirstTurn`, `src/battle_main.c`):
  `AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, attacker, 0, 0, 0)`,
  depois `ABILITYEFFECT_INTIMIDATE1` e `ABILITYEFFECT_TRACE`.

POR QUE NO FIM DA FUNCAO, E NAO NO BLOCO DE TRANSFORMACAO:
`AbilityBattleEffects` com efeito empilha o script da habilidade sobre
o cursor atual com `BattleScriptPushCursorAndCallback`
(`src/battle_util.c:3196`): empurra `gBattlescriptCurrInstr` e troca
`gBattleMainFunc` para `RunBattleScriptCommands`; quando o script da
habilidade termina (`end3` -> `Cmd_end3`, que faz `BattleScriptPop()` e
restaura `gBattleMainFunc`), a execucao volta ao script empilhado. No
inicio de `HandleAction_UseMove` o cursor ainda NAO e o script do
golpe (ele so e atribuido no fim da funcao) — chamar la empilharia um
cursor obsoleto e o golpe nunca rodaria (ou rodaria o script errado).
No fim da funcao o cursor ja e o script do golpe, entao os scripts de
habilidade rodam antes dele, exatamente como `Cmd_switchineffects`
(`src/battle_script_commands.c:5424`) faz quando um mon entra em campo.
`ON_SWITCHIN` sozinho cobre clima (Drought/Drizzle/Sand Stream),
Forecast e Cloud Nine, e arma os flags `STATUS3_INTIMIDATE_POKES` /
`STATUS3_TRACE`; `INTIMIDATE1`/`TRACE` sao as chamadas que de fato
baixam o ATQ / copiam a habilidade (mesma sequencia do inicio de
batalha). Sem disparo duplo: o guarda `ability != megaOldAbility`
pula tudo quando a habilidade base ja era a mesma (ex.: Mega Tyranitar
Sand Stream — o clima ja estava ativo desde a entrada).

RESSALVAS CONHECIDAS (ver RELATORIO-CORRECOES.md):
- A ordem de exibicao fica invertida em relacao ao motor (Trace, depois
  Intimidate, depois clima) porque as 3 chamadas empilham em LIFO; os
  3 efeitos rodam antes do golpe. Cosmetico.
- Se o battler desmaiar entre a transformacao e o fim da funcao (ramo
  Palace com HP 0, `return` antes da cauda), a habilidade nao dispara
  — o mon ja esta fora de cena; sem efeito pratico.
- `gLastUsedAbility` e tocado pelas 3 chamadas (o motor o seta para a
  habilidade nova); o script do golpe o re-seta durante a execucao.

O QUE ESTE SCRIPT FAZ (1 arquivo, nada mais):
- src/battle_util.c: 2 locais em `HandleAction_UseMove` + 1 bloco na
  cauda da funcao. Nao muda saves, nao cria funcao nem arquivo novo,
  nao toca em nenhum outro chamador de `AbilityBattleEffects`.

ORDEM NA CADEIA: roda DEPOIS de `apply_mega_fatia2_v4.py` (que cria o
bloco de transformacao). Se a Fatia 2 nao foi aplicada, este aborta
sem escrever nada (guarda de pre-requisito).

PRE-CONDICAO (fail-high): cada ancora tem que ocorrer exatamente 1x;
qualquer divergencia aborta sem escrever nada. Se ja estiver
corrigido, a aplicacao e no-op (exit 0).

Suporta --dry-run e --check; idempotente.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# ---------------------------------------------------------------------------
# Arquivo-alvo (relativo a --root).
# ---------------------------------------------------------------------------
BATTLE_UTIL_C = "src/battle_util.c"

# Guarda de pre-requisito: marcadores que a Fatia 2 deixa na arvore.
PREREQ_MARKERS = [
    "gBattleStruct->megaRequested[gBattlerAttacker]",
    "gBattleMons[gBattlerAttacker].ability = "
    "gSpeciesInfo[megaSpecies].abilities[0];",
]

# ---------------------------------------------------------------------------
# Patches: (marcador_de_aplicado, ancora_antes, texto_depois).
# ---------------------------------------------------------------------------

_FUNC_TOP_ANCHOR = """void HandleAction_UseMove(void)
{
    u8 side;
    u8 var = 4;"""
_FUNC_TOP_AFTER = """void HandleAction_UseMove(void)
{
    u8 side;
    u8 var = 4;
    u8 megaAbilityChanged = FALSE;
    u16 megaOldAbility = ABILITY_NONE;"""

_ABILITY_ANCHOR = """            gBattleMons[gBattlerAttacker].species = megaSpecies;
            gBattleMons[gBattlerAttacker].type1 = gSpeciesInfo[megaSpecies].types[0];
            gBattleMons[gBattlerAttacker].type2 = gSpeciesInfo[megaSpecies].types[1];
            gBattleMons[gBattlerAttacker].ability = gSpeciesInfo[megaSpecies].abilities[0];"""
_ABILITY_AFTER = """            gBattleMons[gBattlerAttacker].species = megaSpecies;
            gBattleMons[gBattlerAttacker].type1 = gSpeciesInfo[megaSpecies].types[0];
            gBattleMons[gBattlerAttacker].type2 = gSpeciesInfo[megaSpecies].types[1];
            // A-03: guarda a habilidade antiga para disparar a de entrada
            // da forma Mega no fim da funcao (so se ela mudar).
            megaOldAbility = gBattleMons[gBattlerAttacker].ability;
            gBattleMons[gBattlerAttacker].ability = gSpeciesInfo[megaSpecies].abilities[0];
            megaAbilityChanged = TRUE;"""

_TAIL_ANCHOR = """    if (gBattleTypeFlags & BATTLE_TYPE_ARENA)
        BattleArena_AddMindPoints(gBattlerAttacker);

    gCurrentActionFuncId = B_ACTION_EXEC_SCRIPT;
}"""
_TAIL_AFTER = """    if (gBattleTypeFlags & BATTLE_TYPE_ARENA)
        BattleArena_AddMindPoints(gBattlerAttacker);

    // A-03: a forma Mega tem habilidade de entrada (Drought, Intimidate,
    // Trace, ...): dispara-a agora que o script do golpe ja foi escolhido,
    // para os scripts de habilidade empilharem sobre ele
    // (BattleScriptPushCursorAndCallback) e rodarem antes do golpe. So
    // quando a habilidade mudou — sem disparo duplo quando a base ja era
    // a mesma (ex.: Mega Tyranitar Sand Stream). Ordem igual a
    // TryDoEventsBeforeFirstTurn (battle_main.c): ON_SWITCHIN, INTIMIDATE1,
    // TRACE. (Ordem de exibicao invertida pela pilha LIFO; ver docstring.)
    if (megaAbilityChanged && gBattleMons[gBattlerAttacker].ability != megaOldAbility)
    {
        AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, gBattlerAttacker, 0, 0, 0);
        AbilityBattleEffects(ABILITYEFFECT_INTIMIDATE1, 0, 0, 0, 0);
        AbilityBattleEffects(ABILITYEFFECT_TRACE, 0, 0, 0, 0);
    }

    gCurrentActionFuncId = B_ACTION_EXEC_SCRIPT;
}"""


def patches() -> list[tuple[str, str, str]]:
    return [
        ("    u8 megaAbilityChanged = FALSE;",
         _FUNC_TOP_ANCHOR, _FUNC_TOP_AFTER),
        ("            megaOldAbility = gBattleMons[gBattlerAttacker].ability;",
         _ABILITY_ANCHOR, _ABILITY_AFTER),
        ("    if (megaAbilityChanged && gBattleMons[gBattlerAttacker].ability != megaOldAbility)",
         _TAIL_ANCHOR, _TAIL_AFTER),
    ]


def _read(root: Path) -> str:
    dest = root / BATTLE_UTIL_C
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {BATTLE_UTIL_C}", file=sys.stderr)
        sys.exit(1)
    return dest.read_text(encoding="utf-8")


def check_prereq(text: str) -> None:
    missing = [m for m in PREREQ_MARKERS if m not in text]
    if missing:
        print("[FAIL] Pre-requisito ausente: a Fatia 2 da Mega "
              "(apply_mega_fatia2_v4.py) nao foi aplicada nesta arvore.",
              file=sys.stderr)
        for item in missing:
            print(f"       faltando: {item}", file=sys.stderr)
        print("       Aplique primeiro a Fatia 2 antes deste fix. Nada "
              "foi alterado.", file=sys.stderr)
        sys.exit(1)
    print("[OK] Pre-requisito presente: bloco de transformacao da Mega "
          "em HandleAction_UseMove.")


def cmd_check(root: Path) -> int:
    text = _read(root)
    check_prereq(text)
    ok = True
    for marker, _before, _after in patches():
        if marker in text:
            print("[CHECK OK] Trecho corrigido (A-03).")
        else:
            print("[CHECK] Trecho ainda sem o disparo de habilidade "
                  "(A-03).", file=sys.stderr)
            ok = False
    return 0 if ok else 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    text = _read(root)
    check_prereq(text)

    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    pending: list[tuple[str, str, str]] = []
    for marker, before, after in patches():
        if marker in text:
            print("[SKIP] Trecho ja aplicado (A-03).")
            continue
        count = text.count(before)
        if count != 1:
            print(f"[ERRO] Ancora em {BATTLE_UTIL_C} encontrada {count}x "
                  f"(esperado 1x): {before.splitlines()[0][:80]!r}. "
                  f"Abortando sem escrever nada.", file=sys.stderr)
            return 1
        pending.append((marker, before, after))

    if not pending:
        print("[OK] Conserto ja aplicado (no-op, 0 linhas alteradas).")
        return 0

    new_text = text
    for _marker, before, after in pending:
        new_text = new_text.replace(before, after, 1)

    if dry_run:
        print(f"[DRY-RUN] {BATTLE_UTIL_C}: {len(pending)} patch(es) "
              f"(A-03), 0 escritas.")
        print("[DRY-RUN OK] 1 arquivo seria alterado, 0 escritas.")
        return 0

    dest = root / BATTLE_UTIL_C
    dest.write_text(new_text, encoding="utf-8")
    written = dest.read_text(encoding="utf-8")
    for marker, _before, _after in pending:
        if marker not in written:
            print("[ERRO] Falha na verificacao pos-escrita em "
                  f"{dest}: marcador ausente.", file=sys.stderr)
            return 1
    print(f"[OK] {BATTLE_UTIL_C} corrigido e verificado "
          f"(A-03, +{len(pending)} patch(es)).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.7: habilidades de entrada disparam ao "
                    "mega-evoluir (A-03).")
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria alterado sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se os 3 trechos ja existem.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
