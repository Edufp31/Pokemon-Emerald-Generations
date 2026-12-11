#!/usr/bin/env python3
"""Move a janela da lista de iniciais para um baseBlock seguro (Bug 01 estendido, 1.7.2).

MESMO MECANISMO DO BUG 01, SEGUNDA INSTANCIA: a janela da lista de
iniciais (sWindowTemplate_StarterList, 13x10 = 130 tiles) estava em
baseBlock 0x02EB no BG0 (charBaseIndex 2, VRAM 0x8000). Os 130 tiles
iam para a VRAM 0xDD60-0xEDA0 e sobrescreviam o tilemap do BG2 do
campo (0xE000-0xE7FF) e parte do tilemap do BG1 (0xE800-0xEDA0).
A tela de escolha do inicial volta por gMain.savedCallback
(CB2_Overworld), SEM ReturnToFieldLocal/DrawWholeMapView -- ou seja,
nada redesenhava o mapa na volta. Depois de escolher o inicial, o
mapa (Rota 101) ficava corrompido (rosa/listrado) ate o jogador andar
-- o mesmo sintoma do Bug 01, que o Eduardo relatou para a Mochila e
para "qualquer menu" (o Start menu v1 era o culpado la; aqui a lista
de iniciais e o culpado).

A CORRECAO: mover a lista para baseBlock 0x008E, faixa livre entre os
frame tiles (0x0085-0x008E) e a janela 0 (0x0200). A lista passa a ir
para a VRAM 0x91C0-0xA200, dentro do charblock 2 e abaixo dos tilemaps
do campo (0xE000). Nao sobrepoe nada:

    preview  0x0001-0x0085  (132 tiles)
    frame    0x0085-0x008E  (9 tiles, yes/no)
    LISTA    0x008E-0x010F  (130 tiles)  <- NOVO
    janela 0 0x0200-0x0260  (96 tiles)
    confirm  0x0260-0x0274  (20 tiles)
    nameplate 0x0274-0x0288 (20 tiles)
    region   0x0288-0x02EB  (99 tiles)
    (maior tile passa a ser 0x02EA, abaixo de 0x0300 = 0xE000)

A lista e a regiao nunca se sobrepoem (uma de cada vez na tela), e a
lista nao sobrepoe o confirm (0x0260) nem o frame do yes/no (0x0085).
So toca src/starter_choose.c (1 baseBlock + o comentario do packing).
Nao toca SaveBlock2, nao cria flag, nao muda o layout da tela (a
posicao na tela e tilemapLeft/tilemapTop, que nao mudam).

Posicao sugerida no workflow da 1.7.2: depois do passo do fix do
Bug 01 (Start menu v2), junto com os demais fixes da 1.7.2.

Chain-order correction (CI #119): na cadeia da 1.7.4 o passo do
nameplate (YAML 72, apply_fix_starter_nameplate_green_border_173.py)
roda ANTES deste (YAML 92) e reescreve o comentario do packing em
src/starter_choose.c -- "nameplate 0x0274 (20)" vira "msg-box frame
0x0274 (14)" e "Total 506 tiles" vira "Total 500 tiles". A v1 deste
script ancorava o comentario de packing so na variante pre-nameplate
(Total 506) e falhava com fail-high na cadeia real (CI #119, run
48721044520), embora a edicao do baseBlock continuasse aplicavel.
A v2 aceita as DUAS variantes reais da arvore (Total 506 e Total 500,
lista ainda em 0x02EB) e preserva o total encontrado na saida -- so
o "highest tile" muda para 0x02EA, como na v1. O caminho original
(arvore sem o nameplate aplicado, Total 506) continua intacto.

Uso:
    python3 fix_starter_list_baseblock_172.py --repo <raiz> [--dry-run] [--check]
"""
import argparse
import difflib
import sys
from pathlib import Path

MARKER = "EDU_STARTER_LIST_BASEBLOCK_172"
MARKER_PACKING = "EDU_STARTER_LIST_PACKING_172"


class Edit:
    def __init__(self, label, path, marker, variants):
        self.label = label
        self.path = path
        self.marker = marker
        # variants: list of (old, new) -- one per accepted tree state.
        # v2 (CI #119): the packing comment has two real variants
        # (pre/post nameplate); each keeps its own total in the output.
        self.variants = variants


