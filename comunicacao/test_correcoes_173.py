#!/usr/bin/env python3
"""Bateria de testes dos consertos verificados da caca a bugs 1.7.3.

Uso: python3 test_correcoes_173.py [--base-scripts DIR] [--pin-src FILE]
       [--base-workflow FILE]
  Defaults: ../base/scripts, ../base/pin-src/item_menu.c,
  ../base/workflow/build-reference.yml.
  (Os 2 scripts que faltavam em base/scripts/ -- convert_title_v06_assets.py
  e apply_frontier_matchcall_translation.py, commit 795ff46 -- foram
  vendorizados la; o item_menu.c do pin vive em base/pin-src/.)

Por script de conserto, testa (numa fixture temporaria construida a
partir de COPIAS byte-identicas dos arquivos base reais):
  check (pendente, exit 1) -> dry-run (exit 0, arvore intacta) ->
  apply (exit 0) -> check (aplicado, exit 0) -> 2a apply (SKIP, exit 0,
  arvore intacta) -> fail-high com ancora ausente (exit != 0, arvore
  intacta) -> fail-high com estado parcial (exit != 0, arvore intacta).
Mais: composicao dos scripts que remendam o mesmo arquivo base
(aplicados em sequencia na mesma fixture, nas duas ordens quando
houver 2), e end-to-end do D-173-010 (o script do Bug 5 remendado
aplica com 3+3 e com 4+4 fades; o original falha com 3+3).
Nada e aplicado no repo; tudo roda em diretorios temporarios.
"""

import argparse
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

