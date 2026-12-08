#!/usr/bin/env python3
"""
Aplica a Fatia 1 do visual de batalha estilo Black/White (caixas de HP)
em battle_bg.c, sem alterar logica de batalha, danos, efeitos ou fundos.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SLICE_START = "// [GEN_BW_BATTLE_HPBOX_SLICE_1]"
SLICE_END = "// [/GEN_BW_BATTLE_HPBOX_SLICE_1]"

SLICE_1_BLOCK = """// [GEN_BW_BATTLE_HPBOX_SLICE_1] Visual estilo Black/White - Caixas de HP (Fatia 1)
#define BW_HPBOX_PAL_SLOT_OPPONENT   3
#define BW_HPBOX_PAL_SLOT_PLAYER     4

// Paleta RGB555 inspirada no estilo Black/White para acabamento das caixas de HP
static const u16 sBwHpBoxStylePalette[16] =
{
    RGB(0, 0, 0),      RGB(6, 7, 10),     RGB(11, 13, 18),   RGB(18, 21, 27),
    RGB(29, 30, 24),   RGB(24, 27, 29),   RGB(15, 26, 17),   RGB(10, 21, 13),
    RGB(28, 22, 9),    RGB(25, 16, 8),    RGB(26, 9, 12),    RGB(19, 6, 9),
    RGB(14, 10, 22),   RGB(20, 14, 30),   RGB(29, 29, 29),   RGB(31, 31, 31)
};

static void BW_ApplyHpBoxVisualStyle(void)
{
    // Aplica paleta de acabamento das caixas de HP sem tocar em BG0/BG2/BG3
    LoadPalette(sBwHpBoxStylePalette, BG_PLTT_ID(BW_HPBOX_PAL_SLOT_OPPONENT), sizeof(sBwHpBoxStylePalette));
    LoadPalette(sBwHpBoxStylePalette, BG_PLTT_ID(BW_HPBOX_PAL_SLOT_PLAYER), sizeof(sBwHpBoxStylePalette));
}
// [/GEN_BW_BATTLE_HPBOX_SLICE_1]
"""
def apply_bw_hpbox_slice_1(content: str, force: bool = False) -> tuple[str, list[str]]:
    changes: list[str] = []

    if SLICE_START in content and SLICE_END in content:
        if not force:
            changes.append("Bloco [GEN_BW_BATTLE_HPBOX_SLICE_1] ja presente; nenhuma alteracao aplicada (idempotente).")
            return content, changes
        start_idx = content.index(SLICE_START)
        end_idx = content.index(SLICE_END) + len(SLICE_END)
        if end_idx < len(content) and content[end_idx:end_idx + 1] == "\n":
            end_idx += 1
        content = content[:start_idx] + content[end_idx:]
        changes.append("Bloco [GEN_BW_BATTLE_HPBOX_SLICE_1] existente removido para reaplicacao (--force).")

    anchor = "void BattleInitBgsAndWindows(void)\n"
    if anchor not in content:
        raise ValueError("Ancora BattleInitBgsAndWindows nao encontrada no arquivo alvo.")

    content = content.replace(anchor, SLICE_1_BLOCK + "\n" + anchor, 1)
    changes.append("Inserido bloco declarativo e helper BW_ApplyHpBoxVisualStyle() antes de BattleInitBgsAndWindows().")

    hook_target = "    InitWindows(gBattleWindowTemplates[gBattleScripting.windowsType]);\n"
    hook_replacement = (
        "    InitWindows(gBattleWindowTemplates[gBattleScripting.windowsType]);\n"
        "    BW_ApplyHpBoxVisualStyle();\n"
    )
    if hook_target in content and "BW_ApplyHpBoxVisualStyle();" not in content:
        content = content.replace(hook_target, hook_replacement, 1)
        changes.append("Integrada chamada BW_ApplyHpBoxVisualStyle() em BattleInitBgsAndWindows().")

    return content, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Fatia 1 (caixas de HP BW) em battle_bg.c.")
    parser.add_argument("--target", required=True, help="Caminho para o arquivo battle_bg.c")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes no disco")
    parser.add_argument("--force", action="store_true", help="Reaplica o bloco da Fatia 1 se ja existir")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changes = apply_bw_hpbox_slice_1(original, force=args.force)

    print(f"Alvo: {target_path}")
    print(f"Modo: {'DRY-RUN (sem gravacao)' if args.dry_run else 'ESCRITA'}")
    for item in changes:
        print(f"  - {item}")

    if args.dry_run:
        print(f"Bytes originais: {len(original)} | Bytes resultantes: {len(updated)} | Modificado: {updated != original}")
        return 0

    if updated != original:
        target_path.write_text(updated, encoding="utf-8")
        print("Arquivo atualizado com sucesso.")
    else:
        print("Nenhuma escrita necessaria.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())