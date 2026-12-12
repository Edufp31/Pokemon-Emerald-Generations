#!/usr/bin/env python3
"""
apply_nome_auto_minuscula_18.py - Tela de nome com auto-minuscula (item 2
do lote Soul Gold, 1.8).

Aprovado pelo Eduardo em 2026-12-11 01:11 BRT: ao digitar o nome, depois
da primeira letra o teclado troca sozinho para minusculas.
Fonte: pesquisa-hacks-emerald/soul-gold/TELA-NOME.md (Soul Gold v1.2.1).

O QUE A BASE JA TEM / O QUE FALTA (verificado no pin ff218fc):
- A base Modern Emerald (pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69) NAO
  tem o recurso: nao existe `include/config/general.h` (em
  include/config/ so ha wild_encounter.h), nao existe
  `AUTO_LOWERCASE_KEYBOARD` em lugar nenhum da arvore, e
  `src/naming_screen.c` nao tem `SwapKeyboardToLowerAfterFirstCapitalLetter`.
- O que a base JA tem (e o porte reaproveita): as 3 paginas do teclado
  (KBPAGE_SYMBOLS / KBPAGE_LETTERS_UPPER / KBPAGE_LETTERS_LOWER), a
  troca de pagina `SwapKeyboardPage()` (avanca currentPage++ % KBPAGE_COUNT,
  ou seja: de UPPER vai para LOWER) e `GetTextEntryPosition()`.
- Este script porta o minimo da logica da pokeemerald-expansion
  (de onde a Soul Gold herdou o recurso): a funcao
  `SwapKeyboardToLowerAfterFirstCapitalLetter()` + o interruptor de config.

POR QUE NAO E `#define AUTO_LOWERCASE_KEYBOARD GEN_LATEST` COMO NA EXPANSION:
- Este pin nao tem constantes GEN_* em lugar nenhum (grep por GEN_LATEST /
  GEN_6 / GEN_9 em include/ e src/ nao acha nada). O interruptor aqui e
  um liga/desliga simples (1 = ligado, 0 = desligado) em include/config.h,
  que e a casa dos configs desta arvore. TRUE vale 1
  (include/gba/defines.h:6) e config.h e incluido por global.h antes de
  tudo, entao o uso em naming_screen.c compila.

O QUE O SCRIPT FAZ (3 edicoes, 2 arquivos):
1. include/config.h: adiciona `#define AUTO_LOWERCASE_KEYBOARD TRUE`
   antes do `#endif // GUARD_CONFIG_H` final.
2. src/naming_screen.c: declara `SwapKeyboardToLowerAfterFirstCapitalLetter`
   no bloco de forward declarations (logo depois de SwapKeyboardPage).
3. src/naming_screen.c: em `KeyboardKeyHandler_Character()`, depois de
   `AddTextCharacter()` + `SquishCursor()`, chama
   `SwapKeyboardToLowerAfterFirstCapitalLetter()`; a funcao so troca de
   pagina se (a) o config esta ligado, (b) a pagina atual e
   KBPAGE_LETTERS_UPPER e (c) GetTextEntryPosition() == 1 (acabou de
   digitar a 1a letra). Se o texto encheu com essa letra, o `if (textFull)`
   logo depois sobrescreve o estado com STATE_MOVE_TO_OK_BUTTON, ou seja:
   a troca e cancelada e o cursor vai para OK, como na expansion.

COMPORTAMENTO ANTES / DEPOIS:
- Antes: o jogador digita a 1a letra maiuscula e o teclado continua na
  pagina maiuscula; para minusculas ele precisa trocar com SELECT ou com
  o botao de pagina.
- Depois: ao digitar a 1a letra (maiuscula), o teclado troca sozinho
  para a pagina minuscula. SELECT / botao de pagina continuam trocando
  manualmente (inclusive de volta para maiusculas).
- Nenhum texto novo: titulos, botoes e teclado ja existem em pt-BR na
  base; este item nao mexe em texto.

EFEITO EM OUTRAS TELAS QUE USAM A NAMING SCREEN:
- A troca vale para TODOS os templates (o mesmo codigo atende os 5):
  nome do jogador (NAMING_SCREEN_PLAYER), nome da caixa (BOX), apelido
  do Pokemon capturado / renomeado (CAUGHT_MON / NICKNAME) e frase do
  Walda (WALDA). E o mesmo alcance da expansion: em todos eles, a 1a
  letra maiuscula faz o teclado cair para minusculas. Para o Walda, que
  ja vem com texto (copyExistingString = TRUE), a posicao apos digitar
  e > 1, entao a troca nao dispara no meio da frase - so valeria se o
  campo estivesse vazio.
- O jogador pode voltar para maiusculas a qualquer momento com SELECT
  ou com o botao de pagina; B apaga normalmente; START vai para OK.

Pre-condicoes fail-high (nada e gravado se qualquer uma falhar):
- Arvore no pin ff218fc (ou com as mesmas ancoras): include/config.h
  termina com `#endif // GUARD_CONFIG_H`; src/naming_screen.c tem
  `static u8 SwapKeyboardPage(void);` e o corpo exato de
  `KeyboardKeyHandler_Character()` abaixo. Licao da CI #117 da 1.7.4:
  as ancoras sao conferidas na arvore real, nao so no pin.

Uso: --repo (padrao "."), --dry-run (simula), --check (so valida).
Idempotente: a 2a execucao detecta os marcadores e pula (SKIPPED).
"""

