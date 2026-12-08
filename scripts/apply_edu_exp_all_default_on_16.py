#!/usr/bin/env python3
"""
Exp. All (XP-AL) ativo por padrao — Pokemon Emerald: Generations, v1.6.

Decisao do Eduardo (2026-12-08 19:35 BRT): o Compartilhar EXP ("Exp. All")
tem que vir ATIVO por padrao, mas continuar mudavel la nas opcoes — todos
os Pokemons ganham XP. Ele ja viu que da para mudar nas opcoes; o que falta
e o padrao ser ON.

ONDE VIVE A OPCAO (verificado no codigo, cadeia v1.6):
  - A opcao e OPT_ID_EXP_SHARE ("Compartilhar EXP") no menu Journey
    (src/option_menu.c, include/option_menu.h:26).
  - O padrao hoje e OFF em Options_InitDefaultsIfNeeded()
    (src/option_menu.c): sExtraOptions.values[OPT_ID_EXP_SHARE] =
    OPT_BOOL_OFF. (OPT_BOOL_ON = 0, OPT_BOOL_OFF = 1: a lista de escolhas
    e LIGADO/DESLIGADO, com LIGADO no indice 0.)
  - Na batalha, Cmd_getexp ja honra a opcao: battle_script_commands.c
    (state 2) faz expAllOn = FlagGet(FLAG_EXP_ALL) ||
    OptionMenu_IsExpShareEnabled(), e todo mon vivo nao-ovo da equipe ganha
    EXP (calculo por-mon estilo Gen VII+). Nenhuma mudanca na batalha aqui.
  - O valor e salvo no pacote extra de QoL (optionsExtraPacked, SaveBlock2);
    sizeof(SaveBlock2) continua 0xF2C. Nenhuma mudanca de save.

O QUE FAZ (4 edicoes, todas em src/option_menu.c):
  1. Padrao OFF -> ON em Options_InitDefaultsIfNeeded() (cartucho novo, sem
     save: o primeiro menu ja abre com Compartilhar EXP ligado).
  2. A tela de escolha do novo jogo comeca com Compartilhar EXP ligado:
     Options_LoadToTask() forca ON quando sNewGameChoiceActive esta ligada
     (a escolha e o proprio menu de opcoes). Sem isso, um jogador com OFF no
     save anterior veria OFF pre-selecionado no novo jogo — o "padrao ON para
     jogos novos" nao valeria para ele. O jogador ainda pode desligar ali
     mesmo na tela de escolha antes de confirmar.
  3. Excecao a trava de configuracoes: OptionIsLocked() passa a devolver
     FALSE para OPT_ID_EXP_SHARE. A trava (decisao do Eduardo, 2026-12-08)
     trava as outras 9 opcoes de QoL depois da escolha do novo jogo; o
     Compartilhar EXP fica fora dela e continua mudavel nas opcoes sempre,
     como as 3 nativas. Sem essa excecao, o ON padrao viraria uma escolha
     travada — o contrario do que ele pediu.
  4. Comentario acima de OptionMenu_BeginNewGameChoice(): "as 10 opcoes de
     QoL travam" -> "as 9 travam; Compartilhar EXP continua editavel".

O QUE NAO FAZ (limite honesto, declarado):
  - Nao migra saves existentes para ON: um save que ja tem OFF continua OFF
    ate o jogador mudar (ou ate o proximo novo jogo, que comeca ON). O
    OptionsExtra_LoadFromSave() carrega o valor salvo e o padrao so vale
    quando nao ha save.
  - Nao muda a batalha, o item EXP ALL (FLAG_EXP_ALL, que continua
    funcionando sozinho), o atalho R, nem o tamanho de SaveBlock2.

Pre-requisitos (falha alta se faltarem): o menu de configuracoes (passo 15
da cadeia) e o wiring com a trava (passo 30) ja aplicados. Sem o menu, a
ancora do padrao nao existe; sem o wiring, OptionIsLocked() nao existe.

Posicao na workflow: passo novo logo depois de "Apply settings-effects
wiring v1.5" (passo 30 da cadeia).

Seguranca: todas as ancoras sao conferidas ANTES de escrever qualquer
ficheiro (fase de pre-voo em memoria; se uma ancora falhar, nada e gravado
e o script sai com exit 1). Idempotente: a 2a execucao detecta o novo texto
e pula (SKIPPED) sem mudar nada. --dry-run so confere, nao escreve.
"""

