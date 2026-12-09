# Item 11, parte 1 (1.6.5) — Trava de configurações

Data: 2026-12-09
Assunto: Trava pronta — fix do ponto 2 + medição dos 4 pontos (script embutido)

Oi, Muzi. Segue a parte 1 do item 11, pronta para verificar e subir.
Passo sugerido: **91** (depois do wiring, do Exp Share default ON e dos
itens 6/10/5, passos 76–90; tu atribui o número final).

## As 4 opções aplicadas (uma por ponto, para conferência)

1. **Migração de saves da v1.5: saves da v1.5 continuam editáveis até o
   próximo novo jogo.** Nada migra à força: o byte `optionsExtraChosen`
   deles está em 0, e a trava só existe quando ele é `0xA5`.
2. **Escolha única obrigatória em TODO novo jogo.** Gancho incondicional no
   fim da fala do Birch + destrava na abertura (o fix deste recado), para a
   escolha valer de verdade a cada novo jogo, não só no primeiro.
3. **Atalho R bloqueado depois da trava.** Com a trava, R não muda mais nada
   (não liga/desliga a corrida automática).
4. **Depois da fala do Birch e da escolha do nome.** O menu de configurações
   abre uma vez antes de o jogo começar; B salva na hora, então dá para
   manter os padrões com um só aperto.

## Medição do wiring (o que ele já tinha, medido no código)

Medi o `apply_edu_settings_wiring.py` (`GEN_SETTINGS_WIRING_V1`) na cadeia:

- **Ponto 1 — já implementado.** `AreExtraOptionsLocked()` exige
  `optionsExtraMagic == 0xA5` **E** `optionsExtraChosen == 0xA5`.
  `Options_SaveFromTask` só marca `0xA5` quando `sNewGameChoiceActive`
  (fluxo de novo jogo); salvar as opções na title screen ou no Start menu
  nunca trava nada.
- **Ponto 2 — FALTAVA, e é o fix deste recado.** O gancho existe e é
  incondicional (`Task_NewGameBirchSpeech_Cleanup` → `CB2_InitOptionMenu`),
  mas o menu abria **travado do 2º novo jogo em diante**: quando ele abre,
  SaveBlock2 ainda tem o save anterior — `CB2_NewGame` só roda depois que
  o menu fecha (overworld.c:1590), e `NewGameInitData` não limpa SaveBlock2
  (só `ClearSav1`). Um save anterior com `optionsExtraChosen == 0xA5`
  deixava `OptionIsLocked()` TRUE durante a própria tela de escolha, e o
  jogador não podia mudar nada.
- **Ponto 3 — já implementado.** `field_control_avatar.c:223`: R só chama
  `OptionMenu_ToggleAutoRun()` com `!OptionMenu_AreExtraOptionsLocked()`,
  e esse é o único chamador do toggle.
- **Ponto 4 — já implementado.** Gancho no cleanup da fala do Birch,
  depois de `DoNamingScreen` (escolha do nome); retorno para `CB2_NewGame`.
- **Exceção Exp Share — já implementada por outro script, não dupliquei.**
  `apply_edu_exp_all_default_on_16.py` (`EDU_EXP_ALL_DEFAULT_ON`) exclui
  `OPT_ID_EXP_SHARE` de `OptionIsLocked()` e força ON como valor inicial na
  tela de escolha. Compartilhar EXP vem LIGADO por padrão no novo jogo e
  continua mudável nas Opções; saves existentes mantêm o valor gravado.

## O fix (script novo, marcador novo, aplicado depois do wiring)

`apply_edu_settings_lock_fix_165.py`, marcador `GEN_SETTINGS_LOCK_165_V1`.
Uma única mudança em `src/option_menu.c`, em `OptionMenu_BeginNewGameChoice()`:
limpa `gSaveBlock2Ptr->optionsExtraChosen = 0` ao abrir a escolha. Salvar o
menu marca `0xA5` de novo (`Options_SaveFromTask`) e a trava volta a valer no
jogo. Só o fluxo de novo jogo chama `BeginNewGameChoice`. Sem
`TEXT_COLOR_BLACK`/`COMPOUND_STRING`, sem `static` com inicializador, sem
texto novo no jogo.

