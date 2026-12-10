#!/usr/bin/env python3
r"""Fix do Bug 03 da 1.7: enquadramento do menu principal.

Causa raiz (medida, 2026-12-09 21:15-22:00 BRT)
-----------------------------------------------
O Eduardo testou o BPS da 1.7 (CI #96, depois CI #98) no mGBA e
reportou que o enquadramento do menu principal (CONTINUAR / NOVO
JOGO / OPCOES) "nao ta legal, ta dando uma falhada" (captura
``v17-test-build/adm-perfil-menu-2026-12-09.png``). O diagnostico
medio, por leitura de ``src/main_menu.c`` (arvore da cadeia final
17-ADM, verif2) e da captura, encontrou DOIS defeitos de
enquadramento — um de renderizacao e um de layout:

1. A linha de ajuda "Escolha uma opcao" NUNCA aparece. Ela e
   desenhada em ``Task_DisplayMainMenu`` na janela 8 (tiles 17-18,
   baseBlock 0x1DE), mas o ``PutWindowTilemap(8)`` so escreve as
   entradas no BUFFER do tilemap do BG0 (RAM) e o
   ``CopyWindowToVram(8, COPYWIN_GFX)`` so carrega os TILES para a
   VRAM — nenhum dos dois descarrega o tilemap. O unico flush do
   tilemap do BG0 neste fluxo e o ``CopyBgTilemapBufferToVram``
   dentro de ``DrawMainMenuWindowBorder`` — que ja rodou para as
   janelas 2/3/4 ANTES da janela 8 ser desenhada, e a janela 8 nao
   tem borda (comentario no codigo: "Plain emerald panel, no
   border"). Resultado: as entradas da janela 8 ficam so em RAM, o
   tilemap na VRAM continua apontando para o tile 0 (transparente)
   nas linhas 17-18 e o cenario (BG2) aparece no lugar do painel.
   Na captura, a faixa y 136-151 mostra cenario (colinas/flores),
   nao painel. As janelas 2/3/4 aparecem porque o border delas
   descarrega o buffer inteiro — a 8 e a unica sem esse flush.
   (Descartado: limite de impressores de texto — TEXT_SKIP_DRAW
   renderiza na hora no buffer; baseBlock 0x1DE — a janela de erro
   e 26x4 = 104 tiles, 0x16D+0x68 = 0x1D5, e os tiles da moldura
   ocupam 0x1D5-0x1DD, entao 0x1DE e o primeiro tile livre, como o
   script da v1.2 calculou; BG0VOFS = 0; o destaque WIN0 so mexe
   em registradores WIN0H/WIN0V, nao no tilemap.)

2. As caixas estao 3 tiles abaixo do desenho original. A v1.2
   desceu os tops (WIN0 1->4, WIN1 5->8, WIN2 1->4, WIN3 9->11,
   WIN4 13->14) PARA O LOGO EDUFP ("Window tops shifted down for
   the logo", ``main-menu-visual/docs/MENU_VISUAL_V1.2.md``). O
   logo foi removido na v1.4 (ficava cortado no topo; Eduardo
   confirmou que nao deve aparecer no menu principal), mas os tops
   NAO voltaram — o menu ficou com 4 tiles de ceu vazio no topo
   (tiles 0-3) e a ajuda ausente embaixo (tiles 17-18), com o
   conteudo concentrado nos tiles 4-15. E o "enquadramento nao ta
   legal" da captura.

O que muda (so ``src/main_menu.c``)
-----------------------------------
1. ``Task_DisplayMainMenu``: depois de ``CopyWindowToVram(8,
   COPYWIN_GFX);`` acrescenta ``CopyBgTilemapBufferToVram(0);``
   — descarrega o tilemap do BG0 (inclui as entradas da janela 8)
   para a VRAM. Idempotente com o flush das bordas (mesmos dados).
2. Os 5 defines ``MENU_TOP_WIN0..WIN4`` voltam aos valores
   vanilla (1/5/1/9/13). O destaque (``MENU_WIN_VCOORDS``) le os
   defines, entao acompanha sozinho; a ajuda fica no top 17 (nunca
   foi deslocada); a janela de erro (top 15) nao muda.

Nao muda: a linha do inicial ("INICIAL <especie>") continua
escondida quando o save ainda nao tem Pokemon na Party (guarda em
``MainMenu_FormatSavegameStarter`` — por desenho, para um save
pre-inicial como o Adm de 0:07 da captura). Nao e bug; a linha
aparece assim que o inicial e escolhido. Nada de BG, paleta, arte,
SaveBlock2 ou outros arquivos.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- ``src/main_menu.c`` existe, LF, UTF-8.
- Os 5 tops estao nos valores deslocados da v1.2 (4/8/4/11/14),
  exatamente 1 ocorrencia do bloco.
- O bloco da janela 8 esta presente exatamente 1 vez, sem o flush
  depois dele.
- O marcador deste fix esta ausente (ou: fix ja aplicado —
  marcador presente 1 vez, tops vanilla e flush presente — segunda
  execucao imprime SKIP e sai 0).
- A janela de ajuda (template indice 8, baseBlock 0x1DE) e o texto
  "Escolha uma opcao" estao presentes (confirma que e o estado da
  cadeia 1.7).

Uso: fix_bug03_main_menu_enquadramento_17.py [--dry-run] --repo <repo>
  --dry-run: mede o estado, imprime o plano, sai 0 sem modificar
    nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.2 (decisao do Eduardo, 2026-12-09 21:41 BRT:
  os consertos vao para a 1.7.2, nao para a 1.9), depois de todos os
  passos da 1.7 (o fix toca so o menu principal; nao depende de
  nenhum passo da 1.7 alem do visual v1.2, que ja esta na cadeia).
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER_FIX = "EDU_BUG03_MAIN_MENU_ENQUADRAMENTO_17"
MAIN_MENU_REL = "src/main_menu.c"

OLD_TOPS = """#define MENU_TOP_WIN0 4
#define MENU_TOP_WIN1 8
#define MENU_TOP_WIN2 4
#define MENU_TOP_WIN3 11
#define MENU_TOP_WIN4 14"""

