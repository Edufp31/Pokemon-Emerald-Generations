#!/usr/bin/env python3
"""apply_maleta_inicial_18.py - Maleta de inicial com os 9 iniciais (1.8).

Substitui a APRESENTACAO da tela de escolha de inicial (lista por regiao
+ preview) pela maleta da Pokemon Soul Gold v1.2.1 (autor Archie, arte
Mudskip; fonte publica eemeliri/soulgold, tag 1.2.1; autorizacao em
pesquisa-hacks-emerald/soul-gold/AUTORIZACAO-SOUL-GOLD.txt), adaptada
para os NOSSOS 9 iniciais (Kanto/Johto/Hoenn) e para o Modern Emerald.

O que o pacote faz (tudo por acrescimo, exceto 1 funcao):
1. Copia src/ui_birch_case.c (portado/adaptado) + include/ui_birch_case.h
   + graphics/ui_birch_case/ (maleta, fundo da barra de texto, mao do
   cursor normal + shiny) para a arvore. Os .4bpp/.gbapal/.lz sao gerados
   pelo build (gbagfx); a Soul Gold usava .smol/.smolTM, que o nosso
   Makefile nao conhece.
2. src/battle_setup.c: ChooseStarter() passa a abrir a maleta
   (BirchCase_Init(CB2_GiveStarter)) em vez de CB2_ChooseStarter. E a
   UNICA mudanca em codigo existente. A tela antiga (src/starter_choose.c)
   fica intacta no tree; reverter e restaurar 2 linhas em ChooseStarter.

O que NAO muda (comportamento atual preservado):
- A maleta so ESCOLHE. Na confirmacao (A) ela devolve o indice 0..8 em
  gSpecialVar_Result e volta para CB2_GiveStarter, que da o mon (level 5,
  ITEM_NONE, shiny forcado por FLAG_SHINY_CREATION) e comeca a primeira
  batalha, exatamente como a tela atual. Sem dar o mon na maleta, sem
  apelido na maleta (continua no laboratorio), sem mexer em
  VAR_STARTER_MON / FLAG_SYS_POKEMON_GET / Route101.
- A ordem dos 9 e a mesma de sStarterMon (src/starter_choose.c): Kanto
  (Bulbasaur, Charmander, Squirtle), Johto (Chikorita, Cyndaquil,
  Totodile), Hoenn (Treecko, Torchic, Mudkip). A maleta mostra os 9 de
  uma vez (fileiras 4/3/2); o passo de escolher a regiao some por
  definicao (todos visiveis). O campo starterChoice da tabela mapeia
  cada posicao da maleta para o indice 0..8.
- Preview sempre shiny (decisao do Eduardo, 1.5.1): os mons de preview
  sao criados com OT_ID_SHINY; as bolas usam a paleta shiny.
- Textos em pt-BR sem acentos (v1): "Libere um POKEMON!" e
  "Tem certeza? {A_BUTTON} Sim {B_BUTTON} Nao". Rotulo: "No.001 -
  BULBASAUR" + categoria (CopyMonCategoryText, igual a tela atual).

Pre-condicoes (fail-high: se uma ancora nao bater exatamente, aborta
sem gravar nada):
- Arvore Modern Emerald do pin ff218fc COM a cadeia do inicial ja
  aplicada (starter-redesign/apply_generations.py + v16-mega/scripts/
  apply_edu_starter_v12.py + os 4 fix-scripts). O teste confere a ordem
  de sStarterMon; no pin puro (3 iniciais) o script recusa.
- src/battle_setup.c com o ChooseStarter() vanilla (2 linhas).

Idempotente: a 2a execucao nao muda nada (marcador no battle_setup.c
+ arquivos do payload byte-identicos).

Uso:
  python3 apply_maleta_inicial_18.py [--repo <raiz-da-arvore-do-jogo>]
                                     [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

MARKER = "Generations (1.8, maleta-inicial)"

# Arquivos do payload (relativos a grafica-18/upload-18/maleta-inicial/payload).
PAYLOAD_FILES = [
    "src/ui_birch_case.c",
    "include/ui_birch_case.h",
    "graphics/ui_birch_case/case_tiles.png",
    "graphics/ui_birch_case/case_tiles.pal",
    "graphics/ui_birch_case/case_tiles.bin",
    "graphics/ui_birch_case/text_bg_tiles.png",
    "graphics/ui_birch_case/text_bg_tiles.pal",
    "graphics/ui_birch_case/text_bg_tiles.bin",
    "graphics/ui_birch_case/pokeball_hand.png",
    "graphics/ui_birch_case/pokeball_hand.pal",
    "graphics/ui_birch_case/pokeball_hand.shiny.pal",
    # Referencia (nao usada pelo build): mockup 256x256 da maleta.
    "graphics/ui_birch_case/case_bg.png",
    "graphics/ui_birch_case/text_bg.png",
]

EXPECTED_STARTERS = [
    "SPECIES_BULBASAUR",
    "SPECIES_CHARMANDER",
    "SPECIES_SQUIRTLE",
    "SPECIES_CHIKORITA",
    "SPECIES_CYNDAQUIL",
    "SPECIES_TOTODILE",
    "SPECIES_TREECKO",
    "SPECIES_TORCHIC",
    "SPECIES_MUDKIP",
]

# Identificadores da Soul Gold que NAO podem existir no arquivo portado
# (APIs da expansion / sistemas que o nosso pin nao tem). Sao regexes de
# USO em codigo (o cabecalho do arquivo cita alguns deles em prosa para
# documentar o que foi removido, e isso nao e uso).
FORBIDDEN = [
    r'#include\s*"achievements\.h"',
    r"Achievement_Unlock\s*\(",
    r"GiveScriptedMonToPlayer\s*\(",
    r"CreateRandomMon\s*\(",
    r"GetPokedexCategoryName\s*\(",
    r"DecompressDataWithHeaderWram\s*\(",
    r"VAR_PLAYER_STARTER_SPECIES",
    r"optionsFollowers",
    r"ChangePokemonNickname\s*\(",
    r"TryGetLastStarterPicData",
    r"\.smol",
    r"\bisShiny\b",
    r"\bggMaxFactor\b",
    r"\bteraType\b",
]

INCLUDE_ANCHOR = '#include "starter_choose.h"'
CHOOSE_STARTER_OLD = """void ChooseStarter(void)
{
    SetMainCallback2(CB2_ChooseStarter);
    gMain.savedCallback = CB2_GiveStarter;
}"""
CHOOSE_STARTER_NEW = """// Generations (1.8, maleta-inicial): a escolha do inicial abre a maleta
// (src/ui_birch_case.c) em vez da tela de lista (CB2_ChooseStarter).
// A maleta devolve o indice 0..8 em gSpecialVar_Result e volta para
// CB2_GiveStarter, que da o mon e comeca a primeira batalha, como
// antes. Para voltar a tela antiga, restaurar as 2 linhas abaixo.
void ChooseStarter(void)
{
    BirchCase_Init(CB2_GiveStarter);
}"""


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def parse_starter_table(text: str) -> list[str]:
    m = re.search(
        r"static const u16 sStarterMon\[STARTER_MON_COUNT\]\s*=\s*\{(.*?)\};",
        text,
        re.DOTALL,
    )
    if not m:
        raise SystemExit(
            "sStarterMon nao encontrado em src/starter_choose.c: aplique antes "
            "a cadeia do inicial (apply_generations.py + apply_edu_starter_v12.py)."
        )
    return re.findall(r"SPECIES_[A-Z0-9_]+", m.group(1))


def parse_case_table(text: str) -> list[tuple[str, int]]:
    m = re.search(
        r"static const struct MonChoiceData sStarterChoices\[9\]\s*=\s*\{(.*?)\n\};",
        text,
        re.DOTALL,
    )
    if not m:
        raise SystemExit("sStarterChoices nao encontrado no payload src/ui_birch_case.c.")
    entries = re.findall(
        r"\{\s*(SPECIES_[A-Z0-9_]+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([A-Z_]+)\s*\}",
        m.group(1),
    )
    if len(entries) != 9:
        raise SystemExit(f"sStarterChoices tem {len(entries)} entradas, esperado 9.")
    return [(species, int(choice)) for species, _level, choice, _item in entries]


def main() -> None:
    parser = argparse.ArgumentParser(description="Maleta de inicial com os 9 iniciais (1.8).")
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo (default: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que mudaria sem gravar nada.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    # Layout do pacote: ../payload. Layout achatado do repo (script em
    # scripts/): payload-maleta-inicial/ ao lado do script.
    here = Path(__file__).resolve().parent
    payload_dir = None
    for cand in (here.parent / "payload",
                 here / "payload-maleta-inicial",
                 here / "payload"):
        if all((cand / rel).is_file() for rel in PAYLOAD_FILES):
            payload_dir = cand
            break
    if payload_dir is None:
        raise SystemExit(
            "Payload da maleta incompleto/ausente; procurado em: "
            + ", ".join(str(c) for c in (here.parent / "payload",
                                          here / "payload-maleta-inicial",
                                          here / "payload")))

    battle_path = root / "src/battle_setup.c"
    starter_path = root / "src/starter_choose.c"
    for p in (battle_path, starter_path):
        if not p.is_file():
            raise SystemExit(f"Arquivo obrigatorio nao encontrado: {p}")

    for rel in PAYLOAD_FILES:
        if not (payload_dir / rel).is_file():
            raise SystemExit(f"Arquivo do payload nao encontrado: {payload_dir / rel}")

    # --- Pre-condicao 1: a cadeia do inicial (9 starters) ja aplicada. --
    starter_src = starter_path.read_text(encoding="utf-8")
    starters = parse_starter_table(starter_src)
    if starters != EXPECTED_STARTERS:
        raise SystemExit(
            "Ordem de sStarterMon em src/starter_choose.c diferente da esperada:\n"
            f"  encontrado: {starters}\n  esperado:   {EXPECTED_STARTERS}\n"
            "Aplique antes a cadeia do inicial (v0.6 + v1.2 + fix-scripts)."
        )

    # --- Pre-condicao 2: a tabela da maleta mapeia para os mesmos 9. -----
    case_src = (payload_dir / "src/ui_birch_case.c").read_text(encoding="utf-8")
    case_table = parse_case_table(case_src)
    for species, choice in case_table:
        if starters[choice] != species:
            raise SystemExit(
                f"sStarterChoices inconsistente: {species} com starterChoice {choice}, "
                f"mas sStarterMon[{choice}] = {starters[choice]}."
            )

    # --- Pre-condicao 3: nada da expansion no arquivo portado. ------------
    for pattern in FORBIDDEN:
        if re.search(pattern, case_src):
            raise SystemExit(f"Arquivo portado contem identificador proibido: {pattern}")

    # --- Pre-condicao 4: ancora do ChooseStarter. -------------------------
    battle_src = battle_path.read_text(encoding="utf-8")
    already = MARKER in battle_src
    if not already:
        if battle_src.count(INCLUDE_ANCHOR) != 1:
            raise SystemExit(
                f"Ancora de include nao bate em src/battle_setup.c: esperado 1x "
                f"{INCLUDE_ANCHOR!r}, encontrado {battle_src.count(INCLUDE_ANCHOR)}x."
            )
        if battle_src.count(CHOOSE_STARTER_OLD) != 1:
            raise SystemExit(
                "Ancora de ChooseStarter() nao bate em src/battle_setup.c: "
                "esperado 1x o corpo vanilla (SetMainCallback2(CB2_ChooseStarter) "
                "+ gMain.savedCallback = CB2_GiveStarter)."
            )

    # --- O que muda. -------------------------------------------------------
    copied = []
    for rel in PAYLOAD_FILES:
        src = payload_dir / rel
        dst = root / rel
        if dst.is_file() and sha(dst) == sha(src):
            copied.append(f"  ja igual: {rel}")
        else:
            copied.append(f"  copiar:   {rel}" + (" (sobrescreve)" if dst.is_file() else ""))

    print("Maleta de inicial (1.8) — plano:")
    for line in copied:
        print(line)
    if already:
        print("  battle_setup.c: ja aplicado (marcador presente), sem mudanca.")
    else:
        print("  battle_setup.c: include ui_birch_case.h + ChooseStarter() -> BirchCase_Init(CB2_GiveStarter).")
    print("  starter_choose.c: intacto (a tela antiga fica no tree).")
    print("  Route101/scripts.inc: intacto (special ChooseStarter inalterado).")

    if args.dry_run:
        print("Dry-run: nada gravado.")
        return

    for rel in PAYLOAD_FILES:
        src = payload_dir / rel
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    if not already:
        new_battle = replace_exact(
            battle_src, INCLUDE_ANCHOR,
            INCLUDE_ANCHOR + '\n#include "ui_birch_case.h"',
            1, "include ui_birch_case.h",
        )
        new_battle = replace_exact(
            new_battle, CHOOSE_STARTER_OLD, CHOOSE_STARTER_NEW, 1, "ChooseStarter -> maleta",
        )
        battle_path.write_text(new_battle, encoding="utf-8", newline="\n")

    print("Aplicado: maleta de inicial (1.8).")
    print("Proximo passo: make modern -j na arvore e smoke no mGBA (novo jogo ->")
    print("Route 101 -> maleta com os 9, preview shiny, A confirma, B volta).")


if __name__ == "__main__":
    main()