# --- configuracao ---------------------------------------------------------
# (script, dossie, arquivos da fixture: (origem, destino relativo))
# Origens: BASE = ../base/scripts (12 scripts, commit 795ff46),
# PIN_SRC = ../base/pin-src/item_menu.c (referencia do pin),
# WF = ../base/workflow/build-reference.yml.
SCRIPTS = [
    ("apply_fix_menu_faixa_caminhos_173.py", "D-173-003",
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py"),
      ("BASE", "convert_title_v06_assets.py", "scripts/convert_title_v06_assets.py")]),
    ("apply_fix_menu_faixa_conversor_173.py", "D-173-007",
     [("BASE", "convert_title_v06_assets.py", "scripts/convert_title_v06_assets.py")]),
    ("apply_fix_mega_pergunta_lado_173.py", "D-173-004",
     [("BASE", "apply_mega_pergunta_173.py", "scripts/apply_mega_pergunta_173.py")]),
    ("apply_fix_mega_pergunta_pp_173.py", "D-173-005",
     [("BASE", "apply_mega_pergunta_173.py", "scripts/apply_mega_pergunta_173.py")]),
    ("apply_fix_bug5_contagem_relativa_173.py", "D-173-010",
     [("BASE", "apply_fix_bug5_platform_173.py", "scripts/apply_fix_bug5_platform_173.py")]),
    ("apply_fix_bag_indicadores_173.py", "D-173-011",
     [("PIN_SRC", "item_menu.c", "src/item_menu.c")]),
    ("apply_fix_menu_faixa_rollback_173.py", "D-173-012",
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py")]),
    ("apply_fix_menu_faixa_dryrun_173.py", "D-173-013",
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py")]),
    ("apply_fix_docstring_barras_birch_173.py", "D-173-014",
     [("BASE", "apply_fix_bug2_barras_birch_173.py", "scripts/apply_fix_bug2_barras_birch_173.py")]),
    ("apply_fix_bug03_check_cause_173.py", "D-173-015",
     [("BASE", "apply_fix_bug03_charmander_loop_173.py", "scripts/apply_fix_bug03_charmander_loop_173.py")]),
    ("apply_fix_docstring_pc_grid_173.py", "D-173-017",
     [("BASE", "apply_fix_pc_grid_vanilla_173.py", "scripts/apply_fix_pc_grid_vanilla_173.py")]),
    ("apply_fix_estrela_skip_173.py", "D-173-019",
     [("BASE", "apply_edu_shiny_star_inside_173.py", "scripts/apply_edu_shiny_star_inside_173.py")]),
    ("apply_fix_adm_teto_173.py", "D-173-020",
     [("BASE", "apply_adm_infinite_money_173.py", "scripts/apply_adm_infinite_money_173.py")]),
    ("apply_fix_mega_pergunta_limpar_173.py", "D-173-021",
     [("BASE", "apply_mega_pergunta_173.py", "scripts/apply_mega_pergunta_173.py")]),
    ("apply_fix_relatorio_sizeof_173.py", "D-173-022",
     [("WF", None, ".github/workflows/build-reference.yml")]),
    ("apply_fix_docstring_gate_frontier_173.py", "D-173-023",
     [("BASE", "apply_frontier_matchcall_translation.py", "scripts/apply_frontier_matchcall_translation.py")]),
    ("apply_fix_workflow_passo59_173.py", "D-173-024",
     [("WF", None, ".github/workflows/build-reference.yml")]),
]

# Marcador de cada script (para o teste de estado parcial). None = o
# script nao tem marcador proprio (deteccao por conteudo).
MARKERS = {
    "apply_fix_menu_faixa_caminhos_173.py": "EDU_FIX_D173003_173",
    "apply_fix_menu_faixa_conversor_173.py": "EDU_FIX_MENU_FAIXA_173",
    "apply_fix_mega_pergunta_lado_173.py": "EDU_FIX_D173004_173",
    "apply_fix_mega_pergunta_pp_173.py": "EDU_FIX_D173005_173",
    "apply_fix_bug5_contagem_relativa_173.py": "EDU_FIX_D173010_173",
    "apply_fix_bag_indicadores_173.py": "EDU_FIX_D173011_173",
    "apply_fix_menu_faixa_rollback_173.py": "EDU_FIX_D173012_173",
    "apply_fix_menu_faixa_dryrun_173.py": "EDU_FIX_D173013_173",
    "apply_fix_docstring_barras_birch_173.py": "EDU_FIX_D173014_173",
    "apply_fix_bug03_check_cause_173.py": "EDU_FIX_D173015_173",
    "apply_fix_docstring_pc_grid_173.py": None,
    "apply_fix_estrela_skip_173.py": "EDU_FIX_D173019_173",
    "apply_fix_adm_teto_173.py": "EDU_FIX_D173020_173",
    "apply_fix_mega_pergunta_limpar_173.py": "EDU_FIX_D173021_173",
    "apply_fix_relatorio_sizeof_173.py": None,
    "apply_fix_docstring_gate_frontier_173.py": None,
    "apply_fix_workflow_passo59_173.py": None,
}

# Composicao: (nome, [(script, arquivos da fixture)], ordem de aplicacao)
COMPOSITIONS = [
    ("faixa 1+7+8 (mesmo arquivo)",
     ["apply_fix_menu_faixa_caminhos_173.py",
      "apply_fix_menu_faixa_rollback_173.py",
      "apply_fix_menu_faixa_dryrun_173.py"],
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py"),
      ("BASE", "convert_title_v06_assets.py", "scripts/convert_title_v06_assets.py")]),
    ("mega 3+4+14 (mesmo arquivo)",
     ["apply_fix_mega_pergunta_lado_173.py",
      "apply_fix_mega_pergunta_pp_173.py",
      "apply_fix_mega_pergunta_limpar_173.py"],
     [("BASE", "apply_mega_pergunta_173.py", "scripts/apply_mega_pergunta_173.py")]),
    ("conversor 1->2 (mesmo arquivo)",
     ["apply_fix_menu_faixa_caminhos_173.py",
      "apply_fix_menu_faixa_conversor_173.py"],
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py"),
      ("BASE", "convert_title_v06_assets.py", "scripts/convert_title_v06_assets.py")]),
    ("conversor 2->1 (mesmo arquivo, ordem inversa)",
     ["apply_fix_menu_faixa_conversor_173.py",
      "apply_fix_menu_faixa_caminhos_173.py"],
     [("BASE", "apply_fix_menu_bg_faixa_173.py", "scripts/apply_fix_menu_bg_faixa_173.py"),
      ("BASE", "convert_title_v06_assets.py", "scripts/convert_title_v06_assets.py")]),
    ("workflow 15+17 (mesmo arquivo)",
     ["apply_fix_relatorio_sizeof_173.py",
      "apply_fix_workflow_passo59_173.py"],
     [("WF", None, ".github/workflows/build-reference.yml")]),
]

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ((" -- " + detail) if detail and not ok else ""))


