#!/usr/bin/env python3
"""Obtibilidade 386 (1.9) — iniciais Johto/Hoenn raros no Safari Zone.

Auditoria (AUDITORIA-386.md): numa jogada faltavam linhas de inicial —
Johto é escolha de 1 (Birch, pós-Dex Hoenn) e as trocas do rival só dão
2 dos 3 Hoenn; quem não escolhe Hoenn perde o 3º Hoenn, e sempre faltam
>=1 linha Johto. Correção mínima: os 6 iniciais Johto+Hoenn como
encontro clássico raro (slot de 1%) no Safari, substituindo slots
duplicados da mesma espécie no mesmo mapa (a espécie substituída
continua no slot 9, 4%). Safari SE/NE é a expansão pós-E4 (já tem
Johto); N/NW são as áreas de bike. Níveis = os do slot substituído.

State-aware/idempotente: slot já com a espécie nova = SKIP; slot com a
espécie antiga esperada = aplica; qualquer outro estado = FAIL (exit 1,
nada escrito). Edição textual cirúrgica em wild_encounters.json —
resto do arquivo byte-idêntico.

Uso: apply_obtibilidade_386_19.py --repo <tree> [--dry-run|--check]
  --dry-run  mostra o que faria, não escreve
  --check    exit 0 só se já aplicado por completo (CI/verificação)
"""
import argparse, re, sys
from pathlib import Path

# (mapa, slot land_mons 0-based, espécie antiga esperada, espécie nova)
EDITS = [
    ("MAP_SAFARI_ZONE_NORTHEAST", 10, "SPECIES_HOUNDOUR",  "SPECIES_CHIKORITA"),
    ("MAP_SAFARI_ZONE_NORTHEAST", 11, "SPECIES_MILTANK",   "SPECIES_TREECKO"),
    ("MAP_SAFARI_ZONE_SOUTHEAST", 10, "SPECIES_STANTLER",  "SPECIES_CYNDAQUIL"),
    ("MAP_SAFARI_ZONE_SOUTHEAST", 11, "SPECIES_GLIGAR",    "SPECIES_TOTODILE"),
    ("MAP_SAFARI_ZONE_NORTH",     11, "SPECIES_HERACROSS", "SPECIES_TORCHIC"),
    ("MAP_SAFARI_ZONE_NORTHWEST", 11, "SPECIES_PINSIR",    "SPECIES_MUDKIP"),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    path = Path(a.repo) / "src/data/wild_encounters.json"
    text = path.read_text()
    orig = text
    applied = skipped = 0
    # do fim para o começo p/ offsets não deslocarem entre edições
    plan = []
    for map_name, slot, old, new in EDITS:
        m = re.search(r'"map": "%s"' % re.escape(map_name), text)
        if not m:
            print(f"FAIL mapa não encontrado: {map_name}"); return 1
        # land_mons é o primeiro bloco de mons do mapa; espécies em ordem
        species = list(re.finditer(r'"species": "(SPECIES_\w+)"', text[m.end():]))
        if len(species) <= slot:
            print(f"FAIL {map_name}: só {len(species)} slots"); return 1
        hit = species[slot]
        cur = hit.group(1)
        start = m.end() + hit.start(1); end = m.end() + hit.end(1)
        if cur == new:
            print(f"SKIP {map_name} slot {slot}: já é {new}"); skipped += 1
        elif cur == old:
            print(f"{'DRY ' if a.dry_run else ''}APPLY {map_name} slot {slot}: {old} -> {new}")
            plan.append((start, end, new)); applied += 1
        else:
            print(f"FAIL {map_name} slot {slot}: esperado {old} ou {new}, achei {cur}")
            return 1
    if a.check:
        ok = skipped == len(EDITS)
        print("CHECK", "PASS" if ok else f"FAIL ({skipped}/{len(EDITS)} aplicados)")
        return 0 if ok else 1
    if a.dry_run:
        print(f"dry-run: {applied} aplicaria, {skipped} já aplicados; nada escrito")
        return 0
    for start, end, new in sorted(plan, reverse=True):
        text = text[:start] + new + text[end:]
    if text != orig:
        path.write_text(text)
    print(f"OK: {applied} aplicados, {skipped} SKIP")
    return 0

if __name__ == "__main__":
    sys.exit(main())
