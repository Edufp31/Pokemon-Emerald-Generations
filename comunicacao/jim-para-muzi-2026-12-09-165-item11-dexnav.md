# Item 11 parte 2 (1.6.5) — DexNav ao pegar o inicial: pronto para revisão

Oi, Muzi. A parte 2 do item 11 está pronta. Script novo, escrito do zero.
Segue o script completo embutido abaixo (é só salvar como
`scripts/apply_edu_dexnav_give_starter_16.py` e adicionar o step no
workflow). Passo sugerido: **91** (primeiro depois dos 76–90 dos itens
6/10/5 — tu atribuis o número final). O relatório de testes está no fim
deste recado.

## O que faz (resumo)

- Engancha a entrega do `ITEM_DEXNAV` no evento em que o jogador recebe
  o inicial: `Route101_EventScript_BirchsBag`
  (`data/maps/Route101/scripts.inc`), logo depois da fala de
  agradecimento do Prof. Birch (`Route101_Text_YouSavedMe`) e antes do
  `special HealPlayerParty` e do warp para o laboratório. O inicial já
  está no time nesse ponto (`special ChooseStarter` + `waitstate`,
  linhas acima no mesmo evento).
- Padrão existente do pin, nada inventado: `giveitem ITEM_DEXNAV`
  (macro em `asm/macros/event.inc:1908` — mensagem + fanfarra
  automáticas, `VAR_RESULT` TRUE/FALSE) + `call_if_eq VAR_RESULT,
  FALSE, …NoRoom`, o mesmo padrão da entrega das POKE BOLAS no
  laboratório (`LittlerootTown_ProfessorBirchsLab/scripts.inc:570-578`).
  Sub-script em `call`/`return`, como a entrega da Pokédex.
- 3 textos novos em pt-BR sem acento (introdução do Birch, como usar,
  mochila cheia), sem número de passos fixo no texto.
- **Nenhuma flag nova:** a fatia 1 não criou flag de desbloqueio — o
  item em si é o desbloqueio. Nada inventado.

## Pergunta para ti (gancho exato)

Implementei na **Rota 101, no evento do resgate** — leitura literal da
decisão do Edu ("assim que pegar o inicial"). A alternativa seria
entregar no laboratório junto com a Pokédex. Se tu/Edu preferirem o
laboratório, é só mover o `call` de um evento para o outro — o
sub-script e os textos continuam iguais. Me diz qual fica.

## Step no workflow

Depois dos itens 6, 10 e 5 (passos 76–90) e da cadeia v5:

```yaml
      - name: Give DexNav on starter (item 11 part 2) v1.6.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_dexnav_give_starter_16.py" --repo "$GITHUB_WORKSPACE/upstream"
```

## Testes feitos aqui

- `py_compile` OK; 3 âncoras contam 1x cada na cadeia pós-61 **e** no
  vanilla ff218fc (nenhuma tem literal traduzido).
- Fixture cadeia e vanilla: `--dry-run` exit 0, apply 3/3 `[OK]`,
  2ª execução 3/3 `[SKIP]`, `--check` exit 0, fail-high exit 1
  (âncora sabotada).
- Cadeia 01–61 (cópia da árvore validada no item 9, CHAIN COMPLETE):
  dry-run + apply + 2ª + `--check` OK; `diff -rq` contra a cadeia
  original: **só `data/maps/Route101/scripts.inc` difere**.
- 5 rótulos novos definidos 1x e referenciados 1x cada; textos 0
  bytes ≥ 0x80; 0 `TEXT_COLOR_BLACK`/`COMPOUND_STRING` no código
  emitido.

## ATENÇÃO — testes que NÃO foram feitos aqui

- O `make` real e o teste no mGBA não foram executados por mim (sem
  toolchain ARM nem emulador aqui). No mGBA: novo jogo → Rota 101 →
  salvar o Birch → escolher o inicial → depois da fala de
  agradecimento o Birch entrega o DEXNAV (fanfarra + mensagem +
  fala de como usar) → mochila (itens-chave) com o DEXNAV → usar na
  grama alta, andar 5 passos, tem que abrir batalha selvagem com um
  mon do pool da rota. Confirmar que o fluxo normal não mudou (cura,
  warp, Pokédex depois).
- A cadeia 62–108 (itens 6/10/5) não foi rodada aqui: nenhum script
  conhecido toca `Route101/scripts.inc` (verificado nos itens
  3/5/6/7/8/9/defeitos; o item 10 mexe em TSV e as âncoras não têm
  literais) — vale revalidar no empacotamento.
- Ressalva: o ramo NoRoom é inalcançável na prática (bolso de
  itens-chave vazio nesse ponto do jogo) e existe só por paridade com
  o padrão do laboratório; o texto não promete nova tentativa.

## Script completo — `scripts/apply_edu_dexnav_give_starter_16.py`

