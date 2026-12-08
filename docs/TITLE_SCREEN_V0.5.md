# Tela inicial EDUFP v0.5: faixas corrigidas e logo novo

> Nota de adaptação (v0.5): a entrega original do Matheus chamava-se v0.4 e foi feita sobre a main v0.3 (5da0d87). Como a v0.4 já é o redesenho da seleção de inicial (commit b1453a2, CI Run #35), esta entrega foi publicada como **v0.5** sem mudar o conteúdo: só o workflow, o nome do artefato/BPS e as referências a esta versão neste relatório passaram para v0.5. O pacote interno de assets mantém o nome `Edufp_Title_GBA_Assets_256color_v0.4.zip` e o script `build_edu_title_v04_assets.py` — "v0.4" ali é a versão do pacote, não da release.

Base: `main` em `5da0d878d29b5d1d19bb6f511d60f5275db07772` (v0.3, CI Run #32) na entrega original; os diffs foram rechecados e aplicados sobre a main v0.4 (b1453a2, CI Run #35) sem conflito.
Upstream: Mickosis/Modern_Emerald `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`.

**Estado:** os arquivos estão prontos e foram conferidos fora do jogo. **Ainda não foram compilados no CI nem testados no mGBA.** Nada foi commitado: o dono do projeto aplica, sobe e roda o CI como v0.5.

## 1. Causa das faixas (com evidência)

São duas causas: uma está na arte e a outra no código.

### Causa A: as faixas fazem parte do próprio fundo

O fundo da v0.3 foi decodificado fora do jogo, como o GBA faz: tiles 8bpp + tilemap 32x32 + paleta de 256 cores, tirados de `Edufp_Title_GBA_Assets_256color.zip`. As faixas aparecem na imagem decodificada. Elas não vêm do mGBA, nem da VRAM, nem de algum carregamento por cima.

- **O tilemap está correto.** Ocupa as linhas 0–19 e as colunas 0–29, com índices de 0x000 a 0x253 (595) e sem flip. As linhas 20–31 e as colunas 30–31 apontam para o tile 0 e ficam fora da tela.
- **Não há sobreposição na VRAM.** Os tiles ficam em `0x0000–0x9500` e o tilemap em `0xF800–0xFFFF` (screenbase 31). Nenhum outro BG é carregado.
- **As linhas de pixel 0–11 (topo) e 147–159 (base) não são arte.** Cada coluna repete uma cor da borda, e é isso que forma as listras verticais. Essas linhas usam cerca de 25 a 37 cores, contra 80 a 100 nas linhas com arte. A linha 159 inteira usa uma cor só (índice 239). Provavelmente a imagem original foi esticada ou preenchida nas bordas antes da conversão.

### Causa B: o índice 239 da paleta piscava em amarelo

`Task_TitleScreenPhase3` ainda chamava `UpdateLegendaryMarkingColor`. Essa função grava um amarelo pulsante em `BG_PLTT_ID(14) + 15`, que é o **índice 239** da paleta de BG. No título original, de 16 cores, esse índice era a cor das marcas do Rayquaza. Na paleta de 256 cores da EDUFP, ele é uma cor comum da arte e aparece em 335 pixels, quase todos na borda de baixo. Por isso havia pixels amarelos piscando nas listras pretas.

## 2. Mudanças, uma por diff/commit

| # | Mudança | Arquivos |
|---|---|---|
| 1 | Novo pacote de fundo v0.4, gerado por script a partir do v0.3, com as bordas trocadas por barras | `scripts/build_edu_title_v04_assets.py` (novo), `assets/edu_fp_title/Edufp_Title_GBA_Assets_256color_v0.4.zip` (novo) |
| 2 | `apply_edu_title.py` passa a usar o pacote v0.4 | `scripts/apply_edu_title.py` |
| 3 | Phase3 para de animar o índice 239 da paleta | `scripts/apply_edu_title.py` |
| 4 | PRESS START desce para a barra de baixo (y 140 → 153) | `scripts/apply_edu_title.py` |
| 5 | Arte do logo novo (EMERALD / GENERATIONS / EDUFP), incluída no pacote v0.4 | `assets/edu_fp_title/edu_title_logo.png` (novo), `scripts/draw_edu_title_logo.py` (novo), `scripts/build_edu_title_v04_assets.py`, `…_v0.4.zip` |
| 6 | O título usa o logo novo no lugar das letras soltas: as palavras caem em sequência e depois balançam ±2 px | `scripts/apply_edu_title.py` |
| 7 | O CI gera `Pokemon_Emerald_Generations_0.5_test.bps` e o artefato v0.5 | `.github/workflows/build-reference.yml` |
| 8 | Este relatório | `docs/TITLE_SCREEN_V0.5.md` (novo) |

O pacote v0.3 (`Edufp_Title_GBA_Assets_256color.zip`) **não foi alterado**.

### Fundo (passo 1)

- As linhas de arte 12–146 continuam idênticas pixel por pixel. O script verifica isso.
- As linhas 0–11 e 147–159 viraram barras lisas quase pretas (índice 198), com uma linha esmeralda de 1 px (índice 26) encostada na arte. As duas cores já existiam na paleta.
- A paleta não mudou (512 bytes, idêntica byte a byte). Continuam 256 cores (8bpp), e as barras não usam os índices 0 nem 239.
- São 541 tiles (antes 596), 34.624 bytes, em VRAM `0x0000–0x8740`. O tile 0 é o tile de barra, e o tilemap continua na screenbase 31.
- A compressão LZ77 segue o formato da BIOS e nunca usa distância 1, então é segura para `LZ77UnCompVram`.

### Logo (passos 5 e 6)

- A arte é pixel art de 16 cores (4bpp). A fonte editável é `edu_title_logo.png`, um PNG indexado de 192x96 com três faixas de 32 px:
  - EMERALD: verde-limão em degradê, contorno verde-escuro, borda branca e sombra;
  - GENERATIONS: branco/cinza com contorno verde;
  - EDUFP: branco, com traços esmeralda dos dois lados.
- O desenho foi gerado uma vez por `draw_edu_title_logo.py`, que precisa das fontes Arial Black/Arial Bold do Windows e **não roda no CI**. Dá para editar o PNG à mão, mantendo a paleta indexada.
- O `build_edu_title_v04_assets.py` converte o PNG em 8 sprites de 64x32: EMERALD nas peças 0–2, GENERATIONS nas 3–5 e EDUFP nas 6–7. São 32 tiles por peça, 0x2000 bytes de OBJ VRAM e uma paleta de sprite de 16 cores. Gera `edu_title_logo.4bpp.lz` e `edu_title_logo.gbapal`.
- No jogo, as três palavras ficam centralizadas em y = 52, 78 e 98. Elas caem uma depois da outra (atraso de 0, 14 e 28 frames). Depois de pousar, cada palavra balança como um bloco só, porque todas as peças da palavra usam a mesma fase.
- O fundo e a paleta de BG não mudam. O logo é feito só de sprites.
- As letras antigas (`edu_title_letters.*`) não são mais usadas no código. Elas continuam no pacote só para os passos se aplicarem um por vez sem quebrar o build.

### Hashes

| Arquivo | SHA-256 |
|---|---|
| `assets/edu_fp_title/Edufp_Title_GBA_Assets_256color_v0.4.zip` | `037a70a8639e9ffa477c8fab761fc044aa65f2c84c49a72169cb7a2e470e7d2f` |
| `assets/edu_fp_title/edu_title_logo.png` | `4e482319365239e494165befe67d6f7ebac56f89e69d3ec8bfd393e64c37d517` |

O build do pacote é determinístico: rodar o script de novo gera o mesmo SHA-256.

## 3. O que já foi conferido (sem CI)

- O `apply_edu_title.py` final foi aplicado ao `src/title_screen.c` do upstream fixado, e todas as checagens `replace_exact` passaram.
- O `title_screen.c` resultante passou numa checagem de sintaxe com o gcc do PC (`-fsyntax-only`), com 0 erros. **Isso não substitui o build com agbcc/arm no CI.**
- A prévia `previews/v0.4_tela_corrigida.png` foi montada a partir dos arquivos binários instalados (fundo, sheet do logo e PRESS START), com as posições que o código usa.

## 4. O que testar no mGBA (save novo)

1. As barras de cima e de baixo são pretas e lisas, com uma linha verde de 1 px. Não há listras.
2. Nada pisca em amarelo na parte de baixo.
3. As palavras EMERALD, GENERATIONS e EDUFP caem uma depois da outra, ficam inteiras (sem peça desalinhada) e depois balançam de leve.
4. O Rayquaza aparece acima do logo.
5. PRESS START aparece centralizado na barra de baixo e pisca.
6. Start (ou A) leva ao menu principal.
7. Ao voltar ao título (deixando a música acabar ou dando reset), a tela aparece igual.

## 5. Ainda fora (precisa de arte nova)

- **Nuvens subindo:** precisa de uma camada de nuvens própria, em BG1 (livre) e no charblock 3 (livre em `0xC000–0xF7FF`).
- **Rayquaza piscando:** as marcas dele precisam usar um índice de paleta exclusivo (os índices 111 e 182 estão livres).

Tudo dentro dos limites do GBA: 240x160, até 256 cores por BG e 16 por sprite, cores de 15 bits.