import argparse
import os
import sys

OPTION_MENU_C = "src/option_menu.c"

MARKER = "EDU_EXP_ALL_DEFAULT_ON"

# ---------------------------------------------------------------------------
# Edit 1: padrao OFF -> ON em Options_InitDefaultsIfNeeded().
# ---------------------------------------------------------------------------
OLD_DEFAULT = "    sExtraOptions.values[OPT_ID_EXP_SHARE]        = OPT_BOOL_OFF;"
NEW_DEFAULT = "    sExtraOptions.values[OPT_ID_EXP_SHARE]        = OPT_BOOL_ON;"

# ---------------------------------------------------------------------------
# Edit 2: a tela de escolha do novo jogo comeca com Compartilhar EXP ligado.
# Ancora: o loop que copia os valores para a task + o comentario seguinte.
# O wiring nao toca em Options_LoadToTask (so declara o prototipo), entao o
# texto aqui e o mesmo do script do menu (passo 15).
# ---------------------------------------------------------------------------
OLD_LOADTOTASK = (
    "    for (i = 0; i < OPT_ID_COUNT; i++)\n"
    "        gTasks[taskId].data[tOptBase + i] = sExtraOptions.values[i];\n"
    "\n"
    "    // Sincroniza as 3 opcoes nativas de SaveBlock2\n"
)
NEW_LOADTOTASK = (
    "    for (i = 0; i < OPT_ID_COUNT; i++)\n"
    "        gTasks[taskId].data[tOptBase + i] = sExtraOptions.values[i];\n"
    "\n"
    "    // " + MARKER + " (Eduardo, 2026-12-08): um novo jogo sempre\n"
    "    // comeca com Compartilhar EXP ligado. O jogador ainda pode\n"
    "    // desligar aqui mesmo na tela de escolha, e a opcao continua\n"
    "    // editavel depois (nao entra na trava do OptionIsLocked).\n"
    "    if (sNewGameChoiceActive)\n"
    "    {\n"
    "        sExtraOptions.values[OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "        gTasks[taskId].data[tOptBase + OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "    }\n"
    "\n"
    "    // Sincroniza as 3 opcoes nativas de SaveBlock2\n"
)

# ---------------------------------------------------------------------------
# Edit 3: excecao a trava em OptionIsLocked() (bloco inserido pelo wiring).
# ---------------------------------------------------------------------------
OLD_LOCKED = (
    "// TRUE for the 10 QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND)\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)
NEW_LOCKED = (
    "// TRUE for the QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked, and neither is Compartilhar EXP:\n"
    "// Eduardo's decision (2026-12-08) is that Exp. All stays editable in\n"
    "// the options menu even after the new-game choice.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND\n"
    "        || optionId == OPT_ID_EXP_SHARE)\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)

# ---------------------------------------------------------------------------
# Edit 4: comentario acima de OptionMenu_BeginNewGameChoice() (wiring).
# ---------------------------------------------------------------------------
OLD_COMMENT = (
    "// when that menu saves, the choice is marked in the save block and the 10\n"
    "// QoL options become locked. The 3 native options (text speed, battle\n"
    "// style, sound) stay editable. A v1.5 save has optionsExtraChosen == 0, so\n"
)
NEW_COMMENT = (
    "// when that menu saves, the choice is marked in the save block and the 9\n"
    "// QoL options become locked. Compartilhar EXP stays editable (Eduardo,\n"
    "// 2026-12-08). The 3 native options (text speed, battle style, sound)\n"
    "// stay editable. A v1.5 save has optionsExtraChosen == 0, so\n"
)


def read_text(path):
    if not os.path.exists(path):
        raise RuntimeError(f"Ficheiro obrigatorio nao encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def require_count(src, needle, expected, where):
    found = src.count(needle)
    if found != expected:
        raise RuntimeError(
            f"Ancora em {where}: esperava {expected} ocorrencia(s) de "
            f"{needle!r}, achou {found}"
        )


def patch_option_menu_c(src):
    """Aplica as 4 edicoes em memoria. Devolve (novo_texto, lista_de_mudancas)."""
    changed = []

    # Pre-requisito do wiring: a flag da escolha do novo jogo tem que existir
    # E estar declarada antes de Options_LoadToTask (declaracao antes do uso).
    # (Declarada no bloco de prototipos do topo de option_menu.c pelo wiring.)
    decl = "EWRAM_DATA static bool8 sNewGameChoiceActive = FALSE;"
    if decl not in src:
        raise RuntimeError(
            "Pre-requisito nao encontrado em src/option_menu.c: "
            "sNewGameChoiceActive (wiring passo 30) ausente. Rode o "
            "apply_edu_settings_wiring.py antes deste script."
        )
    if src.index(decl) > src.index("static void Options_LoadToTask(u8 taskId)\n{"):
        raise RuntimeError(
            "Ordem errada em src/option_menu.c: sNewGameChoiceActive "
            "declarado DEPOIS de Options_LoadToTask (uso antes da declaracao)."
        )

    # Edit 1: padrao OFF -> ON.
    if NEW_DEFAULT in src:
        changed.append("default: ja ON (SKIPPED)")
    else:
        require_count(src, OLD_DEFAULT, 1, OPTION_MENU_C)
        src = src.replace(OLD_DEFAULT, NEW_DEFAULT, 1)
        changed.append("default: OPT_BOOL_OFF -> OPT_BOOL_ON")

    # Edit 2: novo jogo comeca com Compartilhar EXP ligado.
    if MARKER in src:
        changed.append("escolha do novo jogo: ja forca ON (SKIPPED)")
    else:
        require_count(src, OLD_LOADTOTASK, 1, OPTION_MENU_C)
        src = src.replace(OLD_LOADTOTASK, NEW_LOADTOTASK, 1)
        changed.append("escolha do novo jogo: forca ON em Options_LoadToTask")

    # Edit 3: excecao a trava.
    if "|| optionId == OPT_ID_EXP_SHARE)" in src:
        changed.append("trava: EXP_SHARE ja excluido (SKIPPED)")
    else:
        require_count(src, OLD_LOCKED, 1, OPTION_MENU_C)
        src = src.replace(OLD_LOCKED, NEW_LOCKED, 1)
        changed.append("trava: OptionIsLocked() exclui OPT_ID_EXP_SHARE")

    # Edit 4: comentario da escolha unica.
    if "Compartilhar EXP stays editable (Eduardo," in src:
        changed.append("comentario: ja atualizado (SKIPPED)")
    else:
        require_count(src, OLD_COMMENT, 1, OPTION_MENU_C)
        src = src.replace(OLD_COMMENT, NEW_COMMENT, 1)
        changed.append("comentario: 10 QoL travam -> 9 travam + EXP editavel")

    return src, changed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Exp. All ativo por padrao (mudavel nas opcoes) — v1.6."
    )
    parser.add_argument("--repo", required=True,
                        help="caminho da raiz do repositorio (upstream)")
    parser.add_argument("--dry-run", action="store_true",
                        help="so confere as ancoras, nao escreve nada")
    args = parser.parse_args(argv)

    path = os.path.join(args.repo, OPTION_MENU_C)
    src = read_text(path)

    # Pre-voo em memoria: se qualquer ancora falhar, nada e gravado.
    try:
        new_src, changed = patch_option_menu_c(src)
    except RuntimeError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[dry-run] {OPTION_MENU_C}: ok, mudancas previstas:")
        for c in changed:
            print(f"  - {c}")
        return 0

    if new_src == src:
        print(f"{OPTION_MENU_C}: SKIPPED (tudo ja aplicado)")
        return 0

    with open(path, "w", encoding="utf-8") as f:
        f.write(new_src)
    print(f"{OPTION_MENU_C}: aplicado:")
    for c in changed:
        print(f"  - {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
