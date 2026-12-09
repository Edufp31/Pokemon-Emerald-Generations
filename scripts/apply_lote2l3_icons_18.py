#!/usr/bin/env python3
"""
apply_lote2l3_icons_18.py — Pokemon-Emerald-Generations (1.8, LOTE 2 / L3: icones mystery + contest)

O que este script faz:
- Embute em base64 os 6 icones redesenhados do L3 (Etapa 5,
  VERIFICACAO-LOTE2-L3.md): `mystery.png` (ovo do Resumo) e os 5 icones de
  contest (`contest_cool/beauty/cute/smart/tough.png`), instalados em
  graphics/types/<nome>.png por cima dos vanilla. Efeito colateral L11 da
  decisao L3 (manter Mystery como 19o slot): as 3 paletas novas do lote 2
  (ja instaladas por apply_lote2_battle_types_exp_18.py) recoloriam esses 6
  icones, que compartilham os bancos OBJ 13/14/15 com os icones de tipo.
  O redesenho e so remapeamento de indices — nenhum pixel mudou de posicao
  e nenhuma paleta foi alterada.
- Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: verifica se os 6 arquivos ja estao no lugar e byte-identicos
    (exit 0) ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida TODOS os destinos antes de escrever e so
    escreve depois que todos passam. Um destino pode estar em um de tres
    estados: ausente (escreve), byte-identico ao embutido (no-op) ou
    byte-identico ao VANILLA do pin (sobrescreve — os 6 destinos ja existem
    na base como arquivos vanilla; a integracao e justamente troca-los).
    Qualquer outro conteudo (arquivo corrompido, editado a mao ou de outra
    versao) e fail-high: aborta sem escrever nada. Confere o MD5 de cada
    arquivo escrito.
- Idempotente: segunda execucao e no-op (exit 0).
- Nao altera src/, include/, workflows, graphics_file_rules.mk ou qualquer
  outro arquivo fora dos 6 assets. Nao toca nas paletas move_types_*.pal
  nem nos 17 icones de tipo (esses sao do script aprovado do lote 2, que
  NAO foi modificado).

Base: Modern Emerald pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69.
Trabalho local, nada subido no GitHub, nenhuma CI rodada.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str]] = {
    "graphics/types/mystery.png": (
        "9b940bf4e68384cfe801ae24fb0e5158",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3n" +
        "uM/nuM/nuM/nuM/nuM8vp2KEAAAAZklEQVR4nGWPQQqAQAhFpV23iKATtPAeiQydQ8RrtGnRbbMWqdNbfPDxQQXoGa/CAScXduCO" +
        "VxDyqh6fQBFDFA1BoogUwsgULQlGJfMIodyeSA32ftrCxk09QuTDljpvMMyF6ff9DW0zS/lHgqYcAAAAAElFTkSuQmCC"
    ),
    "graphics/types/contest_cool.png": (
        "4321f6c483bec6c2810e43b3dce7ee5d",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw" +
        "V0b279r279r279r279qr5gDjAAAAYklEQVR4nIXPIQ6AMAyF4RoM19m7QWvqMAjO1SKKwsIpgWQEOgS/aLIvadIRtfV7aqUtUgtF" +
        "0wWGKGowvQHMgnM84KyAvSDsD6xZYUgRBhdUcAlRFxepkA+b8numbkwNn98fby1tUy/M3IwAAAAASUVORK5CYII="
    ),
    "graphics/types/contest_beauty.png": (
        "f4e674b841e093c98d0574f2ee34b0bf",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK" +
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAbklEQVR4nGWP0QnDMAxE9VXIPIKbJyC4G0Bg0y3yF7ptFTdQ7DzbAh9+QjZb2T4Th5194m19" +
        "wbojayMFB1ABIsgqQvAXZGiU6xFuRe7/4FI0lFRwUVJDiWqfdN4B2VhHVKvVn4Npvjd7cWJ//P4LxMVaTJ5nGwIAAAAASUVORK5C" +
        "YII="
    ),
    "graphics/types/contest_cute.png": (
        "786ab02158d6c96c0e2fcac09d83a6d9",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK" +
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAZElEQVR4nGWPMQrAQAgErVLmM8K+JyAs/uPguCpvTJkqb8gdBEEznYPLqkhlfxKX3CNxyigs" +
        "0dAcClX/BMwcRjBEn2IuRQSjLaEoAgzRSsRA5YxES+egd2e05MM8z102Jo7f9y9tNW1gg3RQVQAAAABJRU5ErkJggg=="
    ),
    "graphics/types/contest_smart.png": (
        "cfab325b17848e66264a73051adc3dfb",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3n" +
        "uM/nuM/nuM/nuM/nuM8vp2KEAAAAbUlEQVR4nGWPQQqAQAhFpVXHiKATSHiPhsHuIeK2TdCxc6bZaG+hzNMPDkBmfgIX3DVwQk24" +
        "KFSUvKAidUEiSF6MxD5RixEV8TXtQloEUVCHYPFhjwyxt+0YSYKN1YxNvXeRDtvi+4BpDSy/379VCUtXxYoHZQAAAABJRU5ErkJg" +
        "gg=="
    ),
    "graphics/types/contest_tough.png": (
        "570295ce82f49cc2dee9e52e603ca77c",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw" +
        "V0b279r279r279r279qr5gDjAAAAZUlEQVR4nGWPMQqAUAiGnepAegOdPEVTQ1Nb0HV8FHjKXkaE9g0/+ImiAJVhTkyweOIAL3SB" +
        "ZGT6RAgWYlaKCHF3b+FWBDJmwX02Cft2MAkK0yuaNnHp0VRClMP2XJ8wbon19/0FucVr+Fpw1iIAAAAASUVORK5CYII="
    ),
}


# MD5 dos 6 arquivos VANILLA do pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69
# (medidos em grafica-18/scratch-etapa4/base/graphics/types/). Um destino que
# ainda tem o conteudo vanilla e uma sobrescrita esperada; um destino com
# qualquer outro conteudo (nem vanilla, nem embutido) e conflito e aborta.
VANILLA_MD5: dict[str, str] = {
    "graphics/types/mystery.png": "22c6cbcbdea140b6a25f487f0d6ca0df",
    "graphics/types/contest_cool.png": "8cdef52832aacd48ce42cd54034269fe",
    "graphics/types/contest_beauty.png": "ec9c8918ed4e1aef5b64fcabad403468",
    "graphics/types/contest_cute.png": "01261deca64e5073dd2f6ac8b76141bc",
    "graphics/types/contest_smart.png": "c34835b25f4b0e53cd0749aab77c466e",
    "graphics/types/contest_tough.png": "c5e318fb2e3c9538ae78780941c332a2",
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


def cmd_check(root: Path) -> int:
    missing: list[str] = []
    mismatched: list[str] = []
    for rel_path, (expected_md5, _) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            missing.append(rel_path)
        else:
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 != expected_md5:
                mismatched.append(f"{rel_path} (atual={actual_md5}, esperado={expected_md5})")
    if not missing and not mismatched:
        print(f"[CHECK OK] Todos os {len(ASSETS)} arquivos estao presentes e byte-identicos.")
        return 0
    for m in missing:
        print(f"[FALTANDO] {m}", file=sys.stderr)
    for mm in mismatched:
        print(f"[DIVERGENTE] {mm}", file=sys.stderr)
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    to_write: list[tuple[Path, str, bytes, str]] = []
    already_ok = 0

    for rel_path, (expected_md5, b64_data) in ASSETS.items():
        raw = decode_and_verify(rel_path, expected_md5, b64_data)
        dest = root / rel_path
        if dest.exists():
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 == expected_md5:
                already_ok += 1
                continue
            if actual_md5 == VANILLA_MD5.get(rel_path):
                to_write.append((dest, expected_md5, raw, "vanilla"))
                continue
            print(
                f"[ERRO] Arquivo existente diverge do embutido e nao e o vanilla: "
                f"{rel_path} (atual={actual_md5}, esperado={expected_md5}, "
                f"vanilla={VANILLA_MD5.get(rel_path)}). Abortando.",
                file=sys.stderr,
            )
            return 1
        to_write.append((dest, expected_md5, raw, "novo"))

    if dry_run:
        for dest, _, _, kind in to_write:
            tag = "sobrescreve vanilla" if kind == "vanilla" else "novo"
            print(f"[DRY-RUN] Escreveria {dest.relative_to(root)} ({tag})")
        print(
            f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos, "
            f"{already_ok} ja identico(s)."
        )
        return 0

    for dest, expected_md5, raw, _kind in to_write:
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
        description="Lote 2 / L3 (1.8): integra os 6 icones redesenhados mystery + contest."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se os 6 arquivos estao corretos.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
