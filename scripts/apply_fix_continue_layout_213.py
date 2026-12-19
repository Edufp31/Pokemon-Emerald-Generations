#!/usr/bin/env python3
"""Fix pos-2.1.2 (bug 5): auto-reparo do layout no Continue.

Bug do Eduardo jogando a 2.1.2 (2026-12-18): tela preta ao sair
do RESUMO da party e, ao CONTINUAR, mapa com fundo magenta e so
sprites. Analise do save real dele (2026-12-18, ver
RELATORIO-TELA-PRETA.md): save integro -- checksums validos,
location Petalburg Woods, mapLayoutId 135 = layout do mapa -- e
abre normal no harness nas ROMs com e sem o fix de retratos,
inclusive no caminho party -> RESUMO -> voltar. O sintoma foi
estado de sessao (o vazamento de OBJ VRAM dos retratos, bugs
1/3/4, corrigido em apply_fix_janelas_retratos_213.py), nao
corrupcao gravada.

Mesmo assim, LoadSaveblockMapHeader (src/overworld.c) usa o
mapLayoutId SALVO sem validar: GetMapLayout devolve NULL se o
campo for 0 e le fora do array se for grande demais -- copia
artificial do save dele com mapLayoutId=0 abre em tela preta.
Este fix e o auto-reparo defensivo (precedente Adm 2.0.1): no
Continue, se o mapLayoutId salvo for 0 ou maior que o maior
LAYOUT_* da arvore, restaurar o layout do mapa da localizacao
salva. Layout valido diferente do header (mapas que trocam de
layout via SetCurrentMapLayout) NAO e tocado.

Save compativel obrigatorio: nenhum campo de save, flag ou var
novo; so codigo de carregamento. O save 2.1.2 do Eduardo abre
igual (provado no harness com o save real dele).

Padrao da cadeia: ancora exata com contagem, tudo em memoria
antes de escrever, marcador EDU_FIX_CONTINUE_LAYOUT_213, 2a
execucao SKIPPED, estado parcial/desconhecido = ERRO sem
escrever. --check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import re
import sys

MARKER = "EDU_FIX_CONTINUE_LAYOUT_213"
REL = "src/overworld.c"
OLD = (
    "static void LoadSaveblockMapHeader(void)\n"
    "{\n"
    "    gMapHeader = *Overworld_GetMapHeaderByGroupAndId(gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum);\n"
    "    gMapHeader.mapLayout = GetMapLayout();\n"
    "}\n"
)


def max_layout_id(repo):
    text = (repo / "include/constants/layouts.h").read_text(encoding="utf-8")
    ids = [int(m) for m in re.findall(r"#define\s+LAYOUT_\w+\s+(\d+)", text)]
    if not ids:
        raise ValueError("nenhum LAYOUT_* em include/constants/layouts.h")
    return max(ids)


def new_block(max_id):
    return (
        "static void LoadSaveblockMapHeader(void)\n"
        "{\n"
        "    gMapHeader = *Overworld_GetMapHeaderByGroupAndId(gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum);\n"
        "    // EDU_FIX_CONTINUE_LAYOUT_213: auto-reparo no Continue.\n"
        "    // mapLayoutId salvo 0/fora da faixa faz GetMapLayout\n"
        "    // devolver NULL (ou ler fora do array) e o mapa abre\n"
        "    // preto/magenta so com sprites. Restaurar o layout do\n"
        "    // mapa da localizacao salva; layout valido trocado via\n"
        "    // SetCurrentMapLayout nao e tocado.\n"
        f"    if (gSaveBlock1Ptr->mapLayoutId == 0 || gSaveBlock1Ptr->mapLayoutId > {max_id})\n"
        "        gSaveBlock1Ptr->mapLayoutId = gMapHeader.mapLayoutId;\n"
        "    gMapHeader.mapLayout = GetMapLayout();\n"
        "}\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    try:
        new = new_block(max_layout_id(repo))
    except (OSError, ValueError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    text = (repo / REL).read_text(encoding="utf-8")
    if MARKER in text:
        if text.count(new) == 1:
            print("SKIP: fix continue/layout ja aplicado")
            return 0
        print("ERRO: marcador presente mas bloco nao confere (estado parcial)",
              file=sys.stderr)
        return 1
    if OLD not in text or text.count(OLD) != 1:
        print(f"ERRO: ancora nao encontrada/unica em {REL}", file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: 1 bloco aplicavel em {REL}")
        return 0
    (repo / REL).write_text(text.replace(OLD, new), encoding="utf-8")
    print(f"OK: 1 bloco aplicado em {REL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
