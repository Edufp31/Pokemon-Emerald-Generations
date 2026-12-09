#!/usr/bin/env python3
"""
apply_lote6_battle_water_18.py — Pokemon-Emerald-Generations (1.8, Lote 6 — WATER (fundo de batalha na agua))

O que este script faz:
- Embute em base64 os 5 arquivos verificados do Lote 6 — WATER (fundo de batalha na agua):
  graphics/battle_terrain/water/{tiles.png, map.bin, palette.pal,
  anim_tiles.png, anim_map.bin}.
- Fontes (SHAs-256 conferidos nos manifestos antes de embutir):
  - graphics/battle_terrain/water/tiles.png: SHA-256 9029cb5c7a1c0cadb7ffd3c422e6c3ea94ab3d6161e3b590d6e9fabc850869a8 (lote6 SHA256SUMS.txt)
  - graphics/battle_terrain/water/map.bin: SHA-256 e156020529a83ec374aaf55c828cf324000bd96d7509dd560031791708643335 (lote-mapas-vram, ordem VRAM — L9)
  - graphics/battle_terrain/water/palette.pal: SHA-256 c5a233c7396d2306b30b1f89ca4e04cc73cae9363994a2c34cd4d700a28e42ac (lote6 SHA256SUMS.txt)
  - graphics/battle_terrain/water/anim_tiles.png: SHA-256 b2519dd6f450a401ae546fc57fc3efd77d98a71acab84da27453fb102938b386 (lote-anim18 VERIFICACAO.md)
  - graphics/battle_terrain/water/anim_map.bin: SHA-256 37c88fdcf322f23a371ade999e5cd8e43aba78d2942147397761247293cf464e (lote-anim18 VERIFICACAO.md)
- O mapa instalado e o arquivo em ORDEM VRAM (grafica-18/lote-mapas-vram/),
  nao o original row-major (L9 — ETAPA3-18-RELATORIO.md, secao (b)).
- A paleta .jasc-pal e instalada byte a byte como palette.pal.
- NAO instala nenhum PNG de plataforma: as plataformas fazem parte do mapa;
  o build nao referencia arquivo de plataforma (ver VERIFICACAO-LOTES567.md).
- NAO toca em groudon.pal / kyogre.pal / palette2.pal / palette4.pal /
  palette5.pal / battle_frontier.pal (paletas de chefes/lideres/Frontier).
- Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: verifica se os 5 arquivos ja estao no lugar e byte-identicos
    (exit 0) ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida TODOS os destinos antes de escrever
    qualquer coisa. Cada destino pode estar em um de tres estados:
      (a) ausente -> escreve;
      (b) byte-identico ao embutido -> no-op;
      (c) byte-identico ao arquivo VANILLA original da base (pin
          ff218fcf18679e87e61a2b2523c83aa9e3f0df69, MD5 em VANILLA_MD5) ->
          sobrescreve (e a substituicao pretendida: os 5 arquivos ja
          existem na base como vanilla e sao trocados pelos do lote).
    Qualquer outro estado (arquivo existente que nao e nem o embutido nem
    o vanilla conhecido, ex.: corrompido ou editado a mao) = fail-high:
    aborta sem escrever nada. Assim o apply funciona na base fresca e o
    teste de conflito (corromper 1 destino apos instalar) falha como deve.
    Cria diretorios faltantes e confere o MD5 de cada arquivo escrito.
- Idempotente: segunda execucao e no-op (exit 0).
- Nao altera src/, include/, workflows ou qualquer outro arquivo fora dos
  5 assets.
- Padrao copiado de apply_mega_fatia5_assets.py (estrutura, nao importado).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str]] = {
    "graphics/battle_terrain/water/tiles.png": (
        "b371b7cc54187a498d932a679916531d",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAHFjAMK04URW8gYIsz"
        "fqRPnrxxvs+X192+6Ofc8uvw+PIoU3A9cIlclKSTvcMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAADAu5sjAAAAAXRSTlMAQObYZgAAA2pJREFUeJztmO2SoyAQRbU2mYlRzPu/7Qr0"
        "heYqoklmM1Xb5w8RgT58Gu064dLgW+iFLwHXKIcfKNBPk3PzPEv64Ha7swKTAAFco9wkQkgXQx/a"
        "XWL6IN/zAqMAASeg3Di6ILRkQdTreMGQCn0sO46nBR4CBGYB5R6PKLhkBTFMVLzb9+hAdQSuAgIg"
        "8E3YE9CCKV/KZcGy/tMC6EntGhq+zR8RwH1ccwDO/70C5e2vKhDh/J7YXsL1CB3foHOmKTARpwV4"
        "X2OfAjSMmeCAjmiNSIw2TaPUDyMQexYroCE0rwWGYVgJzIScQxNSaCBFN9HTDosu9NWFYzsQNeYZ"
        "gfwCPCKA/Zj2ZejDcgBJWhWQeCu0gIcFeNWvEAukVYHUg3SEII2cEMgH0lgOh8/QAr5dJbDdASxO"
        "FiinKlIXiD9ze/lp2n0TrW1zFm6fUQJ3z+cEMMTVfRsTnfJy2ORlgdgPmbOpSN8gMAzdjcCiRJFX"
        "Bbj9ko8L3G4VAedieHVwnBWg86MqwAcNTsUYHgJEKSAnppyc0h6KxlbDSISiLLY6B5jW4xX8eRII"
        "3CW5S3KX5P5vBJahwE5MqQzROwT0dOC3EvAP2fioven0jQIe7C78TgII+arAlogPtFfO319tQwZD"
        "5itxit/6moe9JpB2QUuAd4O+5nRrKloj1RRoDXmt4cMCrcXDFc4KtOr9LgG96HgKjk2Jc2ir1s6h"
        "EdD7Vfdsb1tJfNdqZyWAAwIZV4Ir0PYKqeyC4kvJUU4LDAJ08nX8Y6yKrt6MnxLgA6W8zvn8raj1"
        "mo76Lwpc1EmnBdbvF1Q90fw49dOYwEcEZKGEd8mjArToKn9Wv+qvYvwlxYf3KQSClP/wioawvzlA"
        "DJ+320BsBt8QiOEh4MI2cfg7zv+G/etJzPMCTn2C5T8ceQQ4YI3uoo9Ql/Yresj7PX2c3p+Co+Hz"
        "FDyLy1MicytHMh9o8sLlOuZIgK1pVUUKkMGx/Yp3OwLYGbIYl7nNDV6QF6B8HlJkbnQ+bru9Edhq"
        "WN9GL4p8l/Ny/kogzznD5dBufISsAyFfVxKFIr8yQy2Bqyur6a/guplHucjSKOR8HrGjAlce1tpc"
        "s/iV8nnEzggUgbBCGwJpmnHFI1YVMAzDMAzDMAzDMAzDMAzDMAzDMAzDMAzDMAzjv+cvcNO/vuCP"
        "vlUAAAAASUVORK5CYII=",
    ),
    "graphics/battle_terrain/water/map.bin": (
        "6d111bbac9f9a275c1b253f93710ae06",
        "BSAFIDAgMyQvJAUgBSAFIAUgBSAFIBUgISQVJC0gICAgIC4kLCQFIAUgFSAhJBUkBSAFIAUgBSAy"
        "IDEkBSAFICgoFygXKBcoJiwHIAcgHygUKBQoHywHIAcgByAnKBYoFigWKB4sByAHIAcgByAkKCso"
        "FCgUKCUsByAeKCooKSwCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgC"
        "OAI4AjgCOAI4AjgCOAI4AjgCOAI4ATAJMEg0ATABMAEwATABMAEwCTBINAEwATABMAEwDTgcNBs0"
        "DjQKNAYwBjAGMAYwBjAKMA4wGjAdMA08ATABMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDhV"
        "OAwwETgTOBI8CzwIOBg4GTgIOAg4CzgSOBM8ETwMNFQ8ATADOAM4AzgDOAM4AzgDOAM4AzgDOAM4"
        "AzgDOAM4AzgDOAM4RjhGOEY4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4ATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMBA4Pkw5SDlI"
        "AjgCOAI4AjgQOD5MOUg5SAI4AjgCOAI4EDg+TDlIOUgCOAI4AjgCOBA4Pkw5SDlIAjgCOAI4AjgB"
        "MDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PEkw"
        "ZjRlNGI0BDhASENIQkwEOAQ4BDgEOAQ4QEhDSEJMBDgEOAQ4BDgEOEBIQ0hCTAQ4BDgEOAQ4BDhA"
        "SENIQkwjOFs4XDhaPDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4"
        "ODwBMDc4NDg4PAEwNzg0ODg8ATBqOGw0azRnPAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgC"
        "OAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4VjhdOF44UTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4"
        "NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PA84PUw8TDlIAzgDOAM4AzgPOD1MPEw5"
        "SAM4AzgDOAM4Dzg9TDxMOUgDOAM4AzgDOA84PUw8TDlIAzgDOAM4Azg3ODQ4ODwBMDc4NDg4PAEw"
        "Nzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwATANOBw0GzQO"
        "NAo0BjAGMAYwBjAGMAowDjAaMB0wDTwBMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMEc4"
        "DDAROBM4EjwLPAg4GDgZOAg4CDgLOBI4EzwRPAw0RzwBMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATBTOFg4WThXOEQ4RDhEOEQ4TzxOOE08ATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwAjhBSD1MPEwCOAI4AjgCOAI4QUg9TDxMAjgCOAI4AjgCOEFIPUw8TAI4AjgC"
        "OAI4AjhBSD1MPEwCOAI4AjgCOAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4"
        "NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgE"
        "OAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4CTA7RDpAOkABMAEwATABMAkwO0Q6QDpA"
        "ATABMAEwATAJMDtEOkA6QAEwATABMAEwCTA7RDpAOkABMAEwATABMDc4NDg4PAEwNzg0ODg8ATA3"
        "ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwZDA0ODg8ATACOAI4AjgCOAI4"
        "AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjhhOGk4bTRoPGA8ATA2"
        "ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4"
        "Ujw1PAEwOkA/QDtEATABMAEwATABMDpAP0A7RAEwATABMAEwATA6QD9AO0QBMAEwATABMAEwOkA/"
        "QDtEATABMAEwATADOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4"
        "AzgDOAM4AzgDOAM4AzgDOAM4Nzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwB"
        "MDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMEkwYzRfNFA0ATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAiOExIS0xKTAI4AjgCOAI4AjhFSD5MOUgC"
        "OAI4AjgCOAI4RUg+TDlIAjgCOAI4AjgCOEVIPkw5SAI4AjgCOAI4ATA2ODQ4NTwBMDY4NDg1PAEw"
        "Njg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAFIAUg"
        "MCAzJC8kBSAFIAUgBSAFIAUgFSAhJBUkLSAgICAgLiQsJAUgBSAVICEkFSQFIAUgBSAFIDIgMSQF"
        "IAUgKCgXKBcoFygmLAcgByAfKBQoFCgfLAcgByAHICcoFigWKBYoHiwHIAcgByAHICQoKygUKBQo"
        "JSwHIB4oKigpLAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgC"
        "OAI4AjgCOAI4AjgCOAI4AjgBMAkwSDQBMAEwATABMAEwATAJMEg0ATABMAEwATANOBw0GzQONAo0"
        "BjAGMAYwBjAGMAowDjAaMB0wDTwBMAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0OFU4DDAR"
        "OBM4EjwLPAg4GDgZOAg4CDgLOBI4EzwRPAw0VDwBMAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4"
        "AzgDOAM4AzhGOEY4RjgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgBMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwEDg+TDlIOUgCOAI4"
        "AjgCOBA4Pkw5SDlIAjgCOAI4AjgQOD5MOUg5SAI4AjgCOAI4EDg+TDlIOUgCOAI4AjgCOAEwNjg0"
        "ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8STBmNGU0"
        "YjQEOEBIQ0hCTAQ4BDgEOAQ4BDhASENIQkwEOAQ4BDgEOAQ4QEhDSEJMBDgEOAQ4BDgEOEBIQ0hC"
        "TCM4WzhcOFo8Nzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEw"
        "Nzg0ODg8ATA3ODQ4ODwBMGo4bDRrNGc8AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgC"
        "OAI4AjgCOAI4AjgCOAI4AjgCOAI4AjhWOF04XjhRPAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEw"
        "Njg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8Dzg9TDxMOUgDOAM4AzgDOA84PUw8TDlIAzgD"
        "OAM4AzgPOD1MPEw5SAM4AzgDOAM4Dzg9TDxMOUgDOAM4AzgDODc4NDg4PAEwNzg0ODg8ATA3ODQ4"
        "ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATABMA04HDQbNA40CjQG"
        "MAYwBjAGMAYwCjAOMBowHTANPAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwRzgMMBE4"
        "EzgSPAs8CDgYOBk4CDgIOAs4EjgTPBE8DDRHPAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMFM4WDhZOFc4RDhEOEQ4RDhPPE44TTwBMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATACOEFIPUw8TAI4AjgCOAI4AjhBSD1MPEwCOAI4AjgCOAI4QUg9TDxMAjgCOAI4AjgC"
        "OEFIPUw8TAI4AjgCOAI4ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEw"
        "Njg0ODU8ATA2ODQ4NTwBMDY4NDg1PAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgE"
        "OAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgEOAQ4BDgJMDtEOkA6QAEwATABMAEwCTA7RDpAOkABMAEw"
        "ATABMAkwO0Q6QDpAATABMAEwATAJMDtEOkA6QAEwATABMAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4"
        "PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATBkMDQ4ODwBMAI4AjgCOAI4AjgCOAI4"
        "AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOAI4AjgCOGE4aThtNGg8YDwBMDY4NDg1"
        "PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjhSPDU8"
        "ATA6QD9AO0QBMAEwATABMAEwOkA/QDtEATABMAEwATABMDpAP0A7RAEwATABMAEwATA6QD9AO0QB"
        "MAEwATABMAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4AzgDOAM4"
        "AzgDOAM4AzgDOAM4Azg3ODQ4ODwBMDc4NDg4PAEwNzg0ODg8ATA3ODQ4ODwBMDc4NDg4PAEwNzg0"
        "ODg8ATA3ODQ4ODwBMDc4NDg4PAEwSTBjNF80UDQBMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMCI4TEhLTEpMAjgCOAI4AjgCOEVIPkw5SAI4AjgC"
        "OAI4AjhFSD5MOUgCOAI4AjgCOAI4RUg+TDlIAjgCOAI4AjgBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4"
        "NTwBMDY4NDg1PAEwNjg0ODU8ATA2ODQ4NTwBMDY4NDg1PAEwNjg0ODU8ATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMA==",
    ),
    "graphics/battle_terrain/water/palette.pal": (
        "e58d8225e74e1172c05c08f355b24268",
        "SkFTQy1QQUwKMDEwMAo0OAowIDAgMAo3IDIyIDQ4CjEyIDQzIDc4CjIwIDY5IDExMQozMiA5NiAx"
        "MzkKNTEgMTI2IDE2NAo3OSAxNTggMTg4CjExMyAxOTAgMjA3CjE1MSAyMTUgMjIxCjE5MCAyMzIg"
        "MjMxCjIyMCAyNDIgMjM1CjI0MCAyNDggMjQyCjQwIDgzIDExMgo2MSAxMTIgMTM3CjkyIDE0OCAx"
        "NjQKMTQ3IDE4OSAxOTUKMCAwIDAKMyAyMiA1NQo0IDQ2IDkxCjcgNzcgMTI4CjEyIDEwOCAxNjAK"
        "MTkgMTM3IDE4OAozMCAxNjIgMjA1CjU3IDE4NSAyMTgKOTQgMjAyIDIyNQoxMzMgMjE1IDIyOQox"
        "NzcgMjI4IDIzMwoyMDggMjM4IDIzOAo2OCA3NSA4OAo5NiAxMDUgMTE1CjEzNyAxNDMgMTQ2CjE4"
        "NCAxODQgMTc0CjAgMCAwCjQgNDMgNzgKOCA3NyAxMjAKMTUgMTE2IDE1NwozNCAxNTQgMTg0CjY3"
        "IDE5MCAyMDgKMTE1IDIxNyAyMjIKMTcwIDIzNiAyMzIKMjIyIDI0OCAyNDEKMjQ3IDI1MyAyNDgK"
        "ODcgMTQ5IDE3Ngo1OCAxMTkgMTU1CjIzOCAyMTAgMTU5CjIxMyAxNzggMTE5CjE2OCAxMzkgMTAx"
        "CjExMCAxMDUgMTAwCg==",
    ),
    "graphics/battle_terrain/water/anim_tiles.png": (
        "c9bd25ba8994bdd9cb9022d0bea6c7c6",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAHFjAMK04URW8gYIsz"
        "fqRPnrxxvs+X192+6Ofc8uvw+PIoU3A9cIlclKSTvcMAAAADFjcELlsHTYAMbKATibweos05udpe"
        "yuGF1+Wx5OnQ7u5ES1hgaXOJj5K4uK4AAAAEK04ITXgPdJ0imrhDvtBz2d6q7Oje+PH3/fhXlbA6"
        "d5vu0p/Vsneoi2VuaWQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAADlmZT+AAABI0lEQVR4nO3V2w6DIBBFUZNq0weS+f+/rchFOoCCmrZp93oo8TJy"
        "RKDDoNwUff0o/dzq848GmBzx7dQd4OHdvb4AIqM4o2fPhjYNoPvJ3sLeFNrmALKyR2a2NQJpP/GG"
        "ccde92YxBxD7uwSJL7WlK0DpOPQvMUYciSXcZQFqhVLhLhpz6QjsTgA1F6zmAO3cWFcCymZp4sw+"
        "87Lc9kfo+gBLhDMBwj5g22MBhhhAWgKUvkucA72TJHaYzvb0vA9YXBVDPtmLAaQQQBfqnS8NUFuW"
        "tqoSIC9IA6RtKNQ73xpge1kWA5QKQrDaJ3B3rTufHpniJxCTL9+r//e7fUWA7H/53QE+OgItGwkB"
        "fjsAAAAAAAAAAAAAAAAAAAAAAAAAgL/3BBVsIZXZMttRAAAAAElFTkSuQmCC",
    ),
    "graphics/battle_terrain/water/anim_map.bin": (
        "4e67ac4d3ffafad0a4839b50a1e60878",
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFIAkwDSANI"
        "BEgESARIBEgBSAJMA0gDSARIBEgESARIAUgCTANIA0gESARIBEgESAFIAkwDSANIBEgESARIBEgA"
        "AAVIBkgHTAAABUgGSAdMAAAFSAZIB0wAAAVIBkgHTAAABUgGSAdMAAAFSAZIB0wAAAVIBkgHTAhA"
        "CUQKRAtEDEgNSA5ID0wMSAxIDEgMSAxIDUgOSA9MDEgMSAxIDEgMSA1IDkgPTAxIDEgMSAxIDEgN"
        "SA5ID0wQSBFIEkgTTBRIBkgVTAAAFEgGSBVMAAAUSAZIFUwAABRIBkgVTAAAFEgGSBVMAAAUSAZI"
        "FUwAABRIBkgVTAAAFEgGSBVMAAAWSBdEGEQZTARIBEgESARIBEgESARIBEgESARIBEgESARIBEgE"
        "SARIBEgESARIBEgESARIBEgESARIBEgESARIGkgbSBxIHUwAAAVIBkgHTAAABUgGSAdMAAAFSAZI"
        "B0wAAAVIBkgHTAAABUgGSAdMAAAFSAZIB0wAAAVIBkgHTB5IH0wgTANIBEgESARIBEgeSB9MIEwD"
        "SARIBEgESARIHkgfTCBMA0gESARIBEgESB5IH0wgTANIBEgESARIBEgAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=",
    ),
}

# MD5 dos 5 arquivos VANILLA originais da base (pin ff218fcf...).
# Um destino so pode ser sobrescrito se bater com o embutido (no-op)
# ou com este MD5 vanilla; qualquer outro conteudo = fail-high.
VANILLA_MD5: dict[str, str] = {
    "graphics/battle_terrain/water/tiles.png": "4edc326340be627edcbf6fe67cfce4e5",
    "graphics/battle_terrain/water/map.bin": "f93173d8ffb0748124b2810c5bfdc9ed",
    "graphics/battle_terrain/water/palette.pal": "51aa5005745ed044baf69c47894ac879",
    "graphics/battle_terrain/water/anim_tiles.png": "d0715e9b8d8c5110b1a33690af82ddbb",
    "graphics/battle_terrain/water/anim_map.bin": "27f041b0f133e2a498ce454d53882d82",
}


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def decode_and_verify(rel_path: str, expected_md5: str, b64_data: str) -> bytes:
    raw = base64.b64decode(b64_data, validate=True)
    actual_md5 = md5_bytes(raw)
    if actual_md5 != expected_md5:
        raise RuntimeError(
            f"Corrupcao interna em {rel_path}: md5={actual_md5}, esperado={expected_md5}"
        )
    return raw


def cmd_check(root: Path) -> int:
    missing: list[str] = []
    mismatched: list[str] = []
    for rel_path, (expected_md5, _) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            missing.append(rel_path)
        else:
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 != expected_md5:
                mismatched.append(f"{rel_path} (atual={actual_md5}, esperado={expected_md5})")
    if not missing and not mismatched:
        print(f"[CHECK OK] Todos os {len(ASSETS)} arquivos estao presentes e byte-identicos.")
        return 0
    for m in missing:
        print(f"[FALTANDO] {m}", file=sys.stderr)
    for mm in mismatched:
        print(f"[DIVERGENTE] {mm}", file=sys.stderr)
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    # Fase 1 — decodificar e validar TODOS os embutidos antes de tocar no disco.
    decoded: dict[str, bytes] = {}
    for rel_path, (expected_md5, b64_data) in ASSETS.items():
        decoded[rel_path] = decode_and_verify(rel_path, expected_md5, b64_data)

    # Fase 2 — classificar TODOS os destinos antes de escrever qualquer coisa.
    to_write: list[tuple[Path, str, bytes]] = []
    already_ok = 0
    to_overwrite: list[str] = []
    for rel_path, (expected_md5, _) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            to_write.append((dest, expected_md5, decoded[rel_path]))
            continue
        actual_md5 = md5_bytes(dest.read_bytes())
        if actual_md5 == expected_md5:
            already_ok += 1
            continue
        if actual_md5 == VANILLA_MD5[rel_path]:
            to_overwrite.append(rel_path)
            to_write.append((dest, expected_md5, decoded[rel_path]))
            continue
        print(
            f"[ERRO] Arquivo existente diverge do embutido e do vanilla conhecido: {rel_path} "
            f"(atual={actual_md5}, esperado={expected_md5}, vanilla={VANILLA_MD5[rel_path]}). "
            "Abortando sem escrever nada.",
            file=sys.stderr,
        )
        return 1

    if dry_run:
        for dest, _, _ in to_write:
            print(f"[DRY-RUN] Escreveria {dest.relative_to(root)}")
        print(
            f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos "
            f"({len(to_overwrite)} sobrescrevendo vanilla), "
            f"{already_ok} ja identico(s)."
        )
        return 0

    for dest, expected_md5, raw in to_write:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        written_md5 = md5_bytes(dest.read_bytes())
        if written_md5 != expected_md5:
            print(
                f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
                f"md5={written_md5}, esperado={expected_md5}",
                file=sys.stderr,
            )
            return 1

    print(
        f"[OK] {len(to_write)} arquivo(s) escrito(s) e verificados "
        f"({len(to_overwrite)} sobrescrevendo vanilla), "
        f"{already_ok} ja identico(s) (no-op)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lote 6: integra os 5 assets do terreno water (1.8)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se os 5 arquivos estao corretos.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