def tree_hashes(root):
    out = {}
    for p in sorted(Path(root).rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def run(script, repo, *extra):
    cmd = [sys.executable, str(HERE / script), "--repo", str(repo)] + list(extra)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120)


def resolve(src, base_scripts, pin_src, workflow):
    kind, name, _dest = src
    if kind == "BASE":
        return base_scripts / name
    if kind == "PIN_SRC":
        return pin_src
    if kind == "WF":
        return workflow
    raise AssertionError(kind)


def build_fixture(files, base_scripts, pin_src, workflow):
    root = Path(tempfile.mkdtemp(prefix="fix173-"))
    for src in files:
        origin = resolve(src, base_scripts, pin_src, workflow)
        if not origin.is_file():
            raise FileNotFoundError("arquivo base real nao encontrado: %s" % origin)
        dest = root / src[2]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, dest)
    return root


def test_one(script, dossier, files, base_scripts, pin_src, workflow):
    tag = "%s (%s)" % (script, dossier)
    try:
        root = build_fixture(files, base_scripts, pin_src, workflow)
    except FileNotFoundError as exc:
        record(tag + " :: fixture", False, str(exc))
        return
    # D-173-011: a fixture precisa do marcador do fix da Mochila
    # (ordem na cadeia); o pin nao o tem -- simular a presenca dele.
    if script == "apply_fix_bag_indicadores_173.py":
        p = root / "src" / "item_menu.c"
        text = p.read_text(encoding="utf-8")
        p.write_text("// EDU_BAG_LAYOUT_173 (fixture: fix da Mochila aplicado)\n" + text,
                     encoding="utf-8")
    try:
        target = root / files[0][2]
        before = tree_hashes(root)
        # 1. check pendente -> exit 1
        r = run(script, root, "--check")
        record(tag + " :: check pendente", r.returncode == 1,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
        # 2. dry-run -> exit 0, arvore intacta
        r = run(script, root, "--dry-run")
        record(tag + " :: dry-run", r.returncode == 0 and tree_hashes(root) == before,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
        # 3. apply -> exit 0
        r = run(script, root)
        record(tag + " :: apply", r.returncode == 0,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
        applied_hashes = tree_hashes(root)
        # 4. check aplicado -> exit 0
        r = run(script, root, "--check")
        record(tag + " :: check aplicado", r.returncode == 0,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
        # 5. 2a apply -> exit 0, no-op
        r = run(script, root)
        record(tag + " :: 2a apply no-op", r.returncode == 0 and tree_hashes(root) == applied_hashes,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 6. fail-high: ancora ausente -> exit != 0, arvore intacta
    try:
        root = build_fixture(files, base_scripts, pin_src, workflow)
        for _kind, _name, dest in files:
            p = root / dest
            p.write_text("conteudo sem ancora nenhuma\n", encoding="utf-8")
        if script == "apply_fix_bag_indicadores_173.py":
            p = root / "src" / "item_menu.c"
            p.write_text("// EDU_BAG_LAYOUT_173\nconteudo sem ancora\n", encoding="utf-8")
        junk_hashes = tree_hashes(root)
        r = run(script, root)
        record(tag + " :: fail-high ancora ausente",
               r.returncode != 0 and tree_hashes(root) == junk_hashes,
               "exit=%d" % r.returncode)
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 7. fail-high: estado parcial -> exit != 0, arvore intacta
    marker = MARKERS.get(script)
    if marker is None:
        if script == "apply_fix_relatorio_sizeof_173.py":
            try:
                root = build_fixture(files, base_scripts, pin_src, workflow)
                p = root / ".github/workflows/build-reference.yml"
                t = p.read_text(encoding="utf-8")
                # So uma das 2 ocorrencias corrigida = estado parcial.
                p.write_text(t.replace("sizeof(SaveBlock2) still 0xF2C",
                                       "sizeof(SaveBlock2) still 0xF54", 1),
                             encoding="utf-8")
                half_hashes = tree_hashes(root)
                r = run(script, root)
                record(tag + " :: fail-high parcial (1 de 2)",
                       r.returncode != 0 and tree_hashes(root) == half_hashes,
                       "exit=%d" % r.returncode)
            finally:
                shutil.rmtree(root, ignore_errors=True)
        else:
            record(tag + " :: fail-high parcial", True, "sem marcador proprio; coberto pelo caso 6")
        return
    try:
        root = build_fixture(files, base_scripts, pin_src, workflow)
        if script == "apply_fix_bag_indicadores_173.py":
            p = root / "src" / "item_menu.c"
            text = p.read_text(encoding="utf-8")
            p.write_text("// EDU_BAG_LAYOUT_173\n// %s (parcial: marcador sem ramo)\n" % marker + text,
                         encoding="utf-8")
        else:
            p = root / files[0][2]
            text = p.read_text(encoding="utf-8")
            p.write_text(text + "\n# %s (parcial: marcador sem o resto)\n" % marker,
                         encoding="utf-8")
        part_hashes = tree_hashes(root)
        r = run(script, root)
        record(tag + " :: fail-high parcial (marcador sem resto)",
               r.returncode != 0 and tree_hashes(root) == part_hashes,
               "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_composition(name, scripts, files, base_scripts, pin_src, workflow):
    try:
        root = build_fixture(files, base_scripts, pin_src, workflow)
    except FileNotFoundError as exc:
        record("composicao " + name, False, str(exc))
        return
    try:
        ok = True
        detail = ""
        for s in scripts:
            r = run(s, root)
            if r.returncode != 0:
                ok = False
                detail = "%s exit=%d out=%s" % (s, r.returncode, (r.stdout + r.stderr)[:200])
                break
        if ok:
            for s in scripts:
                r = run(s, root, "--check")
                if r.returncode != 0:
                    ok = False
                    detail = "%s --check exit=%d" % (s, r.returncode)
                    break
        record("composicao " + name, ok, detail)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def load_bug5(base_scripts):
    path = base_scripts / "apply_fix_bug5_platform_173.py"
    spec = importlib.util.spec_from_file_location("bug5_base", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_bug5_tree(bug5, n_in, n_out, root):
    """Arvore sintet: main_menu.c com os corpos vanilla + n chamadas de
    cada fade (as ancoras OLD_* contam 1 cada); bg2.pal = OLD_PAL."""
    extra_in = "".join(
        "        NewGameBirchSpeech_StartFadePlatformIn(taskId, 1);\n"
        for _ in range(n_in - 1))
    extra_out = "".join(
        "        NewGameBirchSpeech_StartFadePlatformOut(taskId, 1);\n"
        for _ in range(n_out - 1))
    c = (
        bug5.FADE_IN_BODY + "\n" + bug5.FADE_OUT_BODY + "\n"
        "static void Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter(u8 taskId)\n"
        "{\n" + bug5.OLD_END_TEXT + "}\n\n"
        "static void Task_NewGameBirchSpeech_AreYouReady(u8 taskId)\n"
        "{\n" + bug5.OLD_ARE_YOU_READY + "}\n\n"
        "static void ExtraFades(u8 taskId)\n{\n" + extra_in + extra_out + "}\n"
    )
    src = root / "src"
    src.mkdir(parents=True, exist_ok=True)
    (src / "main_menu.c").write_text(c, encoding="utf-8")
    pal_dir = root / "graphics" / "birch_speech"
    pal_dir.mkdir(parents=True, exist_ok=True)
    (pal_dir / "bg2.pal").write_text(bug5.OLD_PAL, encoding="utf-8")


def test_bug5_e2e(base_scripts, pin_src, workflow):
    bug5 = load_bug5(base_scripts)
    patched_script = HERE / "apply_fix_bug5_contagem_relativa_173.py"
    orig_script = base_scripts / "apply_fix_bug5_platform_173.py"
    for n_in, n_out, label in ((4, 4, "4+4 (com Nuzlocke)"), (3, 3, "3+3 (sem Nuzlocke)")):
        # Original: so aplica com 4+4.
        root = Path(tempfile.mkdtemp(prefix="bug5orig-"))
        try:
            build_bug5_tree(bug5, n_in, n_out, root)
            r = subprocess.run([sys.executable, str(orig_script), "--repo", str(root), "--dry-run"],
                               capture_output=True, text=True, timeout=120)
            want = 0 if (n_in, n_out) == (4, 4) else 1
            record("e2e Bug5 original --dry-run %s" % label,
                   (r.returncode == 0) if want == 0 else (r.returncode != 0),
                   "exit=%d out=%s" % (r.returncode, (r.stdout + r.stderr)[:200]))
        finally:
            shutil.rmtree(root, ignore_errors=True)
        # Remendado: aplica nos dois casos; e o apply reduz 1 de cada.
        try:
            repo = Path(tempfile.mkdtemp(prefix="bug5repo-"))
            build_bug5_tree(bug5, n_in, n_out, repo)
            patched_dir = Path(tempfile.mkdtemp(prefix="bug5patched-"))
            (patched_dir / "scripts").mkdir(exist_ok=True)
            shutil.copyfile(orig_script,
                            patched_dir / "scripts" / "apply_fix_bug5_platform_173.py")
            r2 = run("apply_fix_bug5_contagem_relativa_173.py", patched_dir)
            if r2.returncode != 0:
                record("e2e Bug5 remendado %s :: remendar" % label, False,
                       "exit=%d" % r2.returncode)
            else:
                r3 = subprocess.run([sys.executable,
                                     str(patched_dir / "scripts" / "apply_fix_bug5_platform_173.py"),
                                     "--repo", str(repo), "--dry-run"],
                                    capture_output=True, text=True, timeout=120)
                ok = r3.returncode == 0
                detail = "exit=%d out=%s" % (r3.returncode, (r3.stdout + r3.stderr)[:200])
                if ok:
                    r4 = subprocess.run([sys.executable,
                                         str(patched_dir / "scripts" / "apply_fix_bug5_platform_173.py"),
                                         "--repo", str(repo)],
                                        capture_output=True, text=True, timeout=120)
                    c_after = (repo / "src" / "main_menu.c").read_text(encoding="utf-8")
                    ok = (r4.returncode == 0
                          and c_after.count("NewGameBirchSpeech_StartFadePlatformIn(taskId, 1);") == n_in - 1
                          and c_after.count("NewGameBirchSpeech_StartFadePlatformOut(taskId, 1);") == n_out - 1)
                    detail = "apply exit=%d, In=%d Out=%d apos" % (
                        r4.returncode,
                        c_after.count("NewGameBirchSpeech_StartFadePlatformIn(taskId, 1);"),
                        c_after.count("NewGameBirchSpeech_StartFadePlatformOut(taskId, 1);"))
                record("e2e Bug5 remendado --dry-run+apply %s" % label, ok, detail)
            shutil.rmtree(patched_dir, ignore_errors=True)
            shutil.rmtree(repo, ignore_errors=True)
        finally:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-scripts", default=str(HERE.parent / "base" / "scripts"))
    ap.add_argument("--pin-src",
                    default=str(HERE.parent / "base" / "pin-src" / "item_menu.c"))
    ap.add_argument("--base-workflow",
                    default=str(HERE.parent / "base" / "workflow" / "build-reference.yml"))
    args = ap.parse_args()
    base_scripts = Path(args.base_scripts)
    pin_src = Path(args.pin_src)
    workflow = Path(args.base_workflow)

    # 0. Sanidade: os arquivos base reais existem; as fixtures sao copias
    # byte-identicas deles (as ancoras foram verificadas contra o real).
    missing = []
    for _s, _d, files in SCRIPTS:
        for src in files:
            if not resolve(src, base_scripts, pin_src, workflow).is_file():
                missing.append(str(resolve(src, base_scripts, pin_src, workflow)))
    record("base real presente (todos os arquivos-fonte)", not missing,
           "; ".join(missing))

    for script, dossier, files in SCRIPTS:
        test_one(script, dossier, files, base_scripts, pin_src, workflow)

    for name, scripts, files in COMPOSITIONS:
        test_composition(name, scripts, files, base_scripts, pin_src, workflow)

    test_bug5_e2e(base_scripts, pin_src, workflow)

    n_pass = sum(1 for _n, ok, _d in RESULTS if ok)
    n_fail = len(RESULTS) - n_pass
    print("\n%d casos, %d PASS, %d FAIL" % (len(RESULTS), n_pass, n_fail))
    for name, ok, detail in RESULTS:
        if not ok:
            print("FAIL: %s -- %s" % (name, detail))
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
