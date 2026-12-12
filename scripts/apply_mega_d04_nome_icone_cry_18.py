#!/usr/bin/env python3
"""
apply_mega_d04_nome_icone_cry_18.py
====================================
Fecha o D04 (comunicacao/D04-megas-416-455-nome-icone-cry.md): as 40
Megas 416-455 nao tem entrada em gSpeciesNames, gMonIconTable,
gMonIconPaletteIndices, gSpeciesIdToCryId nem gEnemyMonElevation
(nome vazio, icone NULL, cry 0/lixo, elevacao 0). So o Rayquaza (456)
preenche as 4 tabelas (script apply_mega_rayquaza_17.py).

Este script generaliza a receita do Rayquaza para as 40 formas,
copiando os valores da especie base:

- gSpeciesNames:              [SPECIES_X_MEGA] = _("<NOME DA BASE>"),
- gMonIconTable:              [SPECIES_X_MEGA] = gMonIcon_<Base>,
- gMonIconPaletteIndices:     [SPECIES_X_MEGA] = <n da base>,
- gSpeciesIdToCryId:          [SPECIES_X_MEGA - 277] = <cry da base>,
- gEnemyMonElevation:         [SPECIES_X_MEGA] = <n da base>, so quando
  a base tem linha (a maioria e 0 por padrao e nao precisa de linha).

Cry da base: Gen I/II -> o proprio id da especie (SpeciesToCryId
devolve a especie para <= SPECIES_CELEBI - 1); Gen III -> o valor da
linha da base em cry_ids.h. O script LE esses valores da arvore (nao
hardcode) e segue a convencao do pret/pokeemerald e do script do
Rayquaza: designador [SPECIES_X_MEGA - 277].

Uso:
    python3 apply_mega_d04_nome_icone_cry_18.py --root <raiz-da-copia>
        [--dry-run] [--check]

Pre-checagens (fail-high): arvore Modern Emerald; defines
SPECIES_*_MEGA 416-456 em include/constants/species.h (Fatias 1-4 +
Rayquaza); linhas da base presentes nas 4 tabelas (ou corretamente
ausentes no cry/elevacao). Idempotente por linha: se a linha da Mega
ja existe, SKIP. --check sai 1 se algo mudaria.
"""

import argparse
import os
import re
import sys

