#!/usr/bin/env python3
"""
apply_lote2_battle_types_exp_18.py — Pokemon-Emerald-Generations (1.8, LOTE 2: icones de tipo + paletas)

O que este script faz:
- Embute em base64 os 20 arquivos verificados do lote 2 (Etapa 3, VERIFICACAO.md):
  17 icones de tipo 32x16 em graphics/types/<nome>.png e as 3 paletas
  graphics/types/move_types_1.pal, move_types_2.pal, move_types_3.pal
  (conteudo byte a byte dos .jasc-pal do lote).
- Suporta:
  - `--dry-run`: mostra o que seria escrito sem alterar o disco.
  - `--check`: verifica se os 20 arquivos ja estao no lugar e byte-identicos (exit 0)
    ou lista o que falta/difere (exit 1).
  - Aplicacao padrao: pre-valida TODOS os destinos antes de escrever e so
    escreve depois que todos passam. Um destino pode estar em um de tres
    estados: ausente (escreve), byte-identico ao embutido (no-op) ou
    byte-identico ao VANILLA do pin (sobrescreve — os 20 destinos ja existem
    na base como arquivos vanilla; a integracao e justamente troca-los).
    Qualquer outro conteudo (arquivo corrompido, editado a mao ou de outra
    versao) e fail-high: aborta sem escrever nada. Confere o MD5 de cada
    arquivo escrito.
- Idempotente: segunda execucao e no-op (exit 0).
- Nao altera src/, include/, workflows, graphics_file_rules.mk ou qualquer outro
  arquivo fora dos 20 assets.

NAO INSTALADO POR ESTE SCRIPT (decisoes pendentes do Eduardo, ver VERIFICACAO-LOTE2.md):
- `fairy.png` (L3): nao existe TYPE_FAIRY no pin; a lista de build inclui
  `mystery` (usado no ovo do Resumo) e nao inclui `fairy`. Copiar o icone o
  deixaria morto; remover `mystery` quebraria o build.
- `expbar.png` (L2 + M3): foi desenhado para a paleta nova da placa (indices
  13/14 da healthbox_palette) e tem o tile 0 totalmente transparente (a barra
  some com 0 de EXP). Com a paleta vanilla o fill ficaria verde+vermelho.
- Efeito colateral medido e registrado: `mystery.png` (ovo) e os 5 icones de
  contest compartilham os bancos OBJ 13/14/15 e mudam de cor com as paletas
  novas — ver VERIFICACAO-LOTE2.md, secao 4. Os icones novos precisam das
  paletas novas (a PLTE embutida de cada icone == .pal do seu grupo).

Base: Modern Emerald pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69.
Trabalho local, nada subido no GitHub, nenhuma CI rodada.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

ASSETS: dict[str, tuple[str, str]] = {
    "graphics/types/normal.png": (
        "f607186bf1ea07ce219d30ebeb924893",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAG1JREFUeJxdj8EJw0AMBGeN3s4Z7u8WDK4tvaUIp5RwcgFGfiQmJw/o"
        "oWEFWjHR00xrEpvqK4mn6pLEMXBjAPeg4R44YBDakYf2KwEQBaIXcqFLiEf55RwMCt+hP/lj8O7WFdUxBWb75Nc33eufmzgacv/K"
        "XbYAAAAASUVORK5CYII="
    ),
    "graphics/types/fight.png": (
        "d2018b3dc1df51a8e7e17ef036ecec8a",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAHJJREFUeJyFj7EJw1AMRJ+EWheBuEthvEBWcOGdMpw9y+cGCHgBI1KE"
        "GMtNrjjQQ6dDxo2ztrC5gCXurwJ266cKnIscITUljaRBADC4cIHr8Yvk1wf8iAK4CFLpADmmC/7XBqynccb6riw8411vLHZ9/wMI"
        "mh5fAZjsfgAAAABJRU5ErkJggg=="
    ),
    "graphics/types/flying.png": (
        "b4d1bdf6586c5f394014632e5594e3ca",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAG5JREFUeJxlj0EKg1AMRN9I1vZL3fcKgnfytHqU8uMBJF18C0ZnMZBH"
        "kknEwFXVNCew2ntJ4NA4ZdBxUwfuQVAJKmAAOyAHeeEcieaFP1BzB4OXQk4MIW87hChw+iPWYLuUMxr71PCxbz591f39Hy19Gs2K"
        "J+59AAAAAElFTkSuQmCC"
    ),
    "graphics/types/poison.png": (
        "aadd4534017d7518d6b5aba82f5751ad",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAHFJREFUeJxtj0EKg1AMRF+GbLsQ+rdFegGv4MKz9JJ6FpGuC72ABDeK"
        "P+JAIHkMmcRoqPV3GxIY/flJYLXSZyAuclgIQQheAgGoDdQG32UHsRccjqMBrPSh+dyxOoh3lXIXO1XjgJVHMnT+y6ePdn1/A5bT"
        "Fp4VW/4NAAAAAElFTkSuQmCC"
    ),
    "graphics/types/ground.png": (
        "8fd2e72aa29ac8bb9878e7af47f6856d",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAHRJREFUeJx9j7ENwlAMRJ85lzQUZI4v/QFYIU1WYChGgFkieY8UGSCy"
        "REGROAXX3ZN9pzNuHLW6TQW8/f4sYHNeBXDhJAdmpbLPPQXYMJKKFgA0tt9Lki1b7hlCodAOMkqo6P9rPwc7YcO1HDx8Ges4O8//"
        "AsOJGeXCfAdxAAAAAElFTkSuQmCC"
    ),
    "graphics/types/rock.png": (
        "883df60efdd5636525f08b9ea87b53d4",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAHFJREFUeJxlj6ENgEAMRV8vdSgMt85tgMKjGIFdYAVWONGN8KQCQ4BC"
        "xU/60vzfL7S8Z1eZAli0GwI4lC0AEvxBpVql4gCSRwyKAVA4EuDFbyUBigJq+pi6eblMJY/xj1+swvpaJyQ34aAXmWM5+dY/AWot"
        "GXo8jxfMAAAAAElFTkSuQmCC"
    ),
    "graphics/types/bug.png": (
        "f041e48fd254ec3b103e3265a94cb873",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3n"
        "uM/nuM/nuM/nuM/nuM8vp2KEAAAAAXRSTlMAQObYZgAAAG9JREFUeJx1j8sNwlAMBGeRzzxHcKcFpLRA2ZSQlBI9pwBkLkSJI7G3"
        "HfmzKwaO6qaxgMlurwI+xrsALpxk0AVtTaWawMDVtXp4KvBtpZH1hkI7iBDdM6A5GL+oA6A/b+eDHdH9WgYetjxrOZ3rfwGTwhh7"
        "ra69hgAAAABJRU5ErkJggg=="
    ),
    "graphics/types/ghost.png": (
        "e9bc1fb632078139894652f28d6def50",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAIRJREFUeJxlj8EJwlAQRN/+3aMXCfHsXT4spABbECQtpChL0FqEBcvw"
        "YAGywUMu+XFu8xhmGGHPWh+TsQF366cGfI1bAyhsJN1xCEit+nQ0TtJdk9CqkUOGMxeCAEgNICg4DqBUHF9KFSBfAJiiOCwxmP9m"
        "DR4rOyKHXRM42/vSnpPt/R8q9Rynubo9iAAAAABJRU5ErkJggg=="
    ),
    "graphics/types/steel.png": (
        "c82421f6875523d4b1a262c749e4a4b1",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAGhJREFUeJxjZBBkQAbvWRjLUQQ6WMRdUAR+sjDsQRFgYGJgwCbwm+H3"
        "ht8QARYGBgYGhq0MDAEbGAKQVaBpYUUIsEBp7w3eEFFGiQJUd2BYy8LA0InELWdglOBCURDPyNiOItDBiO59AMEnETtg0VhDAAAA"
        "AElFTkSuQmCC"
    ),
    "graphics/types/fire.png": (
        "49b4ce4d7898bd37dbb4ef0741520f56",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAHJJREFUeJxtjyEOAlEMRF9J0wSJ/Ff76t8AuUgkR9igqrjAnmElZ8GS"
        "qhWEpGWpmfRl2skIJ/K8ROYCJmlLAavyLIAD/AF3D8IDAAWw4TCc8XUEgKcTSz/0I93i0Q1A2rWEvHexCpe03pB2LIbzvtxv/Q34"
        "2xTw9BNQxgAAAABJRU5ErkJggg=="
    ),
    "graphics/types/water.png": (
        "0445db8e200d4b85ff46edff4a1637aa",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAGhJREFUeJxtj7EVgCAMRH986axsZBkKNnAFK0ZwF52Ggn3sfRQ2IsTn"
        "lT+5S06Y6HWqRAN2nS24lMMABj5SgKIlg9cXZAiJTKiWAglKy9DmrqH+mYO41f7xd7b/LCJuNAuLyGbLybf+DbyDEup7sA7jAAAA"
        "AElFTkSuQmCC"
    ),
    "graphics/types/grass.png": (
        "1d7260ce5c0f32e00a1a09132b228b31",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3n"
        "uM/nuM/nuM/nuM/nuM8vp2KEAAAAAXRSTlMAQObYZgAAAGpJREFUeJx9jzEKgEAMBOdCWgtBW7kf+AULf61vkXC14AckWChoFEy1"
        "DMlmN1HznE3TGMCkTQS7MgeAwBe4LThmDqBAyWbgUsjXiXl2wG8PMUFOLUD3NFVA8t9bJSQbSW0VFnpdh1guvesftnUY0jEpLZ0A"
        "AAAASUVORK5CYII="
    ),
    "graphics/types/electric.png": (
        "2f8070d06cec66099a3380c44e25c1b9",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAIFJREFUeJxlj6EOwkAQRN82TRZL6u431t0HQXD3B+i6dQ2SVHGSf8Hy"
        "C0iyhqCa9Npx8zKZyQhH1vqIPBpwkvRswKvn3QA6thpsrpYt22zVar7LMIV6CXW4aPDrcAggytJRQAH1BYyM4UCEjjohyZuN7262"
        "h/PK3pB0aALX/bnt/T8/lCAwr7RFxwAAAABJRU5ErkJggg=="
    ),
    "graphics/types/psychic.png": (
        "479935fc857bbb778ba2dfbe81730a5d",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAHpJREFUeJxljzEOwkAMBMenc0OHKJI/pckP6KjT5QkhX+ALbtzcu6iR"
        "JURBwTlst6PV2iuc6fWssiZwr8MtgVflkQCFg0o4Zh64GYYjlwUNdYBJg3ehfd2vY2aC6Eujuc9EhJo2ZFzyH39nK+ydXZHxlAJX"
        "kS2Pk+P8D0RZII7HeIbBAAAAAElFTkSuQmCC"
    ),
    "graphics/types/ice.png": (
        "e597215df9f656ca6f7df46ba3bfc67d",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6pj/OjPqFzV5djkPD5VYeW2dbNvvjK"
        "j8iunsOlv/b8nLnC6edmiiZ3AAAAAXRSTlMAQObYZgAAAGlJREFUeJxjZBBkQAbvGRlnoAiUs0ikoQj8YGGYhSLAwMSABlgYGBgY"
        "fi37xcaQ8IsNrmJZAlsCA8OyBQgtC36hm8EGF2CUbICY8Ystig1iLQMDA1sCfmsrkLgdDIySnCgK8jE8x4jufQBYVhYvJVffNAAA"
        "AABJRU5ErkJggg=="
    ),
    "graphics/types/dragon.png": (
        "422026d77eca7c9267a1f816f4c63538",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6muRp6x0xvNfzWha3L1nqy35eriv3n"
        "uM/nuM/nuM/nuM/nuM8vp2KEAAAAAXRSTlMAQObYZgAAAHRJREFUeJxlj7ENgwAMBM/YJQ1F2ALJG9BkgDQsCStkBSTvQcEAkaUU"
        "KAIHd3/6f9tCx3V2k6mA2R7PAj7GuwAauIGVlSQjScBAQwPwAPyIpCdEnh0aCugPpAMMwOAg/avecVtrsFzkhPRtMYy21Y5Z/t//"
        "AoVVGZuGplFjAAAAAElFTkSuQmCC"
    ),
    "graphics/types/dark.png": (
        "680274530ab51775aa5cae3c459c2fe2",
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAANHCcbMD349N6op3rCLijiv2W2oTa3t87ugTD30Cxw"
        "V0b279r279r279r279qr5gDjAAAAAXRSTlMAQObYZgAAAHJJREFUeJxljyEOw0AMBMfVSV1aFulIPtU+pTI8GJYvFJeV9j/BYZFh"
        "QUDjyzKP1rta48ZRq9k3gbvVTwJLYU2AC52sjrhcEFPDtVkdBK4GhOD5f4nWZWgHBeEKQqA945VKtlNtgcfhfGP1mgzzeVw//wcr"
        "cxeg6uvMuwAAAABJRU5ErkJggg=="
    ),
    "graphics/types/move_types_1.pal": (
        "6c7b73cc7fee794233f3fe7538cb037c",
        "SkFTQy1QQUwKMDEwMAoxNgowIDAgMAoxMyAyOCAzOQoyNyA0OCA2MQoyNDggMjQ0IDIyMgoxNjggMTY3IDEyMgoxOTQgNDYgNDAK"
        "MjI2IDE5MSAxMDEKMTgyIDE2MSA1NAoxODMgMTgzIDIwNgoyMzggMTI5IDQ4CjI0NyAyMDggNDQKMTEyIDg3IDcwCjI0NiAyMzkg"
        "MjE4CjI0NiAyMzkgMjE4CjI0NiAyMzkgMjE4CjI0NiAyMzkgMjE4Cg=="
    ),
    "graphics/types/move_types_2.pal": (
        "0ca862100e5a812b43350684ee149a77",
        "SkFTQy1QQUwKMDEwMAoxNgowIDAgMAoxMyAyOCAzOQoyNyA0OCA2MQoyNDggMjQ0IDIyMgoxNjkgMTQzIDI0MwoxNjMgNjIgMTYx"
        "CjExNSA4NyAxNTEKOTkgMTQ0IDI0MAoyNDkgODUgMTM1CjE1MCAyMTcgMjE0CjIwNSAxOTAgMjQ4CjIwMiAxNDMgMjAwCjE3NCAx"
        "NTggMTk1CjE2NSAxOTEgMjQ2CjI1MiAxNTYgMTg1CjE5NCAyMzMgMjMxCg=="
    ),
    "graphics/types/move_types_3.pal": (
        "5ffc6fba743d0623e4021e9832a19612",
        "SkFTQy1QQUwKMDEwMAoxNgowIDAgMAoxMyAyOCAzOQoyNyA0OCA2MQoyNDggMjQ0IDIyMgoxNjYgMTg1IDI2CjEyMiAxOTkgNzYK"
        "MTExIDUzIDI1MgoyMTQgMTMzIDE3MwoyMDMgMjE0IDEyMgoxNzggMjIzIDE1MQoxNzEgMTM4IDI1MwoyMzEgMTg0IDIwNwoyMzEg"
        "MTg0IDIwNwoyMzEgMTg0IDIwNwoyMzEgMTg0IDIwNwoyMzEgMTg0IDIwNwo="
    ),
}


# MD5 dos 20 arquivos VANILLA do pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69
# (medidos em grafica-18/scratch-etapa4/base/graphics/types/). Um destino que
# ainda tem o conteudo vanilla e uma sobrescrita esperada; um destino com
# qualquer outro conteudo (nem vanilla, nem embutido) e conflito e aborta.
VANILLA_MD5: dict[str, str] = {
    "graphics/types/normal.png": "09599a525983d7ee170e4201b9d69de6",
    "graphics/types/fight.png": "74975e123df6a3debe2ed7409ad2ffcb",
    "graphics/types/flying.png": "ffa6991ab9f76fbe7085dd45d57fa869",
    "graphics/types/poison.png": "b26f6e854420185e8e6dd90d44550a8d",
    "graphics/types/ground.png": "d194c4056770005a6b9f16d543d824e1",
    "graphics/types/rock.png": "d76a31b2420425e1432e69d8a24eac66",
    "graphics/types/bug.png": "135b27b9cdbab77119b0c68c7c67e822",
    "graphics/types/ghost.png": "2b3f55a727f99a555a95250b9011a6c6",
    "graphics/types/steel.png": "aee4b3e45f1a887df701b92f422d77a1",
    "graphics/types/fire.png": "87bbd2f104268ec903a9622fb78c4104",
    "graphics/types/water.png": "859a03621fe6f621abe627da1fdb1923",
    "graphics/types/grass.png": "b149301f8ae21444877705eeb1276ec1",
    "graphics/types/electric.png": "f4ee39ba68168d311637448949ceb59c",
    "graphics/types/psychic.png": "0b76f4086d9bf24778655662b3c245e3",
    "graphics/types/ice.png": "eb8be4d70f49306b04cdc9a694151986",
    "graphics/types/dragon.png": "a096143deab753de7ded77b111d66884",
    "graphics/types/dark.png": "75e4f9cc3a1d50961f3e2b6ac98f825d",
    "graphics/types/move_types_1.pal": "069d699af190333f8d6bb997929b3539",
    "graphics/types/move_types_2.pal": "06abfa0d459c465645ea0f6cb99f9841",
    "graphics/types/move_types_3.pal": "13924e2d9807cfbf30529eb86763a3ec",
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
    to_write: list[tuple[Path, str, bytes, str]] = []
    already_ok = 0

    for rel_path, (expected_md5, b64_data) in ASSETS.items():
        raw = decode_and_verify(rel_path, expected_md5, b64_data)
        dest = root / rel_path
        if dest.exists():
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 == expected_md5:
                already_ok += 1
                continue
            if actual_md5 == VANILLA_MD5.get(rel_path):
                to_write.append((dest, expected_md5, raw, "vanilla"))
                continue
            print(
                f"[ERRO] Arquivo existente diverge do embutido e nao e o vanilla: "
                f"{rel_path} (atual={actual_md5}, esperado={expected_md5}, "
                f"vanilla={VANILLA_MD5.get(rel_path)}). Abortando.",
                file=sys.stderr,
            )
            return 1
        to_write.append((dest, expected_md5, raw, "novo"))

    if dry_run:
        for dest, _, _, kind in to_write:
            tag = "sobrescreve vanilla" if kind == "vanilla" else "novo"
            print(f"[DRY-RUN] Escreveria {dest.relative_to(root)} ({tag})")
        print(
            f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos, "
            f"{already_ok} ja identico(s)."
        )
        return 0

    for dest, expected_md5, raw, _kind in to_write:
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
        f"[OK] {len(to_write)} arquivo(s) escrito(s) e verificados, "
        f"{already_ok} ja identico(s) (no-op)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lote 2 (1.8): integra os 17 icones de tipo e as 3 paletas move_types."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se os 20 arquivos estao corretos.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
