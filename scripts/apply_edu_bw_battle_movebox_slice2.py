#!/usr/bin/env python3
"""
Aplica a Fatia 2 do visual de batalha estilo Black/White (caixa de golpes com
cantos roxos e indicador M-INFO no L) em battle_bg.c, sem alterar logica de
batalha, danos, efeitos ou fundos.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SLICE_START = "// [GEN_BW_BATTLE_MOVEBOX_SLICE_2]"
SLICE_END = "// [/GEN_BW_BATTLE_MOVEBOX_SLICE_2]"

SLICE_2_BLOCK = """// [GEN_BW_BATTLE_MOVEBOX_SLICE_2] Visual estilo Black/White - Caixa de golpes e M-INFO (Fatia 2)
#define BW_MOVEBOX_PAL_SLOT_PURPLE    6
#define BW_M_INFO_TRIGGER_KEY         L_BUTTON
#define BW_M_INFO_BADGE_TEXT          "M-INFO"

// Paleta RGB555 para cantos roxos e realce de borda da caixa de golpes (GBA 4bpp)
static const u16 sBwMoveBoxPurpleCornerPalette[16] =
{
    RGB(0, 0, 0),      RGB(10, 6, 18),    RGB(16, 10, 27),   RGB(22, 14, 31),
    RGB(27, 19, 31),   RGB(13, 15, 22),   RGB(20, 22, 29),   RGB(28, 29, 31),
    RGB(8, 9, 14),     RGB(15, 17, 24),   RGB(24, 9, 15),    RGB(31, 13, 20),
    RGB(6, 7, 11),     RGB(18, 20, 27),   RGB(25, 26, 30),   RGB(31, 31, 31)
};

static const u8 sBwMoveBoxMInfoLabel[] = BW_M_INFO_BADGE_TEXT;

static void BW_ApplyMoveBoxVisualStyle(void)
{
    // Aplica paleta dos cantos roxos e prepara suporte visual de M-INFO no botao L
    LoadPalette(sBwMoveBoxPurpleCornerPalette, BG_PLTT_ID(BW_MOVEBOX_PAL_SLOT_PURPLE), sizeof(sBwMoveBoxPurpleCornerPalette));
    (void)sBwMoveBoxMInfoLabel;
    (void)BW_M_INFO_TRIGGER_KEY;
}
// [/GEN_BW_BATTLE_MOVEBOX_SLICE_2]
"""
def apply_bw_movebox_slice_2(content: str, force: bool = False) -> tuple[str, list[str]]:
    changes: list[str] = []

    if SLICE_START in content and SLICE_END in content:
        if not force:
            changes.append("Bloco [GEN_BW_BATTLE_MOVEBOX_SLICE_2] ja presente; nenhuma alteracao aplicada (idempotente).")
            return content, changes
        start_idx = content.index(SLICE_START)
        end_idx = content.index(SLICE_END) + len(SLICE_END)
        if end_idx < len(content) and content[end_idx:end_idx + 1] == "\n":
            end_idx += 1
        content = content[:start_idx] + content[end_idx:]
        changes.append("Bloco [GEN_BW_BATTLE_MOVEBOX_SLICE_2] existente removido para reaplicacao (--force).")

    anchor_slice1 = "// [/GEN_BW_BATTLE_HPBOX_SLICE_1]\n"
    anchor_fallback = "void BattleInitBgsAndWindows(void)\n"

    if anchor_slice1 in content:
        content = content.replace(anchor_slice1, anchor_slice1 + SLICE_2_BLOCK, 1)
        changes.append("Inserido bloco declarativo e helper BW_ApplyMoveBoxVisualStyle() apos [/GEN_BW_BATTLE_HPBOX_SLICE_1].")
    elif anchor_fallback in content:
        content = content.replace(anchor_fallback, SLICE_2_BLOCK + "\n" + anchor_fallback, 1)
        changes.append("Inserido bloco declarativo e helper BW_ApplyMoveBoxVisualStyle() antes de BattleInitBgsAndWindows().")
    else:
        raise ValueError("Ancora de insercao nao encontrada no arquivo alvo.")

    hook_target = "    LoadCompressedPalette(gBattleWindowTextPalette, BG_PLTT_ID(5), PLTT_SIZE_4BPP);\n"
    hook_replacement = (
        "    LoadCompressedPalette(gBattleWindowTextPalette, BG_PLTT_ID(5), PLTT_SIZE_4BPP);\n"
        "    BW_ApplyMoveBoxVisualStyle();\n"
    )
    if hook_target in content and "BW_ApplyMoveBoxVisualStyle();" not in content:
        content = content.replace(hook_target, hook_replacement, 1)
        changes.append("Integrada chamada BW_ApplyMoveBoxVisualStyle() em LoadBattleMenuWindowGfx().")

    return content, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Fatia 2 (caixa de golpes BW e M-INFO) em battle_bg.c.")
    parser.add_argument("--target", required=True, help="Caminho para o arquivo battle_bg.c")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes no disco")
    parser.add_argument("--force", action="store_true", help="Reaplica o bloco da Fatia 2 se ja existir")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changes = apply_bw_movebox_slice_2(original, force=args.force)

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