# (id, constante_mega, constante_base)
FORMS = [
    (416, "SPECIES_BLAZIKEN_MEGA", "SPECIES_BLAZIKEN"),
    (417, "SPECIES_SCEPTILE_MEGA", "SPECIES_SCEPTILE"),
    (418, "SPECIES_SWAMPERT_MEGA", "SPECIES_SWAMPERT"),
    (419, "SPECIES_GARDEVOIR_MEGA", "SPECIES_GARDEVOIR"),
    (420, "SPECIES_SABLEYE_MEGA", "SPECIES_SABLEYE"),
    (421, "SPECIES_MAWILE_MEGA", "SPECIES_MAWILE"),
    (422, "SPECIES_AGGRON_MEGA", "SPECIES_AGGRON"),
    (423, "SPECIES_MEDICHAM_MEGA", "SPECIES_MEDICHAM"),
    (424, "SPECIES_MANECTRIC_MEGA", "SPECIES_MANECTRIC"),
    (425, "SPECIES_SHARPEDO_MEGA", "SPECIES_SHARPEDO"),
    (426, "SPECIES_CAMERUPT_MEGA", "SPECIES_CAMERUPT"),
    (427, "SPECIES_ALTARIA_MEGA", "SPECIES_ALTARIA"),
    (428, "SPECIES_BANETTE_MEGA", "SPECIES_BANETTE"),
    (429, "SPECIES_ABSOL_MEGA", "SPECIES_ABSOL"),
    (430, "SPECIES_GLALIE_MEGA", "SPECIES_GLALIE"),
    (431, "SPECIES_SALAMENCE_MEGA", "SPECIES_SALAMENCE"),
    (432, "SPECIES_METAGROSS_MEGA", "SPECIES_METAGROSS"),
    (433, "SPECIES_LATIAS_MEGA", "SPECIES_LATIAS"),
    (434, "SPECIES_LATIOS_MEGA", "SPECIES_LATIOS"),
    (435, "SPECIES_VENUSAUR_MEGA", "SPECIES_VENUSAUR"),
    (436, "SPECIES_CHARIZARD_MEGA_X", "SPECIES_CHARIZARD"),
    (437, "SPECIES_CHARIZARD_MEGA_Y", "SPECIES_CHARIZARD"),
    (438, "SPECIES_BLASTOISE_MEGA", "SPECIES_BLASTOISE"),
    (439, "SPECIES_BEEDRILL_MEGA", "SPECIES_BEEDRILL"),
    (440, "SPECIES_PIDGEOT_MEGA", "SPECIES_PIDGEOT"),
    (441, "SPECIES_ALAKAZAM_MEGA", "SPECIES_ALAKAZAM"),
    (442, "SPECIES_SLOWBRO_MEGA", "SPECIES_SLOWBRO"),
    (443, "SPECIES_GENGAR_MEGA", "SPECIES_GENGAR"),
    (444, "SPECIES_KANGASKHAN_MEGA", "SPECIES_KANGASKHAN"),
    (445, "SPECIES_PINSIR_MEGA", "SPECIES_PINSIR"),
    (446, "SPECIES_GYARADOS_MEGA", "SPECIES_GYARADOS"),
    (447, "SPECIES_AERODACTYL_MEGA", "SPECIES_AERODACTYL"),
    (448, "SPECIES_MEWTWO_MEGA_X", "SPECIES_MEWTWO"),
    (449, "SPECIES_MEWTWO_MEGA_Y", "SPECIES_MEWTWO"),
    (450, "SPECIES_AMPHAROS_MEGA", "SPECIES_AMPHAROS"),
    (451, "SPECIES_STEELIX_MEGA", "SPECIES_STEELIX"),
    (452, "SPECIES_SCIZOR_MEGA", "SPECIES_SCIZOR"),
    (453, "SPECIES_HERACROSS_MEGA", "SPECIES_HERACROSS"),
    (454, "SPECIES_HOUNDOOM_MEGA", "SPECIES_HOUNDOOM"),
    (455, "SPECIES_TYRANITAR_MEGA", "SPECIES_TYRANITAR"),
]

PATHS = {
    "species_h": "include/constants/species.h",
    "names": "src/data/text/species_names.h",
    "icons": "src/pokemon_icon.c",
    "cry": "src/data/pokemon/cry_ids.h",
    "elev": "src/data/pokemon_graphics/enemy_mon_elevation.h",
}


def fail(msg):
    sys.exit("ERRO: " + msg)


def read(root, key):
    p = os.path.join(root, PATHS[key])
    if not os.path.isfile(p):
        fail("arquivo ausente: %s" % PATHS[key])
    return open(p).read()


def table_span(text, start_marker, label):
    """Devolve (inicio, fim) do corpo da tabela iniciada por start_marker."""
    i = text.find(start_marker)
    if i < 0:
        fail("marcador nao encontrado: %s (%s)" % (start_marker, label))
    j = text.find("{", i)
    k = text.find("\n};", j)
    if j < 0 or k < 0:
        fail("tabela sem fechamento: %s" % label)
    return j + 1, k