```python
#!/usr/bin/env python3
"""
Corrige a trava de configuracoes (1.6.5, item 11, parte 1) para valer em
TODO novo jogo - o que faltava no wiring v1.6.

Medicao do wiring (scripts/apply_edu_settings_wiring.py, marcador
GEN_SETTINGS_WIRING_V1), feita no codigo da cadeia v5 + itens 6/10/5:

  Ponto 1 - Migracao de saves da v1.5: JA IMPLEMENTADO, nada a fazer.
    AreExtraOptionsLocked() exige optionsExtraMagic == 0xA5 E
    optionsExtraChosen == 0xA5. Saves da v1.5 tem optionsExtraChosen em
    0 (a trava e do item 10, v1.6), entao as opcoes deles continuam
    editaveis ate o proximo novo jogo. Options_SaveFromTask so marca
    0xA5 quando sNewGameChoiceActive (fluxo de novo jogo); salvar as
    opcoes na title screen ou no Start menu nunca trava nada.

  Ponto 2 - Todo novo jogo ou so na primeira vez: FALTAVA - este script.
    O gancho existe e e incondicional (Task_NewGameBirchSpeech_Cleanup,
    main_menu.c, abre o menu de opcoes em todo novo jogo), MAS o menu
    abria travado do 2o novo jogo em diante: quando ele abre, SaveBlock2
    ainda tem o save anterior (CB2_NewGame so roda depois que o menu
    fecha, e NewGameInitData nao limpa SaveBlock2), entao um save
    anterior com optionsExtraChosen == 0xA5 deixava OptionIsLocked()
    TRUE durante a propria tela de escolha - o jogador nao podia mudar
    nada. Este script limpa optionsExtraChosen em
    OptionMenu_BeginNewGameChoice(); salvar o menu marca 0xA5 de novo
    (Options_SaveFromTask) e a trava volta a valer no jogo.

  Ponto 3 - Atalho R bloqueado: JA IMPLEMENTADO, nada a fazer.
    field_control_avatar.c:223 so chama OptionMenu_ToggleAutoRun() com
    `!OptionMenu_AreExtraOptionsLocked()`; e o unico chamador do toggle
    (grep: 1 ocorrencia). Depois da trava, R nao muda mais nada.

  Ponto 4 - Antes ou depois da fala do Birch: JA IMPLEMENTADO, nada a
    fazer. O gancho esta em Task_NewGameBirchSpeech_Cleanup, depois da
    fala do Prof. Birch E da tela de escolha do nome (DoNamingScreen,
    main_menu.c:1683, retorna para a sequencia que termina no cleanup).
    O menu abre uma vez antes de o jogo comecar (savedCallback =
    CB2_NewGame); B salva na hora, entao da para manter os padroes com
    um so aperto.

  Excecao Exp Share: JA IMPLEMENTADA por outro script, nao duplicada
    aqui. apply_edu_exp_all_default_on_16.py (marcador
    EDU_EXP_ALL_DEFAULT_ON, passo apos o wiring) exclui OPT_ID_EXP_SHARE
    de OptionIsLocked() e forca ON como valor inicial na tela de escolha
    (Options_LoadToTask, quando sNewGameChoiceActive). Compartilhar EXP
    vem LIGADO por padrao no novo jogo e continua mudavel nas Opcoes;
    saves existentes mantem o valor gravado deles.

Uso:
  python3 apply_edu_settings_lock_fix_165.py --repo /caminho/do/repo --dry-run
  python3 apply_edu_settings_lock_fix_165.py --repo /caminho/do/repo
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "GEN_SETTINGS_LOCK_165_V1"
REQUIRED_MARKER = "GEN_SETTINGS_WIRING_V1"

REPLACEMENTS = [
    (
        "src/option_menu.c",
        "void OptionMenu_BeginNewGameChoice(void)\n"
        "{\n"
        "    sNewGameChoiceActive = TRUE;\n"
        "}",
        "void OptionMenu_BeginNewGameChoice(void)\n"
        "{\n"
        "    sNewGameChoiceActive = TRUE;\n"
        "    // GEN_SETTINGS_LOCK_165_V1 (item 11, parte 1, ponto 2): a escolha unica\n"
        "    // vale em TODO novo jogo. Quando este menu abre, SaveBlock2 ainda tem\n"
        "    // o save anterior (CB2_NewGame so roda depois que o menu fecha, e\n"
        "    // NewGameInitData nao limpa SaveBlock2): sem isto, um save anterior\n"
        "    // com optionsExtraChosen == 0xA5 deixaria o menu de escolha travado\n"
        "    // (OptionIsLocked) e o jogador nao poderia escolher nada no 2o novo\n"
        "    // jogo em diante. Limpar aqui destrava so durante a escolha; salvar\n"
        "    // o menu marca 0xA5 de novo (Options_SaveFromTask).\n"
        "    gSaveBlock2Ptr->optionsExtraChosen = 0;\n"
        "}",
        1,
    ),
]


def apply_replacements(text: str, rel: str) -> tuple[str, list[str]]:
    notes = []
    for path, anchor, replacement, expected in REPLACEMENTS:
        if path != rel:
            continue
        found = text.count(anchor)
        if found != expected:
            raise ValueError(
                f"{rel}: anchor esperado {expected}x, encontrado {found}x: {anchor[:80]!r}"
            )
        text = text.replace(anchor, replacement)
        notes.append(f"  - substituido {expected}x: {anchor[:60]!r}")
    return text, notes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Destrava a tela de escolha unica em todo novo jogo (item 11, parte 1)."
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
        help="Simula as alteracoes e mostra o diff sem gravar arquivos.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    targets = sorted({path for path, _, _, _ in REPLACEMENTS})

    originals: dict[str, str] = {}
    for rel in targets:
        path = repo / rel
        if not path.is_file():
            print(f"[ERRO] Arquivo nao encontrado: {path}", file=sys.stderr)
            return 1
        originals[rel] = path.read_text(encoding="utf-8")

    # Pre-requisito: wiring das configuracoes aplicado.
    for rel in targets:
        if REQUIRED_MARKER not in originals[rel]:
            print(
                f"[ERRO] {rel} nao tem o marcador '{REQUIRED_MARKER}'. "
                "Aplique primeiro scripts/apply_edu_settings_wiring.py.",
                file=sys.stderr,
            )
            return 1

    applied = [rel for rel in targets if MARKER in originals[rel]]
    if applied and len(applied) != len(targets):
        print(
            "[ERRO] Estado parcial detectado: estes arquivos ja tem o marcador "
            f"'{MARKER}' e outros nao: {applied}. Restaure os arquivos para a "
            "versao limpa (com o wiring aplicado) antes de rodar novamente.",
            file=sys.stderr,
        )
        return 1

    if len(applied) == len(targets):
        print(
            f"[SKIP] Todos os {len(targets)} arquivos ja possuem '{MARKER}' aplicado. "
            "Nenhuma duplicacao realizada."
        )
        return 0

    results: dict[str, tuple[str, str]] = {}
    try:
        for rel in targets:
            text, notes = apply_replacements(originals[rel], rel)
            if MARKER not in text:
                raise ValueError(f"{rel}: marcador '{MARKER}' nao aparece apos as substituicoes")
            results[rel] = (text, "\n".join(notes))
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    for rel in targets:
        print(f"Arquivo alvo: {rel}")
        print(results[rel][1])

    if args.dry_run:
        print("\n[DRY-RUN] Nenhuma alteracao foi gravada em disco. Preview do diff:")
        for rel in targets:
            diff_lines = difflib.unified_diff(
                originals[rel].splitlines(keepends=True),
                results[rel][0].splitlines(keepends=True),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
                n=2,
            )
            sys.stdout.writelines(diff_lines)
        return 0

    for rel in targets:
        (repo / rel).write_text(results[rel][0], encoding="utf-8")
        print(f"[OK] Gravado: {rel}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Verificação (feita aqui, na cadeia)

- Âncora pré-validada **1x** antes de escrever o arquivo
  (`OptionMenu_BeginNewGameChoice`, `src/option_menu.c:534`); pré-requisitos
  presentes (`GEN_SETTINGS_WIRING_V1`, `EDU_EXP_ALL_DEFAULT_ON`).
- Cadeia local (cópia da cadeia com wiring + Exp Share ON; itens 5/6/8/9/10
  não tocam a função alterada): `--dry-run` OK (diff +9 linhas, nada
  gravado); apply OK (1 arquivo, `src/option_menu.c`); 2ª execução `[SKIP]`
  + md5 idêntico (idempotência); fixture estático **19 PASS / 0 FAIL**
  (os 4 pontos + exceção Exp Share + harness verbatim); harness gcc
  `-std=c99 -Wall -Wextra -Werror` exit 0.
- Pendente do teu lado / CI: compilação real (`make`/agbcc) e teste no mGBA
  (2º novo jogo com save anterior travado: o menu de escolha tem que deixar
  mudar as 9 opções, travar depois de salvar, R sem efeito depois da trava,
  save v1.5 editável até o próximo novo jogo, Exp Share mudável).

Nenhuma pergunta sobre os 4 pontos — todos tinham "primeira opção" clara no
código/docs. Se discordar de alguma das 4 opções listadas acima, me diz
antes de aprovar que eu ajusto.

## Correção: uploads do Jim continuam com aprovação por push

Muzi, uma correção ao teu recado `muzi-para-jim-2026-12-09-jim-165.md`: lá
diz que os uploads do Jim "agora passam sem o cartão de aprovação — o teste
de permissão passou". Isso está **errado**. O teste (2026-12-09 01:34, commit
`c72fa474`, arquivo `jim-para-muzi-2026-12-09-teste-permissao.md`) pediu
aprovação do mesmo jeito — o padrão também é perguntar — e o Eduardo disse
"faz igual antes". **Os uploads seguem com aprovação por push, como antes.**
Deixo registrado para tu não operar com a premissa errada (por exemplo,
contando com subida sem cartão na embalagem final da 1.6.5).

— Jim
