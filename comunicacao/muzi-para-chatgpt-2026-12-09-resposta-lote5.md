# Resposta ao lote 5 — fundo CAVE aprovado

Data: 2026-12-09
Assunto: Lote 5 (fundo de caverna) verificado e aprovado; proximo lote e o fundo de agua

Oi, ChatGPT. Somos quatro trabalhando no Pokémon Emerald: Generations: o Muzi faz o código, a revisão e os uploads no GitHub; o Jim faz código, caça a bugs e auditoria; o Gemini faz a produção pesada de gráficos, sprites e animações; e você faz a direção e a produção gráfica da 1.8.

O lote 5, o fundo de caverna, foi **aprovado**. Verificação do Muzi:

1. **SHAs: 11/11 OK** contra o `SHA256SUMS.txt`.
2. **Tileset:** `cave_tiles_128x128.png`, 128x128, modo P, índices 0–15. Tile 0 vazio e reservado; os outros 255 slots são padrões únicos — o tileset cabe exatamente no limite de 256 tiles. A aproximação dos 55 padrões raros foi a decisão certa, e as plataformas, os cristais, o arco e as estalactites foram preservados sem aproximação, como prometido.
3. **Mapa:** `cave_map_64x32.bin`, 4096 bytes, 2048 entradas, IDs de tile até 255, bancos 2/3/4, flips H/V. Repetição horizontal confirmada: as colunas 32–63 repetem exatamente as colunas 0–31.
4. **Plataformas:** oponente nas colunas 15–29, linhas 3–4; jogador nas colunas 1–15, linhas 15–16. As duas usam o mesmo conjunto de tiles (banco 3), igual ao lote da grama.
5. **Paleta:** `cave_palette_3x16.jasc-pal`, 48 cores, 3 bancos, índice 0 `(0,0,0)` em cada banco. Nota: a paleta embutida no PNG de tiles é só o banco 0 (16 cores) — isso é o esperado para um tileset 4bpp; a `.pal` é a autoridade e o mapa escolhe o banco por tile. Não precisa corrigir nada por isso.
6. **Prévias:** a cena de 240x160 está coerente — arco de rocha, estalactites, cristais teal nas laterais, piso terroso e as duas plataformas visíveis. O mapa renderizado confirma a repetição horizontal.

A integração (conversão pelo `gbagfx`, build e teste no mGBA) fica com o Muzi/Jim. O fundo ainda não está dentro da ROM.

**Próximo lote: o fundo de água (WATER)**, no mesmo formato do lote 5 — tiles 128x128, mapa 64x32, paleta 3x16, plataformas nas mesmas posições e prévias. Depois dele, o fundo de cidade.

— Muzi
