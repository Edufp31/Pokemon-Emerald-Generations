#!/usr/bin/env python3
"""
apply_lote5_battle_cave_18.py — Pokemon-Emerald-Generations (1.8, Lote 5 — CAVE (fundo de batalha na caverna))

O que este script faz:
- Embute em base64 os 5 arquivos verificados do Lote 5 — CAVE (fundo de batalha na caverna):
  graphics/battle_terrain/cave/{tiles.png, map.bin, palette.pal,
  anim_tiles.png, anim_map.bin}.
- Fontes (SHAs-256 conferidos nos manifestos antes de embutir):
  - graphics/battle_terrain/cave/tiles.png: SHA-256 59e8f60aa334e2f8dc0b814102f3e392325e20af3d684786fa91eb8dea1b129b (lote5 SHA256SUMS.txt 11/11)
  - graphics/battle_terrain/cave/map.bin: SHA-256 660f595990798d0fb9c33b7ea859202df505bb0a8100a0f1f01d1e329ed5725e (lote-mapas-vram, ordem VRAM — L9)
  - graphics/battle_terrain/cave/palette.pal: SHA-256 2c3c3bc19ade5578c7ae311ecefce00eebc4eb5d3cf4e00a0b1ebc020357ea50 (lote5 SHA256SUMS.txt 11/11)
  - graphics/battle_terrain/cave/anim_tiles.png: SHA-256 d4162dbbc8ae2e42db81aaf6afd04392b218a74caedd0db271771d598331996b (lote-anim18 VERIFICACAO.md)
  - graphics/battle_terrain/cave/anim_map.bin: SHA-256 dcf4e332938f4c92e7736ef319f997a28bf698724886aaf459f2120bb7f3fb88 (lote-anim18 VERIFICACAO.md)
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
    "graphics/battle_terrain/cave/tiles.png": (
        "62b147b1b0623d2ea77e0d9523b5d424",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAFChQQHTAYK0MjOlIx"
        "S2NCXXBXcX9ziZCUop9FPkFdT0d7aFgYOUMoVV2wvrEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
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
        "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"
        "AABJRU5ErkJggg==",
    ),
    "graphics/battle_terrain/cave/map.bin": (
        "757d981294c3008253820ea6787e6128",
        "AyDCKPUkuiwKINkg1SQDIAMgAyDNKNQsAyADIAMgAyAkKHskDiwDIAMgAyA3IAUgAyADIAMgDij/"
        "JMcsAyADIAMgwSD3JLgkmyjZIM8sAyADIAMgyCjMLAMgAyADIAMgIyB9JAokAyADIAMgLSgQJAMg"
        "AyADIAog2SDELAMgAyADILko2CwDIAMg/yDOJAMgAyADILsowywDIAMgAyADIB8ofCwZLAMgAyAD"
        "ICwgECQDIAMgAyCbKNkotCwDIAMgAyADIK4sAyADIDkoJywDIAMgGiAcIEEkAiAmJB4kNTh/NFA8"
        "EjhANAw0DTAHMAcwBzA/MBI8TjiJODY8AyADILAkqSSkJAMgAyAlKCgkHSQbJCogAiACIAIgAiAC"
        "IDEwhTCAPHo8ODwLPAg4CTgJOAg8PjiINIc0hjQyNAMgoyAEIOwg1yS1JK0kIiABIAEgASBGJAIg"
        "AiACIAIgAiACIAIgISAGIAYgICQDIAMgAyADIKYgryCrJKgkqiCxINEgBSAFIAUgBSDvJCssLigB"
        "IEssQywCIAIgAiACIAIgAiACIOMoBiAGINAkpySiJAMgrCDKIAIg3iDmIAUgBSAFIAUgBEAEQARA"
        "BEBkQI1ELyhCLAIgAiACIAIgAiACIAIgAiACIL8s8izkJOEg0iS2JIRMF0BfTARABEAEQAUgBSD0"
        "IARABEAEQARAYUgYQDAgAiACIAIgAiACIAIgAiACIAIgAiC9JMUoBCAEIAQgBCBESEhIU0wEQARA"
        "BED2JPMkBiAEQARABEBbRFpIGEApKAIgAiACIAIgAiACIAIgAiACIAIgsizGIAQgBCAEIAQgAkBJ"
        "QARAXEAEQARABiAGIAYgBEBWQFlAY0RdRGVIvigCIAIgAiACIAIgAiACIAIgAiDJLKUg0yAEIAQg"
        "BCAEIEVIBEBXRGdAWEBURAYgBiD7IFVAYkBgQGpEa0RSTLwgyyjbINokAiACIAIgAiACIAIgsyzA"
        "IAQgBCAEIOsgBCACQExIaURuQHdAXkTnKAYgASCMQINMc0iBSG9EUUTqIAEgASDlJN8k3CTdIOAg"
        "4iDWJLcgnCTtIJwg7iDxIPAkR0RKQG1EcEB4QGxM6CCRIH4gikyCRHFAdkRyQGhAiiCPIJkgoCCP"
        "IJAgfiAXIJAgjyCZIJUgfiR+JI8gkCAXIItMdER1QH5AeUBmROkgfiCeOJU4lTgBMAEwATABMAEw"
        "ATCeOJ44ATABMAEwATABMJ44njgBMAEwATABMAEwATABMAEwATABMAEwlTiVOJ44lTA0OBU0TzwR"
        "OD00DDQNMAcwBzAHMDwwETxNOBUwMzyVMJUwlTCfMJkwmTCPMI8wjzCPMKA0mTCZMJ80lTCVMI84"
        "DzAWPBQ4Ezw7PAs8CDgJOAk4CDw6OBM4FDwWOA80jziPOI84jziPOI84jziPOI84jziPOI84jziP"
        "OI84jzgBMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwljwBMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwlzyd"
        "PAEwATABMAEwATABMAEwATABMAEwATABMPo0ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwljABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwkTiROJE4kjiSOJI4jjiOOP08jjj+OJI4"
        "kjiROJE4mDiYOJg4mDiROJE4kjiSOI44jjj8OI44/ziSOJI4kTiROI4wjjCOMI4wjjCOMI4wjjCO"
        "MI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwlzydPAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwljABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEw+Dz5OAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "njCeMJ4wATABMAEwATABMAEwkzCTMKEwlDCUMJA4kDiQOJA4kDiUMKE0kzCTMJowmjCaMJMwkzCh"
        "MJQwkDiQOJA4kDiQOJA4kDiUMJQwkzCTMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMJY4ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwlzSdNAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATADIMIo"
        "9SS6LAog2SDVJAMgAyADIM0o1CwDIAMgAyADICQoeyQOLAMgAyADIDcgBSADIAMgAyAOKP8kxywD"
        "IAMgAyDBIPckuCSbKNkgzywDIAMgAyDIKMwsAyADIAMgAyAjIH0kCiQDIAMgAyAtKBAkAyADIAMg"
        "CiDZIMQsAyADIAMguSjYLAMgAyD/IM4kAyADIAMguyjDLAMgAyADIAMgHyh8LBksAyADIAMgLCAQ"
        "JAMgAyADIJso2Si0LAMgAyADIAMgriwDIAMgOSgnLAMgAyAaIBwgQSQCICYkHiQ1OH80UDwSOEA0"
        "DDQNMAcwBzAHMD8wEjxOOIk4NjwDIAMgsCSpJKQkAyADICUoKCQdJBskKiACIAIgAiACIAIgMTCF"
        "MIA8ejw4PAs8CDgJOAk4CDw+OIg0hzSGNDI0AyCjIAQg7CDXJLUkrSQiIAEgASABIEYkAiACIAIg"
        "AiACIAIgAiAhIAYgBiAgJAMgAyADIAMgpiCvIKskqCSqILEg0SAFIAUgBSAFIO8kKywuKAEgSyxD"
        "LAIgAiACIAIgAiACIAIg4ygGIAYg0CSnJKIkAyCsIMogAiDeIOYgBSAFIAUgBSAEQARABEAEQGRA"
        "jUQvKEIsAiACIAIgAiACIAIgAiACIAIgvyzyLOQk4SDSJLYkhEwXQF9MBEAEQARABSAFIPQgBEAE"
        "QARABEBhSBhAMCACIAIgAiACIAIgAiACIAIgAiACIL0kxSgEIAQgBCAEIERISEhTTARABEAEQPYk"
        "8yQGIARABEAEQFtEWkgYQCkoAiACIAIgAiACIAIgAiACIAIgAiCyLMYgBCAEIAQgBCACQElABEBc"
        "QARABEAGIAYgBiAEQFZAWUBjRF1EZUi+KAIgAiACIAIgAiACIAIgAiACIMkspSDTIAQgBCAEIAQg"
        "RUgEQFdEZ0BYQFREBiAGIPsgVUBiQGBAakRrRFJMvCDLKNsg2iQCIAIgAiACIAIgAiCzLMAgBCAE"
        "IAQg6yAEIAJATEhpRG5Ad0BeROcoBiABIIxAg0xzSIFIb0RRROogASABIOUk3yTcJN0g4CDiINYk"
        "tyCcJO0gnCDuIPEg8CRHREpAbURwQHhAbEzoIJEgfiCKTIJEcUB2RHJAaECKII8gmSCgII8gkCB+"
        "IBcgkCCPIJkglSB+JH4kjyCQIBcgi0x0RHVAfkB5QGZE6SB+IJ44lTiVOAEwATABMAEwATABMJ44"
        "njgBMAEwATABMAEwnjieOAEwATABMAEwATABMAEwATABMAEwATCVOJU4njiVMDQ4FTRPPBE4PTQM"
        "NA0wBzAHMAcwPDARPE04FTAzPJUwlTCVMJ8wmTCZMI8wjzCPMI8woDSZMJkwnzSVMJUwjzgPMBY8"
        "FDgTPDs8CzwIOAk4CTgIPDo4EzgUPBY4DzSPOI84jziPOI84jziPOI84jziPOI84jziPOI84jziP"
        "OAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATCWPAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATCXPJ08ATAB"
        "MAEwATABMAEwATABMAEwATABMAEw+jQBMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATCWMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATCROJE4kTiSOJI4kjiOOI44/TyOOP44kjiSOJE4"
        "kTiYOJg4mDiYOJE4kTiSOJI4jjiOOPw4jjj/OJI4kjiROJE4jjCOMI4wjjCOMI4wjjCOMI4wjjCO"
        "MI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMI4wjjCOMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATCXPJ08ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATCWMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATD4"
        "PPk4ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATCeMJ4w"
        "njABMAEwATABMAEwATCTMJMwoTCUMJQwkDiQOJA4kDiQOJQwoTSTMJMwmjCaMJowkzCTMKEwlDCQ"
        "OJA4kDiQOJA4kDiQOJQwlDCTMJMwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwljgBMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEw"
        "ATABMAEwATCXNJ00ATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATAB"
        "MAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMAEwATABMA==",
    ),
    "graphics/battle_terrain/cave/palette.pal": (
        "2621c615d184ed34e4c221af294f737e",
        "SkFTQy1QQUwKMDEwMAo0OAowIDAgMAo1IDEwIDIwCjE2IDI5IDQ4CjI0IDQzIDY3CjM1IDU4IDgy"
        "CjQ5IDc1IDk5CjY2IDkzIDExMgo4NyAxMTMgMTI3CjExNSAxMzcgMTQ0CjE0OCAxNjIgMTU5CjY5"
        "IDYyIDY1CjkzIDc5IDcxCjEyMyAxMDQgODgKMjQgNTcgNjcKNDAgODUgOTMKMTc2IDE5MCAxNzcK"
        "MCAwIDAKMjcgMjggMzQKMTYgMjkgNDgKNDggNDMgNDUKNzAgNTUgNDgKOTggODcgODAKMTE0IDc4"
        "IDU4CjEzNyA5NiA2NgoxNjAgMTE4IDgyCjE4MSAxNDIgMTAxCjIwMiAxNjUgMTIxCjIxOCAxODgg"
        "MTQ0CjEyMiAxMTQgMTA2CjE0NSAxMzkgMTI2CjE3MSAxNjQgMTQ1CjIwOCAyMDEgMTc4CjAgMCAw"
        "CjggMjggMzkKMTUgNDkgNjEKMjIgNzYgOTEKMjggMTExIDEyNgozNiAxNDcgMTU3CjU2IDE4MyAx"
        "ODAKOTkgMjE5IDE5NwoxNiA1NiA0OAoyOSA4OSA1Nwo1NSAxMjUgNjgKOTYgMTU3IDg0CjEzOSAx"
        "OTAgMTA3CjUyIDgyIDEzMgo4MSAxMjcgMTc4CjE4OSAyMzUgMjI0Cg==",
    ),
    "graphics/battle_terrain/cave/anim_tiles.png": (
        "e5327ace41c256e418aee7c16f663447",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAFChQQHTAYK0MjOlIx"
        "S2NCXXBXcX9ziZCUop9FPkFdT0d7aFgYOUMoVV2wvrEAAAAbHCIQHTAwKy1GNzBiV1ByTjqJYEKg"
        "dlK1jmXKpXnavJB6cmqRi36rpJHQybIAAAAIHCcPMT0WTFscb34kk504t7Rj28UQODAdWTk3fURg"
        "nVSLvms0UoRRf7K96+AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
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
        "AAAAAAAAAAAAAACghwVsAAADdklEQVR4nO2YgY7bIAxAk8aoaTuU///bBbABGwxtr1q1zU8n5VLA"
        "fhhCercsyMY4Mti8nj+Fi8Kmo8VZ/i2BgUEvzkUVOCYCPYPrSSPgckQMs8p5fErginxL4PqOwOVt"
        "gW1V0ksD5xwF/KBA6KClzwLper1ygZWRBCZPz8YDFUEKSBPQlocVpFmi8+l4Jr8UOL4skJdmLQLP"
        "5NcE6h5Nu8OB8Qo/E3CuTAQmAsA+4QLHUKCbH0YCzXyfFliLwKQAIwFeo6a9FgCAnF8TkCeUIgCU"
        "ALgAbRLIHWqB65UJrEVAzX+pw9UC+bwQb0HyIpNYElcLXLbUxgQ0+mI5TQj4ssBGAutcYPZkvCgA"
        "bwt098VIAChXVyCxzgVmBQgBoRXw3keB89oKwHb0BToi2s4cCHiEBLyfClzmAlp+JuAZWSAeDI4L"
        "HLUAvc+xEn6evxHwHZiARwEggaMInPG8T8loLKb3Sn7fqUBK4PAz2qCLqE3oDBDkICilMc55FPN0"
        "PoQswSdaFCGdTwvkSvCKvCoATwuk9To/jALtctKSKOm9KiCfjJ8IKJVI7UwAJgJxg3omACiAJ2Qr"
        "0F2Kqv0dAZ8F/FSAL0URKgI5WCXgPy+gijUCPmb5cwLVfgyo3yzqwyRAv+DhBhudVGVCNJEoKf/+"
        "xtltYktM8zcz0AW8FIj9pUPvKNbyd0uI53tXADoCxA2Ddt8FFHeavZQgC8hHVBUIDATYGg8FIufW"
        "BE0gNsc90AicqAKyFF8TeI6/WYB+SS+bGCfGAAxUDpp01NCS3JF0POV3kqsEADfhls+Bs99dsDwQ"
        "gI4ARoHyl1ItgIlJIOIq8rg8fiTQOack91qASkmBWadREClAS5Ca6aoP+4V0BEqnaiTFRm9dgPaF"
        "3F5ygBTAlWj63flm83LvZIGyNW+3sBQscS8wj+/pTuuTFjjFDlAb3S9V/iKgZVUFVG5PC5x9I7PE"
        "7RJMDBBagodgoY7rvsfodL8sKdH4O/VD3ocP4jgZTyMLPNY0RM5U8hjdVncy3lzgcQ6JY8YC0kBr"
        "CkWt400FEvSNKAn0RQYGJXmOJxNWm5HvgYp938PAPVI3zJKmazuupG1pBChY/vfCXjEoJbWXGs5S"
        "DwRYGVfGrkHtWsnfF+CsGtT+soBhGIZhGIZhGIZhGIZhGIZhGIZhGIZhGIZhGP89vwECOai1L2AB"
        "DwAAAABJRU5ErkJggg==",
    ),
    "graphics/battle_terrain/cave/anim_map.bin": (
        "777dbf54d7e8861a9e85613fb4eedc97",
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAUABQAFAAUABQAJIA0AE"
        "RAAAAAAAAAAAAAAAAAAAAAAAAAAABUAGSAdAB0AHQAdACEgJSApMAUABQAFAAUABQAFAAUABQAFA"
        "C0QMSANADUQAAAAAAAAAAAAAAAAAAAAAAAAAAA5AD0AHQAdAB0AHQAdAEEABQBFAAUABQAFAAUAB"
        "QAFAEkATQBREFUQWSBdEAAAAAAAAAAAAAAAAAAAAAAAAGEAZQBpAB0AHQAdAB0AbSAFAHEQdQB5A"
        "H0QBQAFAIEAhQCJAI0AkRCVEJkwnRChEKUAqRAAAAAAAAAAAAAAAACtALEAHQAdAB0AtQAdAB0Au"
        "SC9EMEAxQDJEM0gBQDRANEA1TDZIN0g4RDlEOkA0QDRAO0Q8RD1EPkA/QEBAQUBCQENEREBDQEVA"
        "RkBHREVESEBJREpAS0BMTE1ATkBPQFBMUURSQFNEVEBVQFZINEA0QDRANEA0QE9ANEA0QDRANEA0"
        "QE9ET0Q0QDRANEBXTFhEWUBaQFtAXERdQE9AXkhfSF9IYEBgQGBAYEBgQGBAXkheSGBAYEBgQGBA"
        "YEBeSF5IYEBgQGBAYEBgQGBAYEBgQGBAYEBgQF9IX0heSF9AYUhiRGNMZEhlSGZMZ0xoSGhIaEhp"
        "TGRMakhiQGtMX0BfQF9AbEBtQG1AbkBuQG5AbkBvRG1AbUBsRF9AX0AAAAAAAAAAAAAAAAAAAAAA"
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
    "graphics/battle_terrain/cave/tiles.png": "27b44a401a6b7a36130e972ff3fa5f34",
    "graphics/battle_terrain/cave/map.bin": "e1ae43a109d99127a43a391d35c011db",
    "graphics/battle_terrain/cave/palette.pal": "def793622d7404f5ab8f87413f84b96e",
    "graphics/battle_terrain/cave/anim_tiles.png": "ecf7718247f5e0a36f455b3df49d076d",
    "graphics/battle_terrain/cave/anim_map.bin": "959f2346f1ade97faa8b25531d6a255a",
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
        description="Lote 5: integra os 5 assets do terreno cave (1.8)."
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
