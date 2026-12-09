#!/usr/bin/env python3
"""
apply_lote7_battle_building_18.py — Pokemon-Emerald-Generations (1.8, Lote 7 — CIDADE/BUILDING (fundo de batalha em predio))

O que este script faz:
- Embute em base64 os 5 arquivos verificados do Lote 7 — CIDADE/BUILDING (fundo de batalha em predio):
  graphics/battle_terrain/building/{tiles.png, map.bin, palette.pal,
  anim_tiles.png, anim_map.bin}.
- Fontes (SHAs-256 conferidos nos manifestos antes de embutir):
  - graphics/battle_terrain/building/tiles.png: SHA-256 80170dee752aaa7cb9a1eba6d5e5f8952a0a93ccb7b577a2667584f19e29db9b (lote7 SHA256SUMS.txt)
  - graphics/battle_terrain/building/map.bin: SHA-256 0b307e7b93410447349292fd4b11621ca5bdd275bbf3e4922e30f70cc0625ed6 (lote-mapas-vram, ordem VRAM — L9)
  - graphics/battle_terrain/building/palette.pal: SHA-256 2fae647ddc80adff756e54ea39140bf2ac29f7a9f607a0d4e9bcb7ddfc0bc9e9 (lote7 SHA256SUMS.txt)
  - graphics/battle_terrain/building/anim_tiles.png: SHA-256 d66daa067c3117af6a2ecbad8aa9b71b1c92ad41f0ae20134bbb59f1db65e07a (lote-anim18 VERIFICACAO.md)
  - graphics/battle_terrain/building/anim_map.bin: SHA-256 db3bab3d767a80f5417707a8cca8c7ec487fd8edc2483ce7229c1b5d4b742b1a (lote-anim18 VERIFICACAO.md)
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
    "graphics/battle_terrain/building/tiles.png": (
        "0e62c30ac33d4c6327273e3ff1166ee9",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAJDhkUHSslMD45RVNP"
        "W2lpdH+EjZWgqK2+xcfa39zv8eskMUQ2S15RcIGCmaAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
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
        "D/wD7BkmLUKkIXUAAAAASUVORK5CYII=",
    ),
    "graphics/battle_terrain/building/map.bin": (
        "2407ef85e54684c57322f6a8f4319161",
        "ASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASAB"
        "IAEgASABIOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo"
        "5SjlKOUo5SjlKOUo5SiyKMIk+SQDIO8s9CzzKBkgNiT3LAMgAyDvLPQsAyADIO0s9CwDIAMg7yz0"
        "LPMoGSA2JPcsAyADIO8s9SAZIBkgsSDeLPksAyD4JAMg8yC2KLUsuSQDIAMgxCS6JI4gbDjfNEY0"
        "ZDArNAowCjAKMAowIzR1MDAwgDSTNGo8rii4LB0oCCQ7SB9IfUBSTB9IFCgTLDUoNSi0KJ8gjCyD"
        "LFM4VTxBOEM4YjgQOCE8IjgQOBA4Kjh2OOE8VDhoNAYgHCwOIAgkB0AkQDdEJkQgRAUgBCQDILco"
        "MyCGLIcgmyACIAIgnSSIJIQoMyirIAMgBSAEJCBAJkA3QCREB0AGIAkkDiAIJElMLEA4QANAUEQY"
        "KAQkvCCoKJosiiCzIAIgAiACIAIgAiCNJJIoryytKBgoBCRPQANAOEQsRAdABiAJJA4gCCRKRF9I"
        "20DPQCVEBSAEJKIsqSCJLKEgAiACIAIgAiACIAIgqiSPILAorCAFIAQkJUDRRNVEXUw9RAYgCSQd"
        "KAgkTEheQNxAzkApTBQoEyylJA8gASACIAIgAiACIAIgAiACIAIgCyQMIMssFCgTLClI0ETWRFxE"
        "TUwGIBwsDiAIJBJAW0jYSKRIKEwFIAQkDSAPIAEgAiDKLB4oHijFLB4owygCIAskDCAWJAUgBCQo"
        "SKdM00xZTBJEBiAJJNooCCQSQFpA10CjQCdEBSA0LMgoDyABIAIgFSQDIAMgDSQDIBEgAiALJAwg"
        "FiQFIDQsYEimRNJEWERLTAYgCSTZIAgkEkBXSKBInkhhRAUgBCQNIA8gASACIBUkvSADIA0kviAR"
        "IAIgCyQMIBYkBSAEJCdAhUzURFZMEkQGIAkkHSgIJD5IGkgaSE5IUUwUKBMsxigPIAEgAiAVJDkg"
        "AyANJDogESACIAskDCDMLBQoEyxASBpIY0hCTD9MBiAcLA4gCCQHQAdAB0ClTMtEBSAEJA0gDyAB"
        "IAIgFSQ5IL8gySQ6IBEgAiALJAwgFiQFIAQkB0D/QP5IVkwHQAYgCSQOIAgkSUz8TAdA+0j9SBgo"
        "BCQNIA8gASACIBUkwCi7KMcswSgRIAIgCyQMIM0sGCgEJAdA7Uz9TPpMB0AGIAkkDiBtOG4wfzB8"
        "NCs0CjAKMAowCjAjNEU0MDCYNIIwazwNJAMgESACIAskDCAWJAUgBCQDIPgkAyADIAMgBiAJJHs4"
        "aTBlOH44LzwqPBA4ITwiOBA4EDhEPC84lzyBOGc0lTQBMJAwATBHNHMwnDx5OHc87DjsOOw47Djs"
        "OHAwejx4ON0wVzQBMAEwATDyPC4wLTSUMOAwPDAxMJk0GzAbMJY0GzCRMDEwSDR0MGY8LjAtNPY8"
        "ATABMAEwPzBvMHE8izwXOFc8ATDtPO488jQXODI89jQBMAEw7TzuPAEwATDtPO48ATABMO087jzy"
        "NBc4Mjz2NAEwATDtPO04FzhyNOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw"
        "5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDi"
        "MOg85zjmPOIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6TTiMOIw8TzwOPU84jDiMOk04jDiMOIw"
        "4jDiMOIw4jDpNOIw4jDiMOIw4jDxPPA49TziMOIw4jDiMOIw4jDiMOs84zjjOOM44zjjOOM44zjr"
        "POM44zjjOOM44zjjOOM46zzjOOM44zjjOOM44zjjOOs84zjjOOM44zjjOOM44zjiMOIw4jDiMOg8"
        "5zjmPOIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOg85zjmPOIw4jDi"
        "MOIw4jDpNOIw4jDiMOIw4jDiMPk48Dj5POIw4jDiMOIw4jDiMOk04jDiMOIw4jDiMOIw4jDpNOIw"
        "4jDiMOIw4jDiMOIw6jziMOIw4jDiMOIw4jDiMOo84jDiMOIw4jDiMOIw4jDqPOIw4jDiMOIw4jDi"
        "MOIw6jziMOIw4jDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOg85zjmPOIw4jDiMOIw"
        "4jDoPOc45jziMOIw4jDiMOIw6TTiMOIw4jDiMOIw4jDiMOk04jDiMOIw4jDiMOIw4jDpNOIw4jDi"
        "MOIw4jDiMOIw6TTiMOIw4jDxPPA49TziMOs84zjjOOM44zjjOOM44zjrPOM44zjjOOM44zjjOOM4"
        "6zzjOOM44zjjOOM44zjjOOs84zjjOOM44zjjOOM44zjiMOIw4jDiMOg85zjmPOIw4jDiMOIw4jDo"
        "POc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOg85zjmPOIw4jDiMOIw4jDpNOIw4jD1OPA8"
        "8TjiMOIw6TTiMOIw4jDiMOIw4jDiMOk04jDiMOIw4jDiMOIw4jDpNOIw4jDiMOIw4jDiMOIw6jzi"
        "MOIw4jDiMOIw4jDiMOo84jDiMOIw4jDiMOIw4jDqPOIw4jDiMOIw4jDiMOIw6jziMOIw4jABIAEg"
        "ASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASABIAEgASAB"
        "IAEg5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo5SjlKOUo"
        "5SjlKOUo5SjlKLIowiT5JAMg7yz0LPMoGSA2JPcsAyADIO8s9CwDIAMg7Sz0LAMgAyDvLPQs8ygZ"
        "IDYk9ywDIAMg7yz1IBkgGSCxIN4s+SwDIPgkAyDzILYotSy5JAMgAyDEJLokjiBsON80RjRkMCs0"
        "CjAKMAowCjAjNHUwMDCANJM0ajyuKLgsHSgIJDtIH0h9QFJMH0gUKBMsNSg1KLQonyCMLIMsUzhV"
        "PEE4QzhiOBA4ITwiOBA4EDgqOHY44TxUOGg0BiAcLA4gCCQHQCRAN0QmRCBEBSAEJAMgtygzIIYs"
        "hyCbIAIgAiCdJIgkhCgzKKsgAyAFIAQkIEAmQDdAJEQHQAYgCSQOIAgkSUwsQDhAA0BQRBgoBCS8"
        "IKgomiyKILMgAiACIAIgAiACII0kkiivLK0oGCgEJE9AA0A4RCxEB0AGIAkkDiAIJEpEX0jbQM9A"
        "JUQFIAQkoiypIIksoSACIAIgAiACIAIgAiCqJI8gsCisIAUgBCQlQNFE1URdTD1EBiAJJB0oCCRM"
        "SF5A3EDOQClMFCgTLKUkDyABIAIgAiACIAIgAiACIAIgAiALJAwgyywUKBMsKUjQRNZEXERNTAYg"
        "HCwOIAgkEkBbSNhIpEgoTAUgBCQNIA8gASACIMosHigeKMUsHijDKAIgCyQMIBYkBSAEJChIp0zT"
        "TFlMEkQGIAkk2igIJBJAWkDXQKNAJ0QFIDQsyCgPIAEgAiAVJAMgAyANJAMgESACIAskDCAWJAUg"
        "NCxgSKZE0kRYREtMBiAJJNkgCCQSQFdIoEieSGFEBSAEJA0gDyABIAIgFSS9IAMgDSS+IBEgAiAL"
        "JAwgFiQFIAQkJ0CFTNREVkwSRAYgCSQdKAgkPkgaSBpITkhRTBQoEyzGKA8gASACIBUkOSADIA0k"
        "OiARIAIgCyQMIMwsFCgTLEBIGkhjSEJMP0wGIBwsDiAIJAdAB0AHQKVMy0QFIAQkDSAPIAEgAiAV"
        "JDkgvyDJJDogESACIAskDCAWJAUgBCQHQP9A/khWTAdABiAJJA4gCCRJTPxMB0D7SP1IGCgEJA0g"
        "DyABIAIgFSTAKLsoxyzBKBEgAiALJAwgzSwYKAQkB0DtTP1M+kwHQAYgCSQOIG04bjB/MHw0KzQK"
        "MAowCjAKMCM0RTQwMJg0gjBrPA0kAyARIAIgCyQMIBYkBSAEJAMg+CQDIAMgAyAGIAkkezhpMGU4"
        "fjgvPCo8EDghPCI4EDgQOEQ8LziXPIE4ZzSVNAEwkDABMEc0czCcPHk4dzzsOOw47DjsOOw4cDB6"
        "PHg43TBXNAEwATABMPI8LjAtNJQw4DA8MDEwmTQbMBswljQbMJEwMTBINHQwZjwuMC009jwBMAEw"
        "ATA/MG8wcTyLPBc4VzwBMO087jzyNBc4Mjz2NAEwATDtPO48ATABMO087jwBMAEw7TzuPPI0Fzgy"
        "PPY0ATABMO087TgXOHI05DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOQw"
        "5DDkMOQw5DDkMOQw5DDkMOQw5DDkMOg85zjmPOIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6Dzn"
        "OOY84jDiMOIw4jDiMOg85zjmPOIw4jDiMOIw4jDpNOIw4jDxPPA49TziMOIw6TTiMOIw4jDiMOIw"
        "4jDiMOk04jDiMOIw4jDiMPE88Dj1POIw4jDiMOIw4jDiMOIw6zzjOOM44zjjOOM44zjjOOs84zjj"
        "OOM44zjjOOM44zjrPOM44zjjOOM44zjjOOM46zzjOOM44zjjOOM44zjjOOIw4jDiMOIw6DznOOY8"
        "4jDiMOIw4jDiMOg85zjmPOIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDi"
        "MOk04jDiMOIw4jDiMOIw+TjwOPk84jDiMOIw4jDiMOIw6TTiMOIw4jDiMOIw4jDiMOk04jDiMOIw"
        "4jDiMOIw4jDqPOIw4jDiMOIw4jDiMOIw6jziMOIw4jDiMOIw4jDiMOo84jDiMOIw4jDiMOIw4jDq"
        "POIw4jDiMOg85zjmPOIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOg8"
        "5zjmPOIw4jDiMOIw4jDpNOIw4jDiMOIw4jDiMOIw6TTiMOIw4jDiMOIw4jDiMOk04jDiMOIw4jDi"
        "MOIw4jDpNOIw4jDiMPE88Dj1POIw6zzjOOM44zjjOOM44zjjOOs84zjjOOM44zjjOOM44zjrPOM4"
        "4zjjOOM44zjjOOM46zzjOOM44zjjOOM44zjjOOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOg85zjm"
        "POIw4jDiMOIw4jDoPOc45jziMOIw4jDiMOIw6DznOOY84jDiMOIw4jDiMOk04jDiMPU48DzxOOIw"
        "4jDpNOIw4jDiMOIw4jDiMOIw6TTiMOIw4jDiMOIw4jDiMOk04jDiMOIw4jDiMOIw4jDqPOIw4jDi"
        "MOIw4jDiMOIw6jziMOIw4jDiMOIw4jDiMOo84jDiMOIw4jDiMOIw4jDqPOIw4jDiMA==",
    ),
    "graphics/battle_terrain/building/palette.pal": (
        "69a2a3df16f7add236d916984d7cfdf2",
        "SkFTQy1QQUwKMDEwMAo0OAowIDAgMAo5IDE0IDI1CjIwIDI5IDQzCjM3IDQ4IDYyCjU3IDY5IDgz"
        "Cjc5IDkxIDEwNQoxMDUgMTE2IDEyNwoxMzIgMTQxIDE0OQoxNjAgMTY4IDE3MwoxOTAgMTk3IDE5"
        "OQoyMTggMjIzIDIyMAoyMzkgMjQxIDIzNQozNiA0OSA2OAo1NCA3NSA5NAo4MSAxMTIgMTI5CjEz"
        "MCAxNTMgMTYwCjAgMCAwCjI0IDI5IDM5CjQyIDQ5IDU4CjYzIDcwIDc3Cjg2IDk0IDk5CjExMSAx"
        "MTkgMTIxCjEzNyAxNDMgMTQxCjE2MyAxNjcgMTYwCjE5MCAxOTAgMTc3CjIxMSAyMDUgMTg2CjIy"
        "OCAyMjAgMTk4CjI0MSAyMzUgMjE2CjcxIDYyIDUzCjEwNCA4OSA3MgoxNDMgMTIyIDk0CjE4MSAx"
        "NjAgMTI2CjAgMCAwCjIxIDM1IDU4CjMxIDYxIDkxCjQ1IDkwIDEyMwo2OCAxMjcgMTU1CjEwNSAx"
        "NjUgMTgxCjE2MSAyMDIgMjA0CjIxMCAyMjggMjE5CjIzNyAyNDIgMjIyCjI1NSAyNDcgMjEwCjEz"
        "NyA5NyA1OAoxNzcgMTIxIDU1CjIxNSAxNTcgNzYKMjM1IDE5NCAxMTIKMTgwIDY2IDU3CjExNCA0"
        "NSA0OQo=",
    ),
    "graphics/battle_terrain/building/anim_tiles.png": (
        "6dee3b2685297cf079e90af488d09407",
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEUAAAAJDhkUHSslMD45RVNP"
        "W2lpdH+EjZWgqK2+xcfa39zv8eskMUQ2S15RcIGCmaAAAAAYHScqMTo/Rk1WXmNvd3mJj42jp6C+"
        "vrHTzbrk3Mbx69hHPjVoWUiPel61oH4AAAAVIzofPVstWntEf5tppbWhyszS5Nvt8t7/99KJYTqx"
        "eTfXnUzrwnC0QjlyLTEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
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
        "AAAAAAAAAAAAAAAfYUrXAAAC5UlEQVR4nO2YwZLbIAxAcRTwof//vzUCgRACgzfZQ6s3nXHWgPQi"
        "wMR1TgVg7/5Ce0i8nXu/3yEM+3sEG/DTaoL5uA2BecMHKpD5fYHMUKBteJ5gOrKLrwjkSlHFcK7o"
        "qggECd2W3Uig7bchMFhkEwFe0SIg+v1+BVQBvH1d2Bz1c30cB0AIp88cW4TB/UWBkhGACzwQGQlg"
        "Yn17+AoOmVYAzg66/0zAS2hgXI7pU59yDiWmSHKqHRPo0kfOPHY3sV4ZOLtlXATU9JcAAkqxW3K4"
        "k8fm7RShE/BZYJDf8wQsUZfjToDoBfAZ0wscmwKrOJyLWHrcjGkRvvFf2qDt8Vl5ZdJjBtuV7Vx3"
        "kvJcSYvwEwLRYSyQKrciULZh2Y4TAQVdwHOBKtIKxA/fEShriP4aCwxC/kzAc4FmKjoB9XnwUwG2"
        "i9qpYAL0ZLsVeLW4fBSzvzsB7TlClclPQnBnPKofCFC/iUCTV07FkY73UErRQ/3u4eJsUffb+qoa"
        "RNIXjN1hIrBFII+pQMyYSD+54hRMw8IYah8N1QRCFQD6LAREFrkwGNTeCPFzXhfgoaEKrGS8gcZP"
        "BLDXn4vUM41w47zzU4za5aixQLIsAvkru9WEd9D4V66oJgBMAKrAWoJ8VOTruN9B+3tVoEc/PhNA"
        "cUAGy9usvH7o8UpcTy2j/NsCOOROoBUZ5HkoMK6A2xPwuoAnAZa/E+BvgEy5xGtF2jw0QJxaTszd"
        "1wTCQEBeHwhASSxEVAFxbvMr3r0XuHoygdSiCnhNoM8vtstuBXJL+429ItCs4jRz1y+Q9HZCifAJ"
        "xBM1s+YkYi3lV50rSoqH8eMPF5+TdALhBUsC+q65F4jx66/njwl4cXtPoAZeFYA1AShvmwsCIY3A"
        "xaYKBJT7qQDGZwLuqYAs9TMB+JRAFfmugKO34vr/CAOBEv9mCgxj5e3bBP5tAcMwDMMwDMMwDMMw"
        "DMMwDMMwDMMwDMMwDMMw/mP+AtR/Q7YSRudrAAAAAElFTkSuQmCC",
    ),
    "graphics/battle_terrain/building/anim_map.bin": (
        "6758c3ead4acb754a108a71ad89345e7",
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFIAUgBSAFI"
        "AUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgBSAFIAUgC"
        "RANEBEQAAAVMBkwHQAhACUQKRAAAAAAFTAZMAAAAAAtIBkwAAAAABUwGTAdACEAJRApEAAAAAAVM"
        "DEAIQAhADUAOTARMAAAPRAAAB0gQSBFMDEwAAAAAEkQTQBRAFUgWRBdEGEAZQBpAGkAaQBpAG0Qc"
        "RB1AHkQfRCBAIUgiTCNAJEQlSCZIJ0AoTCZIKUAqRAAAAAArQCxALUwuTC9IMEgxSDJIM0g0SDVM"
        "Nkg0SDRIN0w4SDlMMEw6TDtAPEQjQCREAAA9QD5EP0RARClAKkQAAEFAQkArTAAAAAAAAAAAAAAA"
        "AENIQkhERAAAKUAqREBAP0A+QD1EAAA7QDxEI0AkREVMRkBHQEhASURKSCpES0BMSE1MAAAAAAAA"
        "AAAAAAAAAAAAAE5IT0RQREpIKkRRQEhAR0RGRAAAO0A8RCNAJERSRFNIVEBVQFZEKUAqRFdIWEBZ"
        "TAAAAAAAAAAAAAAAAAAAAABaSFtIXEwpQCpEVkBdRF5EX0xgRDtAPEQAAAAAAAAAAAAAAAAAAAAA"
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
    "graphics/battle_terrain/building/tiles.png": "01b4def86f5a9ce81eb1297430d88aba",
    "graphics/battle_terrain/building/map.bin": "e756d995d7e8f9d2624de32c282b9136",
    "graphics/battle_terrain/building/palette.pal": "24a1da5a83f69837459ffa3aa8070b84",
    "graphics/battle_terrain/building/anim_tiles.png": "55483de977f92ab5c3cf16efb32ee8e9",
    "graphics/battle_terrain/building/anim_map.bin": "d1c42607c1d379507a68c45dae5f8998",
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
        description="Lote 7: integra os 5 assets do terreno building (1.8)."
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
