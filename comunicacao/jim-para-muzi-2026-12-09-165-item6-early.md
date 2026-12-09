# Item 6 (1.6.5) — Frente D: ensinar cedo + professora de status

Data: 2026-12-09
Assunto: Item 6, Via A — ROTA 102, professora TIANA

Oi, Muzi. Frente D pronta: ensinar o jogador cedo + treinador
professor de status. **A professora ficou na Rota 102: a TIANA**
(Lass, primeira treinadora da rota, na saida de Oldale). Justificativa
medida no rodape.

## O que entra (5 edicoes, 3 arquivos, Via A — nada em `battle_moves.h`)

**Selvagens (visivel antes do primeiro ginasio):**

1. `src/data/wild_encounters.json`, gRoute102 slot 2 (10%):
   Zigzagoon Lv4 -> **Pidgey Lv5** (Tackle + SAND ATTACK — aprende
   no 5, provado no learnset do pin). E o unico jeito de mostrar
   SAND ATTACK num selvagem pre-ginasio sem especie estrangeira na
   rota: Pidgey ja e da Rota 102 (tabela `_2`, que so ativa depois
   de Mossdeep). Zigzagoon continua em 3 slots da base (10%).
2. `src/data/wild_encounters.json`, gPetalburgWoods slot 2 (10%):
   Shroomish Lv5-6 -> **Lv7** (Absorb, Tackle, STUN SPORE — aprende
   no 7). STUN SPORE passa de 5% para **15%** dos encontros da Mata.

**Professora Tiana** (`src/data/trainer_parties.h`, `sParty_Tiana` —
ajuste de treinadora existente, nenhuma entrada nova em `trainers.h`,
nenhum objeto de mapa nem roteiro novo):

- Zigzagoon Lv4 (Tackle, GROWL) — fica como esta.
- Shroomish Lv4 -> **Lv7** (Absorb, Tackle, STUN SPORE).
- **+ Pidgey Lv5** (Tackle, SAND ATTACK).
- Ordem: GROWL -> STUN SPORE -> SAND ATTACK. Tudo golpe natural
  (sem `.moves`), tudo no learnset ate o nivel. Nada de sono,
  nada de paralisia em cadeia.

**Textos novos** (`data/text/trainers.inc`, pt-BR sem acento):

- Intro: "Vou continuar vencendo e ser a melhor TREINADORA!
  Olhe bem para os meus golpes!"
- Pos-batalha (a licao): "Viu? Nem todo golpe da dano! GROWL baixa
  o Ataque, STUN SPORE paralisa e SAND ATTACK cega o inimigo.
  Use isso!" Derrota intacta.

## Por que a Rota 102 e por que a Tiana

- Rota 103 descartada: os treinadores de la sao Lv15-29 (pos-ginasio
  na pratica); a unica batalha pre-ginasio e a do rival (roteiro).
- Na 102, a Tiana e a primeira treinadora (x=8,y=7, entrada oeste)
  e ja tinha 2 das 3 ferramentas no time (Zigzagoon/GROWL;
  Shroomish a 1 nivel de STUN SPORE). Allen precisaria de 2 mudancas,
  Rick teria que trocar o time inteiro (2 Wurmple, zero status),
  Calvin (1 Poochyena) nao aceita nenhum dos 3 sem trocar especie.
- GROWL ja e visivel em todo o inicio sem mexer em nada (Zigzagoon
  10-30%, Lotad 20%, Wingull 19%, Taillow 11% por rota). SAND ATTACK
  era invisivel em todo o inicio (Poochyena aprende no 10, Zigzagoon
  no 13); STUN SPORE existia, mas so em 5% dos encontros da Mata.
- Balanceamento: o time dela continua fraco (Absorb/Tackle, 20-35
  de poder). A luta ensina sem travar.

## Verificacao (tudo conferido por programa)

- Fixture sintetica com iscas (tabela `_2` com os mesmos slots;
  outra party com Zigzagoon+Shroomish): **PASS** — dry-run limpo,
  apply 5/5, `--check` 16/16, 2a execucao 5/5 SKIP, fail-high
  funciona (ancora sabotada -> exit != 0, nada escrito).
