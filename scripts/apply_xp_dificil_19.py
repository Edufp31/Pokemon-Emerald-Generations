#!/usr/bin/env python3
"""XP mais dificil da 1.9 -- formula vanilla Gen III x 0,75.

Intencao registrada (Eduardo, 2026-12-10 23:02 BRT): o ganho de XP do
Definitivo e mais interessante (Bulbasaur Lv5 derrotou Zigzagoon Lv3 e
ganhou so 18 de EXP, sem subir de level); no Generations "matou um
Pokemon, upa de level". Avaliacao em
grafica-18/scratch-xp-definitivo/AVALIACAO-XP-DEFINITIVO.md: a base
herdou a formula escalada da Gen VII SEM o divisor /5, rendendo
5,21x o vanilla no comeco (125 de EXP no caso observado, Lv5 -> Lv7
com um Zigzagoon Lv3) e ~9,3x em level igual. A pendencia no
MANIFESTO-19.md era literal: "nao ha script no pacote" -- nenhum
fator tinha sido decidido alem da proposta da avaliacao.

O que faz (1 arquivo, 2 edicoes em src/battle_script_commands.c):
1. Remove o helper CalcScaledExp (so era chamado pelo calculo
   antigo; mante-lo geraria warning de funcao estatica nao usada).
2. Em Cmd_getexp (caso 2), troca o calculo escalado pela formula
   vanilla da Gen III com multiplicador global de 0,75x:
   EXP = baseExp * L_inimigo / s * 3/28, com s=1 (lutou) ou s=2
   (banco, EXP Share / XP-AL), antes dos multiplicadores existentes
   (x1,5 treinador, Lucky Egg, trocado) e do clamp do level cap por
   insignia, que ficam intactos. Reproduz o caso observado:
   56 * 3 * 3 / 28 = 18. Minimo de 1 EXP preservado (bloco seguinte).

Nao toca: level cap (levelCappedBadge / BadgeLevelCap_ClampExpGain),
XP-AL (expAllOn / s=2), EVs, save, expYield das especies.

Uso:
  python3 apply_xp_dificil_19.py [--repo DIR] [--check] [--dry-run]

Disciplina (padrao da 1.9): state-aware, fail-high (ancora fora do
esperado aborta sem escrever), idempotente (2a aplicacao = SKIP),
--check so reporta o estado, --dry-run valida sem escrever.
"""

import argparse
import os
import sys

TARGET = "src/battle_script_commands.c"

FUNC_BLOCK_OLD = '// Modern Gen VII+ scaled EXP formula helper.\n// Computes: scaledBase * (numerator / denominator)^2.5\n// Decomposes x^2.5 = x^2 * sqrt(x) using pure 32-bit integer arithmetic\n// and the GBA BIOS Sqrt() function to avoid floating-point.\n//\n// Value range analysis (ratio = (2*Le + 10) / (Le + Lp + 10)):\n//   ratio max  = 210/21  = 10.0 (Le=100, Lp=1) -- WAIT, actually:\n//   ratio max  = 210/111 = 1.89 (Le=100, Lp=1) \n//   ratio min  = 12/111  = 0.11 (Le=1, Lp=100)\n//   ratio^2.5 max = 1.89^2.5 ≈ 4.92\n//   scaledBase max = 255 * 100 = 25,500\n//   final max  = 25,500 * 4.92 ≈ 125,460 (easily fits u32)\n//\n// Uses 12.12 fixed-point (max representable ~1048575.999).\nstatic u32 CalcScaledExp(u32 scaledBase, u32 numerator, u32 denominator)\n{\n    u32 ratio_fp;\n    u32 ratio_sq_fp;\n    u32 ratio_sqrt_fp;\n    u32 ratio_pow_fp;\n\n    if (denominator == 0)\n        return 0;\n\n    // 12.12 fixed-point ratio: (numerator << 12) / denominator\n    // Max: (210 << 12) / 21 = 860160 / 21 = 40960, fits u32 easily\n    ratio_fp = (numerator << 12) / denominator;\n\n    // ratio^2 in 12.12: (ratio_fp * ratio_fp) >> 12\n    // Max: 40960 * 40960 = 1,677,721,600 (~1.68B), fits u32\n    ratio_sq_fp = (ratio_fp * ratio_fp) >> 12;\n\n    // sqrt(ratio) in 12.12:\n    // Sqrt(ratio_fp) where ratio_fp is in 12.12:\n    //   Sqrt(x * 2^12) = Sqrt(x) * 2^6\n    // To get 12.12 result: Sqrt(ratio_fp) << 6\n    // Max: Sqrt(40960) = 202, << 6 = 12928\n    ratio_sqrt_fp = Sqrt(ratio_fp) << 6;\n\n    // ratio^2.5 in 12.12: (ratio_sq_fp * ratio_sqrt_fp) >> 12\n    // Max: 40960 * 12928 = 529,530,880 (~530M), fits u32\n    ratio_pow_fp = (ratio_sq_fp * ratio_sqrt_fp) >> 12;\n\n    // Final: scaledBase * ratio^2.5, converting from 12.12 back to integer\n    // Max: 25500 * 20152 = ~514M, fits u32. >> 12 = ~125K\n    return (scaledBase * ratio_pow_fp) >> 12;\n}\n\n'

