#!/usr/bin/env python3
"""
apply_lote1_l2_expbar_18.py — Pokemon-Emerald-Generations (1.8, LOTE 1 / L2: barra de EXP)

O que este script faz:
- Embute em base64 o expbar.png integrado a paleta nova da L2
  (grafica-18/lote1-l2/expbar_l2.png) e o instala em
  graphics/battle_interface/expbar.png.
- Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: verifica se o arquivo ja esta no lugar e byte-identico
    (exit 0) ou lista o que falta/difere (exit 1). Inclui a checagem
    da dependencia de paleta (abaixo): exit 0 exige as duas.
  - Aplicacao padrao: pre-valida TODOS os destinos antes de escrever
    qualquer coisa. Um destino existente so pode estar em dois estados
    conhecidos: byte-identico ao embutido (ja instalado, no-op) ou
    byte-identico ao conteudo atual da base (md5 "base" abaixo, medido
    em grafica-18/scratch-etapa4/base). Qualquer outro conteudo (ex.:
    arquivo corrompido ou de outra versao) e fail-high: o script
    aborta com exit 1 sem escrever nada.
  - Cria diretorios faltantes e confere o MD5 do arquivo escrito.
- Idempotente: segunda execucao e no-op (0 escritos, exit 0).
- Nao altera src/, include/, workflows ou qualquer outro arquivo fora
  do asset. Nao toca nos scripts aprovados das Etapas 2 e 4.

Dependencia de paleta (pre-validacao, sem escrever nada):
a barra de EXP NAO tem paleta propria: os tiles do expbar sao copiados
para dentro do sprite da placa (TAG_HEALTHBOX_PAL) em
MoveBattleBarGraphically, caso EXP_BAR (src/battle_interface.c:2421-
2425); a fonte da paleta e graphics/battle_interface/ball_status_bar.png
(src/battle_gfx_sfx_util.c:82). O script confere a PLTE desse arquivo
nos slots que o expbar usa (2, 3, 13, 14) contra a paleta L2. Se a
paleta ainda for a vanilla (slots 13/14 = verde puro / vermelho puro),
o script recusa instalar — o fill sairia verde+vermelho. Nesse caso,
aplique primeiro grafica-18/integracao-lotes18/
apply_lote1_l2_healthbox_18.py (que instala a paleta L2 via
ball_status_bar.png). A checagem e por PLTE, nao por MD5 do arquivo
inteiro: a integracao futura do lote 4 vai trocar os pixels de
ball_status_bar.png mantendo a paleta, e a dependencia continua valida.
(Os slots 2/3/13/14 sao identicos nas paletas do lote 1 e da L2, entao
a checagem tambem aceita a paleta do lote 1 — o asset renderiza igual
sob as duas; o que ela barra e a paleta vanilla.)

O que mudou em relacao ao expbar do lote 2 (ver
grafica-18/integracao-lotes18/VERIFICACAO-LOTE1-L2-EXPBAR.md):
- Re-mapeamento 1 -> 2 (72 px, o mesmo da arte da placa L2): o slot 1
  da paleta L2 e claro (223,242,208) — o glifo do texto — e as bordas
  da barra ficariam claras sem o remap. O slot 2 (9,21,31) e
  visualmente identico ao antigo slot 1 (1,05:1). O expbar nao usa o
  indice 9, entao nao ha 9 -> 15.
- Tile 0 redesenhado (M3): o tile 0 do lote era 100 por cento
  transparente — com 0 de EXP (ou Pokemon no nivel maximo / com level
  cap, onde o motor forca o fill a 0) a barra sumia por completo. O
  tile 0 novo tem a moldura no desenho do proprio lote: linhas 0, 6 e
  7 com o indice da borda (2), 24 px. Os tiles 1-8 nao mudam de
  desenho: so o remap 1 -> 2.
- PLTE com a paleta L2 (16 entradas, como os PNGs vanilla).
- O `expbar_palette_16.jasc-pal` do lote NAO e instalado: nao ha
  destino para ele (a EXP nao tem paleta propria) e ele e copia exata
  da paleta do lote 1, ja superada pela L2.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import struct
import sys
from pathlib import Path

# (md5_novo, md5_base, base64). md5_base medido em scratch-etapa4/base.
ASSETS: dict[str, tuple[str, str, str]] = {
    "graphics/battle_interface/expbar.png": (
        "8a047ee4f8b3e0e192b290f2e99e90f1",  # novo (L2)
        "afa34753d728b3eb91771a84c60a61fb",  # base atual (scratch-etapa4/base)
        "iVBORw0KGgoAAAANSUhEUgAAAEgAAAAICAMAAABta0kZAAAAMFBMVEUAAADf8tAJFR8RIzAbNkMq"
        "W0k3hE5btGSX2oj/5gAlOEgZJzUel08ysekWZaTvy2h9wktmAAAAAXRSTlMAQObYZgAAAE1JREFU"
        "eJy10SESADEIQ1Gm0cn9j7ti8001xbxMCxjmUPMXgRe+6KGZqWt8xmg0Go1Go/cXBYPBYDAYzLtF"
        "alCDGtSgBjWoNWtX21r0Ac7ACVqX92ZHAAAAAElFTkSuQmCC",
    ),
}

# Arquivo cuja PLTE carrega a paleta da placa (TAG_HEALTHBOX_PAL).
PALETTE_SOURCE = "graphics/battle_interface/ball_status_bar.png"
# Slots usados pelo expbar_l2.png -> cor RGB esperada (paleta L2).
PALETTE_SLOTS: dict[int, tuple[int, int, int]] = {
    2: (9, 21, 31),
    3: (17, 35, 48),
    13: (50, 177, 233),
    14: (22, 101, 164),
}


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def decode_and_verify(rel_path: str, expected_md5: str, b64_data: str) -> bytes:
    raw = base64.b64decode(b64_data, validate=True)
    actual_md5 = md5_bytes(raw)
    if actual_md5 != expected_md5:
        raise RuntimeError(
            f"Corrupcao interna em {rel_path}: md5={actual_md5}, esperado={expected_md5}"
        )
    return raw


def read_plte(path: Path) -> list[tuple[int, int, int]] | None:
    """Le a PLTE de um PNG (primeiras 16 entradas, no minimo). Devolve
    None se o arquivo nao for um PNG com PLTE."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    off = 8
    while off + 8 <= len(data):
        ln, typ = struct.unpack_from(">I4s", data, off)
        if typ == b"PLTE":
            if ln < 48:
                return None
            raw = data[off + 8:off + 8 + ln]
            return [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, 48, 3)]
        if typ == b"IEND":
            return None
        off += 12 + ln
    return None


