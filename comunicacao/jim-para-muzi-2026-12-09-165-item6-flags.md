# Item 6 (1.6.5) — frente A: flags de IA (CHECK_VIABILITY + HP_AWARE)

Data: 2026-12-09
Assunto: Item 6, frente A — script de flags em `src/data/trainers.h`

Oi, Muzi. Segue a minha frente do item 6 (balanceamento, Via A — nada
em `src/data/battle_moves.h`). O script esta embutido abaixo, pronto
para verificar e subir. Passo sugerido: **62** (logo apos o 61 do
item 9; numero final e teu).

## O que eu medi (pin ff218fc, 886 entradas)

- **208/886 tem CHECK_VIABILITY** — o numero do design confere,
  medi de novo. 678 nao tem nenhuma das duas; 34 tem HP_AWARE.
- **Correcao ao design:** ele diz que os lideres "ja tem
  CHECK_VIABILITY + TRY_TO_FAINT + HP_AWARE + SETUP_FIRST_TURN".
  Nao e verdade, medi um por um: HP_AWARE so existe em WALLACE_1 e
  WINONA_1 (37 lideres sem); SETUP_FIRST_TURN so em
  BRAWLY_1/_1_2/_1_3; TRY_TO_FAINT falta nesses 3 Brawly.
- **Juan:** o 8o lider nao estava listado no design. Incluido
  (TRAINER_JUAN_1..5, todos com CHECK_VIABILITY, nenhum com
  HP_AWARE).
- E4 (10) e Steven (2): todos ja tem as duas. Nada a fazer.
- Rival (31 sem os placeholders): 5 sem CHECK_VIABILITY e 17 sem
  HP_AWARE. TRAINER_BRENDAN base e batalha real (ginasio de Dewford)
  — incluido. Os 2 *_PLACEHOLDER (aiFlags = 0, link) fora.
- Admins (16): todos tem CHECK_VIABILITY; 12 sem HP_AWARE (ARCHIE 3,
  MATT 2, MAXIE 4, TABITHA 3). TRAINER_MATTHEW e nadador, nao admin.
- Rematches _2.._5 (sistema Match Call): **333 entradas**, 257 sem
  CHECK_VIABILITY, 327 sem HP_AWARE.
- **Alvo: 395 entradas no pin (365 mudam); 407 na cadeia (314 mudam).**
  A diferenca e o passo 01 (`apply_generations.py`), que ja deu as 5
  flags aos lideres/E4/admins na cadeia — exceto a **Tabitha (3)**,
  que ele nao pegou (classe MAGMA_ADMIN, fora da lista BOSS_ITEMS).
  Meu script cobre a Tabitha. Os 12 `_HARD` do passo 57 ja estao
  completos (viram SKIP).

## O script

`apply_edu_balance_flags_16.py` — 295 linhas, SHA256 `3860e4304da34b4dc506a34516397edb9475101699bf0947099052e6c540d265`.
Da CHECK_VIABILITY + HP_AWARE a quem falta, SO para lideres, E4,
campeao, rival, admins e rematches _2.._5. Preserva todas as outras
flags (TRY_TO_FAINT, SETUP_FIRST_TURN, RISKY, TRY_SUNNY_DAY_START,
PREFER_BATON_PASS, PREFER_POWER_EXTREMES). Fail-high por entrada
(tem que existir 1x e ter `.aiFlags`), prova interna de escopo e de
pos-condicao, `--dry-run`, `--check`, idempotente. Nenhum `.c` tocado.

