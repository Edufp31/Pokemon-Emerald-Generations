#!/usr/bin/env python3
"""
apply_lote1_l2_healthbox_18.py — Pokemon-Emerald-Generations (1.8, LOTE 1 / L2: placa HP)

O que este script faz:
- Embute em base64 os 3 arquivos verificados do redesenho L2 (decisao do
  Eduardo, 2026-12-09 11:55 BRT) e os instala em graphics/battle_interface/:
  healthbox_singles_opponent.png e healthbox_singles_player.png (arte do
  lote 1 re-indexada e reposicionada — L10) e ball_status_bar.png (pixels
  vanilla, paleta nova embutida — e a paleta que o build converte em
  ball_status_bar.gbapal, carregada como TAG_HEALTHBOX_PAL em
  src/battle_gfx_sfx_util.c:82 e como TAG_STATUS_SUMMARY_BAR_PAL em
  src/battle_interface.c:648).
- Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: verifica se os 3 arquivos ja estao no lugar e byte-identicos
    (exit 0) ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida TODOS os destinos antes de escrever
    qualquer coisa. Um destino existente so pode estar em dois estados
    conhecidos: byte-identico ao embutido (ja instalado, no-op) ou
    byte-identico ao conteudo atual da base (md5 "base" abaixo, medido em
    grafica-18/scratch-etapa4/base). Qualquer outro conteudo (ex.: arquivo
    corrompido ou de outra versao) e fail-high: o script aborta com exit 1
    sem escrever nada.
  - Cria diretorios faltantes e confere o MD5 de cada arquivo escrito.
- Idempotente: segunda execucao e no-op (0 escritos, exit 0).
- Nao altera src/, include/, workflows ou qualquer outro arquivo fora dos
  3 assets.

O que mudou em relacao ao lote 1 (ver
grafica-18/integracao-lotes18/VERIFICACAO-LOTE1-L2.md):
- Paleta refeita (opcao (b) do brief L2, sem mudar codigo): slot 1
  (glifo do texto) claro (223,242,208) sobre fill slot 2 (9,21,31) —
  contraste 15,59:1 (vanilla 10,02:1; lote 1,08:1; minimo 4,5:1). Slot 9
  dourado (255,230,0) como no vanilla, para a estrela shiny da 1.6.5
  continuar dourada; os filetes claros da arte foram para o slot 15.
- Arte re-indexada (1 -> 2, 9 -> 15) e reposicionada (L10): oponente
  -13 px em x; jogador -11 px em x e -12 px em y — geometria de volta
  a do vanilla; nome e "Lv" 100 por cento dentro da moldura (antes 82 por
  cento fora no jogador, 11 por cento fora no oponente).

O que este script NAO instala (pendente, ver VERIFICACAO-LOTE1-L2.md §6):
- healthbox_doubles_opponent/player.png e healthbox_safari.png: nao ha
  arte nova de duplas/Safari no lote 1; com a paleta nova elas viram
  placas escuras de moldura verde (o texto continua legivel, 15,59:1),
  mas a arte nao foi redesenhada para o tema.
- party_team_bar_128x8_l2.png (grafica-18/lote1-l2/): a barra do lote 4
  remapada para a paleta nova (1 -> 2, 9 -> 15). E insumo da integracao
  do lote 4, que troca os pixels de ball_status_bar.png — nao entra aqui
  porque este script instala ball_status_bar.png com os pixels vanilla
  (so a paleta muda).
- healthbox_opponent_left/right_64x32.png: sem destino no build (ver
  VERIFICACAO-LOTE1.md §4.3).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str, str]] = {
    "graphics/battle_interface/healthbox_singles_opponent.png": (
        "654a1bf39428fd9b25eaa16a3c6d1cf6",  # novo (L2)
        "42af724ee87b22ad316c6de1438ce0b9",  # base atual (scratch-etapa4/base)
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAMFBMVEUAAADf8tAJFR8RIzAbNkMqW0k3hE5btGSX2oj/5gAlOEgZ"
        "JzUel08ysekWZaTvy2h9wktmAAAA20lEQVR4nO2X0Q7CIAxFyZC64IP//7fSBdEstBcKiUY5z3BoGNwy576E3UyeT3Q3kudvZvL8"
        "CFAFvH70FwUfvUiuXxnBAMF100YswURBqNMuEA/SEkwTAJJAuKlZcF6xJ5GqglszUwRpK0YENUOfwO0hnL5NpyDVwPdqQMCNhZKE"
        "nqBj8cak1vbnDG+SfteIoEHIiQI0IAE06FnGSQYMWAAMSABLWALnhLZfgIJyYKwVLMEEwetJbhRw7kTp+dGSCNyefl0QQKQdAvv6"
        "DQIU60eT1/4bwfzx1vZxHiRvNta09OmnAAAAAElFTkSuQmCC",
    ),
    "graphics/battle_interface/healthbox_singles_player.png": (
        "f279c3291ff8f1e16221317e39692a74",  # novo (L2)
        "42cbd1b9ee47a0099aaadb430e38747d",  # base atual (scratch-etapa4/base)
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAACACAMAAACMX59YAAAAMFBMVEUAAADf8tAJFR8RIzAbNkMqW0k3hE5btGSX2oj/5gAlOEgZ"
        "JzUel08ysekWZaTvy2h9wktmAAABG0lEQVR4nO2YyxKDIAxFGRHK0IX//7dFy2iL5AHSqYt71uQYNbxizE0I3eR475dOcvzUTY6P"
        "AqxgfX60M4ONliTnz4xYEQSPiRsBwUCBq6MXkIUEwTCBQBIQMzUL+qkLYsuSVhU81UDwO4EeqpDUlUAKWl4hTYkrgs1wSWCCc0V4"
        "2utaBCmHiwITCoH3jQJTCEJoqAMAAAAAfKFuEVCIpyjveQNxj/iENygEvOF8witZeIMssHwOCoGFQBAQbYEdUbBXS28GEAwQHC27"
        "TgETpxOsq1ak+huaJWW9tkDwb8G7z8Q1hedZrIMzUV9I9QvtWIH8EXnB5By3tRGC4wc4x2+ugiCFC9s7IfAbKXkvHTCItoD+iAMA"
        "AADcihfXxFGTg6IYTwAAAABJRU5ErkJggg==",
    ),
    "graphics/battle_interface/ball_status_bar.png": (
        "fb72f84226ef2522a20ecdd77e4ec2be",  # novo (L2)
        "72bfc61e579c6c4cc53019041cad9dbd",  # base atual (scratch-etapa4/base)
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAAAICAMAAAAGAwdMAAAAMFBMVEUAAADf8tAJFR8RIzAbNkMqW0k3hE5btGSX2oj/5gAlOEgZ"
        "JzUel08ysekWZaTvy2h9wktmAAAAOElEQVR4nGNgAAM2doaBBGzs7APpAJD1pAMOGIQCNhiEAlYYhAIqW49wAQeaC9jQXEDQAaNg"
        "xAMAj6YFmbM6nKkAAAAASUVORK5CYII=",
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
    for rel_path, (expected_md5, _, _) in ASSETS.items():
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
    to_write: list[tuple[Path, str, bytes]] = []
    already_ok = 0

    # Pre-validacao de TODOS os destinos antes de escrever qualquer coisa.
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
        description="Lote 1 / L2 (1.8): integra as placas HP redesenhadas (paleta + geometria)."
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