CALC_BLOCK_OLD = '                    // ---- Modern Gen VII+ Scaled EXP Formula ----\n                    // EXP = floor((Base * L_enemy / s) * ((2*L_e + 10) / (L_e + L_p + 10))^2.5 + 1) * multipliers\n                    u16 baseExpYield = *exp;\n                    u8 enemyLevel = gBattleMons[gBattlerFainted].level;\n                    u8 playerLevel = GetMonData(&gPlayerParty[monId], MON_DATA_LEVEL);\n                    u32 scaledBase;\n                    u32 levelNum;\n                    u32 levelDen;\n                    u32 expResult;\n\n                    // s = 1 for active battlers, 2 for benched (EXP Share / EXP. ALL)\n                    scaledBase = (u32)baseExpYield * enemyLevel;\n                    if (!isActiveBattler)\n                        scaledBase /= 2;\n\n                    // Level ratio rubber-band: ((2*Le + 10) / (Le + Lp + 10))^2.5\n                    levelNum = 2 * (u32)enemyLevel + 10;\n                    levelDen = (u32)enemyLevel + (u32)playerLevel + 10;\n\n                    expResult = CalcScaledExp(scaledBase, levelNum, levelDen);\n                    expResult += 1; // +1 per formula specification\n\n'

CALC_BLOCK_NEW = '                    // ---- EDU 1.9: XP mais dificil (ritmo do Definitivo) ----\n                    // Formula vanilla da Gen III com multiplicador global\n                    // de 0,75x: EXP = baseExp * L_inimigo / 7 * 3/4\n                    // (= baseExp * L_inimigo * 3 / 28), antes dos\n                    // multiplicadores de treinador/Lucky Egg/trocado.\n                    // Substitui a formula escalada Gen VII da base, que\n                    // nao tinha o divisor /5 e rendia ~5-9x o vanilla\n                    // (Zigzagoon Lv3 selvagem: 125 de EXP; agora 18,\n                    // igual ao observado no Definitivo).\n                    u16 baseExpYield = *exp;\n                    u8 enemyLevel = gBattleMons[gBattlerFainted].level;\n                    u32 expBase;\n                    u32 expResult;\n\n                    // s = 1 para quem lutou, 2 para o banco (EXP Share / XP-AL)\n                    expBase = (u32)baseExpYield * enemyLevel;\n                    if (!isActiveBattler)\n                        expBase /= 2;\n\n                    expResult = (expBase * 3) / 28;\n\n'

EDITS = [
    ("remove CalcScaledExp", FUNC_BLOCK_OLD, "", 1),
    ("formula vanilla x0,75 em Cmd_getexp", CALC_BLOCK_OLD, CALC_BLOCK_NEW, 1),
]

MARKER = "EDU 1.9: XP mais dificil"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    path = os.path.join(args.repo, TARGET)
    if not os.path.isfile(path):
        print(f"ERRO: {path} nao existe", file=sys.stderr)
        return 2
    text = open(path, encoding="utf-8").read()

    new_counts = [text.count(new) if new else 0 for _, _, new, _ in EDITS]
    old_counts = [text.count(old) for _, old, _, _ in EDITS]
    applied = MARKER in text and "CalcScaledExp" not in text
    pristine = all(c == n for c, (_, _, _, n) in zip(old_counts, EDITS)) and MARKER not in text

    if args.check:
        state = "APLICADO" if applied else ("PRISTINO" if pristine else "MISTO/INESPERADO")
        print(f"{TARGET}: {state} (ancoras antigas={old_counts}, marcador={MARKER in text}, CalcScaledExp={'CalcScaledExp' in text})")
        return 0 if (applied or pristine) else 1

    if applied:
        print("SKIP: XP mais dificil ja aplicado (idempotente)")
        return 0
    if not pristine:
        print(f"ERRO fail-high: estado misto/inesperado (ancoras antigas={old_counts}, "
              f"marcador={MARKER in text}); nada escrito", file=sys.stderr)
        return 1

    out = text
    for name, old, new, n in EDITS:
        assert out.count(old) == n, name
        out = out.replace(old, new)
    # round-trip: o resultado tem o marcador, nao tem o helper, e
    # reaplicar as ancoras antigas nao encontra nada
    assert MARKER in out and "CalcScaledExp" not in out
    assert all(out.count(old) == 0 for _, old, _, _ in EDITS)

    if args.dry_run:
        print(f"DRY-RUN OK: 2 edicoes em {TARGET} ({len(text)} -> {len(out)} bytes), nada escrito")
        return 0
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"APLICADO: XP mais dificil (vanilla x0,75) em {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