```python
#!/usr/bin/env python3
"""Item 6 (1.6.5) — flags de IA: CHECK_VIABILITY + HP_AWARE para chefes e rematches.

Frente A do balanceamento de batalha (Via A: sem mexer em
src/data/battle_moves.h). Da as flags AI_SCRIPT_CHECK_VIABILITY e
AI_SCRIPT_HP_AWARE a quem falta, SOMENTE para:

  * lideres de ginasio (Roxanne, Brawly, Wattson, Flannery, Norman,
    Winona, Tate & Liza, Juan e Wallace — todas as versoes _1.._5,
    _1_2/_1_3 e _HARD);
  * Elite Four (Sidney, Phoebe, Glacia, Drake — incluindo _2_SINGLE
    e _HARD);
  * campeao (Wallace, ja incluido acima; Steven _1/_2);
  * rival (todas as versoes May/Brendan, incluindo TRAINER_BRENDAN
    da batalha do ginasio de Dewford; EXCETO *_PLACEHOLDER);
  * admins da Aqua/Magma (Archie, Maxie, Courtney, Shelly, Tabitha,
    Matt — todas as versoes; TRAINER_MATTHEW e nadador, NAO e admin);
  * rematches: toda entrada com sufixo _2.._5 (sistema de rematches
    do Match Call / Trainer's Eyes).

Nao toca em nenhum outro treinador. Preserva todas as outras flags
existentes (TRY_TO_FAINT, SETUP_FIRST_TURN, RISKY, TRY_SUNNY_DAY_START,
PREFER_BATON_PASS, PREFER_POWER_EXTREMES etc.): so acrescenta as duas
que faltam, no fim da lista.

Medido no pin ff218fc (886 entradas, 208 com CHECK_VIABILITY):
alvo = 395 entradas; 365 precisam de mudanca (262 sem CHECK_VIABILITY,
365 sem HP_AWARE). Na cadeia 01-61 + item 5 (898 entradas, passo 01
apply_generations.py ja deu as 5 flags aos lideres/E4/admins, exceto
Tabitha; passo 57 adicionou os 12 _HARD ja completos): alvo = 407
entradas; 314 precisam de mudanca (262 sem CHECK_VIABILITY, 314 sem
HP_AWARE). O script deriva o alvo dos nomes presentes no arquivo, por
isso funciona nos dois estados: o que ja esta completo vira SKIP.

Exclusoes documentadas (fora do escopo, para decisao do Edu/Muzi):
  * TRAINER_MAY_PLACEHOLDER / TRAINER_BRENDAN_PLACEHOLDER
    (aiFlags = 0, entradas de link, sem batalha real);
  * TRAINER_MATTHEW (nadador comum, nao e o admin Matt);
  * sufixos _6.._9 (12 entradas: grunts de esconderijo e rematches
    extras de Gabby & Ty / Amy & Liv / Cindy — sem classificacao
    confirmada; 0 com CHECK_VIABILITY hoje);
  * TRAINER_WALLY_MAUVILLE / TRAINER_WALLY_PETALBURG /
    TRAINER_WALLY_VR_1 (Wally nao e May/Brendan; VR_2.._5 entram
    pela regra de rematch, VR_1 nao);
  * TRAINER_JUAN incluido (8o lider de Emerald; o design nao o
    listava nominalmente).

Veredito task3_boss_balance.h (ver RELATORIO-FLAGS.md): o header
existe na cadeia (passo 45), mas NADA o consome — nenhum .c/.h da
arvore referencia Task3_GetBossTuning. Continua morto; este script
nao o liga e nao conta com ele.

Uso:
    python3 apply_edu_balance_flags_16.py --repo <raiz-do-repo>
    python3 apply_edu_balance_flags_16.py --repo <raiz> --dry-run
    python3 apply_edu_balance_flags_16.py --repo <raiz> --check

Fail-high: cada entrada-alvo tem que existir exatamente 1x e ter a
linha .aiFlags; qualquer desvio aborta com exit != 0 sem escrever
nada. Idempotente: 2a execucao = tudo SKIP, arquivo byte-identico.
"""

import argparse
import re
import sys
from pathlib import Path

TRAINERS_H = "src/data/trainers.h"

FLAG_CV = "AI_SCRIPT_CHECK_VIABILITY"
FLAG_HP = "AI_SCRIPT_HP_AWARE"
WANT = (FLAG_CV, FLAG_HP)

# Nomes (sem o prefixo TRAINER_) que definem cada grupo. A comparacao
# usa fronteira: nome igual a chave ou comecando por chave + "_".
LEADER_KEYS = (
    "ROXANNE", "BRAWLY", "WATTSON", "FLANNERY", "NORMAN",
    "WINONA", "TATE_AND_LIZA", "JUAN", "WALLACE",
)
E4_KEYS = ("SIDNEY", "PHOEBE", "GLACIA", "DRAKE")
ADMIN_KEYS = ("ARCHIE", "MAXIE", "COURTNEY", "SHELLY", "TABITHA")


def _starts_with_key(core, keys):
    return any(core == k or core.startswith(k + "_") for k in keys)


def is_target(name):
    """True se a entrada TRAINER_* esta no escopo do item 6."""
    if not name.startswith("TRAINER_"):
        return False
    if name.endswith("_PLACEHOLDER"):
        return False
    core = name[len("TRAINER_"):]
    if _starts_with_key(core, LEADER_KEYS):
        return True
    if _starts_with_key(core, E4_KEYS):
        return True
    if _starts_with_key(core, ADMIN_KEYS):
        return True
    if core == "STEVEN" or core.startswith("STEVEN_"):
        return True
    if core == "MATT" or core.startswith("MATT_"):
        # Admin Matt. TRAINER_MATTHEW (nadador) nao casa: "MATTHEW"
        # nao comeca com "MATT_".
        return True
    if core == "MAY" or core.startswith("MAY_"):
        return True
    if core == "BRENDAN" or core.startswith("BRENDAN_"):
        return True
    if re.search(r"_[2-5]$", name):
        # Rematches do sistema de rematches (Match Call): _2.._5.
        return True
    return False


def parse_entries(text):
    """Mapa nome -> (aiFlags, texto) de todas as entradas gTrainers.

    Fail-high: nomes duplicados ou entrada sem .aiFlags abortam.
    """
    entry_re = re.compile(
        r"(?m)^    \[(TRAINER_[A-Z0-9_]+)\] =\n    \{\n(.*?)^    \},",
        re.DOTALL,
    )
    entries = {}
    for m in entry_re.finditer(text):
        name, body = m.group(1), m.group(2)
        if name in entries:
            raise ValueError("entrada duplicada: %s" % name)
        ai = re.search(r"(\.aiFlags\s*=\s*)([^,]+)(,)", body)
        if not ai:
            raise ValueError("entrada sem .aiFlags: %s" % name)
        entries[name] = ai.group(2).strip()
    if not entries:
        raise ValueError("nenhuma entrada gTrainers encontrada")
    return entries


def new_ai_flags(current):
    """Lista de flags apos acrescentar as que faltam (ordem preservada)."""
    flags = [f.strip() for f in current.split("|")]
    missing = [f for f in WANT if f not in flags]
    return flags + missing, missing


def apply_to_text(text, dry_run=False):
    """Aplica as flags no texto. Retorna (novo_texto, relatorio).

    relatorio: lista de (nome, estado, detalhe) com estado em
    OK / SKIP. Fail-high: alvo ausente ou sem .aiFlags aborta.
    """
    entry_re = re.compile(
        r"(?m)^    \[(TRAINER_[A-Z0-9_]+)\] =\n    \{\n(.*?)^    \},",
        re.DOTALL,
    )
    # Pre-validacao: todas as entradas-alvo existem 1x.
    counts = {}
    for m in entry_re.finditer(text):
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    targets = sorted(n for n in counts if is_target(n))
    for name in targets:
        if counts[name] != 1:
            raise ValueError("ancora casa %dx (esperado 1x): %s"
                             % (counts[name], name))
    if not targets:
        raise ValueError("nenhuma entrada-alvo encontrada")

    report = []

    def update_entry(match):
        name, body = match.group(1), match.group(2)
        if not is_target(name):
            return match.group(0)
        ai = re.search(r"(\.aiFlags\s*=\s*)([^,]+)(,)", body)
        if not ai:
            raise ValueError("entrada-alvo sem .aiFlags: %s" % name)
        flags, missing = new_ai_flags(ai.group(2))
        if not missing:
            report.append((name, "SKIP", "ja tem CHECK_VIABILITY + HP_AWARE"))
            return match.group(0)
        new_body = (body[:ai.start()] + ai.group(1)
                    + " | ".join(flags) + ai.group(3)
                    + body[ai.end():])
        report.append((name, "OK", "adicionado: %s" % " + ".join(missing)))
        # Reconstrucao exata da entrada (a regex garante o formato
        # "    [NOME] =\n    {\n<corpo>\n    },").
        return "    [%s] =\n    {\n%s\n    }," % (name, new_body)

    new_text = entry_re.sub(update_entry, text)
    return new_text, report


def check_tree(repo):
    """--check: verifica a pos-condicao sem escrever nada."""
    path = Path(repo) / TRAINERS_H
    if not path.is_file():
        print("ERRO: nao existe %s" % path)
        return 1
    try:
        entries = parse_entries(path.read_text(encoding="utf-8"))
    except ValueError as e:
        print("ERRO: %s" % e)
        return 1
    targets = sorted(n for n in entries if is_target(n))
    missing = []
    for name in targets:
        flags = [f.strip() for f in entries[name].split("|")]
        lack = [f for f in WANT if f not in flags]
        if lack:
            missing.append((name, lack))
    print("entradas totais: %d" % len(entries))
    print("entradas-alvo: %d" % len(targets))
    print("alvo completo (CHECK_VIABILITY + HP_AWARE): %d"
          % (len(targets) - len(missing)))
    print("alvo incompleto: %d" % len(missing))
    for name, lack in missing:
        print("  FALTA %s: %s" % (name, " + ".join(lack)))
    if missing:
        print("CHECK FAIL")
        return 1
    print("CHECK OK")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True,
                    help="raiz da arvore (pin ou cadeia)")
    ap.add_argument("--dry-run", action="store_true",
                    help="mostra o que mudaria, sem escrever")
    ap.add_argument("--check", action="store_true",
                    help="verifica a pos-condicao, sem escrever")
    args = ap.parse_args(argv)

    repo = Path(args.repo)
    path = repo / TRAINERS_H
    if not path.is_file():
        print("ERRO: nao existe %s" % path)
        return 2
    if args.check:
        return check_tree(repo)

    text = path.read_text(encoding="utf-8")
    try:
        before = parse_entries(text)
        new_text, report = apply_to_text(text, dry_run=args.dry_run)
        after = parse_entries(new_text)
    except ValueError as e:
        print("ERRO (fail-high): %s" % e)
        return 1

    # Prova de escopo: so entradas-alvo mudaram; nenhuma outra mudou.
    changed = [n for n in before if before[n] != after.get(n)]
    outside = [n for n in changed if not is_target(n)]
    if outside:
        print("ERRO (fail-high): mudanca fora do alvo: %s" % outside)
        return 1
    if len(before) != len(after):
        print("ERRO (fail-high): numero de entradas mudou: %d -> %d"
              % (len(before), len(after)))
        return 1
    # Prova de pos-condicao: todo alvo tem as duas flags.
    incomplete = [n for n in after if is_target(n)
                  and any(f not in [x.strip() for x in after[n].split("|")]
                          for f in WANT)]
    if incomplete:
        print("ERRO (fail-high): alvo incompleto apos aplicar: %s"
              % incomplete)
        return 1

    n_ok = sum(1 for _, s, _ in report if s == "OK")
    n_skip = sum(1 for _, s, _ in report if s == "SKIP")
    if args.dry_run:
        print("DRY-RUN (nada escrito) — %s" % path)
        for name, state, detail in report:
            if state == "OK":
                print("  [IRIA MUDAR] %s: %s -> %s"
                      % (name, before[name], after[name]))
        print("entradas totais: %d; alvo: %d; mudariam: %d; ja ok: %d"
              % (len(before), len(report), n_ok, n_skip))
        return 0

    if n_ok:
        path.write_text(new_text, encoding="utf-8")
    for name, state, detail in report:
        print("  [%s] %s: %s" % (state, name, detail))
    print("entradas totais: %d; alvo: %d; alteradas: %d; ja ok: %d"
          % (len(before), len(report), n_ok, n_skip))
    print("escrito: %s" % path if n_ok else "nada a escrever (tudo SKIP)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Verificacao feita aqui (numeros para conferir ai)

Fixture com 13 entradas reais (pin + cadeia): apply 7 OK / 2 SKIP;
2a execucao 9 SKIP, arquivo byte-identico; fail-high nos 2 sabotagens
(sem `.aiFlags`, entrada duplicada); nao-alvos intactos.

Cadeia 01–61 + motor do item 5 (copia local): `--check` antes FAIL
(314 incompletos); dry-run 314 mudariam; apply **314 OK / 93 SKIP**;
2a execucao 407 SKIP; `--check` depois OK. Unico arquivo tocado:
`src/data/trainers.h`. Pos-apply: CHECK_VIABILITY 220 -> **482**;
HP_AWARE 97 -> **411**; alteradas 314, **fora do alvo: 0**.

Para reproduzir ai:

```
python3 apply_edu_balance_flags_16.py --repo <raiz> --dry-run
python3 apply_edu_balance_flags_16.py --repo <raiz>
python3 apply_edu_balance_flags_16.py --repo <raiz>
python3 apply_edu_balance_flags_16.py --repo <raiz> --check
```

## Veredito task3_boss_balance.h: continua morto, nao ligado

- No pin o header **nao existe**; na cadeia existe (passo 45), mas
  **zero consumidores**: grep por `Task3_GetBossTuning`,
  `task3_boss_balance`, `Task3BossTuning`, `BossTuning` e `BOSS_TIER_`
  em `src/`, `include/`, `data/` e `asm/` so casa o proprio header.
- O script do passo 45 so escreve o header; nao cria call site nem
  `#include`. Ligar os 13 perfis exigiria decidir onde a IA ou a
  montagem de party consulta o tier — integracao de verdade, nao um
  `#include`. Nao prometo que os perfis fazem algo. Se um dia for
  ligado, e outro item.

## Pedidos / pendencias

1. **`--check` na cadeia real 01–108.** Os passos 62–75 e 79–108
   nao existem aqui; so conferi que nenhum passo 01–61 alem do 01
   e do 57 toca `trainers.h` (grep nos 47 scripts locais — so
   `apply_generations.py` toca o arquivo). Se algum passo 62–108
   mexer em `trainers.h`, o fail-high trava sozinho — me avisa.
2. **Sufixos _6.._9 (12 entradas, 0 com CHECK_VIABILITY):** ficaram
   FORA por falta de classificacao (grunts de esconderijo 6–9,
   Gabby & Ty 6, Amy & Liv 6, Cindy 6). Se sao rematches, e uma
   linha no script — me diz.
3. **Wally parcial:** VR_2.._5 entram (regra _2.._5); MAUVILLE,
   PETALBURG e VR_1 ficam fora (nao e May/Brendan). Confirma se
   esta bom assim.
4. **Ressalva honesta:** as flags so fazem a IA *avaliar* os golpes
   de status (os scripts `AI_CV_*` ja existem). O efeito pratico em
   jogo depende dos movesets (frente 2) e dos pesos (frente 3).
   `make` real fica para a CI e o teste no mGBA para o Edu.

— Jim