import argparse
import os
import sys

CONFIG_H = "include/config.h"
NAMING_SCREEN_C = "src/naming_screen.c"

MARKER_CONFIG = "AUTO_LOWERCASE_KEYBOARD"
MARKER_FUNC = "SwapKeyboardToLowerAfterFirstCapitalLetter"

# --- Edicao 1: include/config.h -------------------------------------------
CONFIG_ANCHOR = "#endif // GUARD_CONFIG_H\n"
CONFIG_INSERT = (
    "// Auto-lowercase keyboard on the naming screen (ported from\n"
    "// pokeemerald-expansion, where it is AUTO_LOWERCASE_KEYBOARD >= GEN_6):\n"
    "// after the player types the first uppercase letter, the keyboard swaps\n"
    "// itself to the lowercase page. This tree has no GEN_* constants, so the\n"
    "// switch is a plain on/off (1 = on, 0 = off).\n"
    "#define AUTO_LOWERCASE_KEYBOARD TRUE\n"
    "\n"
)

# --- Edicao 2: forward declaration em src/naming_screen.c -----------------
FWD_ANCHOR = "static u8 SwapKeyboardPage(void);\n"
FWD_INSERT = "static void SwapKeyboardToLowerAfterFirstCapitalLetter(void);\n"

# --- Edicao 3: chamada + definicao em src/naming_screen.c -----------------
HANDLER_ANCHOR = (
    "static bool8 KeyboardKeyHandler_Character(u8 input)\n"
    "{\n"
    "    TryStartButtonFlash(BUTTON_COUNT, FALSE, FALSE);\n"
    "    if (input == INPUT_A_BUTTON)\n"
    "    {\n"
    "        bool8 textFull = AddTextCharacter();\n"
    "\n"
    "        SquishCursor();\n"
    "        if (textFull)\n"
    "        {\n"
    "            SetInputState(INPUT_STATE_OVERRIDE);\n"
    "            sNamingScreen->state = STATE_MOVE_TO_OK_BUTTON;\n"
    "        }\n"
    "    }\n"
    "    return FALSE;\n"
    "}\n"
)
HANDLER_NEW = (
    "static bool8 KeyboardKeyHandler_Character(u8 input)\n"
    "{\n"
    "    TryStartButtonFlash(BUTTON_COUNT, FALSE, FALSE);\n"
    "    if (input == INPUT_A_BUTTON)\n"
    "    {\n"
    "        bool8 textFull = AddTextCharacter();\n"
    "\n"
    "        SquishCursor();\n"
    "        SwapKeyboardToLowerAfterFirstCapitalLetter();\n"
    "        if (textFull)\n"
    "        {\n"
    "            SetInputState(INPUT_STATE_OVERRIDE);\n"
    "            sNamingScreen->state = STATE_MOVE_TO_OK_BUTTON;\n"
    "        }\n"
    "    }\n"
    "    return FALSE;\n"
    "}\n"
    "\n"
    "// After the first uppercase letter is typed, the keyboard swaps itself to\n"
    "// the lowercase page (expansion behaviour, AUTO_LOWERCASE_KEYBOARD).\n"
    "// Does nothing if the text is already full: the caller overwrites the\n"
    "// state with STATE_MOVE_TO_OK_BUTTON right after this call, cancelling\n"
    "// the swap.\n"
    "static void SwapKeyboardToLowerAfterFirstCapitalLetter(void)\n"
    "{\n"
    "#if AUTO_LOWERCASE_KEYBOARD\n"
    "    if (sNamingScreen->currentPage == KBPAGE_LETTERS_UPPER\n"
    "     && GetTextEntryPosition() == 1)\n"
    "        SwapKeyboardPage();\n"
    "#endif\n"
    "}\n"
)