NEW_TOPS = """// Tops de volta aos valores vanilla (1/5/1/9/13): a v1.2 desceu
// as janelas +3 para o logo EDUFP e o logo foi removido na v1.4, mas
// os tops nao voltaram - o menu ficava 3 tiles abaixo do desenho
// original, com 4 tiles de ceu vazio no topo. O destaque
// (MENU_WIN_VCOORDS) segue os defines, entao acompanha sozinho.
#define MENU_TOP_WIN0 1
#define MENU_TOP_WIN1 5
#define MENU_TOP_WIN2 1
#define MENU_TOP_WIN3 9
#define MENU_TOP_WIN4 13"""

OLD_HELP = """        FillWindowPixelBuffer(8, PIXEL_FILL(0xA));
        AddTextPrinterParameterized3(8, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, gText_MainMenuChooseOption, MENU_WIDTH * 8), 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuChooseOption);
        PutWindowTilemap(8);
        CopyWindowToVram(8, COPYWIN_GFX);"""

NEW_HELP = """        FillWindowPixelBuffer(8, PIXEL_FILL(0xA));
        AddTextPrinterParameterized3(8, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, gText_MainMenuChooseOption, MENU_WIDTH * 8), 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuChooseOption);
        PutWindowTilemap(8);
        CopyWindowToVram(8, COPYWIN_GFX);
        // EDU_BUG03_MAIN_MENU_ENQUADRAMENTO_17: descarrega o tilemap
        // da janela 8 para a VRAM. PutWindowTilemap so escreve no
        // buffer em RAM e COPYWIN_GFX so carrega os tiles; o unico
        // flush do tilemap do BG0 neste fluxo e o
        // CopyBgTilemapBufferToVram dentro de
        // DrawMainMenuWindowBorder - que ja rodou (janelas 2/3/4)
        // antes da janela 8 ser desenhada, e a janela 8 nao tem
        // borda. Sem este flush, "Escolha uma opcao" nunca aparece.
        CopyBgTilemapBufferToVram(0);"""


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo
    dry = args.dry_run

    mm_path = repo + "/" + MAIN_MENU_REL
    try:
        raw = read_bytes(mm_path)
    except OSError:
        fail("arquivo nao existe: %s" % mm_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % MAIN_MENU_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % MAIN_MENU_REL)

    # --- precondicoes: e o estado da cadeia 1.7? ---
    if "baseBlock = 0x1DE" not in text:
        fail("janela de ajuda (baseBlock 0x1DE) ausente — nao e o "
             "estado da cadeia 1.7")
    if "gText_MainMenuChooseOption" not in text:
        fail("texto da ajuda (gText_MainMenuChooseOption) ausente")
    if "EDUFIX_MENU_LOGO_REMOVED" not in text:
        fail("marcador da remocao do logo (v1.4) ausente — o fix dos "
             "tops pressupoe o logo ja removido")
    if "CopyBgTilemapBufferToVram" not in text:
        fail("CopyBgTilemapBufferToVram nao existe no arquivo "
             "(esperava em DrawMainMenuWindowBorder)")

    # --- marcadores / estado ---
    fix_count = text.count(MARKER_FIX)
    if fix_count > 1:
        fail("marcador do fix %s ocorre %d vezes" % (MARKER_FIX, fix_count))
    tops_old = text.count(OLD_TOPS)
    tops_new = text.count(NEW_TOPS)
    help_old = text.count(OLD_HELP)
    help_new = text.count(NEW_HELP)
    if tops_old > 1 or tops_new > 1:
        fail("bloco dos tops ocorre %d/%d vezes (velho/novo)"
             % (tops_old, tops_new))
    if help_old > 1 or help_new > 1:
        fail("bloco da janela 8 ocorre %d/%d vezes (velho/novo)"
             % (help_old, help_new))

    # --- deteccao de estado / idempotencia ---
    # (OLD_HELP e prefixo de NEW_HELP, entao depois de aplicado o
    # count(OLD_HELP) e 1 — o estado e medido por NEW_HELP e pela
    # linha do flush, nao por count(OLD_HELP) == 0.)
    if fix_count == 1:
        if tops_old != 0 or tops_new != 1:
            fail("estado parcial: marcador presente mas os tops nao "
                 "estao nos valores vanilla (%d velho / %d novo)"
                 % (tops_old, tops_new))
        if help_new != 1 or text.count("CopyBgTilemapBufferToVram(0);") != 1:
            fail("estado parcial: marcador presente mas o flush da "
                 "janela 8 nao esta aplicado (%d novo / flush %d)"
                 % (help_new, text.count("CopyBgTilemapBufferToVram(0);")))
        print("SKIP: fix do Bug 03 ja aplicado (marcador presente, "
              "tops vanilla 1/5/1/9/13 + flush da janela 8)")
        return 0
    # Fix pendente: os dois blocos tem que estar no estado velho.
    if tops_old != 1 or tops_new != 0:
        fail("tops em estado inesperado: %d velho / %d novo (esperava "
             "1/0 — estado diferente da cadeia 1.7?)" % (tops_old, tops_new))
    if help_old != 1 or help_new != 0:
        fail("janela 8 em estado inesperado: %d velho / %d novo "
             "(esperava 1/0)" % (help_old, help_new))

    print("tops atuais: WIN0 4, WIN1 8, WIN2 4, WIN3 11, WIN4 14 "
          "(deslocados +3 pela v1.2 para o logo, removido na v1.4)")
    print("janela 8: PutWindowTilemap(8) + COPYWIN_GFX sem flush do "
          "tilemap — 'Escolha uma opcao' nunca chega a VRAM")
    print("mudanca: tops -> vanilla 1/5/1/9/13; flush "
          "CopyBgTilemapBufferToVram(0) apos CopyWindowToVram(8, "
          "COPYWIN_GFX); marcador %s" % MARKER_FIX)
    print("sha256 antes: %s" % sha256_bytes(raw))
    if dry:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao ---
    new_text = text.replace(OLD_TOPS, NEW_TOPS, 1)
    new_text = new_text.replace(OLD_HELP, NEW_HELP, 1)

    # --- auto-verificacao antes de escrever ---
    if new_text.count(MARKER_FIX) != 1:
        fail("auto-verificacao: marcador do fix != 1")
    if new_text.count(OLD_TOPS) != 0 or new_text.count(NEW_TOPS) != 1:
        fail("auto-verificacao: tops nao ficaram 0 velho / 1 novo")
    if new_text.count(NEW_HELP) != 1:
        fail("auto-verificacao: bloco novo da janela 8 != 1")
    if new_text.count("baseBlock = 0x1DE") != 1:
        fail("auto-verificacao: baseBlock da janela 8 mudou")
    if new_text.count("CopyBgTilemapBufferToVram(0);") != 1:
        fail("auto-verificacao: flush CopyBgTilemapBufferToVram(0) != 1")
    # Nada mais pode ter mudado: o diff tem que ser so os 2 blocos.
    # (Comparacao por linhas: so as linhas dos 2 blocos diferem.)
    old_lines = text.split("\n")
    new_lines = new_text.split("\n")
    # O bloco dos tops ganha 5 linhas de comentario; o da ajuda,
    # 8 linhas de comentario + 1 de codigo.
    if len(new_lines) - len(old_lines) != 14:
        fail("auto-verificacao: diff de linhas = %d, esperava 14 "
             "(5 comentario tops + 9 ajuda)"
             % (len(new_lines) - len(old_lines)))

    with open(mm_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (tops vanilla + flush da janela 8)"
          % MAIN_MENU_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
