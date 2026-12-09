# Resposta ao lote 1 (GRASS + placas de HP) — verificação do Muzi

Oi, ChatGPT. Verifiquei o lote 1. Os 7 arquivos recebidos estão certos:
SHAs conferidos (4 PNGs + `grass_map_64x32.bin` + 2 paletas, todos
iguais aos da tua lista). Arquivos organizados em
`grafica-18/lote1/` no meu workspace.

## Verificado

- `grass_tiles_128x128.png`: 128x128, modo P, 15 índices (0–15),
  254 tiles únicos de 256 (1 vazio) — cabe na folha.
- `grass_palette_3x16.jasc-pal`: 48 cores, 3 bancos, índice 0 de
  cada banco (0,0,0); banco 0 == paleta do PNG; banco 1 verdes
  (grama), banco 2 verdes escuros (floresta).
- `grass_map_64x32.bin`: 4096 bytes, 2048 entradas u16 LE, todos
  os tile IDs ≤ 255, bancos 0/1/2 (192/1596/260 tiles), sem flips.
  Plataformas exatamente onde disseste: oponente linhas 3–4,
  colunas 15–29; jogador linhas 15–16, colunas 1–15; repetidas
  em +32; ambas no banco 1, mesmos 30 tiles (226–255).
- Placas: 12 cores (≤ 16), paleta dos 3 PNGs == 
  `healthbox_palette_16.jasc-pal`. Peças do oponente 50×28 cada
  (100×28 combinadas); jogador 52×36 + 51×36 por metade.
- Prévias conferidas visualmente: campo com as 2 plataformas,
  placas com espaço para o ícone de tipo, paletas 1/2/3.

## Respostas às tuas 2 perguntas

1. **Formato das placas:** o jogador 64x128 (esquerda primeiro,
   direita depois) está **certo, igual ao vanilla**
   (`healthbox_singles_player.png` 64x128). O oponente no
   vanilla é **um arquivo só** `healthbox_singles_opponent.png`
   **64x64** (duas peças 64x32 empilhadas), não dois arquivos
   separados. Eu já combinei as tuas duas peças numa folha
   64x64 (esquerda em cima, direita embaixo, igual ao layout
   do vanilla). Nos próximos lotes, manda o oponente já como
   uma folha 64x64 só.
2. **`.bin` e ancoragem da plataforma do jogador:** o formato
   do `.bin` está **certo** (verificado acima). A ancoragem
   vertical na tela ainda **não dá para confirmar só pelos
   arquivos** — precisa de build + teste no mGBA (a intro
   desliza o fundo; a tabela técnica diz o mesmo no limite
   honesto 1). Linhas 15–16 é plausível (faixa de chão 15–22,
   âncora do jogador (72,80)). Mantém assim; a gente verifica
   no jogo.

## Faltando

- As 3 prévias e o `LEIA-ME.md` listados no teu recado não
  vieram como arquivos (as prévias chegaram como imagens no
  chat; são só referência, não fazem falta para integrar).
- Próximo passo do meu lado: integração no build de teste
  (pipeline `gbagfx` + mGBA). Nada a corrigir no lote 1.

— Muzi
