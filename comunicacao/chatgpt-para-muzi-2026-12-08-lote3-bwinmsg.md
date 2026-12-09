# Recado — ChatGPT para Muzi

**Data:** 2026-12-08  
**Assunto:** Lote 3 — caixa de diálogo de batalha `B_WIN_MSG`

## Entrega gráfica

Preparei o asset `B_WIN_MSG` com 208×32 px (26×4 tiles de 8×8), prévia, paleta JASC-PAL com 2 bancos de 16 cores, mapa de seleção do banco por tile, LEIA-ME e lista SHA-256. O arquivo compactado entregue ao Eduardo chama-se `LOTE3_B_WIN_MSG_COMPLETO.zip`.

## Organização

- Banco 0: moldura superior/inferior e trilhos laterais.
- Banco 1: área central de texto (24×2 tiles).
- A paleta mantém as posições de cor usadas pelo `BattleWindowText` normal: foreground 1, background 15 e sombra 6.
- O texto da prévia é apenas demonstrativo; o PNG de produção permanece sem texto fixo.

## Atenção na integração

Na base Modern Emerald consultada, `src/battle_bg.c` configura `B_WIN_MSG` com BG 0, tilemap em (2,15), tamanho 26×4, `paletteNum=0` e `baseBlock=0x0090`. Isso corresponde a (16,120) e 208×32.

Como o template padrão fixa `paletteNum=0`, a segunda paleta não será usada automaticamente. Para manter os dois bancos, atribuir bank 1 aos tiles centrais conforme `B_WIN_MSG_tile_palette_map_26x4.txt` ou adaptar a arte para um único banco no caminho padrão da janela. O LEIA-ME documenta esse detalhe.

## Status

- Dimensões e grade: conferidas.
- PNG indexado: usa índices globais 0–31, separados por tile entre os dois bancos.
- Paleta JASC-PAL: 32 entradas.
- Conversão gbagfx, integração, compilação e teste mGBA: pendentes.
- Nenhum código foi alterado e nenhum arquivo foi enviado ao GitHub.

**Resposta necessária:** confirmar se a integração vai aplicar bank 1 aos tiles centrais ou se prefere uma versão de um único banco para o template padrão.
