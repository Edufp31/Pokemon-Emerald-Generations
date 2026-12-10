#!/usr/bin/env python3
"""
apply_fix_mega_requested_clear_17.py - 1.7: limpar `megaRequested` ao
desmaiar/trocar (achado A-02 da caca a bugs da 1.7).

CAUSA RAIZ (RELATORIO.md, A-02; evidencias em work/mega/ACHADOS.md, A2):
`megaRequested[battler]` so e zerado dentro de `HandleAction_UseMove`,
DEPOIS do early-return de battler ausente
(`if (absentBattlerFlags & gBitTable[gBattlerAttacker]) { ...; return; }`
— `src/battle_util.c:85` no pin). Dois caminhos deixam o flag armado
no slot:
1. O mon arma a Mega (START) e desmaia antes de agir (um oponente mais
   rapido o nocauteia, ou dano residual): `HandleAction_UseMove` nunca
   roda para ele alem do early-return, o flag fica 1, e o substituto —
   que reutiliza o mesmo indice de battler — mega-evolui
   automaticamente no 1o golpe, sem o jogador apertar START, consumindo
   a Mega do lado.
2. O jogador arma a Mega, aperta B para voltar a escolha de acao e
   troca de Pokemon em vez de lutar: mesmo efeito no mon que entra.
Nenhum outro lugar limpa `megaRequested`.

CORRECAO (2 sitios, cobrindo os 2 caminhos do relatorio):
- `src/battle_util.c`, `HandleAction_UseMove`: dentro do ramo de
  battler ausente, limpar `megaRequested[gBattlerAttacker]` antes do
  `return`. E o ponto unico por onde passa todo battler que nao vai
  agir neste turno — cobre o desmaio antes de agir, a troca forcada
  (Roar/Whirlwind) e qualquer outro caminho que marque o battler como
  ausente antes da sua acao. O clear fica DENTRO do ramo ausente (nao
  antes do teste): limpar incondicionalmente no inicio da funcao
  apagaria o pedido do mon que vai agir normalmente e a Mega nunca
  dispararia.
- `src/battle_controller_player.c`, `HandleInputChooseMove`: no ramo do
  botao B (voltar a escolha de acao), limpar
  `megaRequested[gActiveBattler]`. O flag vale so para o turno e o mon
  em que foi armado; cancelar a escolha de golpe desarma a Mega (o
  jogador volta a armar com START se quiser). Nao se limpa no B da
  escolha de alvo (`HandleInputChooseTarget`) nem no B do submenu de
  descricao: nesses casos o jogador continua na escolha de golpe e a
  Mega armada continua valida.

O QUE ESTE SCRIPT FAZ (2 arquivos, nada mais):
- src/battle_util.c: +1 linha (+ comentario) no ramo ausente de
  `HandleAction_UseMove`.
- src/battle_controller_player.c: +1 linha (+ comentario) no ramo B
  de `HandleInputChooseMove`.
Nao muda saves (o campo ja existia) e nao toca em nenhum outro
controlador (o toggle START e do jogador; o inimigo nao arma Mega).

ORDEM NA CADEIA: roda DEPOIS de `apply_mega_fatia2_v4.py` (que cria o
campo e os 2 sitios). Se a Fatia 2 nao foi aplicada, este aborta sem
escrever nada (guarda de pre-requisito).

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
# Arquivos-alvo (relativos a --root).
# ---------------------------------------------------------------------------
BATTLE_UTIL_C = "src/battle_util.c"
PLAYER_C = "src/battle_controller_player.c"

# Guarda de pre-requisito: marcadores que a Fatia 2 deixa na arvore.
PREREQ_MARKERS = [
    (BATTLE_UTIL_C, "gBattleStruct->megaRequested[gBattlerAttacker]"),
    (PLAYER_C, "megaRequested[gActiveBattler]"),
]

# ---------------------------------------------------------------------------
# Patches: (arquivo, marcador_de_aplicado, ancora_antes, texto_depois).
# ---------------------------------------------------------------------------

_ABSENT_ANCHOR = """    if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])
    {
        gCurrentActionFuncId = B_ACTION_FINISHED;
        return;
    }"""
_ABSENT_AFTER = """    if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])
    {
        // A-02: o mon desmaiou (ou saiu) com a Mega armada e nao vai agir
        // neste turno: limpa o pedido, senao o substituto — mesmo indice
        // de battler — mega-evoluiria sozinho no 1o golpe, sem START.
        gBattleStruct->megaRequested[gBattlerAttacker] = FALSE;
        gCurrentActionFuncId = B_ACTION_FINISHED;
        return;
    }"""

_B_BUTTON_ANCHOR = """    else if ((JOY_NEW(B_BUTTON) || gPlayerDpadHoldFrames > 59)  && !sDescriptionSubmenu)
    {
        PlaySE(SE_SELECT);
        BtlController_EmitTwoReturnValues(BUFFER_B, 10, 0xFFFF);
        PlayerBufferExecCompleted();
    }"""
_B_BUTTON_AFTER = """    else if ((JOY_NEW(B_BUTTON) || gPlayerDpadHoldFrames > 59)  && !sDescriptionSubmenu)
    {
        PlaySE(SE_SELECT);
        // A-02: cancelar a escolha de golpe desarma a Mega; senao o mon
        // que entrar no lugar (troca) herdaria o pedido armado.
        gBattleStruct->megaRequested[gActiveBattler] = FALSE;
        BtlController_EmitTwoReturnValues(BUFFER_B, 10, 0xFFFF);
        PlayerBufferExecCompleted();
    }"""


def patches() -> list[tuple[str, str, str, str]]:
    return [
        (BATTLE_UTIL_C, _ABSENT_AFTER, _ABSENT_ANCHOR, _ABSENT_AFTER),
        (PLAYER_C, _B_BUTTON_AFTER, _B_BUTTON_ANCHOR, _B_BUTTON_AFTER),
    ]


def _read(root: Path, rel: str) -> str:
    dest = root / rel
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {rel}", file=sys.stderr)
        sys.exit(1)
    return dest.read_text(encoding="utf-8")


def check_prereq(root: Path) -> None:
    missing = []
    for rel, marker in PREREQ_MARKERS:
        if marker not in _read(root, rel):
            missing.append(f"{rel} (sem {marker!r})")
    if missing:
        print("[FAIL] Pre-requisito ausente: a Fatia 2 da Mega "
              "(apply_mega_fatia2_v4.py) nao foi aplicada nesta arvore.",
              file=sys.stderr)
        for item in missing:
            print(f"       faltando: {item}", file=sys.stderr)
        print("       Aplique primeiro a Fatia 2 antes deste fix. Nada "
              "foi alterado.", file=sys.stderr)
        sys.exit(1)
    print("[OK] Pre-requisito presente: Fatia 2 aplicada "
          "(megaRequested).")


def _load_all(root: Path) -> dict[str, str]:
    texts: dict[str, str] = {}
    for rel, _marker, _before, _after in patches():
        if rel not in texts:
            texts[rel] = _read(root, rel)
    return texts


def cmd_check(root: Path) -> int:
    check_prereq(root)
    texts = _load_all(root)
    ok = True
    for rel, marker, _before, _after in patches():
        if marker in texts[rel]:
            print(f"[CHECK OK] {rel} corrigido (A-02).")
        else:
            print(f"[CHECK] {rel} ainda sem o clear de megaRequested "
                  f"(A-02).", file=sys.stderr)
            ok = False
    return 0 if ok else 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    check_prereq(root)
    texts = _load_all(root)

    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    new_texts: dict[str, str] = dict(texts)
    changed: list[str] = []
    for rel, marker, before, after in patches():
        text = new_texts[rel]
        if marker in text:
            print(f"[SKIP] {rel} (ja aplicado: A-02).")
            continue
        count = text.count(before)
        if count != 1:
            print(f"[ERRO] Ancora em {rel} encontrada {count}x "
                  f"(esperado 1x): {before.splitlines()[0][:80]!r}. "
                  f"Abortando sem escrever nada.", file=sys.stderr)
            return 1
        new_texts[rel] = text.replace(before, after, 1)
        changed.append(rel)

    if not changed:
        print("[OK] Conserto ja aplicado (no-op, 0 linhas alteradas).")
        return 0

    if dry_run:
        for rel in sorted(set(changed)):
            print(f"[DRY-RUN] {rel}: aplicaria patch (A-02), 0 escritas.")
        print(f"[DRY-RUN OK] {len(set(changed))} arquivo(s) seriam "
              f"alterados, 0 escritas.")
        return 0

    for rel in sorted(set(changed)):
        dest = root / rel
        dest.write_text(new_texts[rel], encoding="utf-8")
        written = dest.read_text(encoding="utf-8")
        for r2, marker, _b, _a in patches():
            if r2 == rel and marker not in written:
                print("[ERRO] Falha na verificacao pos-escrita em "
                      f"{dest}: marcador ausente.", file=sys.stderr)
                return 1
        print(f"[OK] {rel} corrigido e verificado (A-02).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.7: limpa megaRequested ao desmaiar/trocar e ao "
                    "cancelar a escolha de golpe (A-02).")
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria alterado sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se os 2 clears ja existem.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
