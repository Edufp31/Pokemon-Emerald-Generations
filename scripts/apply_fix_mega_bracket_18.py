#!/usr/bin/env python3
"""
apply_fix_mega_bracket_18.py — Pokémon Emerald: Generations (1.8, conserto do `[` do `[MEGA]`).

Bug latente da cadeia (F2 v4, `apply_mega_fatia2_v4.py`, patch #8):
a F2 escreveu, em `src/battle_controller_player.c:1579`,
`static const u8 sText_MegaArmed[] = _(" [MEGA]");`, mas o caractere
`[` (U+005B) NAO existe no `charmap.txt` do pin — o preproc do pin
rejeita a string (`error: unknown character U+5B`, exit 1) e o `make`
de verdade quebra. Nunca foi pego porque a cadeia só foi checada com
gcc host, que nao passa pelo preproc.

Conserto (escopo SÓ este): `" [MEGA]"` -> `" (MEGA)"`, ou seja, a
linha passa a ser
`static const u8 sText_MegaArmed[] = _(" (MEGA)");`
(`(` e `)` existem no charmap; provado com o preproc do pin — ver
`grafica-18/integracao-lotes18/VERIFICACAO-FIX-BRACKET.md`).

Posicao na cadeia: DEPOIS da F2 v4 (`apply_mega_fatia2_v4.py`).
Depende da F2 aplicada: a ancora e a linha exata que a F2 escreveu,
e a pre-validacao exige tambem a linha irma da mesma patch
(`sText_MegaHint`, `" (START)"`).

Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: exit 0 se o conserto ja esta aplicado; exit 1 se
    falta aplicar (ancora presente) ou se a arvore esta em estado
    desconhecido (nem ancora nem conserto — conflito).
  - Aplicacao padrao: pre-valida TUDO antes de escrever qualquer
    coisa (fail-high). O destino so pode estar em dois estados
    conhecidos: com a ancora exata (aplica) ou com o conserto exato
    (no-op). Qualquer outro conteudo — ancora ausente/duplicada, ou
    a linha irma da F2 ausente — aborta com exit 1 sem escrever nada.
  - Escrita atomica (temporario + `os.replace`) e verificacao
    pos-escrita (ancora some, conserto aparece 1 vez).
- Idempotente: segunda execucao e no-op (0 escritos, exit 0).
- Nao altera nenhum script aprovado (F2 v4 e demais scripts das
  Etapas 2 e 4 nao sao tocados) nem qualquer outro arquivo.
- NAO inclui o conserto do nome "DRAGON ASCENT" no Summary
  (FONT_NARROW): esse e escopo do Rayquaza, nao deste fix.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TARGET = "src/battle_controller_player.c"

# Ancora exata: a linha que a F2 v4 escreveu (20 espacos de indentacao,
# medida em scratch-fechamento18/chain, linha 1579).
ANCHOR = '                    static const u8 sText_MegaArmed[] = _(" [MEGA]");'
FIXED = '                    static const u8 sText_MegaArmed[] = _(" (MEGA)");'
# Linha irma, escrita pela mesma patch #8 da F2 v4 (pre-condicao:
# prova que a F2 foi aplicada nesta arvore).
HINT = '                    static const u8 sText_MegaHint[] = _(" (START)");'


def _read(path: Path) -> str:
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def _state(content: str) -> tuple[int, int, bool]:
    """(ocorrencias da ancora, ocorrencias do conserto, linha irma presente)."""
    return content.count(ANCHOR), content.count(FIXED), HINT in content


def cmd_check(root: Path) -> int:
    dest = root / TARGET
    if not dest.exists():
        print(f"[FALTA] {TARGET} nao existe.", file=sys.stderr)
        return 1
    anchor_n, fixed_n, _hint = _state(_read(dest))
    if fixed_n == 1 and anchor_n == 0:
        print(f"[CHECK OK] {TARGET}: conserto aplicado (\" (MEGA)\", sem \"[MEGA]\").")
        return 0
    if anchor_n == 1 and fixed_n == 0:
        print(
            f"[FALTA] {TARGET}: ainda com \" [MEGA]\" (ancora presente, "
            f"conserto ausente). Aplique o script.",
            file=sys.stderr,
        )
        return 1
    print(
        f"[ERRO] {TARGET} em estado desconhecido: ancora={anchor_n}, "
        f"conserto={fixed_n}. Nada foi alterado.",
        file=sys.stderr,
    )
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    dest = root / TARGET
    if not dest.exists():
        print(f"[ERRO] Arquivo nao encontrado: {TARGET}", file=sys.stderr)
        return 1
    content = _read(dest)
    anchor_n, fixed_n, hint_ok = _state(content)

    # Ja aplicado: no-op, 0 escritos.
    if fixed_n == 1 and anchor_n == 0:
        print(f"[OK] {TARGET}: conserto ja aplicado (no-op, 0 escritos).")
        return 0

    # Pre-validacao fail-high, antes de escrever qualquer coisa.
    if anchor_n != 1:
        print(
            f"[ERRO] Ancora em {TARGET} encontrada {anchor_n} vez(es), "
            f"esperado 1. Abortando sem escrever nada.\nAncora:\n{ANCHOR}",
            file=sys.stderr,
        )
        return 1
    if fixed_n != 0:
        print(
            f"[ERRO] {TARGET} tem ancora ({anchor_n}) e conserto ({fixed_n}) "
            f"ao mesmo tempo. Abortando sem escrever nada.",
            file=sys.stderr,
        )
        return 1
    if not hint_ok:
        print(
            f"[ERRO] Pre-requisito ausente: a linha irma da F2 v4 "
            f"({HINT.strip()}) nao esta em {TARGET}. A F2 v4 pode nao "
            f"ter sido aplicada. Abortando sem escrever nada.",
            file=sys.stderr,
        )
        return 1

    if dry_run:
        print(f"[DRY-RUN] {TARGET}: trocaria \" [MEGA]\" por \" (MEGA)\" (1 linha).")
        print("[DRY-RUN OK] 1 arquivo seria escrito, 0 ja identicos.")
        return 0

    new_content = content.replace(ANCHOR, FIXED, 1)
    tmp = dest.with_name(dest.name + ".tmp-fix-bracket")
    try:
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            f.write(new_content)
        tmp.replace(dest)
    except OSError as exc:
        print(f"[ERRO] Falha ao escrever {TARGET}: {exc}", file=sys.stderr)
        try:
            tmp.unlink()
        except OSError:
            pass
        return 1

    # Verificacao pos-escrita.
    after = _read(dest)
    anchor_n2, fixed_n2, _ = _state(after)
    if anchor_n2 != 0 or fixed_n2 != 1:
        print(
            f"[ERRO] Verificacao pos-escrita falhou em {TARGET}: "
            f"ancora={anchor_n2}, conserto={fixed_n2}. Restaurando o conteudo anterior.",
            file=sys.stderr,
        )
        try:
            with open(dest, "w", encoding="utf-8", newline="") as f:
                f.write(content)
        except OSError:
            pass
        return 1

    print(f"[OK] {TARGET}: aplicado (\" [MEGA]\" -> \" (MEGA)\", 1 linha).")
    print("[OK] 1 arquivo escrito e verificado, 0 ja identicos (no-op).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.8: conserta o '[' de \" [MEGA]\" (F2 v4) para \" (MEGA)\"."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se o conserto esta aplicado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
