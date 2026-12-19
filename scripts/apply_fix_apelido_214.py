#!/usr/bin/env python3
"""Fix pos-2.1.3: congelamento ao renomear pelo Resumo + titulo colado.

Bug do Eduardo jogando a 2.1.3 (2026-12-18 23:14, mGBA ~489 fps):
o jogo CONGELOU por completo na tela de apelido ao renomear o
Mudkip (ja dele, apelido "Dede") apertando A na pagina INFO do
Resumo. Na foto, "Dede" digitado, teclado minusculas, e o titulo
colado "MUDKIPApelido de ?".

Causas raiz (provadas localmente, ver RELATORIO.md):
1. CONGELAMENTO: Task_OpenSummaryRenameScreen
   (src/pokemon_summary_screen.c, renomear customizado do Resumo)
   passava `nickname`, um buffer LOCAL DE PILHA
   (u8 nickname[POKEMON_NAME_LENGTH + 1]), como destBuffer da
   tela de naming. A tela guarda o ponteiro
   (sNamingScreen->destBuffer) e, ao confirmar, SaveInputText
   (src/naming_screen.c) escreve 11 bytes
   (StringCopyN(destBuffer, textBuffer, maxChars + 1)) nesse
   endereco -- pilha ja morta e reutilizada pela propria tela.
   A escrita corrompe a pilha viva (variaveis/enderecos de
   retorno da cadeia de tasks) e o jogo congela ao confirmar.
   Reproduzido no harness com o save do Eduardo pelo caminho
   real (party -> RESUMO -> A na INFO -> digitar Dede ->
   START -> A): frames identicos apos o A, B sem efeito.
   Todos os outros chamadores de DoNamingScreen passam buffers
   persistentes (gStringVar2/3, caughtMonNick, playerName...);
   so o do Resumo passava pilha. Agravante: o callback
   CB2_SummaryScreenAfterRename le gStringVar1, que nunca era
   o destino -- mesmo sem congelar, o apelido novo nao era o
   digitado. E o template era NAMING_SCREEN_CAUGHT_MON, cuja
   logica de "enviado pro PC" (party cheia) nao faz sentido
   renomeando. Conserto: destBuffer = gStringVar1 (persistente,
   e o que o callback ja le) + NAMING_SCREEN_NICKNAME.
2. TITULO: DrawMonTextEntryBox monta especie + titulo anexado
   (modelo vanilla "'s nickname?"), mas a traducao virou
   "Apelido de {STR_VAR_1}?" (src/strings.c) -- resultado
   "MUDKIPApelido de ?" com placeholder expandindo vazio.
   Conserto: montar "Apelido de <ESPECIE>?" direto, sem
   placeholder e sem tocar gStringVar1 (que agora e o destino).

Save compativel obrigatorio: nenhum campo de save, flag ou var
novo/alterado; so o caminho de renomear e o titulo da tela. O
save 2.1.3 do Eduardo continua abrindo igual.

Padrao da cadeia: ancora exata com contagem, tudo em memoria
antes de escrever, marcador EDU_FIX_APELIDO_214, 2a execucao
SKIPPED, estado parcial/desconhecido = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_FIX_APELIDO_214"

EDITS = [
    ("src/pokemon_summary_screen.c",
     "static void Task_OpenSummaryRenameScreen(u8 taskId)\n"
     "{\n"
     "    u8 nickname[POKEMON_NAME_LENGTH + 1];\n"
     "    u16 species = sMonSummaryScreen->summary.species;\n",
     "static void Task_OpenSummaryRenameScreen(u8 taskId)\n"
     "{\n"
     "    u16 species = sMonSummaryScreen->summary.species;\n"),
    ("src/pokemon_summary_screen.c",
     "    StopPokemonAnimations();\n"
     "    GetMonNickname(&sMonSummaryScreen->currentMon, nickname);\n"
     "    FreeSummaryScreen();\n"
     "    DestroyTask(taskId);\n"
     "    DoNamingScreen(\n"
     "        NAMING_SCREEN_CAUGHT_MON,\n"
     "        nickname,\n",
     "    StopPokemonAnimations();\n"
     "    // EDU_FIX_APELIDO_214: destBuffer TEM que ser persistente.\n"
     "    // Era um buffer local de pilha: a tela de naming guarda o\n"
     "    // ponteiro e escreve 11 bytes nele ao confirmar\n"
     "    // (SaveInputText), corrompendo a pilha viva e congelando\n"
     "    // o jogo (bug do Eduardo 2026-12-18). gStringVar1 e o\n"
     "    // buffer que CB2_SummaryScreenAfterRename ja le. Template\n"
     "    // NICKNAME, nao CAUGHT_MON (sem logica de enviado-pro-PC\n"
     "    // ao renomear com a party cheia).\n"
     "    GetMonNickname(&sMonSummaryScreen->currentMon, gStringVar1);\n"
     "    FreeSummaryScreen();\n"
     "    DestroyTask(taskId);\n"
     "    DoNamingScreen(\n"
     "        NAMING_SCREEN_NICKNAME,\n"
     "        gStringVar1,\n"),
    ("src/naming_screen.c",
     "static void DrawMonTextEntryBox(void)\n"
     "{\n"
     "    u8 buffer[32];\n"
     "\n"
     "    StringCopy(buffer, gSpeciesNames[sNamingScreen->monSpecies]);\n"
     "    StringAppendN(buffer, sNamingScreen->template->title, 15);\n",
     "// EDU_FIX_APELIDO_214: titulo montado como \"Apelido de <ESPECIE>?\";\n"
     "// o modelo vanilla (especie + sufixo anexado) com a traducao\n"
     "// \"Apelido de {STR_VAR_1}?\" gerava \"MUDKIPApelido de ?\".\n"
     "static const u8 sText_NicknameTitlePrefix[] = _(\"Apelido de \");\n"
     "static const u8 sText_NicknameTitleSuffix[] = _(\"?\");\n"
     "\n"
     "static void DrawMonTextEntryBox(void)\n"
     "{\n"
     "    u8 buffer[32];\n"
     "\n"
     "    StringCopy(buffer, sText_NicknameTitlePrefix);\n"
     "    StringAppend(buffer, gSpeciesNames[sNamingScreen->monSpecies]);\n"
     "    StringAppend(buffer, sText_NicknameTitleSuffix);\n"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending = []
    done = 0
    for rel, old, new in EDITS:
        if rel not in texts:
            texts[rel] = (repo / rel).read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            assert text.count(new) == 1, f"bloco novo duplicado em {rel}"
            done += 1
        elif old in text:
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    if not pending:
        print(f"SKIP: fix apelido ja aplicado ({done} bloco(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
