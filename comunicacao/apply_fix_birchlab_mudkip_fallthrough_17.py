#!/usr/bin/env python3
"""
apply_fix_birchlab_mudkip_fallthrough_17.py - 1.7: conserto do fall-through
de BrendanStarterMudkip1/2 no Laboratorio do Birch (achados C-02 e C-03
da caca a bugs da 1.7).

CAUSA RAIZ (RELATORIO.md, C-02/C-03; evidencias em
work/iniciais/ACHADOS.md, achados 1-2):
`apply_fix_birchlab_trades_starter166.py` insere os 12 rotulos novos de
cada troca imediatamente apos o bloco `BrendanStarterMudkip1/2`. No
vanilla isso era seguro porque esses dois blocos caiam direto em
`ChoseTradeMon(2)` — a docstring do proprio script registra isso
("comportamento identico ao goto"). Depois da insercao, o fall-through
cai no primeiro rotulo novo, `MayStarterBulbasaur1/2`, que executa uma
segunda troca completa (fantasma). Os outros 11 rotulos antigos todos
terminam com `goto ChoseTradeMon(2)`; so os dois do Brendan/Mudkip nao
tem o `goto`.

EFEITO: so jogadora mulher (rival Brendan) que escolheu Mudkip (indice
8) — 1 das 18 combinacoes sexo x inicial por troca. Aceitar a troca 1
entrega o Mudkip e abre a troca fantasma (pede Bulbasaur, oferece
Torchic); recusar (ou errar o mon) cai em `DeclineTrade` /
`NotRequestedMon`, que dao `end` sem setar
`FLAG_RIVAL_TRADE_1_COMPLETED`. A troca 1 fica travada para sempre (o
jogador nao tem mais como obter outro Mudkip) e, por consequencia, a
troca 2 e os presentes Kanto (`RivalGiveKantoMons`, que exige a flag 2)
tambem ficam inalcancaveis. O mesmo vale para a troca 2 (C-03).

CORRECAO (opcao recomendada no relatorio): `goto
ChoseTradeMon` / `goto ChoseTradeMon2` explicito no fim dos dois blocos
`BrendanStarterMudkip1` e `BrendanStarterMudkip2`. O `goto` deixa o
fall-through impossivel mesmo se a ordem dos rotulos mudar de novo.

ALTERNATIVA DOCUMENTADA (nao usada): mover o ponto de insercao dos
rotulos novos para depois de `ChoseTradeMon(2)`. Resolve o sintoma, mas
deixa os dois blocos sem terminador explicito — um futuro reordenamento
reintroduziria o bug silenciosamente. A pergunta 5 das 19 pendentes da
caca (goto explicito vs. mover o ponto de insercao) continua aberta
para o Edu/Muzi; este fix usa a opcao recomendada no relatorio.

O QUE ESTE SCRIPT FAZ (1 arquivo, nada mais):
- data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc:
  +1 linha em cada um dos 2 blocos (`goto ..._ChoseTradeMon(2)`).
  Nao toca nos rotulos novos, nos switches, nas constantes nem em
  `src/data/trade.h`. Nao muda saves.

ORDEM NA CADEIA: roda DEPOIS de
`apply_fix_birchlab_trades_starter166.py` (que cria os rotulos novos e
o fall-through). Se o script original nao foi aplicado, este aborta
sem escrever nada (guarda de pre-requisito).

PRE-CONDICAO (fail-high): cada ancora tem que ocorrer exatamente 1x;
qualquer divergencia aborta sem escrever nada. Se ja estiver
corrigido, a aplicacao e no-op (exit 0).

Suporta:
  - --dry-run: mostra o que seria alterado sem escrever.
  - --check: verifica se os 2 blocos ja tem o `goto` (exit 0) ou
    lista o que falta (exit 1).
  - Aplicacao padrao: pre-valida todas as ancoras ANTES de escrever
    qualquer coisa, escreve e confere os marcadores pos-escrita.
- Idempotente: segunda execucao e no-op (exit 0).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# ---------------------------------------------------------------------------
# Arquivo-alvo (relativo a --root).
# ---------------------------------------------------------------------------
SCRIPTS_INC = "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc"

PREFIX = "LittlerootTown_ProfessorBirchsLab"

# Guarda de pre-requisito: os rotulos novos so existem depois do script
# original (apply_fix_birchlab_trades_starter166.py). Sem eles, nao ha
# fall-through para corrigir e este script nao tem o que fazer.
PREREQ_MARKERS = [
    f"{PREFIX}_EventScript_MayStarterBulbasaur1::",
    f"{PREFIX}_EventScript_MayStarterBulbasaur2::",
    f"{PREFIX}_EventScript_ChoseTradeMon::",
    f"{PREFIX}_EventScript_ChoseTradeMon2::",
]


def _brendan_mudkip_block(trade: int) -> str:
    """Bloco antigo do Brendan/Mudkip, sem `goto` (texto do vanilla,
    inalterado pelo script original — ele so insere rotulos DEPOIS)."""
    offered = "TREECKO" if trade == 1 else "TORCHIC"
    const = f"INGAME_TRADE_{offered}_BRENDAN_MUDKIP"
    return (
        f"{PREFIX}_EventScript_BrendanStarterMudkip{trade}::\n"
        f"\tsetvar VAR_0x8008, {const}\n"
        f"\tcall {PREFIX}_EventScript_DoTrade{trade}\n"
        f"\tlockall\n"
        f"\tmsgbox {PREFIX}_Text_PleaseBeGoodToMyMudkip, "
        f"MSGBOX_DEFAULT\n"
    )


def _brendan_mudkip_fixed(trade: int) -> str:
    """Mesmo bloco + o `goto` que falta."""
    chose = "ChoseTradeMon" if trade == 1 else "ChoseTradeMon2"
    return (
        _brendan_mudkip_block(trade)
        + f"\tgoto {PREFIX}_EventScript_{chose}\n"
    )


def patches() -> list[tuple[str, str, str]]:
    """(marcador_de_aplicado, ancora_antes, texto_depois)."""
    out = []
    for trade in (1, 2):
        out.append((
            _brendan_mudkip_fixed(trade),
            _brendan_mudkip_block(trade),
            _brendan_mudkip_fixed(trade),
        ))
    return out


def _read(root: Path) -> str:
    dest = root / SCRIPTS_INC
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {SCRIPTS_INC}", file=sys.stderr)
        sys.exit(1)
    return dest.read_text(encoding="utf-8")


def check_prereq(text: str) -> None:
    missing = [m for m in PREREQ_MARKERS if m not in text]
    if missing:
        print("[FAIL] Pre-requisito ausente: o script original "
              "apply_fix_birchlab_trades_starter166.py nao foi aplicado "
              "nesta arvore.", file=sys.stderr)
        for item in missing:
            print(f"       faltando: {item}", file=sys.stderr)
        print("       Aplique primeiro o script original antes deste "
              "fix. Nada foi alterado.", file=sys.stderr)
        sys.exit(1)
    print("[OK] Pre-requisito presente: rotulos novos do Birch Lab e "
          "ChoseTradeMon(2) na arvore.")


def cmd_check(root: Path) -> int:
    text = _read(root)
    check_prereq(text)
    ok = True
    for marker, _before, _after in patches():
        if marker in text:
            print("[CHECK OK] Bloco BrendanStarterMudkip ja tem o goto.")
        else:
            print("[CHECK] Bloco BrendanStarterMudkip ainda sem o goto.",
                  file=sys.stderr)
            ok = False
    return 0 if ok else 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    text = _read(root)
    check_prereq(text)

    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    pending: list[tuple[str, str, str]] = []
    for marker, before, after in patches():
        if marker in text:
            print(f"[SKIP] {SCRIPTS_INC} (ja aplicado: "
                  f"goto no bloco BrendanStarterMudkip).")
            continue
        count = text.count(before)
        if count != 1:
            print(f"[ERRO] Ancora em {SCRIPTS_INC} encontrada {count}x "
                  f"(esperado 1x): {before.splitlines()[0]!r}. Abortando "
                  f"sem escrever nada.", file=sys.stderr)
            return 1
        pending.append((marker, before, after))

    if not pending:
        print("[OK] Conserto ja aplicado (no-op, 0 linhas alteradas).")
        return 0

    new_text = text
    for _marker, before, after in pending:
        new_text = new_text.replace(before, after, 1)

    if dry_run:
        print(f"[DRY-RUN] {SCRIPTS_INC}: +{len(pending)} linha(s) "
              f"(2 gotos), 0 escritas.")
        print("[DRY-RUN OK] 1 arquivo seria alterado, 0 escritas.")
        return 0

    dest = root / SCRIPTS_INC
    dest.write_text(new_text, encoding="utf-8")
    written = dest.read_text(encoding="utf-8")
    for marker, _before, _after in pending:
        if marker not in written:
            print("[ERRO] Falha na verificacao pos-escrita em "
                  f"{dest}: marcador ausente.", file=sys.stderr)
            return 1
    print(f"[OK] {SCRIPTS_INC} corrigido e verificado "
          f"(+{len(pending)} goto(s)).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.7: adiciona o goto ChoseTradeMon(2) que falta no "
                    "fim de BrendanStarterMudkip1/2 (C-02/C-03).")
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria alterado sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se os 2 blocos ja tem o goto.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
