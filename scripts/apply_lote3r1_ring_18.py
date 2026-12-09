#!/usr/bin/env python3
"""
apply_lote3r1_ring_18.py - R1 (redesign do anel B_WIN_MSG) da 1.8: integracao.

O QUE ESTE SCRIPT FAZ (somente assets):
- Instala o textbox.png novo (anel da arte do lote 3 fatiado nos slots
  33-53, demais tiles intactos) e o textbox_map.bin novo (anel nas linhas
  14-19, cols 0-29; interior tile 10 e demais janelas intactos), em
  graphics/battle_interface/.
- Pre-valida que as paletas novas do lote 3 ja estao instaladas
  (textbox_0.pal / textbox_1.pal, md5 do VERIFICACAO-LOTE3 §1.2): o anel
  usa os indices do banco 0 novo. Sem elas, aborta sem escrever nada
  (se ainda vanilla, diz para rodar apply_lote3_battle_msgbox_18.py antes).

O QUE ESTE SCRIPT NAO FAZ (deliberado; ver VERIFICACAO-R1.md):
- NAO instala paletas (o script do lote 3 e o dono delas).
- NAO toca em b_win_msg_tiles.png (59 tiles, staging do lote 3): com o
  redesign, ele fica sem referencia — o campo texturizado interno se perde
  por desenho (o sistema de janelas preenche a janela com o indice 15
  solido) e o anel vive nos slots 33-53 do textbox.png. A remocao dele e
  decisao de limpeza futura; este script nao apaga arquivos.
- NAO muda src/, include/, *.mk, nem adiciona loader/INCBIN: o loader do
  §5.1 do VERIFICACAO-LOTE3 NAO e necessario (justificativa abaixo).
- NAO toca nos tiles vanilla 3-17 nem nas linhas 34-39/54-59 do mapa:
  prompt/menu/golpes renderizam pixel a pixel iguais ao vanilla
  (com as paletas novas do lote 3).

POR QUE NAO PRECISA DE LOADER (desenho revisado do §5.1):
- O anel usa SO os tiles 33-53 (< 0x90). Esses tiles fazem parte de
  gBattleTextboxTiles (o .4bpp inteiro do textbox.png: 256 tiles), que
  LoadBattleTextboxAndBackground (src/battle_bg.c:970) e
  LoadChosenBattleElement caso 0 (src/battle_bg.c:1345) JA carregam em
  BG_CHAR_ADDR(0). Nenhum INCBIN novo, nenhuma carga nova.
- Os tiles da janela (0x0090-0x00F7, 104 tiles) sao escritos pelo proprio
  sistema de janelas (FillWindowPixelBuffer + CopyWindowToVram); o mapa do
  anel esta fora do retangulo da janela e nunca e reescrito (provado por
  re-render + simulacao da primeira mensagem em VERIFICACAO-R1.md §3).
- Nenhum outro uso de BG_CHAR_ADDR(0) colide: o menor baseBlock de janela
  no BG 0 e 0x0090 (B_WIN_MSG); os baseBlocks 0x0020-0x0080 sao janelas VS
  nos BG 1/2, nao no BG 0. O mapa novo referencia no maximo o tile 53.
- Correcao ao VERIFICACAO-LOTE3 §2.2: a area da janela em VRAM e
  0x0090-0x00F7 (104 tiles: 0x90+104-1=0xF7), nao 0x00F3 como la escrito
  (0x90-0xF3 sao so 100 tiles). Conclusoes inalteradas.

Suporta:
  - --dry-run: mostra o que seria escrito sem alterar o disco.
  - --check: verifica se os 2 assets estao no lugar e byte-identicos E se
    as 2 paletas novas do lote 3 estao instaladas (exit 0) ou lista o que
    falta/difere (exit 1).
  - Aplicacao padrao: pre-valida tudo (paletas + destinos) ANTES de
    escrever qualquer coisa (fail-high), escreve apenas os arquivos
    ausentes e as substituicoes vanilla -> novo, e confere o MD5 de cada
    arquivo escrito.
- Idempotente: segunda execucao e no-op (exit 0).
- Nao altera src/, include/, *.mk, as paletas, b_win_msg_tiles.png ou
  qualquer outro arquivo fora dos 2 assets.

Fontes (conferir SHAs em grafica-18/lote3-r1/BUILD-LOG.md e VERIFICACAO-R1.md):
  textbox.png novo      08aa426393ae323d2039d699751a2856 (md5)
  textbox_map.bin novo  d778ab4c14174d9a7494f0949f1756a2 (md5)
  textbox.png vanilla   e306a8b16e0004753df97266e7c220e3 (md5)
  textbox_map.bin vanilla 8d1d29493e53c471efefdeffb70e0c79 (md5)
  textbox_0.pal (novo, lote 3) 93db1e7955d5e7fb00f3f1aa3ee3d062
  textbox_1.pal (novo, lote 3) 970c0bb391ee19d38e6b7305f8d4c1da
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str, str | None]] = {
    # (md5 do conteudo novo, base64, md5 do conteudo ANTES esperado ou None)
    # textbox.png novo (609 bytes, 128x128, PLTE = banco 0 novo): anel do
    # lote 3 nos slots 33-53; demais 235 tiles byte-identicos ao vanilla.
    # Substitui o vanilla (md5 e306a8b1..., medido na base pin ff218fcf);
    # qualquer outro conteudo previo aborta.
    "graphics/battle_interface/textbox.png": (
        "08aa426393ae323d2039d699751a2856",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACABAMAAAAxEHz4AAAAMFBMVEUFChDu9vQMFh4cKzYtQ05MbHczTFjK5+Bou60ueIUdOUdciZfnxnfTW1uXvrwJFh9HSmT9AAAB7ElEQVR4nO2TQUrDQBRAp+ABOtBNtyJeIKnrlgYEtyUHcFNxGRCDN4jusrHGohs3GhXXteABBA+gOO5FvIAbnT/Jb37SBNN2+x9MM8nMvJn//1QIjdS0o8iLSrhQ6u2XcK/U66VS7/gulhGMlVIP84JRbUH0nX0kAl9G0ZPK8VUh0DGo59hgBO1QC0aepANxfKdfPssFZKNEEOkj+FLSoyVzPyoEGakghCgkTY7mR79OagoiI6DlAV50DP8KcKIgrG3tuYbD3S7tk5KbDaXvewKPKlpOSq8g2E/6p9UCk6zGjpWy0cwLhiNfczSkgjATYLnWroYp+WNrwex7JpAokAIvDJ2YE2zid9md3ZkQBZ4UmE16VCpo9NLJstWc3RmZ3BtoRJAlK5d5klx6Z2B3gAiqS0chFUgEMG99BYwAYocCwjMIsl+rBkYw1cD/b1ogroFwUyBNbgHHsWxMYd9yShF0seP4Bziw7c8LyzACiAWfeTrZzAHMGXRcK3lLRqxEALHA9GJ8cPAggBH9q4OpTCJ0oCTFwVplxI4dx33aiheoEtzNPtMLocXHptUWYLz2uV4MLb4xrbYAy2YWj1EwqS/AKtnXGP/JYjnAgtq3KHhcMonLVmHlMjIMwzAMwzAMwzAMwzAMwzAMwyzIH2fu5hoWrGrrAAAAAElFTkSuQmCC",
        "e306a8b16e0004753df97266e7c220e3",
    ),
    # textbox_map.bin novo (4096 bytes): 68 entradas alteradas (linhas
    # 14-19, cols 0-29); resto byte-identico ao vanilla, incluindo as
    # linhas 34-39 (prompt/menu) e 54-59 (golpes) e o interior (tile 10).
    # Substitui o vanilla (md5 8d1d2949..., medido na base pin ff218fcf);
    # qualquer outro conteudo previo aborta.
    "graphics/battle_interface/textbox_map.bin": (
        "d778ab4c14174d9a7494f0949f1756a2",
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAjACQAIQAhACEAIQAhACEAIQAhACEAIQAhACEAIQAhACEAIQAhACEAIQAhACEAIQAhACEAIQAhACUAJgAeAB4AMgAJAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgALADQAHgAeADMACQAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACwA1AB4AHgAyAAkACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAsANAAeAB4AMwAJAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgALADUAHgAeACcAKAAiACsAIgAiACIALAAiACIALQAuACIAIgAvACIAIgAiADAAIgAiADEAIgAiACIAIgAiACIAKQAqAB4AHgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMABAAFAAUABQAFAAUABQAFAAUABQAFAAUABQAFABIQExATEBMQExATEBMQExATEBMQExATEBMQExAUEB4AHgAIAAkACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAVEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFxAeAB4ACAAJAAoACgAKAAoACgAKAAoACgAKAAoACgAKAAoAFRAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBcQHgAeAAgACQAKAAoACgAKAAoACgAKAAoACgAKAAoACgAKABUQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAXEB4AHgAIAAkACgAKAAoACgAKAAoACgAKAAoACgAKAAoACgAVEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFxAeAB4ADQAOAA8ADwAPAA8ADwAPAA8ADwAPAA8ADwAPAA8AGBAZEBkQGRAZEBkQGRAZEBkQGRAZEBkQGRAZEBoQHgAeAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEhATEBMQExATEBMQExATEBMQExATEBMQExATEBMQExATEBMQExAUEBIQExATEBMQExATEBMQExATEBQQHgAeABUQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFxAVEBYQFhAWEBYQFhAWEBYQFhAXEB4AHgAVEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBcQFRAWEBYQFhAWEBYQFhAWEBYQFxAeAB4AFRAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAXEBUQFhAWEBYQFhAWEBYQFhAWEBcQHgAeABUQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFhAWEBYQFxAVEBYQFhAWEBYQFhAWEBYQFhAXEB4AHgAYEBkQGRAZEBkQGRAZEBkQGRAZEBkQGRAZEBkQGRAZEBkQGRAZEBoQGBAZEBkQGRAZEBkQGRAZEBkQGhAeAB4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==",
        "8d1d29493e53c471efefdeffb70e0c79",
    ),
}

# Paletas novas do lote 3 (donas: apply_lote3_battle_msgbox_18.py).
# Este script NAO as instala; exige que ja estejam no lugar.
PALETTES: dict[str, tuple[str, str]] = {
    # (md5 novo exigido, md5 vanilla — para a mensagem de erro)
    "graphics/battle_interface/textbox_0.pal": (
        "93db1e7955d5e7fb00f3f1aa3ee3d062",
        "41de0d448be4bbeca61050470c31f795",
    ),
    "graphics/battle_interface/textbox_1.pal": (
        "970c0bb391ee19d38e6b7305f8d4c1da",
        "b70ac0b40aa785fb7ec6e90a185d7fe6",
    ),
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


def check_palettes(root: Path) -> list[str]:
    """Retorna a lista de problemas nas paletas (vazia = OK)."""
    problems: list[str] = []
    for rel_path, (new_md5, vanilla_md5) in PALETTES.items():
        dest = root / rel_path
        if not dest.exists():
            problems.append(f"{rel_path} (ausente)")
            continue
        actual = md5_bytes(dest.read_bytes())
        if actual == new_md5:
            continue
        if actual == vanilla_md5:
            problems.append(
                f"{rel_path} (ainda vanilla — rode apply_lote3_battle_msgbox_18.py antes)"
            )
        else:
            problems.append(f"{rel_path} (atual={actual}, esperado novo={new_md5})")
    return problems


def cmd_check(root: Path) -> int:
    missing: list[str] = []
    mismatched: list[str] = []
    for rel_path, (expected_md5, _, before_md5) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            missing.append(rel_path)
        else:
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 != expected_md5:
                if before_md5 is not None and actual_md5 == before_md5:
                    mismatched.append(f"{rel_path} (ainda vanilla, nao aplicado)")
                else:
                    mismatched.append(f"{rel_path} (atual={actual_md5}, esperado={expected_md5})")
    pal_problems = check_palettes(root)
    if not missing and not mismatched and not pal_problems:
        print("[CHECK OK] Assets R1 presentes e byte-identicos; paletas novas do lote 3 instaladas.")
        return 0
    for m in missing:
        print(f"[FALTANDO] {m}", file=sys.stderr)
    for mm in mismatched:
        print(f"[DIVERGENTE] {mm}", file=sys.stderr)
    for pp in pal_problems:
        print(f"[PALETA] {pp}", file=sys.stderr)
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    # Pre-validacao das paletas ANTES de qualquer escrita (dependencia).
    pal_problems = check_palettes(root)
    if pal_problems:
        for pp in pal_problems:
            print(f"[ERRO] Paleta do lote 3 nao instalada: {pp}", file=sys.stderr)
        print("[ERRO] Abortando sem escrever nada.", file=sys.stderr)
        return 1

    to_write: list[tuple[Path, str, bytes]] = []
    already_ok = 0

    # Pre-validacao total dos assets ANTES de escrever qualquer coisa
    # (fail-high): decodifica e confere o md5 embutido de cada asset, e
    # aborta sem tocar na arvore se algum destino existente tiver conteudo
    # inesperado (nem o novo, nem o "antes" conhecido do vanilla).
    for rel_path, (expected_md5, b64_data, before_md5) in ASSETS.items():
        raw = decode_and_verify(rel_path, expected_md5, b64_data)
        dest = root / rel_path
        if dest.exists():
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 == expected_md5:
                already_ok += 1
                continue
            if before_md5 is not None and actual_md5 == before_md5:
                to_write.append((dest, expected_md5, raw))
                continue
            print(
                f"[ERRO] Arquivo existente com conteudo inesperado: {rel_path} "
                f"(atual={actual_md5}, esperado novo={expected_md5}"
                + (f" ou vanilla={before_md5}" if before_md5 else "")
                + "). Abortando.",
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
        description="R1 (1.8): instala o anel redesenhado do B_WIN_MSG (textbox.png + textbox_map.bin)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica os 2 assets e as paletas do lote 3.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
