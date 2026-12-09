#!/usr/bin/env python3
"""
apply_mega_fatia4_v6.py — Pokemon-Emerald-Generations (Fatia 4 v6: 39 novas Megas, 417-455)

O que este script faz:
- Define numeracao explicita 417-455 para as 39 novas formas Mega (SPECIES_BLAZIKEN_MEGA
  permanece em 416 da Fatia 1 v3) e atualiza NUM_SPECIES para (SPECIES_TYRANITAR_MEGA + 1)
  em include/constants/species.h de forma idempotente.
- Mantem os stats oficiais de cada forma Mega e substitui corretamente os valores
  entre chaves de `.types` (`{ ... }`) e `.abilities` (`{ ... }`), alem de garantir
  virgula apos a entrada anterior em `src/data/pokemon/species_info.h`.
- Traz o conjunto exato das 26 formas verificadas na v1 (sem Latias, Latios e Slowbro),
  com `--print-26` para conferencia.
- Embute os base64 verificados do Mega Sceptile (`back.png` e `anim_front.png`), grava
  em `graphics/pokemon/sceptile_mega/`, gera `normal.pal` (JASC-PAL extraido do
  PLTE do PNG verificado) e `shiny.pal` (paleta shiny REAL, embutida em base64
  e verificada por md5 — ver MEGA_SCEPTILE_SHINY_PAL_B64) sem sobrescrever
  os arquivos das bases.
- Insere `gMonFrontPic_*` em `src/anim_mon_front_pics.c`, `gMonBackPic_*` /
  `gMonPalette_*` / `gMonShinyPalette_*` em `src/data/graphics/pokemon.h`, as 156
  declaracoes `extern const u32` dentro da guarda `#endif` de `include/graphics.h`,
  entradas dentro de `};` nas 4 tabelas de sprite (com guardas por
  `SPECIES_SPRITE`/`SPECIES_PAL`/`SPECIES_SHINY_PAL` sem duplicar), entradas em
  `gMegaEvolutionTable` e dex map em `src/pokemon.c`, ponteiros em
  `level_up_learnset_pointers.h`, bloco `{ .learnset = { ... } }` copiado da base
  em `tmhm_learnsets.h`, e coords (copiadas da base) e footprints em
  `front_pic_coordinates.h`, `back_pic_coordinates.h` e `footprint_table.h`.
- Suporta `--dry-run` real, fail-high em ancoras, pre-validacao atomica e idempotencia
  verificada (execucoes repetidas mantem o mesmo MD5).

Correcoes da v6 sobre a v5 (bugs M3, M4 e M5 da Etapa 1 do polimento da 1.8):
- M3: os 4 nomes de pedra que a v5 referenciava e a Fatia 3 nao define foram
  corrigidos para os nomes exatos da Fatia 3 v3/v4: ITEM_SABLENITE ->
  ITEM_SABLEYNITE, ITEM_ALAKAZAMITE -> ITEM_ALAKAZITE, ITEM_MEWTWOXITE ->
  ITEM_MEWTWONITE_X, ITEM_MEWTWOYITE -> ITEM_MEWTWONITE_Y. A v6 usa so nomes
  de item, nenhum ID numerico (a renumeracao 380-418 da F3 v4 nao a afeta).
  Upgrade v5 -> v6: se a v5 ja foi aplicada, a v6 troca as 4 linhas erradas
  da gMegaEvolutionTable pelas corretas (ou as remove, se as corretas ja
  existirem) em vez de duplicar; os demais artefatos sao identicos e pulados.
- M4/M5: o `shiny.pal` do Mega Sceptile deixa de ser um placeholder (copia da
  normal.pal, md5 39f1934e) e passa a ser a paleta shiny real da Fatia 5
  (md5 ab450a9f), embutida em base64 e verificada por md5 em tempo de plano.
  Com isso a Fatia 5 encontra o arquivo byte-identico e da SKIP (o fail-high
  dela so aborta quando o conteudo existente DIVERGE do esperado), e a ordem
  F5->F4 nao sobrescreve mais a paleta real (a v6 reescreve os mesmos bytes).
  Guarda fail-high: se ja existir um `shiny.pal` com md5 diferente do
  placeholder conhecido (39f1934e) e da paleta real (ab450a9f), a v6 aborta
  na pre-validacao sem escrever nada.

O que este script NAO faz:
- Nao gera PNGs nem arquivos `.pal` para as outras 38 formas Mega (apenas para o
  Mega Sceptile); o build completo ainda depende dos assets dessas 38 formas.
- Nao executa `make` nem altera o repositorio Git.
- Se alguma ancora/bloco exato do pin ou do estado pos-Fatia 3 v3 diferir do repo atual,
  aborta na pre-validacao antes de escrever qualquer arquivo.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from dataclasses import dataclass
from pathlib import Path
import re
import sys

MEGA_SCEPTILE_BACK_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAEAAAABABAMAAABYR2ztAAAAMFBMVEV7apz/5mr/xVLFgzn/7rT/alLVUjmkSjE5YiB7Ylr///+9/3Oc1UpzrDFaeyAQEBCalCXuAAAC4ElEQVR4nLWUv27TUBTGPSYDvnL7BDELXRClUyWqPgMDYkFCDM3WCjqUhaE7ioBuSAUegqWSQ5YKFSnHAYklSD65GUGxUwMLUp2Yc+71n2vXFRN3iePz83eOv+9eW9Z/WfPGu/Y8v29D3ATMPO9cF2bwuREA8AZM2B40ShAAw0GMOOsDTBuAawSAj8MBCTT2sOlBCDyPBWDUNERAAp4XsUDzECHdp3r/SiDiwlDXL00pAKUNxqpPmQDisn81IIAAGRTl0w1ZFyAAk1Jg/1ZdgAFZAk+26wIMGBL72zWBuw8wl/DVENs1gXsKUBIjBs6SuCKQA0pCGfYsrghkM2iJgxDmptcCDIAlDvbm3dAA0soiiYNut7tXz5uzoMAnrMXAouakyiIugJ2HIq4LcBZ2n4Gz7s79WjnPYtlHBhrqKotHu1IBHy/XdRbdXUx41z29XFdOMCAZeGxU/pQCUBhpCIhPpQAURhpAMi4FiiwMC4U/LgWKLIzd2sJD/qllYQCJBrI5UM4grJwY4RsAZ/H7TliZsYXSEOAsVo8rQGIAOoufaxWgh8v88l12Lq4HxlvSCBfZQO38XPw6Nt4y9aU3LSbQgDQAIcmUUTFBkUUJjDEZnZcCWRaj7zmwSAgfTguBPAs/+9wKXMjMtmoWw2wwgT0GJlY9iwtvoDtIXMCLfPfbbwFCnxXoK/ZBuyQxTa1i989gFKguQd4Xx+bRsft+xJ/hEmhh5WzNYIKqzj2UOwuaMa+2X9re6UYQ6NdAJUEdonwztDurrfcdZ1MLTPh4+9MFX+sda71ynHDdcVaOFRCNRaKnkYja1c7KTewQsKUE6LEsupRUVBPHvfHVIWAtB5T1PsYC0ddAZAIT7b0v+U2GX7iF22PAzYCAZFMCyEIRKVePbiKuO667pYdkgAhlwnLo0b92hHjkuu4bDYAaLNUZXKhoe4g/brub2qYQDg2HxfMTyoE7f3uNTYAlTqx/rr/8nFHa6gkaQgAAAABJRU5ErkJggg=='

MEGA_SCEPTILE_FRONT_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAEAAAACABAMAAABJr3JZAAAAMFBMVEV7apz/5mr/xVLFgzn/7rT/alLVUjmkSjE5YiB7Ylr///+9/3Oc1UpzrDFaeyAQEBCalCXuAAAFZElEQVR4nO2Wz4vbRhTHBSXFl7XYQn9cmxzSS0kb95BD6dK/oIXivbRQcoj2sklPXV+yYY+CWNYf0nMgINmBQjZL/WTllDVII28vicDySGloEKzs6ZuRRpY3K7vn0mGNdvQ+8+bN6M2br6L8q9Y8E4+GrtcA01HC7Z4NSQ0Ao5ilHkAd4AM4kynUAls2OJawV4ErH35fAbyBDS7ASWXYlfbPS8CxMIAsg0kNAM7A/sPCGarA3+2fkhLwPTi9jpEeVYDzyqJ9P3r23fY+OJUYVQujkh2vDwc3rgGQCnCOQOmCr1Hbh1kd0LAcOgOHknF1Bg4UczQI1fboqz0yqQEU9uuupmkrwNuPGG9yTrW9ewF4X3OqXeHjcMUDAtWYFfVth1SDzOACgJGSyhsVOFCdQ1GMTUCXA60v8s7tX+QiGkcS+Noh/pvta3lHu0tp7k6VOfLeZ/i5//z2A/Fa5UBchFu4+OoTvnPbBUBICajOc/H8kgOj7asCmHOgmCPwnojnzc95SsU3xDGqAFtPrD7/p2F2ESAW+p0OWNE44D22ZhyY2t6jp+1HFiTNoW2cqYbcA2+QxfhR8e3Qard/tOGsGdiRm43lnkVjOncTpQnO0H7a5ifsfOF23WV2qhM2DwIWgePZxxpGQaZuz3Arm8wUFWOGOBrYx/cobneGQ9JEqTQjnhF2czoA7eV+nJLJvDsZV4FGQHFB3wz7kYNb2WIG6a5mgiH2tDm0oogDO2pKiO4mVQe8E4E9wp0ctbCDW+S7SbLiAAHRHMbDxp/vMjXJHYTi6ecAYUwdMzPJkMhMlQPC3qSFAxK35sFiEhsm8xdZhjbhpxmNCjsJWju9cBw7acBC2pNx+OAUdhIwBGg27oa9OCxSRtmy7GcAvo/20wfghiE1YiOmvVgCU8t+0XEcdHB6sG9BSuNRPOrRRU8CHgLaXgebpiHs0izQg0VIF0nDFCsFC15ou7vihCMAiznNQhpTmhpuDgA80+7cQbt2D2HQqTCHWFUSCYw63KztPeCLmXAzAj1apAVuc0A4sXcY5AAfjvYi8RUD82hGTjtYAALccjKhPWEOZV7hOSIhydsMf3GoCzshRzLtyNg0hJ1i+pEFj4DqZLysKPNeoi5mJMADSYjZ42buag7SxQKTQk3FQKajA72HZoPoviyU+VFmHIlp2psJ84S4aQH0aJwviB9IarLcPO5CUSdTaecrMmmsz9GMAbBiBpXIWsHhlISpSUhKTJAz8GJQemA4P3dhdt0MRGZj8LNxmVuqicBENzE+YPmnOh9Zo4ePS0Bf6GOdpTg6S0QBUbITBOzlFCkYdtdV8U+OYcCy8nLiNXYO2YmS159iUJ77ZVdlK/1lo2eXvi5bE0brAUyVtS62eK5dPrd04Hh9wtKjWsDxBrOARieSqOgHMYPjuUOLX5byfqjIA96IZaN+qKqQVaDBr2/nN7sCVPQDB3xc5e/XuV1Ocb4imlS2iI4/ff3x0sGKflBENkbam9v3y5cr+kG4YAvAYl6ehIsAn4RHIB2syoN8kjcU9st74l1A/avV0u6W98QF/cCXffPajnb4XHYv6gdF+eHqjqYtr4F39YOoQMsx7+qHt7wClcBl8qDTOVyvHxqb9MMtHLJWP9zCWvd6nX54yAvgOv3Qxa111umHh5v0g7dBP/StTfrB2qQfrA36gQw36YfIPqazdfohgpfaOv1gDfjtW68fImuUAzX6oQk2ROv0QxM26IdCX9TrBylAavVDtEk/+FI/PKjRD/dz/XB6cO9y/dDfu8/1Q+dAq9EPfSkf6vSDo23SDwd3NuiHA22DfjgV5g6p1w+vOvzw/q8fZPtv6od/AA/HIeXbCoHkAAAAAElFTkSuQmCC'

# Paleta shiny REAL do Mega Sceptile (Fatia 5, verificada).
# Fonte: graphics/pokemon/sceptile_mega/shiny.pal do zip da Fatia 5
# (mega-sprites-fatia5-completo.zip, md5 12b6b837...), byte-identica ao
# base64 embutido no script da Fatia 5 (apply_mega_fatia5_assets.py).
# A v5 escrevia aqui uma copia da normal.pal (placeholder, md5 39f1934e...),
# o que fazia a F5 abortar (fail-high) e, na ordem F5->F4, sobrescrevia a
# paleta real. A v6 embute a paleta real: a F5 encontra o arquivo
# byte-identico e da SKIP (cmd_apply: md5 igual -> already_ok, sem escrita).
MEGA_SCEPTILE_SHINY_PAL_B64 = 'SkFTQy1QQUwNCjAxMDANCjE2DQoxMjMgMTA2IDE1Ng0KMjU1IDEwNiA4Mg0KMjEzIDgyIDU3DQoxNjQgNzQgNDkNCjI1NSAyMzggMTgwDQoyNTUgMjMwIDEwNg0KMjU1IDE4MCA4Mg0KMTk3IDEzMSA1Nw0KNTcgOTggMzINCjEyMyA5OCA5MA0KMjU1IDI1NSAyNTUNCjE4OSAyNDYgMjU1DQoxNjQgMjIyIDIzMA0KOTAgMTgwIDE2NA0KODIgMTM5IDEzMQ0KMTYgMTYgMTYNCg=='
MEGA_SCEPTILE_SHINY_PAL_MD5 = "ab450a9fc8b96492b2d916e59f2a20db"
# md5 do placeholder da v5 (= normal.pal, PLTE do anim_front.png). Estado
# previo conhecido: se a v5 ja rodou, a v6 pode sobrescrever com a real.
MEGA_SCEPTILE_SHINY_PLACEHOLDER_MD5 = "39f1934ec7953d3b86845b3f3548d619"

# Nomes errados de pedra que a v5 escreveu na gMegaEvolutionTable, por nome
# correto da v6. Se a v5 ja foi aplicada, a v6 troca a linha errada pela
# correta (ou a remove, se a correta ja existir) em vez de inserir duplicata.
V5_WRONG_STONE_NAMES = {
    "ITEM_SABLEYNITE": "ITEM_SABLENITE",
    "ITEM_ALAKAZITE": "ITEM_ALAKAZAMITE",
    "ITEM_MEWTWONITE_X": "ITEM_MEWTWOXITE",
    "ITEM_MEWTWONITE_Y": "ITEM_MEWTWOYITE",
}

ANCHOR_SPECIES_LAST_DEFINE = "#define SPECIES_BLAZIKEN_MEGA 416"
ANCHOR_NUM_SPECIES_PRE = "#define NUM_SPECIES SPECIES_BLAZIKEN_MEGA"
ANCHOR_NUM_SPECIES_POST = "#define NUM_SPECIES (SPECIES_TYRANITAR_MEGA + 1)"
ANCHOR_MEGA_TABLE_END = "static const struct MegaEvolution gMegaEvolutionTable[]"
ANCHOR_DEX_MAP = "SPECIES_TO_NATIONAL(CHIMECHO),"

EXACT_26_GEN3_SPECIES: set[str] = {
    "SPECIES_GARDEVOIR_MEGA",
    "SPECIES_SABLEYE_MEGA",
    "SPECIES_MAWILE_MEGA",
    "SPECIES_AGGRON_MEGA",
    "SPECIES_SHARPEDO_MEGA",
    "SPECIES_CAMERUPT_MEGA",
    "SPECIES_ALTARIA_MEGA",
    "SPECIES_BANETTE_MEGA",
    "SPECIES_ABSOL_MEGA",
    "SPECIES_GLALIE_MEGA",
    "SPECIES_SALAMENCE_MEGA",
    "SPECIES_METAGROSS_MEGA",
    "SPECIES_CHARIZARD_MEGA_X",
    "SPECIES_BLASTOISE_MEGA",
    "SPECIES_BEEDRILL_MEGA",
    "SPECIES_PIDGEOT_MEGA",
    "SPECIES_KANGASKHAN_MEGA",
    "SPECIES_PINSIR_MEGA",
    "SPECIES_GYARADOS_MEGA",
    "SPECIES_AERODACTYL_MEGA",
    "SPECIES_MEWTWO_MEGA_X",
    "SPECIES_AMPHAROS_MEGA",
    "SPECIES_STEELIX_MEGA",
    "SPECIES_SCIZOR_MEGA",
    "SPECIES_HERACROSS_MEGA",
    "SPECIES_HOUNDOOM_MEGA",
}
assert len(EXACT_26_GEN3_SPECIES) == 26


@dataclass(frozen=True)
class MegaFormV6:
    species_id: int
    mega_species: str
    base_species: str
    slug: str
    stone: str
    type1: str
    type2: str
    ability1: str
    ability2: str
    stats: tuple[int, int, int, int, int, int]
    back_b64: str = ""
    front_b64: str = ""


MEGA_FORMS_39: list[MegaFormV6] = [
    MegaFormV6(417, "SPECIES_SCEPTILE_MEGA",    "SPECIES_SCEPTILE",   "sceptile_mega",    "ITEM_SCEPTILITE",    "TYPE_GRASS",    "TYPE_DRAGON",   "ABILITY_LIGHTNING_ROD", "ABILITY_NONE", (70, 110, 75, 145, 85, 145), MEGA_SCEPTILE_BACK_B64, MEGA_SCEPTILE_FRONT_B64),
    MegaFormV6(418, "SPECIES_SWAMPERT_MEGA",    "SPECIES_SWAMPERT",   "swampert_mega",    "ITEM_SWAMPERTITE",   "TYPE_WATER",    "TYPE_GROUND",   "ABILITY_SWIFT_SWIM",    "ABILITY_NONE", (100, 150, 110, 95, 110, 70)),
    MegaFormV6(419, "SPECIES_GARDEVOIR_MEGA",   "SPECIES_GARDEVOIR",  "gardevoir_mega",   "ITEM_GARDEVOIRITE",  "TYPE_PSYCHIC",  "TYPE_PSYCHIC",  "ABILITY_TRACE",         "ABILITY_NONE", (68, 85, 65, 165, 135, 100)),
    MegaFormV6(420, "SPECIES_SABLEYE_MEGA",     "SPECIES_SABLEYE",    "sableye_mega",     "ITEM_SABLEYNITE",     "TYPE_DARK",     "TYPE_GHOST",    "ABILITY_KEEN_EYE",      "ABILITY_NONE", (50, 85, 125, 85, 115, 20)),
    MegaFormV6(421, "SPECIES_MAWILE_MEGA",      "SPECIES_MAWILE",     "mawile_mega",      "ITEM_MAWILITE",      "TYPE_STEEL",    "TYPE_STEEL",    "ABILITY_HUGE_POWER",    "ABILITY_NONE", (50, 105, 125, 55, 95, 50)),
    MegaFormV6(422, "SPECIES_AGGRON_MEGA",      "SPECIES_AGGRON",     "aggron_mega",      "ITEM_AGGRONITE",     "TYPE_STEEL",    "TYPE_STEEL",    "ABILITY_STURDY",        "ABILITY_NONE", (70, 140, 230, 60, 80, 50)),
    MegaFormV6(423, "SPECIES_MEDICHAM_MEGA",    "SPECIES_MEDICHAM",   "medicham_mega",    "ITEM_MEDICHAMITE",   "TYPE_FIGHTING", "TYPE_PSYCHIC",  "ABILITY_PURE_POWER",    "ABILITY_NONE", (60, 100, 85, 80, 85, 100)),
    MegaFormV6(424, "SPECIES_MANECTRIC_MEGA",   "SPECIES_MANECTRIC",  "manectric_mega",   "ITEM_MANECTITE",     "TYPE_ELECTRIC", "TYPE_ELECTRIC", "ABILITY_INTIMIDATE",    "ABILITY_NONE", (70, 75, 80, 135, 80, 135)),
    MegaFormV6(425, "SPECIES_SHARPEDO_MEGA",    "SPECIES_SHARPEDO",   "sharpedo_mega",    "ITEM_SHARPEDONITE",  "TYPE_WATER",    "TYPE_DARK",     "ABILITY_ROUGH_SKIN",    "ABILITY_NONE", (70, 140, 70, 110, 65, 105)),
    MegaFormV6(426, "SPECIES_CAMERUPT_MEGA",    "SPECIES_CAMERUPT",   "camerupt_mega",    "ITEM_CAMERUPTITE",   "TYPE_FIRE",     "TYPE_GROUND",   "ABILITY_MAGMA_ARMOR",   "ABILITY_NONE", (70, 120, 100, 145, 105, 20)),
    MegaFormV6(427, "SPECIES_ALTARIA_MEGA",     "SPECIES_ALTARIA",    "altaria_mega",     "ITEM_ALTARIANITE",   "TYPE_DRAGON",   "TYPE_FLYING",   "ABILITY_NATURAL_CURE",  "ABILITY_NONE", (75, 110, 110, 110, 105, 80)),
    MegaFormV6(428, "SPECIES_BANETTE_MEGA",     "SPECIES_BANETTE",    "banette_mega",     "ITEM_BANETTITE",     "TYPE_GHOST",    "TYPE_GHOST",    "ABILITY_INSOMNIA",      "ABILITY_NONE", (64, 165, 75, 93, 83, 75)),
    MegaFormV6(429, "SPECIES_ABSOL_MEGA",       "SPECIES_ABSOL",      "absol_mega",       "ITEM_ABSOLITE",      "TYPE_DARK",     "TYPE_DARK",     "ABILITY_PRESSURE",      "ABILITY_NONE", (65, 150, 60, 115, 60, 115)),
    MegaFormV6(430, "SPECIES_GLALIE_MEGA",      "SPECIES_GLALIE",     "glalie_mega",      "ITEM_GLALITITE",     "TYPE_ICE",      "TYPE_ICE",      "ABILITY_INNER_FOCUS",   "ABILITY_NONE", (80, 120, 80, 120, 80, 100)),
    MegaFormV6(431, "SPECIES_SALAMENCE_MEGA",   "SPECIES_SALAMENCE",  "salamence_mega",   "ITEM_SALAMENCITE",   "TYPE_DRAGON",   "TYPE_FLYING",   "ABILITY_INTIMIDATE",    "ABILITY_NONE", (95, 145, 130, 120, 90, 120)),
    MegaFormV6(432, "SPECIES_METAGROSS_MEGA",   "SPECIES_METAGROSS",  "metagross_mega",   "ITEM_METAGROSSITE",  "TYPE_STEEL",    "TYPE_PSYCHIC",  "ABILITY_CLEAR_BODY",    "ABILITY_NONE", (80, 145, 150, 105, 110, 110)),
    MegaFormV6(433, "SPECIES_LATIAS_MEGA",      "SPECIES_LATIAS",     "latias_mega",      "ITEM_LATIASITE",     "TYPE_DRAGON",   "TYPE_PSYCHIC",  "ABILITY_LEVITATE",      "ABILITY_NONE", (80, 100, 120, 140, 150, 110)),
    MegaFormV6(434, "SPECIES_LATIOS_MEGA",      "SPECIES_LATIOS",     "latios_mega",      "ITEM_LATIOSITE",     "TYPE_DRAGON",   "TYPE_PSYCHIC",  "ABILITY_LEVITATE",      "ABILITY_NONE", (80, 130, 100, 160, 120, 110)),
    MegaFormV6(435, "SPECIES_VENUSAUR_MEGA",    "SPECIES_VENUSAUR",   "venusaur_mega",    "ITEM_VENUSAURITE",   "TYPE_GRASS",    "TYPE_POISON",   "ABILITY_THICK_FAT",     "ABILITY_NONE", (80, 100, 123, 122, 120, 80)),
    MegaFormV6(436, "SPECIES_CHARIZARD_MEGA_X", "SPECIES_CHARIZARD",  "charizard_mega_x", "ITEM_CHARIZARDITE_X","TYPE_FIRE",     "TYPE_DRAGON",   "ABILITY_BLAZE",         "ABILITY_NONE", (78, 130, 111, 130, 85, 100)),
    MegaFormV6(437, "SPECIES_CHARIZARD_MEGA_Y", "SPECIES_CHARIZARD",  "charizard_mega_y", "ITEM_CHARIZARDITE_Y","TYPE_FIRE",     "TYPE_FLYING",   "ABILITY_DROUGHT",       "ABILITY_NONE", (78, 104, 78, 159, 115, 100)),
    MegaFormV6(438, "SPECIES_BLASTOISE_MEGA",   "SPECIES_BLASTOISE",  "blastoise_mega",   "ITEM_BLASTOISINITE", "TYPE_WATER",    "TYPE_WATER",    "ABILITY_TORRENT",       "ABILITY_NONE", (79, 103, 120, 135, 115, 78)),
    MegaFormV6(439, "SPECIES_BEEDRILL_MEGA",    "SPECIES_BEEDRILL",   "beedrill_mega",    "ITEM_BEEDRILLITE",   "TYPE_BUG",      "TYPE_POISON",   "ABILITY_SWARM",         "ABILITY_NONE", (65, 150, 40, 15, 80, 145)),
    MegaFormV6(440, "SPECIES_PIDGEOT_MEGA",     "SPECIES_PIDGEOT",    "pidgeot_mega",     "ITEM_PIDGEOTITE",    "TYPE_NORMAL",   "TYPE_FLYING",   "ABILITY_KEEN_EYE",      "ABILITY_NONE", (83, 80, 80, 135, 80, 121)),
    MegaFormV6(441, "SPECIES_ALAKAZAM_MEGA",    "SPECIES_ALAKAZAM",   "alakazam_mega",    "ITEM_ALAKAZITE",   "TYPE_PSYCHIC",  "TYPE_PSYCHIC",  "ABILITY_TRACE",         "ABILITY_NONE", (55, 50, 65, 175, 105, 150)),
    MegaFormV6(442, "SPECIES_SLOWBRO_MEGA",     "SPECIES_SLOWBRO",    "slowbro_mega",     "ITEM_SLOWBRONITE",   "TYPE_WATER",    "TYPE_PSYCHIC",  "ABILITY_SHELL_ARMOR",   "ABILITY_NONE", (95, 75, 180, 130, 80, 30)),
    MegaFormV6(443, "SPECIES_GENGAR_MEGA",      "SPECIES_GENGAR",     "gengar_mega",      "ITEM_GENGARITE",     "TYPE_GHOST",    "TYPE_POISON",   "ABILITY_SHADOW_TAG",    "ABILITY_NONE", (60, 65, 80, 170, 95, 130)),
    MegaFormV6(444, "SPECIES_KANGASKHAN_MEGA",  "SPECIES_KANGASKHAN", "kangaskhan_mega",  "ITEM_KANGASKHANITE", "TYPE_NORMAL",   "TYPE_NORMAL",   "ABILITY_EARLY_BIRD",    "ABILITY_NONE", (105, 125, 100, 60, 100, 100)),
    MegaFormV6(445, "SPECIES_PINSIR_MEGA",      "SPECIES_PINSIR",     "pinsir_mega",      "ITEM_PINSIRITE",     "TYPE_BUG",      "TYPE_FLYING",   "ABILITY_HYPER_CUTTER",  "ABILITY_NONE", (65, 155, 120, 65, 90, 105)),
    MegaFormV6(446, "SPECIES_GYARADOS_MEGA",    "SPECIES_GYARADOS",   "gyarados_mega",    "ITEM_GYARADOSITE",   "TYPE_WATER",    "TYPE_DARK",     "ABILITY_INTIMIDATE",    "ABILITY_NONE", (95, 155, 109, 70, 130, 81)),
    MegaFormV6(447, "SPECIES_AERODACTYL_MEGA",  "SPECIES_AERODACTYL", "aerodactyl_mega",  "ITEM_AERODACTYLITE", "TYPE_ROCK",     "TYPE_FLYING",   "ABILITY_ROCK_HEAD",     "ABILITY_NONE", (80, 135, 85, 70, 95, 150)),
    MegaFormV6(448, "SPECIES_MEWTWO_MEGA_X",    "SPECIES_MEWTWO",     "mewtwo_mega_x",    "ITEM_MEWTWONITE_X",    "TYPE_PSYCHIC",  "TYPE_FIGHTING", "ABILITY_PRESSURE",      "ABILITY_NONE", (106, 190, 100, 154, 100, 130)),
    MegaFormV6(449, "SPECIES_MEWTWO_MEGA_Y",    "SPECIES_MEWTWO",     "mewtwo_mega_y",    "ITEM_MEWTWONITE_Y",    "TYPE_PSYCHIC",  "TYPE_PSYCHIC",  "ABILITY_INSOMNIA",      "ABILITY_NONE", (106, 150, 70, 194, 120, 140)),
    MegaFormV6(450, "SPECIES_AMPHAROS_MEGA",    "SPECIES_AMPHAROS",   "ampharos_mega",    "ITEM_AMPHAROSITE",   "TYPE_ELECTRIC", "TYPE_DRAGON",   "ABILITY_STATIC",        "ABILITY_NONE", (90, 95, 105, 165, 110, 45)),
    MegaFormV6(451, "SPECIES_STEELIX_MEGA",     "SPECIES_STEELIX",    "steelix_mega",     "ITEM_STEELIXITE",    "TYPE_STEEL",    "TYPE_GROUND",   "ABILITY_ROCK_HEAD",     "ABILITY_NONE", (75, 125, 230, 55, 95, 30)),
    MegaFormV6(452, "SPECIES_SCIZOR_MEGA",      "SPECIES_SCIZOR",     "scizor_mega",      "ITEM_SCIZORITE",     "TYPE_BUG",      "TYPE_STEEL",    "ABILITY_SWARM",         "ABILITY_NONE", (70, 150, 140, 65, 100, 75)),
    MegaFormV6(453, "SPECIES_HERACROSS_MEGA",   "SPECIES_HERACROSS",  "heracross_mega",   "ITEM_HERACRONITE",   "TYPE_BUG",      "TYPE_FIGHTING", "ABILITY_GUTS",          "ABILITY_NONE", (80, 185, 115, 40, 105, 75)),
    MegaFormV6(454, "SPECIES_HOUNDOOM_MEGA",    "SPECIES_HOUNDOOM",   "houndoom_mega",    "ITEM_HOUNDOOMINITE", "TYPE_DARK",     "TYPE_FIRE",     "ABILITY_EARLY_BIRD",    "ABILITY_NONE", (75, 90, 90, 140, 90, 115)),
    MegaFormV6(455, "SPECIES_TYRANITAR_MEGA",   "SPECIES_TYRANITAR",  "tyranitar_mega",   "ITEM_TYRANITARITE",  "TYPE_ROCK",     "TYPE_DARK",     "ABILITY_SAND_STREAM",   "ABILITY_NONE", (100, 164, 150, 95, 120, 71)),
]

assert len(MEGA_FORMS_39) == 39
assert [m.species_id for m in MEGA_FORMS_39] == list(range(417, 456))
assert sum(1 for m in MEGA_FORMS_39 if m.mega_species in EXACT_26_GEN3_SPECIES) == 26


def print_exact_26() -> None:
    items = [m for m in MEGA_FORMS_39 if m.mega_species in EXACT_26_GEN3_SPECIES]
    print(f"=== 26 FORMAS EXATAS (VERIFICACAO V1) — TOTAL: {len(items)} ===")
    for i, m in enumerate(items, 1):
        print(
            f"{i:2d}. {m.mega_species:24s} | id={m.species_id} | base={m.base_species:18s} "
            f"| types=({m.type1}, {m.type2}) | ab=({m.ability1}, {m.ability2})"
        )


def decode_verified_png(label: str, b64_str: str) -> bytes:
    cleaned = "".join(b64_str.split())
    raw = base64.b64decode(cleaned, validate=True)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"{label} nao e um PNG valido.")
    return raw


def decode_verified_shiny_pal() -> bytes:
    raw = base64.b64decode(MEGA_SCEPTILE_SHINY_PAL_B64, validate=True)
    actual_md5 = hashlib.md5(raw).hexdigest()
    if actual_md5 != MEGA_SCEPTILE_SHINY_PAL_MD5:
        raise ValueError(
            f"Paleta shiny embutida corrompida: md5={actual_md5}, "
            f"esperado={MEGA_SCEPTILE_SHINY_PAL_MD5}"
        )
    return raw


def camel_name(species_or_slug: str) -> str:
    clean = species_or_slug.replace("SPECIES_", "").lower()
    return "".join(part.capitalize() for part in clean.split("_"))


def extract_species_block(sp_info_text: str, species_const: str) -> str:
    pat = re.compile(rf"(\[{re.escape(species_const)}\]\s*=\s*\{{.*?\n\s*\}},?)", re.DOTALL)
    m = pat.search(sp_info_text)
    if not m:
        raise RuntimeError(f"Bloco de {species_const} nao encontrado em species_info.h")
    block = m.group(1)
    if not block.endswith(","):
        block = block + ","
    return block


def extract_jasc_pal_from_png(png_bytes: bytes) -> bytes:
    import struct
    pos = 8
    while pos + 8 <= len(png_bytes):
        length = struct.unpack(">I", png_bytes[pos : pos + 4])[0]
        ctype = png_bytes[pos + 4 : pos + 8]
        data = png_bytes[pos + 8 : pos + 8 + length]
        if ctype == b"PLTE":
            lines = ["JASC-PAL", "0100", "16"]
            for i in range(0, min(len(data), 48), 3):
                r, g, b = data[i], data[i + 1], data[i + 2]
                lines.append(f"{r} {g} {b}")
            while len(lines) < 19:
                lines.append("0 0 0")
            return ("\n".join(lines) + "\n").encode("ascii")
        pos += 12 + length
    raise ValueError("Chunk PLTE nao encontrado no PNG para gerar paleta JASC-PAL.")


def extract_coord_line(coords_text: str, base_species: str, mega_species: str, label: str) -> str:
    pat = re.compile(rf"^\s*\[{re.escape(base_species)}\]\s*=\s*\{{[^\n]+\}},?", re.MULTILINE)
    m = pat.search(coords_text)
    if not m:
        raise RuntimeError(f"Coordenada base de {base_species} nao encontrada em {label}")
    line = m.group(0).replace(f"[{base_species}]", f"[{mega_species}]", 1)
    if not line.endswith(","):
        line += ","
    return line + "\n"


def insert_before_header_endif(text: str, addition: str, label: str) -> str:
    idx = text.rfind("#endif")
    if idx == -1:
        raise RuntimeError(f"Guarda '#endif' nao encontrada em {label}")
    prefix = text[:idx]
    if prefix and not prefix.endswith("\n"):
        addition = "\n" + addition
    return prefix + addition + text[idx:]


def extract_tmhm_block(tmhm_text: str, base_species: str) -> str:
    pat = re.compile(rf"(\[{re.escape(base_species)}\]\s*=\s*\{{.*?\n\s*\}}\s*\}},)", re.DOTALL)
    m = pat.search(tmhm_text)
    if not m:
        raise RuntimeError(f"Bloco TM/HM de {base_species} nao encontrado em tmhm_learnsets.h")
    return m.group(1)


def build_mega_species_info_entry(spec: MegaFormV6, base_block: str) -> str:
    hp, atk, df, spa, spd, spe = spec.stats
    t2 = spec.type2 if spec.type2 != "TYPE_NONE" else spec.type1
    entry = base_block.replace(f"[{spec.base_species}]", f"[{spec.mega_species}]", 1)

    scalar_replacements = {
        "baseHP": str(hp),
        "baseAttack": str(atk),
        "baseDefense": str(df),
        "baseSpeed": str(spe),
        "baseSpAttack": str(spa),
        "baseSpDefense": str(spd),
    }
    for field, val in scalar_replacements.items():
        entry, count = re.subn(
            rf"(\.{field}\s*=\s*)([^\n,]+)",
            rf"\g<1>{val}",
            entry,
            count=1,
        )
        if count == 0:
            raise RuntimeError(f"Campo .{field} ausente no bloco base de {spec.base_species}")

    brace_replacements = {
        "types": f"{{ {spec.type1}, {t2} }}",
        "abilities": f"{{ {spec.ability1}, {spec.ability2} }}",
    }
    for field, val in brace_replacements.items():
        entry, count = re.subn(
            rf"(\.{field}\s*=\s*)\{{[^}}]*\}}",
            rf"\g<1>{val}",
            entry,
            count=1,
        )
        if count == 0:
            raise RuntimeError(f"Campo .{field} ausente no bloco base de {spec.base_species}")

    return entry


def insert_before_last_closing_brace(text: str, addition: str, label: str) -> str:
    idx = text.rfind("};")
    if idx == -1:
        raise RuntimeError(f"Fechamento '}}; ' nao encontrado em {label}")
    return text[:idx] + addition + text[idx:]


def ensure_trailing_comma_before_insert(text: str, insert_pos: int) -> str:
    prefix = text[:insert_pos].rstrip()
    if prefix.endswith("}") and not prefix.endswith("},"):
        brace_idx = text[:insert_pos].rfind("}")
        return text[: brace_idx + 1] + "," + text[brace_idx + 1 :]
    return text


def plan_fatia4_v6(root: Path) -> tuple[dict[Path, str], dict[Path, bytes]]:
    species_h = root / "include/constants/species.h"
    graphics_h = root / "include/graphics.h"
    species_info_h = root / "src/data/pokemon/species_info.h"
    pokemon_c = root / "src/pokemon.c"
    learnset_ptrs_h = root / "src/data/pokemon/level_up_learnset_pointers.h"
    tmhm_h = root / "src/data/pokemon/tmhm_learnsets.h"
    anim_front_c = root / "src/anim_mon_front_pics.c"
    pokemon_gfx_h = root / "src/data/graphics/pokemon.h"
    front_pic_tbl = root / "src/data/pokemon_graphics/front_pic_table.h"
    back_pic_tbl = root / "src/data/pokemon_graphics/back_pic_table.h"
    pal_tbl = root / "src/data/pokemon_graphics/palette_table.h"
    shiny_pal_tbl = root / "src/data/pokemon_graphics/shiny_palette_table.h"
    front_coords_h = root / "src/data/pokemon_graphics/front_pic_coordinates.h"
    back_coords_h = root / "src/data/pokemon_graphics/back_pic_coordinates.h"
    footprint_tbl_h = root / "src/data/pokemon_graphics/footprint_table.h"

    required = [
        species_h, graphics_h, species_info_h, pokemon_c, learnset_ptrs_h, tmhm_h,
        anim_front_c, pokemon_gfx_h, front_pic_tbl, back_pic_tbl, pal_tbl, shiny_pal_tbl,
        front_coords_h, back_coords_h, footprint_tbl_h,
    ]
    for path in required:
        if not path.exists():
            raise FileNotFoundError(f"Arquivo obrigatorio nao encontrado: {path}")

    texts: dict[Path, str] = {p: p.read_text(encoding="utf-8") for p in required}
    binaries: dict[Path, bytes] = {}

    if ANCHOR_SPECIES_LAST_DEFINE not in texts[species_h]:
        raise RuntimeError(f"Ancora ausente em species.h: {ANCHOR_SPECIES_LAST_DEFINE}")
    has_pre = ANCHOR_NUM_SPECIES_PRE in texts[species_h]
    has_post = ANCHOR_NUM_SPECIES_POST in texts[species_h]
    if not has_pre and not has_post:
        raise RuntimeError("Ancora NUM_SPECIES ausente em species.h.")
    if ANCHOR_MEGA_TABLE_END not in texts[pokemon_c]:
        raise RuntimeError(f"Ancora gMegaEvolutionTable ausente em src/pokemon.c: {ANCHOR_MEGA_TABLE_END}")
    if ANCHOR_DEX_MAP not in texts[pokemon_c]:
        raise RuntimeError(f"Ancora dex map ausente em src/pokemon.c: {ANCHOR_DEX_MAP}")

    for spec in MEGA_FORMS_39:
        if spec.back_b64:
            binaries[root / f"graphics/pokemon/{spec.slug}/back.png"] = decode_verified_png(f"{spec.mega_species}_BACK", spec.back_b64)
        if spec.front_b64:
            binaries[root / f"graphics/pokemon/{spec.slug}/anim_front.png"] = decode_verified_png(f"{spec.mega_species}_FRONT", spec.front_b64)
            pal_bytes = extract_jasc_pal_from_png(binaries[root / f"graphics/pokemon/{spec.slug}/anim_front.png"])
            binaries[root / f"graphics/pokemon/{spec.slug}/normal.pal"] = pal_bytes
            binaries[root / f"graphics/pokemon/{spec.slug}/shiny.pal"] = decode_verified_shiny_pal()

    # Guarda M4/M5: se graphics/pokemon/sceptile_mega/shiny.pal ja existe, o
    # conteudo tem que ser um dos dois estados conhecidos — o placeholder da
    # v5 (copia da normal.pal) ou a paleta real (que a v6 e a F5 escrevem).
    # Qualquer outro conteudo aborta na pre-validacao (fail-high), sem escrita.
    shiny_pal_path = root / "graphics/pokemon/sceptile_mega/shiny.pal"
    if shiny_pal_path.exists():
        existing_md5 = hashlib.md5(shiny_pal_path.read_bytes()).hexdigest()
        if existing_md5 not in (MEGA_SCEPTILE_SHINY_PAL_MD5, MEGA_SCEPTILE_SHINY_PLACEHOLDER_MD5):
            raise RuntimeError(
                f"shiny.pal do Mega Sceptile com conteudo inesperado: md5={existing_md5} "
                f"(esperado {MEGA_SCEPTILE_SHINY_PAL_MD5} ou placeholder {MEGA_SCEPTILE_SHINY_PLACEHOLDER_MD5}). Abortando."
            )

    # 1. include/constants/species.h (417..455 e NUM_SPECIES = (SPECIES_TYRANITAR_MEGA + 1))
    sp_h = texts[species_h]
    defines_to_add = [
        f"#define {spec.mega_species} {spec.species_id}"
        for spec in MEGA_FORMS_39
        if not re.search(rf"^\s*#define\s+{re.escape(spec.mega_species)}\b", sp_h, flags=re.MULTILINE)
    ]
    if defines_to_add:
        sp_h = sp_h.replace(
            ANCHOR_SPECIES_LAST_DEFINE,
            ANCHOR_SPECIES_LAST_DEFINE + "\n" + "\n".join(defines_to_add),
            1,
        )
    if has_pre:
        sp_h = sp_h.replace(ANCHOR_NUM_SPECIES_PRE, ANCHOR_NUM_SPECIES_POST, 1)
    texts[species_h] = sp_h

    # 2. src/data/pokemon/species_info.h (com virgula garantida antes da primeira entrada nova)
    sp_info = texts[species_info_h]
    new_info_entries: list[str] = []
    for spec in MEGA_FORMS_39:
        if re.search(rf"\[{re.escape(spec.mega_species)}\]\s*=", sp_info):
            continue
        base_block = extract_species_block(sp_info, spec.base_species)
        new_info_entries.append(build_mega_species_info_entry(spec, base_block))
    if new_info_entries:
        end_idx = sp_info.rfind("};")
        if end_idx == -1:
            raise RuntimeError("Fim da tabela gSpeciesInfo ('};') nao encontrado em species_info.h")
        sp_info = ensure_trailing_comma_before_insert(sp_info, end_idx)
        end_idx = sp_info.rfind("};")
        sp_info = sp_info[:end_idx] + "\n".join(new_info_entries) + "\n" + sp_info[end_idx:]
    texts[species_info_h] = sp_info

    # 3. src/pokemon.c (gMegaEvolutionTable e dex map)
    pk_c = texts[pokemon_c]
    for spec in MEGA_FORMS_39:
        mega_row = f"    {{ {spec.stone}, {spec.base_species}, {spec.mega_species} }},"
        # Upgrade v5 -> v6: a v5 escreveu a linha com o nome errado da pedra.
        # Se a linha errada existir, troca pela correta (ou a remove, se a
        # correta ja estiver la) em vez de inserir uma segunda linha.
        wrong_stone = V5_WRONG_STONE_NAMES.get(spec.stone)
        wrong_row = (
            f"    {{ {wrong_stone}, {spec.base_species}, {spec.mega_species} }},"
            if wrong_stone is not None
            else None
        )
        if wrong_row is not None and wrong_row in pk_c:
            if mega_row in pk_c:
                pk_c = pk_c.replace(wrong_row + "\n", "", 1)
            else:
                pk_c = pk_c.replace(wrong_row, mega_row, 1)
        elif mega_row not in pk_c:
            tbl_start = pk_c.find(ANCHOR_MEGA_TABLE_END)
            tbl_end = pk_c.find("};", tbl_start)
            if tbl_end == -1:
                raise RuntimeError("Fechamento de gMegaEvolutionTable nao encontrado em src/pokemon.c")
            pk_c = ensure_trailing_comma_before_insert(pk_c, tbl_end)
            tbl_end = pk_c.find("};", tbl_start)
            pk_c = pk_c[:tbl_end] + mega_row + "\n" + pk_c[tbl_end:]

        dex_row = f"    [{spec.mega_species} - 1] = NATIONAL_DEX_{spec.base_species.replace('SPECIES_', '')},"
        if dex_row not in pk_c:
            pk_c = pk_c.replace(ANCHOR_DEX_MAP, ANCHOR_DEX_MAP + "\n" + dex_row, 1)
    texts[pokemon_c] = pk_c

    # 4. level_up_learnset_pointers.h e tmhm_learnsets.h
    ls_h = texts[learnset_ptrs_h]
    tm_h = texts[tmhm_h]
    for spec in MEGA_FORMS_39:
        base_camel = camel_name(spec.base_species)
        ls_row = f"    [{spec.mega_species}] = s{base_camel}LevelUpLearnset,"
        if f"[{spec.mega_species}]" not in ls_h:
            idx_ls = ls_h.rfind("};")
            if idx_ls == -1:
                raise RuntimeError("Fechamento '};' nao encontrado em level_up_learnset_pointers.h")
            ls_h = ensure_trailing_comma_before_insert(ls_h, idx_ls)
            idx_ls = ls_h.rfind("};")
            ls_h = ls_h[:idx_ls] + ls_row + "\n" + ls_h[idx_ls:]

        if f"[{spec.mega_species}]" not in tm_h:
            base_tm_block = extract_tmhm_block(tm_h, spec.base_species)
            mega_tm_block = base_tm_block.replace(f"[{spec.base_species}]", f"[{spec.mega_species}]", 1)
            idx_tm = tm_h.rfind("};")
            if idx_tm == -1:
                raise RuntimeError("Fechamento '};' nao encontrado em tmhm_learnsets.h")
            tm_h = ensure_trailing_comma_before_insert(tm_h, idx_tm)
            idx_tm = tm_h.rfind("};")
            tm_h = tm_h[:idx_tm] + mega_tm_block + "\n" + tm_h[idx_tm:]
    texts[learnset_ptrs_h] = ls_h
    texts[tmhm_h] = tm_h

    # 5. include/graphics.h, src/anim_mon_front_pics.c, src/data/graphics/pokemon.h,
    #    4 tabelas de sprite (dentro de }; e com guardas por macro sem colchetes),
    #    coords e footprint_table.h
    inc_gfx = texts[graphics_h]
    anim_c = texts[anim_front_c]
    gfx_h = texts[pokemon_gfx_h]

    for spec in MEGA_FORMS_39:
        mega_camel = camel_name(spec.slug)
        sym_front = f"gMonFrontPic_{mega_camel}"
        sym_back = f"gMonBackPic_{mega_camel}"
        sym_pal = f"gMonPalette_{mega_camel}"
        sym_shiny = f"gMonShinyPalette_{mega_camel}"

        externs = [
            f"extern const u32 {sym_front}[];",
            f"extern const u32 {sym_back}[];",
            f"extern const u32 {sym_pal}[];",
            f"extern const u32 {sym_shiny}[];",
        ]
        missing_externs = [ex for ex in externs if ex not in inc_gfx]
        if missing_externs:
            inc_gfx = insert_before_header_endif(inc_gfx, "\n".join(missing_externs) + "\n", "include/graphics.h")

        front_incbin = f'const u32 {sym_front}[] = INCBIN_U32("graphics/pokemon/{spec.slug}/anim_front.4bpp.lz");'
        if front_incbin not in anim_c:
            anim_c = anim_c + ("\n" if not anim_c.endswith("\n") else "") + front_incbin + "\n"

        gfx_incbins = [
            f'const u32 {sym_back}[] = INCBIN_U32("graphics/pokemon/{spec.slug}/back.4bpp.lz");',
            f'const u32 {sym_pal}[] = INCBIN_U32("graphics/pokemon/{spec.slug}/normal.gbapal.lz");',
            f'const u32 {sym_shiny}[] = INCBIN_U32("graphics/pokemon/{spec.slug}/shiny.gbapal.lz");',
        ]
        missing_gfx = [line for line in gfx_incbins if line not in gfx_h]
        if missing_gfx:
            gfx_h = gfx_h + ("\n" if not gfx_h.endswith("\n") else "") + "\n".join(missing_gfx) + "\n"

        tag = spec.mega_species.replace("SPECIES_", "")
        front_macro = f"SPECIES_SPRITE({tag},"
        if front_macro not in texts[front_pic_tbl]:
            line = f"    SPECIES_SPRITE({tag}, {sym_front}),\n"
            texts[front_pic_tbl] = insert_before_last_closing_brace(texts[front_pic_tbl], line, "front_pic_table.h")

        back_macro = f"SPECIES_SPRITE({tag},"
        if back_macro not in texts[back_pic_tbl]:
            line = f"    SPECIES_SPRITE({tag}, {sym_back}),\n"
            texts[back_pic_tbl] = insert_before_last_closing_brace(texts[back_pic_tbl], line, "back_pic_table.h")

        pal_macro = f"SPECIES_PAL({tag},"
        if pal_macro not in texts[pal_tbl]:
            line = f"    SPECIES_PAL({tag}, {sym_pal}),\n"
            texts[pal_tbl] = insert_before_last_closing_brace(texts[pal_tbl], line, "palette_table.h")

        shiny_macro = f"SPECIES_SHINY_PAL({tag},"
        if shiny_macro not in texts[shiny_pal_tbl]:
            line = f"    SPECIES_SHINY_PAL({tag}, {sym_shiny}),\n"
            texts[shiny_pal_tbl] = insert_before_last_closing_brace(texts[shiny_pal_tbl], line, "shiny_palette_table.h")

        if f"[{spec.mega_species}]" not in texts[front_coords_h]:
            line = extract_coord_line(texts[front_coords_h], spec.base_species, spec.mega_species, "front_pic_coordinates.h")
            texts[front_coords_h] = insert_before_last_closing_brace(texts[front_coords_h], line, "front_pic_coordinates.h")

        if f"[{spec.mega_species}]" not in texts[back_coords_h]:
            line = extract_coord_line(texts[back_coords_h], spec.base_species, spec.mega_species, "back_pic_coordinates.h")
            texts[back_coords_h] = insert_before_last_closing_brace(texts[back_coords_h], line, "back_pic_coordinates.h")

        if f"[{spec.mega_species}]" not in texts[footprint_tbl_h]:
            base_camel = camel_name(spec.base_species)
            line = f"    [{spec.mega_species}] = gMonFootprint_{base_camel},\n"
            texts[footprint_tbl_h] = insert_before_last_closing_brace(texts[footprint_tbl_h], line, "footprint_table.h")

    texts[graphics_h] = inc_gfx
    texts[anim_front_c] = anim_c
    texts[pokemon_gfx_h] = gfx_h
    return texts, binaries


def main() -> int:
    parser = argparse.ArgumentParser(description="Fatia 4 v6 (39 novas Megas, 417-455).")
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Valida e planeja sem escrever no disco.")
    parser.add_argument("--print-26", action="store_true", help="Exibe exatamente as 26 formas da v1.")
    args = parser.parse_args()

    if args.print_26:
        print_exact_26()
        return 0

    try:
        texts, binaries = plan_fatia4_v6(args.root)
    except Exception as exc:
        print(f"[ERRO] Falha na pre-validacao: {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[DRY-RUN OK] {len(texts)} arquivo(s) de codigo e {len(binaries)} sprite(s) planejados sem escrita.")
        return 0

    for path, content in texts.items():
        path.write_text(content, encoding="utf-8")
    for bpath, raw in binaries.items():
        bpath.parent.mkdir(parents=True, exist_ok=True)
        bpath.write_bytes(raw)
    print("[OK] Fatia 4 v6 aplicada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