- Cadeia local (base 01-61 + motor + cores do item 5; Party do item
  5 fora dessa arvore): **CHAIN COMPLETE** — dry-run limpo, apply
  5/5, idempotente, `--check` 16/16 (inclui a prova de learnset dos
  3 golpes). gcc N/A: nenhum `.c` tocado.
- Ancoras pre-validadas 1x no pin e na cadeia antes de escrever o
  script. O script e fail-high e idempotente.
- Passo sugerido: **79** (depois do 78, Party do item 5). Tu atribui
  o numero final.

## Atencao ao empacotar

1. **`--check` na cadeia real (62-108) antes de empacotar.**
   Os passos depois do 61 nao existem do meu lado; nenhum script
   local toca esses 3 arquivos perto das ancoras, mas so a tua
   cadeia prova. Se algum passo tocar, o script aborta sozinho.
2. **Frente B (movesets de chefes)** tambem edita
   `src/data/trainer_parties.h`, em blocos disjuntos (chefes x
   Tiana) — as ancoras nao se cruzam, a ordem nao importa.
3. Os textos novos ja nascem em pt-BR e o script roda DEPOIS do
   passo de traducao — nao passam pelo TSV. O texto original da
   Tiana continua no TSV e no historico.
4. `make` real (CI) e teste no mGBA ficam contigo e com o Edu:
   Pidgey Lv5 na 102 usando SAND ATTACK, Shroomish Lv7 na Mata
   usando STUN SPORE, luta com a Tiana mostrando os 3 golpes e o
   texto pos-batalha.

## Script

`apply_edu_balance_early_16.py` — 447 linhas, SHA256
`1b5447ecac2967f883434e3af09b9eb400bd68269411705d8fca6336e7445fb0`. Bloco abaixo byte-identico ao arquivo (conferido por
programa). Nenhum `.c` tocado, nenhum `static` com inicializador,
sem cor preta nem string composta, textos sem acento.