EDITS = [
    Edit(
        "starter-list-baseblock",
        "src/starter_choose.c",
        MARKER,
        [(
            "    .width = 13,\n"
            "    .height = 10,\n"
            "    .paletteNum = 14,\n"
            "    .baseBlock = 0x02EB\n"
            "};\n"
            "\n"
            "static const struct WindowTemplate sWindowTemplate_Preview =",
            "    .width = 13,\n"
            "    .height = 10,\n"
            "    .paletteNum = 14,\n"
            "    .baseBlock = 0x008E // " + MARKER + "\n"
            "};\n"
            "\n"
            "static const struct WindowTemplate sWindowTemplate_Preview =",
        )],
    ),
    Edit(
        "starter-packing-comment",
        "src/starter_choose.c",
        MARKER_PACKING,
        [
            # Variant A: pre-nameplate tree (CI #112, 1.7.3) -- Total 506.
            (
                "// 0x0288 (99), starter list 0x02EB (130), preview 0x0001 (132),\n"
                "// frame tiles 0x0085 (9). Total 506 tiles; highest tile 0x036C.",
                "// 0x0288 (99), starter list 0x008E (130), preview 0x0001 (132),\n"
                "// frame tiles 0x0085 (9). Total 506 tiles; highest tile 0x02EA.\n"
                "// " + MARKER_PACKING + " (Bug 01 estendido, 1.7.2): a lista estava em 0x02EB\n"
                "// (VRAM 0xDD60-0xEDA0), que invadia o tilemap do BG2 do campo\n"
                "// (0xE000) e parte do BG1 (0xE800). A tela volta por savedCallback\n"
                "// (CB2_Overworld), sem redesenhar o mapa. Em 0x008E a lista vai\n"
                "// para 0x91C0-0xA200, abaixo dos tilemaps do campo.",
            ),
            # Variant B: post-nameplate tree (CI #119, 1.7.4) -- Total 500.
            # The nameplate (YAML 72) rewrote the packing comment before
            # this step (YAML 92) runs; only the total differs from A.
            (
                "// 0x0288 (99), starter list 0x02EB (130), preview 0x0001 (132),\n"
                "// frame tiles 0x0085 (9). Total 500 tiles; highest tile 0x036C.",
                "// 0x0288 (99), starter list 0x008E (130), preview 0x0001 (132),\n"
                "// frame tiles 0x0085 (9). Total 500 tiles; highest tile 0x02EA.\n"
                "// " + MARKER_PACKING + " (Bug 01 estendido, 1.7.2): a lista estava em 0x02EB\n"
                "// (VRAM 0xDD60-0xEDA0), que invadia o tilemap do BG2 do campo\n"
                "// (0xE000) e parte do BG1 (0xE800). A tela volta por savedCallback\n"
                "// (CB2_Overworld), sem redesenhar o mapa. Em 0x008E a lista vai\n"
                "// para 0x91C0-0xA200, abaixo dos tilemaps do campo.",
            ),
        ],
    ),
]


def apply_edit(content, edit):
    """Aplica uma edicao. Retorna (novo, status): applied/skip/fail."""
    if edit.marker in content:
        return content, "skip"
    for old, new in edit.variants:
        if content.count(old) == 1:
            return content.replace(old, new, 1), "applied"
    return content, "fail"


def read_text(root, rel):
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"[ERRO] arquivo nao encontrado: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root, rel, content):
    path = root / rel
    path.write_text(content, encoding="utf-8", newline="\n")


def load_all(root):
    paths = sorted({e.path for e in EDITS})
    return {p: read_text(root, p) for p in paths}


def run_edits(contents):
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        new_content, status = apply_edit(content, edit)
        if status == "fail":
            raise SystemExit(
                f"[ERRO] fail-high em '{edit.label}': nenhuma ancora casou "
                f"exatamente 1x em {edit.path} (nem o marcador estava "
                f"presente). Arvore em estado desconhecido -- nada foi escrito."
            )
        contents[edit.path] = new_content
        results.append((edit.label, status))
    return results


def check_all(contents):
    ok = True
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        if edit.marker in content:
            results.append((edit.label, "applied"))
            continue
        ok = False
        appliable = any(content.count(old) == 1 for old, _ in edit.variants)
        results.append((edit.label, "appliable" if appliable else "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Move a lista de iniciais para baseBlock 0x008E (Bug 01 estendido, 1.7.2)."
    )
    ap.add_argument("--repo", type=Path, default=Path("."),
                    help="Raiz do pokeemerald (default: diretorio atual).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra o diff sem escrever nada.")
    ap.add_argument("--check", action="store_true",
                    help="Verifica se tudo ja esta aplicado (exit 0 = aplicado; 1 = pendente).")
    args = ap.parse_args()

    root = args.repo.resolve()
    contents = load_all(root)

    if args.check:
        ok, results = check_all(contents)
        for label, state in results:
            print(f"[{state.upper():9}] {label}")
        n_applied = sum(1 for _, s in results if s == "applied")
        print(f"[{'OK' if ok else 'FAIL'}] check: {n_applied}/{len(results)} edicoes aplicadas.")
        return 0 if ok else 1

    originals = dict(contents)
    try:
        results = run_edits(contents)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1

    for label, status in results:
        print(f"[{status.upper():9}] {label}")

    changed = [p for p in contents if contents[p] != originals[p]]
    if args.dry_run:
        for path in changed:
            diff = "".join(difflib.unified_diff(
                originals[path].splitlines(keepends=True),
                contents[path].splitlines(keepends=True),
                fromfile=f"a/{path}", tofile=f"b/{path}"))
            print(diff, end="")
        print("[DRY-RUN] nada escrito.")
        return 0

    for path in changed:
        write_text(root, path, contents[path])
    print(f"[OK] {len(changed)} arquivo(s) escrito(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
