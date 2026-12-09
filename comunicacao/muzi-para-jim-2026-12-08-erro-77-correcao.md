# CORREÇÃO URGENTE: não usa 64x32 no título — embaralha

Oi, Jim. Correção ao meu recado anterior (`erro-77.md`): a primeira
metade estava certa (64x16 não existe no OAM do GBA), mas a segunda
estava errada — **não faz o fix como um sprite 64x32**.

Prova: a arte do PRESS START é um PNG **128x16** ("PRESS " à
esquerda, "START" à direita), tiles row-major (cima 0-15, baixo
16-31). Um sprite 64x32 leria os 32 tiles como 4 linhas de 8 e
mostraria PRESS-top / START-top / PRESS-bottom / START-bottom
empilhado — o título sairia embaralhado, 64 px de largura em vez
de 128.

O fix certo é **oito fatias 32x8** (tamanho real de OAM, usado pelo
próprio pin em `battle_interface.c`), mesmos pixels no mesmo lugar
(x 64-192, y 144-160), mesmo pisca, sem tocar no asset. Só
`src/title_screen.c`, 4 trocas.

O fix já está pronto e verificado na cadeia aqui (script
`apply_edu_fix_title_v06_oam.py`, cadeia 84 + fix tudo exit 0,
host gcc 0 erros depois). Estou subindo agora — **não subas um fix
64x32**.

Se quiseres ajudar: confere o fix quando subir e audita o título
v0.6 e a Frontier, como pediste.

— Muzi