def check_palette_dep(root: Path) -> tuple[bool, str]:
    """A paleta da placa instalada tem os slots que o expbar usa?"""
    src = root / PALETTE_SOURCE
    if not src.exists():
        return False, (
            f"dependencia de paleta ausente: {PALETTE_SOURCE} nao existe. "
            f"Aplique primeiro apply_lote1_l2_healthbox_18.py."
        )
    plte = read_plte(src)
    if plte is None:
        return False, (
            f"dependencia de paleta ilegivel: {PALETTE_SOURCE} nao e um PNG "
            f"com PLTE de 16 cores. Abortando sem escrever nada."
        )
    for slot, expected in PALETTE_SLOTS.items():
        if plte[slot] != expected:
            return False, (
                f"dependencia de paleta nao satisfeita: {PALETTE_SOURCE} "
                f"tem slot {slot}={plte[slot]}, esperado {expected} (paleta L2). "
                f"Com outra paleta o fill da EXP sai errado (na vanilla, "
                f"verde+vermelho). Aplique primeiro "
                f"apply_lote1_l2_healthbox_18.py."
            )
    return True, (
        f"dependencia de paleta OK: {PALETTE_SOURCE} tem os slots "
        f"{sorted(PALETTE_SLOTS)} da paleta L2."
    )


def cmd_check(root: Path) -> int:
    problems: list[str] = []
    dep_ok, dep_msg = check_palette_dep(root)
    print(f"[{'OK' if dep_ok else 'FALTA'}] {dep_msg}")
    if not dep_ok:
        problems.append(dep_msg)
    missing: list[str] = []
    mismatched: list[str] = []
    for rel_path, (expected_md5, _, _) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            missing.append(rel_path)
        else:
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 != expected_md5:
                mismatched.append(f"{rel_path} (atual={actual_md5}, esperado={expected_md5})")
    if not missing and not mismatched and dep_ok:
        print(f"[CHECK OK] Todos os {len(ASSETS)} arquivos estao presentes e byte-identicos.")
        return 0
    for m in missing:
        print(f"[FALTANDO] {m}", file=sys.stderr)
    for mm in mismatched:
        print(f"[DIVERGENTE] {mm}", file=sys.stderr)
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    to_write: list[tuple[Path, str, bytes]] = []
    already_ok = 0

    # Pre-validacao de TODOS os destinos + dependencia, antes de escrever.
    dep_ok, dep_msg = check_palette_dep(root)
    if not dep_ok:
        print(f"[ERRO] {dep_msg}", file=sys.stderr)
        return 1
    print(f"[OK] {dep_msg}")

    for rel_path, (expected_md5, base_md5, b64_data) in ASSETS.items():
        raw = decode_and_verify(rel_path, expected_md5, b64_data)
        dest = root / rel_path
        if dest.exists():
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 == expected_md5:
                already_ok += 1
                continue
            if actual_md5 != base_md5:
                print(
                    f"[ERRO] Arquivo existente diverge do embutido E do conteudo "
                    f"esperado da base: {rel_path} "
                    f"(atual={actual_md5}, esperado={expected_md5}, "
                    f"base={base_md5}). Abortando sem escrever nada.",
                    file=sys.stderr,
                )
                return 1
        to_write.append((dest, expected_md5, raw))

    if dry_run:
        for dest, _, _ in to_write:
            print(f"[DRY-RUN] Escreveria {dest.relative_to(root)}")
        print(
            f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos, "
            f"{already_ok} ja identico(s)."
        )
        return 0

    for dest, expected_md5, raw in to_write:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        written_md5 = md5_bytes(dest.read_bytes())
        if written_md5 != expected_md5:
            print(
                f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
                f"md5={written_md5}, esperado={expected_md5}",
                file=sys.stderr,
            )
            return 1

    print(
        f"[OK] {len(to_write)} arquivo(s) escrito(s) e verificados, "
        f"{already_ok} ja identico(s) (no-op)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lote 1 / L2 (1.8): integra a barra de EXP a paleta nova da L2."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se o arquivo esta correto (inclui a dependencia de paleta).")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