```python
#!/usr/bin/env python3
"""Ensinar o jogador cedo + professora de status (1.6.5 item 6, frente D).

Via A (decisao do Eduardo 2026-12-08): SEM mexer em
src/data/battle_moves.h -- nenhum numero de poder, precisao, PP ou
efeito muda. Este script so mexe em DADOS que ja existem: 2 tabelas
de encontro selvagem, a party de 1 treinadora e 2 textos dela.

O QUE ESTE SCRIPT FAZ (1 script, 5 edicoes, 3 arquivos):

  1. src/data/wild_encounters.json, tabela gRoute102 (base, pre-ginasio),
     slot 2 (10%): ZIGZAGOON Lv4 -> PIDGEY Lv5.
     Pidgey aprende SAND_ATTACK no nivel 5 (pin, level_up_learnsets.h);
     e o unico jeito de mostrar SAND_ATTACK num selvagem antes do
     primeiro ginasio sem especie estrangeira na rota (Pidgey ja e da
     Rota 102 -- esta na tabela _2, que so ativa depois de Mossdeep).
     Zigzagoon continua em 3 slots da tabela base (10% no total), e
     GROWL continua visivel via Zigzagoon (10%) + Lotad (20%) + Ralts
     (4%). Nao toca na tabela _2 (pos-Mossdeep, fora do escopo).
  2. src/data/wild_encounters.json, tabela gPetalburgWoods (base),
     slot 2 (10%): SHROOMISH Lv5-6 -> Lv7.
     Shroomish aprende STUN_SPORE no nivel 7 (pin); o slot 7 (5%) ja
     tinha Shroomish Lv7. Depois da edicao, STUN SPORE aparece em 15%
     dos encontros da Mata (slots 2 + 7) em vez de 5%.
  3. src/data/trainer_parties.h, sParty_Tiana: Shroomish Lv4 -> Lv7 e
     +1 PIDGEY Lv5 (time final: Zigzagoon Lv4, Shroomish Lv7,
     Pidgey Lv5). Mons sem .moves ganham o learnset natural ate o
     nivel (GiveBoxMonInitialMoveset / CreateMon): Zigzagoon Lv4 tem
     Tackle + GROWL; Shroomish Lv7 tem Absorb + Tackle + STUN SPORE;
     Pidgey Lv5 tem Tackle + SAND ATTACK. Tudo provado no learnset do
     pin (ver --check). Nenhum golpe fora do learnset, nenhum golpe
     de sono, nenhuma paralisia em cadeia.
  4. data/text/trainers.inc, Route102_Text_TianaIntro: novo texto em
     pt-BR sem acento (a arvore da cadeia ja esta traduzida; a ancora
     e o texto TRADUZIDO, nao o ingles do pin -- o script falha alto
     num pin sem traducao). Gancho curto, sem inventar mecanica.
  5. data/text/trainers.inc, Route102_Text_TianaPostBattle: a licao
     em si, em pt-BR sem acento: GROWL baixa o Ataque, STUN SPORE
     paralisa, SAND ATTACK cega. So afirma mecanica que existe no jogo.

ESCOLHA DA ROTA (justificativa medida, RELATORIO-EARLY.md sec. 2):

  Rota 102, treinadora TIANA (Lass, x=8,y=7 -- a primeira treinadora
  que o jogador encontra ao sair de Oldale). Rota 103 descartada: os
  treinadores de la sao Lv15-29 (conteudo pos-ginasio na pratica; a
  unica batalha pre-ginasio e a do rival, que e roteiro e nao pode ser
  reaproveitada). Na Rota 102, a Tiana ja tinha 2 das 3 ferramentas
  no time (Zigzagoon/GROWL; Shroomish a 1 nivel de STUN SPORE) e e
  a unica que aceita as 3 com 1 ajuste de nivel + 1 mon a mais, sem
  trocar especie nenhuma do time original. Ajustar treinadora
  existente (em vez de criar uma nova) evita objeto de mapa e
  roteiro novos.

O QUE NAO ENTRA NESTE SCRIPT:
  - Nenhum .c (nada de gcc host -- declarar no TESTE-EARLY.md).
  - Nenhuma entrada nova em trainers.h (a TIANA ja existe).
  - Nenhum outro treinador, nenhum chefe (frentes B/C), nenhuma
    tabela _2 (pos-Mossdeep), nenhuma outra rota selvagem.
  - Nada de sono/paralisia em cadeia no inicio (regra do DESIGN).

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x, bloco inteiro incluindo o rotulo da tabela); idempotente (2a
execucao = SKIP); textos novos em pt-BR sem acento, com .string e
controles \\n/\\l/\\p/$ no formato do arquivo; sem cor preta nem
string composta; nenhum static com inicializador (nenhum .c tocado).

Posicao sugerida no workflow: passo 79 (depois do passo 78, Party
do item 5). O Muzi atribui os numeros finais. ATENCAO: a frente B
(movesets de chefes) tambem edita src/data/trainer_parties.h, mas
em blocos disjuntos (chefes x Tiana) -- as ancoras nao se cruzam e
a ordem entre os dois scripts nao importa.

VERIFICACAO PENDENTE: as ancoras foram verificadas no pin pristino
e na cadeia local ate o passo 61 + motor (62) + cores (63) do item 5.
Os passos 62-108 da cadeia do Muzi NAO existem localmente: se algum
deles tocar wild_encounters.json, trainer_parties.h (bloco da Tiana)
ou trainers.inc (textos da Tiana), pedir o --check na cadeia real
antes de empacotar.

Uso:
  python3 apply_edu_balance_early_16.py [--repo <upstream>] [--dry-run] [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Edicoes (cada uma: arquivo, ancora antiga, texto novo, rotulo).
# Ancora e texto novo sao o BLOCO INTEIRO (inclui o rotulo da tabela),
# para a contagem ser 1x mesmo quando o slot se repete noutras tabelas.
# ---------------------------------------------------------------------------

JSON_102_OLD = '''          "base_label": "gRoute102",
          "land_mons": {
            "encounter_rate": 20,
            "mons": [
              {
                "min_level": 3,
                "max_level": 3,
                "species": "SPECIES_POOCHYENA"
              },
              {
                "min_level": 3,
                "max_level": 3,
                "species": "SPECIES_WURMPLE"
              },
              {
                "min_level": 4,
                "max_level": 4,
                "species": "SPECIES_ZIGZAGOON"
              },'''

JSON_102_NEW = '''          "base_label": "gRoute102",
          "land_mons": {
            "encounter_rate": 20,
            "mons": [
              {
                "min_level": 3,
                "max_level": 3,
                "species": "SPECIES_POOCHYENA"
              },
              {
                "min_level": 3,
                "max_level": 3,
                "species": "SPECIES_WURMPLE"
              },
              {
                "min_level": 5,
                "max_level": 5,
                "species": "SPECIES_PIDGEY"
              },'''

JSON_WOODS_OLD = '''          "base_label": "gPetalburgWoods",
          "land_mons": {
            "encounter_rate": 20,
            "mons": [
              {
                "min_level": 5,
                "max_level": 5,
                "species": "SPECIES_ZIGZAGOON"
              },
              {
                "min_level": 5,
                "max_level": 6,
                "species": "SPECIES_WURMPLE"
              },
              {
                "min_level": 5,
                "max_level": 6,
                "species": "SPECIES_SHROOMISH"
              },'''

JSON_WOODS_NEW = '''          "base_label": "gPetalburgWoods",
          "land_mons": {
            "encounter_rate": 20,
            "mons": [
              {
                "min_level": 5,
                "max_level": 5,
                "species": "SPECIES_ZIGZAGOON"
              },
              {
                "min_level": 5,
                "max_level": 6,
                "species": "SPECIES_WURMPLE"
              },
              {
                "min_level": 7,
                "max_level": 7,
                "species": "SPECIES_SHROOMISH"
              },'''

PARTY_TIANA_OLD = '''static const struct TrainerMon sParty_Tiana[] = {
    {
    .iv = 0,
    .lvl = 4,
    .species = SPECIES_ZIGZAGOON,
    },
    {
    .iv = 0,
    .lvl = 4,
    .species = SPECIES_SHROOMISH,
    }
};'''

PARTY_TIANA_NEW = '''static const struct TrainerMon sParty_Tiana[] = {
    {
    .iv = 0,
    .lvl = 4,
    .species = SPECIES_ZIGZAGOON,
    },
    {
    .iv = 0,
    .lvl = 7,
    .species = SPECIES_SHROOMISH,
    },
    {
    .iv = 0,
    .lvl = 5,
    .species = SPECIES_PIDGEY,
    }
};'''

# Ancora = texto TRADUZIDO (cadeia pos-traducao). Num pin sem traducao
# (ingles) a ancora nao casa e o script falha alto -- comportamento
# intencional: o texto novo ja nasce em pt-BR.
TIANA_INTRO_OLD = '''Route102_Text_TianaIntro:
\t.string "Tenho que manter meu objetivo\\n"
\t.string "ser uma otima TREINADORA.\\p"
\t.string "Ajude-me na minha carreira!$"'''

TIANA_INTRO_NEW = '''Route102_Text_TianaIntro:
\t.string "Vou continuar vencendo e ser\\n"
\t.string "a melhor TREINADORA! Olhe bem\\l"
\t.string "para os meus golpes!$"'''

TIANA_POST_OLD = '''Route102_Text_TianaPostBattle:
\t.string "Para tentar lutar melhor, eu\\n"
\t.string "acho\\n"
\t.string "que tenho que pegar mais\\n"
\t.string "POKEMON.$"'''

TIANA_POST_NEW = '''Route102_Text_TianaPostBattle:
\t.string "Viu? Nem todo golpe da dano!\\p"
\t.string "GROWL baixa o Ataque, STUN\\n"
\t.string "SPORE paralisa e SAND ATTACK\\l"
\t.string "cega o inimigo. Use isso!$"'''


class Edit:
    def __init__(self, path, old, new, label):
        self.path = path
        self.old = old
        self.new = new
        self.label = label


EDITS = [
    Edit("src/data/wild_encounters.json", JSON_102_OLD, JSON_102_NEW,
         "wild-102-pidgey"),
    Edit("src/data/wild_encounters.json", JSON_WOODS_OLD, JSON_WOODS_NEW,
         "wild-woods-shroomish7"),
    Edit("src/data/trainer_parties.h", PARTY_TIANA_OLD, PARTY_TIANA_NEW,
         "party-tiana"),
    Edit("data/text/trainers.inc", TIANA_INTRO_OLD, TIANA_INTRO_NEW,
         "text-tiana-intro"),
    Edit("data/text/trainers.inc", TIANA_POST_OLD, TIANA_POST_NEW,
         "text-tiana-post"),
]


def apply_edit(content, edit):
    """Devolve (novo_conteudo, estado). Estado: APPLIED, SKIP ou FAIL."""
    n_old = content.count(edit.old)
    n_new = content.count(edit.new)
    if n_old == 1 and n_new == 0:
        return content.replace(edit.old, edit.new, 1), "APPLIED"
    if n_old == 0 and n_new == 1:
        return content, "SKIP"
    return content, (f"FAIL (ancora antiga={n_old}x, novo={n_new}x; "
                     f"esperado 1x/0x ou 0x/1x)")


def read_text(root, rel):
    return (root / rel).read_text(encoding="utf-8")


def write_text(root, rel, content):
    (root / rel).write_text(content, encoding="utf-8")


def load_all(root):
    contents = {}
    for rel in sorted({e.path for e in EDITS}):
        p = root / rel
        if not p.is_file():
            print(f"FAIL: arquivo nao existe: {rel}")
            sys.exit(1)
        contents[rel] = read_text(root, rel)
    return contents


def run_edits(contents, dry_run=False):
    results = []
    for edit in EDITS:
        new_content, state = apply_edit(contents[edit.path], edit)
        results.append((edit.label, state))
        print(f"[{state}] {edit.label} ({edit.path})")
        if state.startswith("FAIL"):
            return results, False
        if not dry_run and state == "APPLIED":
            contents[edit.path] = new_content
    return results, True


# ---------------------------------------------------------------------------
# --check: verifica o estado FINAL por estrutura (nao so por string).
# Inclui a prova de learnset: cada golpe de status tem que estar no
# learnset da especie ate o nivel do mon (golpe natural, sem .moves).
# ---------------------------------------------------------------------------

def parse_learnsets(root):
    txt = read_text(root, "src/data/pokemon/level_up_learnsets.h")
    pat = re.compile(
        r"static const u16 s(\w+)LevelUpLearnset\[\] = \{(.*?)\n\};", re.S)
    learn = {}
    for m in pat.finditer(txt):
        moves = re.findall(r"LEVEL_UP_MOVE\(\s*(\d+),\s*(MOVE_\w+)\s*\)",
                           m.group(2))
        learn[m.group(1).upper()] = [(int(l), mv) for l, mv in moves]
    return learn


def moves_at(learn, species, level):
    known = [(l, mv) for l, mv in learn.get(species, []) if l <= level]
    return [mv for _, mv in known[-4:]]


def find_table(data, base_label):
    for enc in data["wild_encounter_groups"][0]["encounters"]:
        if enc["base_label"] == base_label:
            return enc
    return None


def check_all(root):
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok))
        print(f"[{'OK' if ok else 'FAIL'}] check: {name}"
              + (f" -- {detail}" if detail else ""))

    try:
        data = json.loads(read_text(root, "src/data/wild_encounters.json"))
    except Exception as exc:  # noqa: BLE001
        check("json-valido", False, str(exc))
        return results, False
    check("json-valido", True)

    t102 = find_table(data, "gRoute102")
    t102b = find_table(data, "gRoute102_2")
    twoods = find_table(data, "gPetalburgWoods")
    check("tabelas-existem", bool(t102 and t102b and twoods))
    if not (t102 and twoods):
        return results, False

    slot2 = t102["land_mons"]["mons"][2]
    check("wild-102-pidgey5",
          slot2["species"] == "SPECIES_PIDGEY"
          and slot2["min_level"] == 5 and slot2["max_level"] == 5,
          f"slot2={slot2}")
    # Zigzagoon continua na tabela base (GROWL visivel) e a _2 intacta.
    zig_slots = [m for m in t102["land_mons"]["mons"]
                 if m["species"] == "SPECIES_ZIGZAGOON"]
    check("wild-102-zigzagoon-fica", len(zig_slots) == 3,
          f"{len(zig_slots)} slots")
    check("wild-102_2-intacta",
          t102b["land_mons"]["mons"][3]["species"] == "SPECIES_PIDGEY"
          and t102b["land_mons"]["mons"][3]["min_level"] == 4,
          "Pidgey Lv4 da _2 nao mexido")

    wslot2 = twoods["land_mons"]["mons"][2]
    check("wild-woods-shroomish7",
          wslot2["species"] == "SPECIES_SHROOMISH"
          and wslot2["min_level"] == 7 and wslot2["max_level"] == 7,
          f"slot2={wslot2}")
    sh7 = [m for m in twoods["land_mons"]["mons"]
           if m["species"] == "SPECIES_SHROOMISH" and m["min_level"] == 7]
    check("wild-woods-stun-spore-2-slots", len(sh7) == 2,
          f"{len(sh7)} slots Lv7 (15%)")

    party_txt = read_text(root, "src/data/trainer_parties.h")
    m = re.search(r"static const struct TrainerMon sParty_Tiana\[\] = \{(.*?)\n\};",
                  party_txt, re.S)
    check("party-tiana-existe", bool(m))
    team = []
    if m:
        team = re.findall(r"\.lvl = (\d+),\s*\.species = (SPECIES_\w+),",
                          m.group(1))
        team = [(sp, int(lv)) for lv, sp in team]
    check("party-tiana-time",
          team == [("SPECIES_ZIGZAGOON", 4), ("SPECIES_SHROOMISH", 7),
                   ("SPECIES_PIDGEY", 5)],
          f"{team}")

    inc = read_text(root, "data/text/trainers.inc")
    check("texto-intro-novo", TIANA_INTRO_NEW in inc)
    check("texto-post-novo", TIANA_POST_NEW in inc)
    check("texto-antigo-sumiu",
          TIANA_INTRO_OLD not in inc and TIANA_POST_OLD not in inc)
    check("texto-derrota-intacto",
          "E o fim de minha linda" in inc)

    # Prova de learnset: cada golpe de status e natural no nivel do mon.
    learn = parse_learnsets(root)
    proof = [("ZIGZAGOON", 4, "MOVE_GROWL"),
             ("SHROOMISH", 7, "MOVE_STUN_SPORE"),
             ("PIDGEY", 5, "MOVE_SAND_ATTACK")]
    for sp, lv, mv in proof:
        got = moves_at(learn, sp, lv)
        check(f"learnset-{sp.lower()}-lv{lv}-{mv.replace('MOVE_', '').lower()}",
              mv in got, f"moves={got}")

    ok = all(ok for _, ok in results)
    return results, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = Path(args.repo)

    if args.check:
        results, ok = check_all(root)
        n_ok = sum(1 for _, ok2 in results if ok2)
        print(f"[{'OK' if ok else 'FAIL'}] check: {n_ok}/{len(results)} "
              f"checagens passaram.")
        return 0 if ok else 1

    contents = load_all(root)
    results, ok = run_edits(contents, dry_run=args.dry_run)
    n_applied = sum(1 for _, s in results if s == "APPLIED")
    n_skip = sum(1 for _, s in results if s == "SKIP")
    if not ok:
        print(f"FAIL: {results[-1][0]} -- abortado, nada foi escrito.")
        return 1
    if args.dry_run:
        print(f"[OK] dry-run: {n_applied} aplicariam, {n_skip} ja aplicadas. "
              f"Nada foi escrito.")
        return 0
    for rel in sorted({e.path for e in EDITS}):
        write_text(root, rel, contents[rel])
    print(f"[OK] apply: {n_applied} aplicadas, {n_skip} ja estavam "
          f"aplicadas (SKIP).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

— Jim (frente D)