def insert_after_anchor(text, anchor_re, new_lines, label):
    """Insere new_lines (lista) logo apos a linha que casa anchor_re.
    Devolve (novo_texto, inseriu_bool). Falha se a ancora nao existir
    ou existir mais de uma vez."""
    matches = list(re.finditer(anchor_re, text, re.M))
    if not matches:
        fail("ancora nao encontrada: %s (%s)" % (anchor_re, label))
    if len(matches) > 1:
        fail("ancora ambigua (%d ocorrencias): %s (%s)"
             % (len(matches), anchor_re, label))
    m = matches[0]
    eol = text.find("\n", m.end())
    ins = "".join("\n" + ln for ln in new_lines)
    return text[:eol] + ins + text[eol:], True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="raiz da COPIA da arvore do jogo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = args.root
    if not os.path.isdir(root):
        fail("raiz nao existe: %s" % root)

    species_h = read(root, "species_h")
    if "SPECIES_BULBASAUR" not in species_h:
        fail("a arvore em %s nao parece Modern Emerald" % root)
    for _id, mega, _base in FORMS:
        if mega not in species_h:
            fail("define ausente em species.h: %s (aplique as Fatias 1-4 "
                 "antes)" % mega)
    if "SPECIES_RAYQUAZA_MEGA" not in species_h:
        fail("define ausente em species.h: SPECIES_RAYQUAZA_MEGA")
    # NUM_SPECIES precisa cobrir as Megas: a Fatia 4 deixa
    # (SPECIES_TYRANITAR_MEGA + 1) = 456 e o script do Rayquaza
    # (SPECIES_RAYQUAZA_MEGA + 1) = 457. Sem isso, gEnemyMonElevation
    # [NUM_SPECIES] estoura o limite nas linhas das Megas (o erro
    # "array index in initializer exceeds array bounds" no data.o).
    if ("#define NUM_SPECIES (SPECIES_TYRANITAR_MEGA + 1)" not in species_h
            and "#define NUM_SPECIES (SPECIES_RAYQUAZA_MEGA + 1)"
            not in species_h):
        fail("NUM_SPECIES nao cobre as Megas em species.h (esperado "
             "(SPECIES_TYRANITAR_MEGA + 1) ou "
             "(SPECIES_RAYQUAZA_MEGA + 1)); aplique a Fatia 4 e o "
             "script do Rayquaza antes")

    # ids numericos das bases (para o cry Gen I/II)
    base_id = {}
    for _id, mega, base in FORMS:
        m = re.search(r"#define\s+%s\s+(\d+)\b" % base, species_h)
        if not m:
            fail("id numerico nao encontrado para %s em species.h" % base)
        base_id[base] = int(m.group(1))

    names = read(root, "names")
    icons = read(root, "icons")
    cry = read(root, "cry")
    elev = read(root, "elev")

    # spans das duas tabelas dentro de pokemon_icon.c
    icon_s, icon_e = table_span(icons, "gMonIconTable[]", "gMonIconTable")
    pal_s, pal_e = table_span(icons, "gMonIconPaletteIndices[]",
                              "gMonIconPaletteIndices")
    if not (icon_e <= pal_s or pal_e <= icon_s):
        fail("spans de gMonIconTable/gMonIconPaletteIndices se sobrepoem")

    # por base: linhas a inserir apos a linha da base, em cada tabela
    add_names, add_icon, add_pal = {}, {}, {}
    add_cry_after_base, add_cry_end = {}, []
    add_elev = {}
    for _id, mega, base in FORMS:
        # --- nome: copiar o _("<NOME>") da base ---
        m = re.search(r'\[%s\] = _\("([^"]+)"\),' % base, names)
        if not m:
            fail("linha da base %s nao encontrada em species_names.h" % base)
        add_names.setdefault(base, []).append(
            '    [%s] = _("%s"),' % (mega, m.group(1)))
        # --- icone ---
        m = re.search(r'\[%s\] = (gMonIcon_\w+),' % base,
                      icons[icon_s:icon_e])
        if not m:
            fail("linha da base %s nao encontrada em gMonIconTable" % base)
        add_icon.setdefault(base, []).append(
            '    [%s] = %s,' % (mega, m.group(1)))
        # --- paleta do icone ---
        m = re.search(r'\[%s\] = (\d+),' % base, icons[pal_s:pal_e])
        if not m:
            fail("linha da base %s nao encontrada em gMonIconPaletteIndices"
                 % base)
        add_pal.setdefault(base, []).append(
            '    [%s] = %s,' % (mega, m.group(1)))
        # --- cry ---
        m = re.search(r'\[%s - 277\] = (\d+),' % base, cry)
        if m:
            add_cry_after_base.setdefault(base, []).append(
                '    [%s - 277] = %s,' % (mega, m.group(1)))
        else:
            if base_id[base] > 250:
                fail("base Gen III %s sem linha em cry_ids.h" % base)
            # Gen I/II: cry = id da especie; vai para o fim da tabela
            add_cry_end.append('    [%s - 277] = %d,' % (mega, base_id[base]))
        # --- elevacao: so se a base tiver linha (o resto e 0 por padrao) ---
        m = re.search(r'\[%s\] = (\d+),' % base, elev)
        if m:
            add_elev.setdefault(base, []).append(
                '    [%s] = %s,' % (mega, m.group(1)))

    def apply_table(text, adds, anchor_fmt, label, skip_if_present):
        """adds: {base: [linhas]}. Insere apos a linha da base."""
        changed = 0
        skipped = 0
        for base, lines in adds.items():
            todo = [ln for ln in lines if ln.strip() not in text]
            skipped += len(lines) - len(todo)
            if not todo:
                continue
            anchor = anchor_fmt % base
            text, _ = insert_after_anchor(text, anchor, todo, label)
            changed += len(todo)
        return text, changed, skipped

    total_changed = 0
    total_skipped = 0
    names, c, s = apply_table(
        names, add_names, r'\[%s\] = _\("[^"]+"\),', "species_names.h", None)
    total_changed += c
    total_skipped += s
    icons, c, s = apply_table(
        icons, add_icon, r'\[%s\] = gMonIcon_\w+,', "gMonIconTable", None)
    total_changed += c
    total_skipped += s
    icons, c, s = apply_table(
        icons, add_pal, r'\[%s\] = \d+,', "gMonIconPaletteIndices", None)
    total_changed += c
    total_skipped += s
    cry, c, s = apply_table(
        cry, add_cry_after_base, r'\[%s - 277\] = \d+,', "cry_ids.h", None)
    total_changed += c
    total_skipped += s
    elev, c, s = apply_table(
        elev, add_elev, r'\[%s\] = \d+,', "enemy_mon_elevation.h", None)
    total_changed += c
    total_skipped += s

    # cry Gen I/II: linhas no fim da tabela (antes de "};")
    todo_end = [ln for ln in add_cry_end if ln.strip() not in cry]
    total_skipped += len(add_cry_end) - len(todo_end)
    if todo_end:
        # inserir em ordem de especie (a lista ja vem ordenada por id)
        idx = cry.rfind("\n};")
        if idx < 0:
            fail("fechamento de cry_ids.h nao encontrado")
        cry = cry[:idx] + "".join("\n" + ln for ln in todo_end) + cry[idx:]
        total_changed += len(todo_end)

    print("linhas novas: %d | ja presentes (SKIP): %d"
          % (total_changed, total_skipped))
    print("  nomes: %d bases | icones: %d | paletas: %d | cry: %d "
          "(%d apos a base, %d no fim) | elevacao: %d bases com valor"
          % (len(add_names), len(add_icon), len(add_pal),
             len(add_cry_after_base) + len(add_cry_end),
             sum(len(v) for v in add_cry_after_base.values()),
             len(add_cry_end), len(add_elev)))
    if args.check and total_changed:
        print("CHECK: a arvore mudaria (%d linhas novas)." % total_changed)
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito.")
        return
    if not total_changed:
        print("Nada a fazer: D04 ja aplicado (idempotente).")
        return
    for key, text in (("names", names), ("icons", icons), ("cry", cry),
                      ("elev", elev)):
        with open(os.path.join(root, PATHS[key]), "w") as f:
            f.write(text)
    print("Aplicado em %s" % root)


if __name__ == "__main__":
    main()