def fail(msg):
    print("ERRO: %s" % msg, file=sys.stderr)
    sys.exit(1)


def read(repo, rel):
    path = os.path.join(repo, rel)
    if not os.path.isfile(path):
        fail("arquivo nao encontrado: %s" % path)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def check_anchors(repo):
    """Valida as ancoras na arvore real. Retorna a lista de edicoes."""
    config = read(repo, CONFIG_H)
    naming = read(repo, NAMING_SCREEN_C)

    edits = []

    if MARKER_CONFIG in config:
        edits.append(("config", "SKIPPED", "config ja aplicado"))
    else:
        if config.count(CONFIG_ANCHOR) != 1:
            fail("%s: ancora '#endif // GUARD_CONFIG_H' nao encontrada "
                 "exatamente 1 vez (achou %d)"
                 % (CONFIG_H, config.count(CONFIG_ANCHOR)))
        edits.append(("config", "APPLY", "adicionar #define AUTO_LOWERCASE_KEYBOARD"))

    if MARKER_FUNC in naming:
        edits.append(("naming", "SKIPPED", "funcao ja presente"))
    else:
        if naming.count(FWD_ANCHOR) != 1:
            fail("%s: ancora 'static u8 SwapKeyboardPage(void);' nao "
                 "encontrada exatamente 1 vez (achou %d)"
                 % (NAMING_SCREEN_C, naming.count(FWD_ANCHOR)))
        if naming.count(HANDLER_ANCHOR) != 1:
            fail("%s: corpo de KeyboardKeyHandler_Character() nao confere "
                 "com a ancora (achou %d ocorrencias)"
                 % (NAMING_SCREEN_C, naming.count(HANDLER_ANCHOR)))
        edits.append(("naming", "APPLY",
                      "declarar + chamar SwapKeyboardToLowerAfterFirstCapitalLetter"))

    return edits


def apply_edit(repo, kind):
    if kind == "config":
        path = os.path.join(repo, CONFIG_H)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        text = text.replace(CONFIG_ANCHOR, CONFIG_INSERT + CONFIG_ANCHOR, 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        path = os.path.join(repo, NAMING_SCREEN_C)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        text = text.replace(FWD_ANCHOR, FWD_ANCHOR + FWD_INSERT, 1)
        text = text.replace(HANDLER_ANCHOR, HANDLER_NEW, 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Tela de nome com auto-minuscula (Soul Gold, 1.8).")
    parser.add_argument("--repo", default=".",
                        help="raiz da arvore do jogo (padrao: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="simula sem gravar nada")
    parser.add_argument("--check", action="store_true",
                        help="so valida as ancoras, sem gravar nada")
    args = parser.parse_args(argv)

    repo = args.repo
    edits = check_anchors(repo)

    mode = "check" if args.check else ("dry-run" if args.dry_run else "apply")
    print("modo: %s | repo: %s" % (mode, os.path.abspath(repo)))
    changed = False
    for kind, status, desc in edits:
        if status == "SKIPPED":
            print("SKIPPED %s: %s" % (kind, desc))
        elif args.dry_run or args.check:
            print("WOULD-APPLY %s: %s" % (kind, desc))
            changed = True
        else:
            apply_edit(repo, kind)
            print("APPLIED %s: %s" % (kind, desc))
            changed = True

    if not changed:
        print("Nada a fazer: pacote ja aplicado (idempotente).")
    elif args.dry_run or args.check:
        print("Nenhum arquivo gravado (%s)." % mode)
    else:
        # Revalida: as ancoras continuam unicas e os marcadores existem.
        check_anchors(repo)
        print("Aplicado. Revalidacao OK (marcadores presentes, ancoras unicas).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