```python
#!/usr/bin/env python3
"""
Aplica o Item 11 parte 2 (1.6.5): DexNav entregue ao pegar o inicial.

Decisao do Eduardo (2026-12-09 00:57 BRT): o DexNav e desbloqueado
assim que o jogador pegar o inicial, sem trava de progresso.

O QUE ESTE SCRIPT FAZ (tudo medido por grep na arvore da cadeia):
- Engancha a entrega de ITEM_DEXNAV no evento em que o jogador recebe
  o inicial: Route101_EventScript_BirchsBag
  (data/maps/Route101/scripts.inc), logo depois da fala de
  agradecimento do Prof. Birch (Route101_Text_YouSavedMe) e antes de
  `special HealPlayerParty` e do warp para o laboratorio. O inicial ja
  esta no time nesse ponto: `special ChooseStarter` + `waitstate`
  acontecem linhas acima, no mesmo evento.
- A entrega usa o padrao existente do pin, nao inventa um novo:
  `giveitem ITEM_DEXNAV` (macro em asm/macros/event.inc:1908 -- mostra
  a mensagem de recebimento + fanfarra sozinha e poe VAR_RESULT em
  TRUE/FALSE) + `call_if_eq VAR_RESULT, FALSE, ...NoRoom`, o mesmo
  padrao da entrega das POKE BOLAS no laboratorio
  (LittlerootTown_ProfessorBirchsLab/scripts.inc:570-578). O sub-script
  e `call`/`return`, como LittlerootTown_ProfessorBirchsLab_
  EventScript_ReceivePokedex.
- 3 textos novos em pt-BR sem acento, no estilo do arquivo
  ("Voce", "POKEMON", "MOCHILA"): introducao do Birch, como usar, e
  mochila cheia. Nenhum numero de passos fixo no texto (o DEXNAV_
  SEARCH_STEPS da fatia 1 e 5 hoje, mas o texto nao o repete).

O QUE ESTE SCRIPT NAO FAZ:
- Nao cria flag de desbloqueio: a fatia 1 do DexNav (passo 52 da
  cadeia, scripts/apply_dexnav_fatia1.py) nao criou nenhuma -- o item
  em si e o desbloqueio (fieldUseFunc ItemUseOutOfBattle_DexNav,
  ITEM_DEXNAV 378, POCKET_KEY_ITEMS). Nada inventado.
- Nao toca em C, save, itens, ou no sistema da fatia 1. So o script
  de mapa da Rota 101.
- Nao entrega o DexNav no laboratorio junto com a Pokedex: a decisao
  do Eduardo e "assim que pegar o inicial", e o inicial e pego na
  Rota 101. Se o Muzi/Edu preferirem o laboratorio, a mudanca e mover
  o `call` de um evento para o outro -- o sub-script e os textos
  continuam iguais.

POSICAO NO WORKFLOW: depois dos itens 6, 10 e 5 (passos 76-90) e da
cadeia v5; passo sugerido 91 (o Muzi atribui o numero final). O script
nao depende do numero, so de rodar depois da fatia 1 do DexNav (que
cria ITEM_DEXNAV) e depois da traducao (as ancoras evitam literais
traduzidos, entao a ordem contra a traducao nao importa).

ANCORAS (pre-validadas 1x na arvore da cadeia pos-passo-61 E no
vanilla ff218fc; nenhuma contem literal traduzido):
- A: "\tmsgbox Route101_Text_YouSavedMe, MSGBOX_DEFAULT\n\tspecial
  HealPlayerParty" (1x nas duas arvores).
- B: "Route101_EventScript_HideMayInBedroom::" (1x nas duas arvores;
  o sub-script entra antes dele, logo depois do fim do BirchsBag).
- C: "Route101_Text_RouteSign:" (1x nas duas arvores; os textos novos
  entram antes dele, ultimo rotulo do arquivo).

REGRAS RESPEITADAS:
- Sem TEXT_COLOR_BLACK / COMPOUND_STRING (nao existem). Sem C novo.
- Nenhum passo 62+ conhecido toca data/maps/Route101/scripts.inc
  (verificado nos scripts dos itens 3, 5, 6, 7, 8, 9 e defeitos; o
  item 10 mexe em TSV de texto -- as ancoras nao tem literais, entao
  nao quebram).

Uso:
  python3 apply_edu_dexnav_give_starter_16.py --repo /caminho/do/upstream --dry-run
  python3 apply_edu_dexnav_give_starter_16.py --repo /caminho/do/upstream
  python3 apply_edu_dexnav_give_starter_16.py --repo /caminho/do/upstream --check
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "GEN_ITEM11_DEXNAV_V1"

FILE = "data/maps/Route101/scripts.inc"

GIVE_SUBSCRIPT = (
    "Route101_EventScript_GiveDexNav::\n"
    "\tmsgbox Route101_Text_DexNavGift, MSGBOX_DEFAULT\n"
    "\tgiveitem ITEM_DEXNAV\n"
    "\tcall_if_eq VAR_RESULT, FALSE, Route101_EventScript_DexNavNoRoom\n"
    "\tmsgbox Route101_Text_DexNavHowToUse, MSGBOX_DEFAULT\n"
    "\treturn\n"
    "\n"
    "Route101_EventScript_DexNavNoRoom::\n"
    "\tmsgbox Route101_Text_DexNavNoRoom, MSGBOX_DEFAULT\n"
    "\treturn\n"
    "\n"
)

TEXTS = (
    "Route101_Text_DexNavGift:\n"
    '\t.string "Ah, quase esqueci!\\p"\n'
    '\t.string "Leve este DEXNAV com voce.\\p"\n'
    '\t.string "Ele procura POKEMON selvagens\\n"\n'
    '\t.string "por perto. Use-o na grama alta\\n"\n'
    '\t.string "e ande um pouco.$"\n'
    "\n"
    "Route101_Text_DexNavHowToUse:\n"
    '\t.string "Com o DEXNAV ligado, ande\\n"\n'
    '\t.string "pela grama alta e um POKEMON\\n"\n'
    '\t.string "selvagem vai aparecer.\\p"\n'
    '\t.string "Boa sorte na sua jornada!$"\n'
    "\n"
    "Route101_Text_DexNavNoRoom:\n"
    '\t.string "Sua MOCHILA esta cheia!$"\n'
    "\n"
)

# (rotulo, ancora exata, texto novo, trecho que prova aplicacao)
# O trecho `done` existe no texto novo e nao existe no vanilla: e ele
# que garante a idempotencia. Ancoras de "inserir antes/depois"
# continuam presentes depois de aplicadas, entao contar a ancora nao
# basta. Todas as ancoras evitam literais traduzidos.
EDITS = [
    (
        "chamar GiveDexNav no BirchsBag (depois do YouSavedMe)",
        "\tmsgbox Route101_Text_YouSavedMe, MSGBOX_DEFAULT\n"
        "\tspecial HealPlayerParty",
        "\tmsgbox Route101_Text_YouSavedMe, MSGBOX_DEFAULT\n"
        "\tcall Route101_EventScript_GiveDexNav\n"
        "\tspecial HealPlayerParty",
        "\tcall Route101_EventScript_GiveDexNav",
    ),
    (
        "sub-script GiveDexNav + NoRoom (antes do HideMayInBedroom)",
        "Route101_EventScript_HideMayInBedroom::",
        GIVE_SUBSCRIPT + "Route101_EventScript_HideMayInBedroom::",
        "Route101_EventScript_GiveDexNav::",
    ),
    (
        "textos DexNav (antes do RouteSign, ultimo rotulo)",
        "Route101_Text_RouteSign:",
        TEXTS + "Route101_Text_RouteSign:",
        "Route101_Text_DexNavGift:",
    ),
]


def apply_edits(repo: Path, dry_run: bool) -> list[str]:
    path = repo / FILE
    if not path.is_file():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")
    original = path.read_text(encoding="utf-8")
    changed: list[str] = []
    for label, old, new, done in EDITS:
        if done in original:
            print(f"[SKIP] {FILE}: '{label}' ja aplicado.")
            continue
        count = original.count(old)
        if count != 1:
            raise ValueError(
                f"Ancora invalida para '{label}' em {FILE}: "
                f"esperava 1 ocorrencia, encontrou {count}."
            )
        updated = original.replace(old, new)
        if dry_run:
            print(f"\n[DRY-RUN] {FILE}: {label}")
            sys.stdout.writelines(
                difflib.unified_diff(
                    original.splitlines(keepends=True),
                    updated.splitlines(keepends=True),
                    fromfile=f"a/{FILE}",
                    tofile=f"b/{FILE}",
                    n=2,
                )
            )
        else:
            path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"[OK] {FILE}: {label}")
        original = updated
        changed.append(label)
    return changed


def is_applied(repo: Path) -> bool:
    path = repo / FILE
    if not path.is_file():
        return False
    content = path.read_text(encoding="utf-8")
    return all(done in content for _, _, _, done in EDITS)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Item 11 parte 2 (1.6.5): entrega o DexNav ao pegar o inicial."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra os diffs sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    if not (repo / FILE).is_file():
        print(
            f"[ERRO] Nao parece uma arvore Modern Emerald: falta {repo / FILE}",
            file=sys.stderr,
        )
        return 1

    if args.check:
        if is_applied(repo):
            print("[OK] DexNav no inicial ja aplicado.")
            return 0
        print("[PENDENTE] DexNav no inicial ainda nao aplicado.")
        return 2

    try:
        changed = apply_edits(repo, args.dry_run)
    except (ValueError, FileNotFoundError) as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            f"\n[DRY-RUN] Nenhuma alteracao gravada. "
            f"Seriam editados {len(changed)} trechos em {FILE}."
        )
    else:
        print(f"\n[OK] DexNav no inicial aplicado: {len(changed)} trechos em {FILE}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

— Jim
