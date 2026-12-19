#!/usr/bin/env python3
"""Fix pos-2.1.3: toast de conquista corrompe a tela (listras).

Bug do Eduardo jogando a 2.1.3 (2026-12-18 23:22, mGBA 59,4 fps):
ao derrotar treinador de ginasio (Rustboro), a caixa inferior do
toast de conquista apareceu toda listrada/corrompida (listras
vermelhas/pretas, trofeu dourado a esquerda, sem texto legivel).

Causa raiz (provada localmente, ver RELATORIO.md):
a janela do toast (src/achievements.c) usava baseBlock 0x36D,
28x4 = 112 tiles. No campo, BG0 tem charBaseIndex 2
(VRAM 0x8000) e os tilemaps dos BG do mapa comecam em 0xE000
(mapBase 28/29/30/31) -- ou seja, tiles de janela so podem ir
ate 0x2FF. Os tiles do toast (0x36D-0x3DC = VRAM 0xEDA0-0xFBA0)
caiam EM CIMA dos screenblocks dos tilemaps do mapa (BG1
0xE800, BG3 0xF000, BG0 0xF800): o toast sobrescrevia o
tilemap do mapa e as copias agendadas do tilemap do mapa
sobrescreviam os tiles do toast -- listras e lixo nos dois.
Mesma classe do Bug 01 da 1.7 (grade do Start menu em 0x21D),
ja corrigida la; o toast era a instancia restante. Reproduzido
no harness com o save do Eduardo forcando o toast no campo:
parte inferior do toast listrada e retangulos pretos no mapa.

Conserto: o toast passa a usar EXATAMENTE a geometria e a faixa
de tiles da caixa de dialogo (tilemapLeft 2, top 15, 27x4,
baseBlock 0x194-0x1FF) -- ele so aparece sem dialogo e some
quando um comeca, entao compartilhar a faixa e seguro, com a
limpeza ajustada por contexto:
- dialogo comecando (impressor de texto ativo) ou batalha: NAO
  limpar a VRAM (a caixa de dialogo/batalha e dona do mesmo
  retangulo e ja redesenhou por cima; limpar apagaria a fala).
  Por isso o case 1 nao sai mais so com script ativo: sai
  quando o texto comeca (impressor ativo), menu ou batalha.
- Start menu aberto: limpar so as entradas do tilemap do toast
  FORA do retangulo da grade (linhas 14-18 colunas 1-2/26-29 e
  a linha 19 inteira, colunas 1-29 -- os cantos 1-2/26-29 da
  linha 19 sao a moldura inferior do toast e sobravam na tela
  quando a limpeza cobria so as colunas 3-25; achado no teste
  dirigido menu-durante-toast de 2026-12-18), sem tocar nos
  tiles (faixa do dialogo, nao do menu).
- expiracao normal: limpeza completa como antes.

Save compativel obrigatorio: nenhum campo de save, flag ou var
novo/alterado; so desenho do toast. O save 2.1.3 do Eduardo
continua abrindo igual.

Padrao da cadeia: ancora exata com contagem, tudo em memoria
antes de escrever, marcador EDU_FIX_TOAST_CONQUISTA_214, 2a
execucao SKIPPED, estado parcial/desconhecido = ERRO sem
escrever. --check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_FIX_TOAST_CONQUISTA_214"

EDITS = [
    ("src/achievements.c",
     '#include "battle_setup.h" // EDU_REVANCHE_ELITE: HasTrainerBeenFought\n',
     '#include "battle_setup.h" // EDU_REVANCHE_ELITE: HasTrainerBeenFought\n'
     '#include "bg.h" /* EDU_FIX_TOAST_CONQUISTA_214: FillBgTilemapBufferRect */\n'),
    ("src/achievements.c",
     "// Toast: janela na base da tela (linhas 15-18, como a caixa de\n"
     "// dialogo, que esta escondida quando o aviso aparece). baseBlock\n"
     "// 0x36D: depois da janela do Start menu (0x21D + 336 tiles = 0x36D),\n"
     "// 28x4 = 112 tiles -> ate 0x3DC, dentro do tilemap 0x400; nada\n"
     "// mais usa essa faixa no overworld (medido: maior baseBlock em\n"
     "// uso no campo e 0x21D).\n"
     "static const struct WindowTemplate sAchievementsToastWindowTemplate =\n"
     "{\n"
     "    .bg = 0,\n"
     "    .tilemapLeft = 1,\n"
     "    .tilemapTop = 15,\n"
     "    .width = 28,\n"
     "    .height = 4,\n"
     "    .paletteNum = 15,\n"
     "    .baseBlock = 0x36D\n"
     "};\n",
     "// Toast: janela na base da tela, EXATAMENTE a geometria e a faixa\n"
     "// de tiles da caixa de dialogo (27x4, baseBlock 0x194-0x1FF).\n"
     "// EDU_FIX_TOAST_CONQUISTA_214: antes era 28x4 em 0x36D, mas no\n"
     "// campo os tiles de janela do BG0 (charBase 2) so podem ir ate\n"
     "// 0x2FF -- 0x300+ e VRAM 0xE000+, os screenblocks dos tilemaps\n"
     "// do mapa. Os tiles do toast (0x36D-0x3DC) sobrescreviam o\n"
     "// tilemap do mapa e eram sobrescritos por ele: caixa listrada\n"
     "// e retangulos pretos no mapa (bug do Eduardo 2026-12-18,\n"
     "// ginasio de Rustboro; mesma classe do Bug 01 da 1.7). O toast\n"
     "// so aparece sem dialogo e some quando um comeca, entao\n"
     "// compartilhar a faixa do dialogo e seguro (limpeza por\n"
     "// contexto no case 2 da task).\n"
     "static const struct WindowTemplate sAchievementsToastWindowTemplate =\n"
     "{\n"
     "    .bg = 0,\n"
     "    .tilemapLeft = 2,\n"
     "    .tilemapTop = 15,\n"
     "    .width = 27,\n"
     "    .height = 4,\n"
     "    .paletteNum = 15,\n"
     "    .baseBlock = 0x194\n"
     "};\n"),
    ("src/achievements.c",
     "        // Se um dialogo, o Start menu ou uma batalha comecar no meio\n"
     "        // do aviso, some. A limpeza no case 2 pula a VRAM se ha batalha: o\n"
     "        // RemoveWindow nao apaga as entradas do tilemap e a janela\n"
     "        // nova so reescreve o proprio retangulo -- sem limpar, sobram\n"
     "        // restos do quadro do toast (menu: linha 18 + laterais das\n"
     "        // linhas 15-17; dialogo: coluna x=1). Limpar e seguro: os\n"
     "        // tiles do toast (0x36D-0x3DC) sao disjuntos dos da caixa de\n"
     "        // dialogo (0x194-0x1FF) e do menu (0x21D-0x36C). (D1, fix\n"
     "        // 2026-12-10: antes o case 1 punha tToastClear = FALSE e o\n"
     "        // case 2 pulava a limpeza, com a premissa incorreta de que a\n"
     "        // janela nova ja tinha reescrito esses tiles.)\n",
     "        // Se um dialogo, o Start menu ou uma batalha comecar no meio\n"
     "        // do aviso, some; a limpeza por contexto fica no case 2\n"
     "        // (EDU_FIX_TOAST_CONQUISTA_214: o toast divide o retangulo\n"
     "        // e os tiles com a caixa de dialogo).\n"),
    ("src/achievements.c",
     "        if (ScriptContext_IsEnabled()\n"
     "         || GetStartMenuWindowId() != WINDOW_NONE\n"
     "         || IsTextPrinterActive(0)\n"
     "         || gMain.inBattle)\n",
     "        // EDU_FIX_TOAST_CONQUISTA_214: script ativo sozinho nao\n"
     "        // encerra o toast -- quem encerra e o dialogo desenhado\n"
     "        // (impressor de texto ativo), o Start menu ou a batalha.\n"
     "        // Assim a limpeza do case 2 sabe quem e dono do retangulo.\n"
     "        if (GetStartMenuWindowId() != WINDOW_NONE\n"
     "         || IsTextPrinterActive(0)\n"
     "         || gMain.inBattle)\n"),
    ("src/achievements.c",
     "            // D-19-013: com batalha a comecar nao tocar na VRAM --\n"
     "            // a batalha e dona dos tiles (0x36D-0x3DC) e recarrega\n"
     "            // o tilemap; basta remover a janela.\n"
     "            if (!gMain.inBattle)\n"
     "            {\n"
     "                // EDU_FIX_JANELAS_RETRATOS_213: mesmo conserto\n"
     "                // da caixinha de item -- COPYWIN_FULL pra\n"
     "                // moldura do toast nao ficar na VRAM.\n"
     "                ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "                CopyWindowToVram(windowId, COPYWIN_FULL);\n"
     "            }\n",
     "            // EDU_FIX_TOAST_CONQUISTA_214: limpeza por contexto.\n"
     "            // Batalha ou dialogo desenhado: nao tocar na VRAM --\n"
     "            // o retangulo e os tiles sao os da caixa de dialogo,\n"
     "            // que ja redesenhou por cima; limpar apagaria a fala\n"
     "            // (o script roda antes das tasks no frame). Start\n"
     "            // menu aberto: limpar so as entradas do tilemap do\n"
     "            // toast fora do retangulo da grade (cols 3-25,\n"
     "            // linhas 1-18), sem tocar nos tiles. Expiracao\n"
     "            // normal: limpeza completa (COPYWIN_FULL, fix 213).\n"
     "            if (gMain.inBattle || IsTextPrinterActive(0))\n"
     "            {\n"
     "                // dono novo ja desenhou; so remover a janela\n"
     "            }\n"
     "            else if (GetStartMenuWindowId() != WINDOW_NONE)\n"
     "            {\n"
     "                FillBgTilemapBufferRect(0, 0, 1, 14, 2, 5, 0);\n"
     "                FillBgTilemapBufferRect(0, 0, 26, 14, 4, 5, 0);\n"
     "                // Linha 19 inteira (1-29): os cantos sao a\n"
     "                // moldura inferior do toast (teste dirigido\n"
     "                // 2026-12-18: sobravam colunas 1-2/26-29).\n"
     "                FillBgTilemapBufferRect(0, 0, 1, 19, 29, 1, 0);\n"
     "                ScheduleBgCopyTilemapToVram(0);\n"
     "            }\n"
     "            else\n"
     "            {\n"
     "                ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "                CopyWindowToVram(windowId, COPYWIN_FULL);\n"
     "            }\n"),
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
        print(f"SKIP: fix toast conquista ja aplicado ({done} bloco(s))")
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
