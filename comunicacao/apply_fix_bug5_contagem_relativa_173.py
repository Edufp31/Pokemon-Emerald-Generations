#!/usr/bin/env python3
r"""Correcao D-173-010 (MEDIO) -- pos-condicao de contagem relativa do Bug 5 (F2-02).

O que estava errado (dossie F2-02): a pos-condicao de
apply_fix_bug5_platform_173.py exige exatamente 3 chamadas restantes
de StartFadePlatformIn e 3 de StartFadePlatformOut. No pin ha 4 de
cada -- a 4a de In vive em Task_NewGameBirchSpeech_AreYouSureSelection
(caso 0 -- confirmar dificuldade), na cadeia do Nuzlocke. A docstring
do Bug 4 afirma que o Generations removeu o seletor de Nuzlocke do
caminho do genero; se a arvore 1.7.2 APAGOU essa cadeia (em vez de
mante-la inalcancavel no codigo), antes do fix ja haveria so 3 In --
e apos remover o de pin:1826 restariam 2. A pos-condicao != 3
falharia e o script sairia com erro sem escrever nada (fail-high, sem
corrupcao) -- o fix da plataforma NAO aplicaria na arvore real e o
passo da cadeia falharia alto. A docstring do Bug 5 nao menciona essa
dependencia em nenhum lugar.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fix_bug5_platform_173.py, a pos-condicao vira RELATIVA:
contar as chamadas antes do patch e exigir exatamente uma a menos
depois (calls_in_before - 1, idem out), em vez do numero fixo 3. O
mesmo ajuste no teste de SKIP: na hora do SKIP a contagem pre-fix e
desconhecida, entao o teste passa a verificar o estado (os dois
blocos novos presentes, as duas ancoras antigas ausentes, pal 16,
reload presente) em vez do numero absoluto -- o que e exatamente o
que "um a menos" significa. A docstring ganha a nota de dependencia
do fade de AreYouSureSelection (cadeia Nuzlocke).

Ressalva: o Muzi ainda precisa confirmar se a cadeia do Nuzlocke
existe na arvore 1.7.2 (pergunta 2 da Frente 2). Com este conserto o
script aplica nos dois casos; sem ele, so aplicava com a cadeia
presente.

Uso: apply_fix_bug5_contagem_relativa_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173010_173"

BUG5_REL = "scripts/apply_fix_bug5_platform_173.py"

# --- 1. contar antes do patch (inserido antes de "# --- apply in memory") --
OLD_APPLY_HEAD = (
    "    # --- apply in memory ------------------------------------------------\n"
    "    patched_c = c_content.replace(OLD_END_TEXT, NEW_END_TEXT, 1)\n"
)

NEW_APPLY_HEAD = (
    "    # %s: contagem RELATIVA (nao absoluta): o numero de fades\n"
    "    # antes do patch depende de a cadeia do Nuzlocke existir na arvore\n"
    "    # (AreYouSureSelection tem um StartFadePlatformIn); exigir exatamente\n"
    "    # um a menos depois, em vez do numero fixo 3.\n"
    '    calls_in_before = count_calls(c_content, "StartFadePlatformIn")\n'
    '    calls_out_before = count_calls(c_content, "StartFadePlatformOut")\n'
    "\n"
    "    # --- apply in memory ------------------------------------------------\n"
    "    patched_c = c_content.replace(OLD_END_TEXT, NEW_END_TEXT, 1)\n"
) % MARKER

# --- 2. pos-condicoes absolutas -> relativas ------------------------------
OLD_POST_IN = (
    '    if count_calls(patched_c, "StartFadePlatformIn") != 3:\n'
    "        raise SystemExit(\n"
    '            "Post-condition failed: expected 3 remaining "\n'
    '            "StartFadePlatformIn calls (the 3 earlier fades), found "\n'
    "            f\"{count_calls(patched_c, 'StartFadePlatformIn')}\")\n"
)

NEW_POST_IN = (
    '    if count_calls(patched_c, "StartFadePlatformIn") != calls_in_before - 1:\n'
    "        raise SystemExit(\n"
    '            "Post-condition failed: expected one fewer "\n'
    '            "StartFadePlatformIn call than before "\n'
    '            f"({calls_in_before} -> {calls_in_before - 1}), found "\n'
    "            f\"{count_calls(patched_c, 'StartFadePlatformIn')}\")\n"
)

OLD_POST_OUT = (
    '    if count_calls(patched_c, "StartFadePlatformOut") != 3:\n'
    "        raise SystemExit(\n"
    '            "Post-condition failed: expected 3 remaining "\n'
    '            "StartFadePlatformOut calls (the 3 earlier fades), found "\n'
    "            f\"{count_calls(patched_c, 'StartFadePlatformOut')}\")\n"
)

NEW_POST_OUT = (
    '    if count_calls(patched_c, "StartFadePlatformOut") != calls_out_before - 1:\n'
    "        raise SystemExit(\n"
    '            "Post-condition failed: expected one fewer "\n'
    '            "StartFadePlatformOut call than before "\n'
    '            f"({calls_out_before} -> {calls_out_before - 1}), found "\n'
    "            f\"{count_calls(patched_c, 'StartFadePlatformOut')}\")\n"
)

OLD_POST_PRINT = (
    '    print("[OK] Post-conditions hold: 2 markers, 3+3 earlier fade calls, "\n'
    '          "explicit ramp reload, 16-entry pal with ramp unchanged")\n'
)

NEW_POST_PRINT = (
    '    print("[OK] Post-conditions hold: 2 markers, "\n'
    '          f"{calls_in_before - 1}+{calls_out_before - 1} earlier fade calls, "\n'
    '          "explicit ramp reload, 16-entry pal with ramp unchanged")\n'
)

# --- 3. teste de SKIP absoluto -> por estado ------------------------------
OLD_SKIP = (
    "        if (len(pal_entries) == 16\n"
    "                and pal_entries[8:] == [(0, 0, 0)] * 8\n"
    "                and calls_in == 3 and calls_out == 3\n"
    '                and "LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));" in c_content):\n'
)

NEW_SKIP = (
    "        if (len(pal_entries) == 16\n"
    "                and pal_entries[8:] == [(0, 0, 0)] * 8\n"
    "                and NEW_END_TEXT in c_content\n"
    "                and NEW_ARE_YOU_READY in c_content\n"
    "                and OLD_END_TEXT not in c_content\n"
    "                and OLD_ARE_YOU_READY not in c_content\n"
    '                and "LoadPalette(&sBirchSpeechBgGradientPal[0], BG_PLTT_ID(0) + 1, PLTT_SIZEOF(8));" in c_content):\n'
)

# --- 4. docstring: dependencia do fade do Nuzlocke ------------------------
OLD_PRECOND_TAIL = (
    "  * All replacements are computed in memory first; nothing is\n"
    "    written until all of them check out.\n"
)

NEW_PRECOND_TAIL = (
    "  * All replacements are computed in memory first; nothing is\n"
    "    written until all of them check out.\n"
    "  * %s: the fade counts are RELATIVE, not absolute. The tree has\n"
    "    4 StartFadePlatformIn/Out calls if the Nuzlocke chain\n"
    "    (AreYouSureSelection) is still in the code, 3 if it was\n"
    "    removed -- so the post-condition counts before the patch and\n"
    "    requires exactly one fewer after, instead of the fixed 3+3.\n"
    "    The SKIP test checks the state (new blocks present, old\n"
    "    anchors gone), not an absolute count, for the same reason.\n"
) % MARKER


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


EDITS = [
    (OLD_APPLY_HEAD, NEW_APPLY_HEAD),
    (OLD_POST_IN, NEW_POST_IN),
    (OLD_POST_OUT, NEW_POST_OUT),
    (OLD_POST_PRINT, NEW_POST_PRINT),
    (OLD_SKIP, NEW_SKIP),
    (OLD_PRECOND_TAIL, NEW_PRECOND_TAIL),
]


DOC_NOTE = "the fade counts are RELATIVE, not absolute"


def _old_expected(old, new):
    """Quantas vezes o texto antigo deve ocorrer no estado aplicado:
    1 se ele esta contido no novo (prefixo/apendice), 0 caso contrario."""
    return 1 if old in new else 0


def state(repo):
    text = read_text(repo + "/" + BUG5_REL)
    aplicado = (
        text.count(MARKER) == 2
        and text.count(DOC_NOTE) == 1
        and all(text.count(new) == 1 for _, new in EDITS)
        and all(text.count(old) == _old_expected(old, new)
                for old, new in EDITS)
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(DOC_NOTE) == 0
        and all(text.count(old) == 1 for old, _ in EDITS)
        and all(text.count(new) == 0 for _, new in EDITS)
    )
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-010 ja aplicado (contagem relativa no Bug 5)")
            return 0
        if pendente:
            print("CHECK: pendente (pos-condicao 3+3 absoluta no Bug 5)")
            return 1
        fail("estado parcial em %s" % BUG5_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-010 ja aplicado (contagem relativa no Bug 5)")
        return 0
    if not pendente:
        fail("estado parcial: esperava as 6 ancoras antigas 1x cada em "
             "%s -- nada escrito" % BUG5_REL)

    print("mudanca: pos-condicao 3+3 -> calls_before - 1; SKIP por estado; "
          "docstring do Nuzlocke")
    print("sha256 antes (%s): %s" % (BUG5_REL, sha256(repo + "/" + BUG5_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        new_text = new_text.replace(old, new, 1)

    # Auto-verificacao antes de escrever.
    # O marcador aparece 2x: no comentario da contagem e na docstring.
    if new_text.count(MARKER) != 2:
        fail("auto-verificacao: marcador != 2 apos a edicao")
    for _, new in EDITS:
        if new_text.count(new) != 1:
            fail("auto-verificacao: texto novo != 1 apos a edicao: %r"
                 % new[:40])
    for old, new in EDITS:
        if new_text.count(old) != _old_expected(old, new):
            fail("auto-verificacao: texto antigo != %d apos a edicao: %r"
                 % (_old_expected(old, new), old[:40]))
    # Round-trip: reverter reproduz o original.
    rt = new_text
    for old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % BUG5_REL)

    with open(repo + "/" + BUG5_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (BUG5_REL, sha256(repo + "/" + BUG5_REL)))
    print("APLICADO: D-173-010 -- contagem relativa no Bug 5")
    return 0


if __name__ == "__main__":
    sys.exit(main())
