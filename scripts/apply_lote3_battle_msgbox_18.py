#!/usr/bin/env python3
"""
apply_lote3_battle_msgbox_18.py - LOTE 3 (B_WIN_MSG) da 1.8: integracao parcial.

O QUE ESTE SCRIPT FAZ (parte de assets, somente):
- Instala o tileset combinado de 59 tiles como um novo arquivo de build
  (graphics/battle_interface/b_win_msg_tiles.png). O arquivo ainda nao e
  referenciado por nenhum .c: ele fica em staging ate o loader existir
  (ver "O QUE ESTE SCRIPT NAO FAZ").
- Substitui as duas paletas da textbox de batalha pelos 2 bancos novos:
  graphics/battle_interface/textbox_0.pal (banco 0) e
  graphics/battle_interface/textbox_1.pal (banco 1), derivados de
  grafica-18/lote3/B_WIN_MSG_2x16.jasc-pal (SHA-256
  a4c7b9570933c9cbe279f76e93e4d0149e845c0a620c18538d870a116c826b5e).
  O Makefile ja constroi textbox.gbapal como cat dos dois .gbapal
  (graphics_file_rules.mk:313-315), entao nenhum .mk muda.

O QUE ESTE SCRIPT NAO FAZ (deliberado; ver VERIFICACAO-LOTE3.md):
- NAO toca em graphics/battle_interface/textbox_map.bin (o contrato do
  SPLIT-B_WIN_MSG.md §5 - "escrever o tilemap 26x4 na posicao da janela" -
  nao e implementavel como escrito: o sistema de janelas sobrescreve o
  retangulo da janela (mapa + tiles VRAM 0x0090-0x00F3) a cada texto
  impresso, e as 2 linhas de texto precisam dos 32 px de altura que a
  arte reserva para a moldura).
- NAO adiciona INCBIN em src/graphics.c nem carga em
  LoadBattleTextboxAndBackground (src/battle_bg.c:968) / LoadChosenBattleElement
  (src/battle_bg.c:1345): sem o redesign da moldura, o loader carregaria
  arte que o primeiro texto apagaria.
- NAO muda os templates de B_WIN_MSG nem sTextOnWindowsInfo_*.
  O desenho do loader pendente e o redesign necessario (moldura como anel
  EXTERNO a janela, estilo vanilla) estao em VERIFICACAO-LOTE3.md, §§ 5–6.

Efeito colateral ACEITO desta etapa (medido; reversivel restaurando os
dois .pal vanilla): trocar gBattleTextboxPalette muda o tom de tudo que
usa paletteNum 0/1 no BG0 da batalha (texto da mensagem e do prompt,
molduras pre-desenhadas do prompt/menu/golpes). O texto da placa
(healthbox) NAO e afetado: ele e renderizado numa janela scratch e
copiado para sprites cuja paleta e ball_status_bar.gbapal. Valores
medidos em VERIFICACAO-LOTE3.md, SS 4.

Suporta:
  - --dry-run: mostra o que seria escrito sem alterar o disco.
  - --check: verifica se os 3 arquivos ja estao no lugar e byte-identicos
    (exit 0) ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida todos os destinos (falha alto se algum
    arquivo existente tiver conteudo inesperado — nem o novo embutido,
    nem o vanilla conhecido registrado em ASSETS), escreve apenas os
    arquivos ausentes e as substituicoes vanilla -> novo, e confere o
    MD5 de cada arquivo escrito.
- Idempotente: segunda execucao e no-op (exit 0).
- Nao altera src/, include/, *.mk, textbox_map.bin ou qualquer outro
  arquivo fora dos 3 assets.

Fontes (conferir SHAs em grafica-18/lote3/VERIFICACAO.md e SPLIT):
  B_WIN_MSG_frame_208x32.png  a70f8cb8697def63298e6133ae98747b4213a1f410b5f367e38584c69fa03aca
  B_WIN_MSG_inner_208x32.png  6cb49ec9f837fab0be19ab924a5d6c035defa7bdcf1e85f837508c9691fae49e
  B_WIN_MSG_tilemap_26x4.bin  9f4646a279da5719c4d1431e480e25397cdeb1400c3371f7b92c0a9a4adbafa6
  B_WIN_MSG_2x16.jasc-pal     a4c7b9570933c9cbe279f76e93e4d0149e845c0a620c18538d870a116c826b5e
Tileset combinado (59 tiles, branco no indice 6): ordem de dedup do
SPLIT SS3, reproduzida por build_lote3_assets.py; re-render 0 px vs o
PNG original e .4bpp do gbagfx com 59 tiles em ordem (ver § 3 do
relatorio).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str, str | None]] = {
    # (md5 do conteudo novo, base64, md5 do conteudo ANTES esperado ou None)
    # Tileset combinado (59 tiles, 472x8 px, PLTE = banco 0). Arquivo NOVO:
    # se ja existir com outro conteudo, aborta (fail-high).
    "graphics/battle_interface/b_win_msg_tiles.png": (
        "e5e30790b571d208043ddd31ec8e21ad",
        "iVBORw0KGgoAAAANSUhEUgAAAdgAAAAIBAMAAACovvMxAAAAMFBMVEUFChDu9vQMFh4cKzYtQ05MbHczTFjK5+Bou60ueIUdOUdciZfnxnfTW1uXvrwJFh9HSmT9AAABMElEQVR4nK2V0W3DIBCGmaUrgN0BIOp7iRco3SCReMkAbieokgVSZ4K0A3StcrbBmP7FWPInJRxwx91vsGEPANF1kjmo9T/kl+PRnmzPT/8fOrERphIf0DkoxB6ODuz+DjFaq23tyGCJDy/2TZJNLd+MKukb5KSLlqqLIwylZd8AcfZiPyXZ1HYrCdnrXA2p8LGwBWBUnEjjONYAZmIvJPYuleIic2hmSO68IZrn1WMZA2ZN1JRER2KVsse40CerlLh6se/hnUUPJUem6riK7L4jKVHtZtl7wCdhKEDcvNivINYtE0nRVcO90UubjH40KSi3YYmEAvUw0oC5NC1D7xv6GtPhbNuS9M5L/HeMx6IWxRN6Mt0TKLkBnr3xgufxzm5w9SxeDcQrviIQa/MjfgHPzumKhUScYQAAAABJRU5ErkJggg==",
        None,
    ),
    # Banco 0 da paleta nova (16 cores, JASC-PAL, CRLF como o vanilla).
    # Substitui o vanilla (md5 41de0d448be4bbeca61050470c31f795, medido na
    # base pin ff218fcf); qualquer outro conteudo previo aborta.
    "graphics/battle_interface/textbox_0.pal": (
        "93db1e7955d5e7fb00f3f1aa3ee3d062",
        "SkFTQy1QQUwNCjAxMDANCjE2DQo1IDEwIDE2DQoyMzggMjQ2IDI0NA0KMTIgMjIgMzANCjI4IDQzIDU0DQo0NSA2NyA3OA0KNzYgMTA4IDExOQ0KNTEgNzYgODgNCjIwMiAyMzEgMjI0DQoxMDQgMTg3IDE3Mw0KNDYgMTIwIDEzMw0KMjkgNTcgNzENCjkyIDEzNyAxNTENCjIzMSAxOTggMTE5DQoyMTEgOTEgOTENCjE1MSAxOTAgMTg4DQo5IDIyIDMxDQo=",
        "41de0d448be4bbeca61050470c31f795",
    ),
    # Banco 1 da paleta nova (16 cores, JASC-PAL, CRLF como o vanilla).
    # Substitui o vanilla (md5 b70ac0b40aa785fb7ec6e90a185d7fe6, medido na
    # base pin ff218fcf); qualquer outro conteudo previo aborta.
    "graphics/battle_interface/textbox_1.pal": (
        "970c0bb391ee19d38e6b7305f8d4c1da",
        "SkFTQy1QQUwNCjAxMDANCjE2DQo5IDIyIDMxDQoyMzggMjQ2IDI0NA0KMTMgMjggMzkNCjE2IDM2IDQ4DQoxOSA0NCA1Ng0KMjMgNTQgNjYNCjUxIDc2IDg4DQozMSA3MCA3OQ0KMzkgODcgOTQNCjUxIDEwMyAxMDUNCjY3IDEyNiAxMjENCjg5IDE1MCAxMzkNCjEzMCAxNzcgMTYwDQoxNzEgMjA4IDE5MA0KMjEwIDIzMiAyMTcNCjkgMjIgMzENCg==",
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
    if not missing and not mismatched:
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

    # Pre-validacao total ANTES de escrever qualquer coisa (fail-high):
    # decodifica e confere o md5 embutido de cada asset, e aborta sem
    # tocar na arvore se algum destino existente tiver conteudo inesperado
    # (nem o novo, nem o "antes" conhecido do vanilla).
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
        description="LOTE 3 (1.8): instala os assets da caixa de dialogo B_WIN_MSG (tileset + 2 paletas)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se os 3 arquivos estao corretos.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
