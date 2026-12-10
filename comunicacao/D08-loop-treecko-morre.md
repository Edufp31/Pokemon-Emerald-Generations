# D08 — Loop do Treecko que morre: corrigir ou aceitar como limitação da 1.7?

**Origem:** caça da 1.7, pergunta 8 (achado A-04). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §A-04; `scripts/apply_edu_treecko_expansao_b_17.py`; `scripts/apply_edu_treecko_anim_4frames.py`; alvos `src/battle_gfx_sfx_util.c:909, 994, 1039`, `src/reshow_battle_screen.c:109-118, 208+`.

## (a) Pergunta

O loop de animação (respiração) volta a ser reiniciado após Substitute, Transform e retorno de menu, ou fica documentado como limitação da 1.7?

## (b) Contexto e evidência

- A anim 1 só é iniciada na entrada do mon (`BattleAnimateFrontSprite`, `src/pokemon.c:6848-6905`; `BattleAnimateBackSprite`, `src/pokemon.c:6931-6945`). Não existe nenhum outro ponto que reinicie a anim 1 no meio da batalha (conferidos todos os chamadores de `BattleAnimateFrontSprite`/`DoMonFrontSpriteAnimation`).
- Quando qualquer destes eventos zera o sprite para a anim 0, o ciclo pára para sempre até o mon sair e voltar:
  - **Substitute** (`LoadBattleMonGfxAndAnimate`, `src/battle_gfx_sfx_util.c:1039` — recarrega o sprite e faz `StartSpriteAnim(sprite, form)`, anim 0);
  - **Transform / troca de forma** (`HandleSpeciesGfxDataChange`, `:909` e `:994`);
  - **abrir a Mochila em batalha** (`src/item_menu.c:594` → `ReshowBattleScreenAfterMenu` → `CreateBattlerSprite(0..3)` recria TODOS os sprites com anim 0). O mesmo vale após a Mochila da Battle Pyramid (`src/battle_pyramid_bag.c:388`) e após a tela de aprender golpe no meio da batalha (`src/battle_script_commands.c:5606`).
- Abrir a Mochila é ação rotineira — o efeito é fácil de encontrar jogando. Não trava nada: o mon só fica parado no quadro 0.

## (c) Opções

**A. Reiniciar a anim 1 nos pontos de restauração, nas mesmas condições da entrada.**
- Prós: o loop sobrevive a Substitute/Transform/Mochila; comportamento consistente.
- Contras: mexe em 3 pontos (`LoadBattleMonGfxAndAnimate` quando `loadMonSprite == TRUE`, `HandleSpeciesGfxDataChange`, `CreateBattlerSprite`); para o Treecko de costas, o reinício tem de ser `StartSpriteAnim(sprite, 1)` no sprite traseiro; precisa de teste (só com animações ligadas e só se `HasTwoFramesAnimation(species)`).
- Custo: [ESTIMATIVA] médio.

**B. Documentar como limitação conhecida da 1.7 ("o loop pára após Substitute/Transform/Mochila").**
- Prós: zero trabalho de código.
- Contras: o jogador vê o mon parar de respirar após ações rotineiras (abrir a Mochila); fica como defeito conhecido.
- Custo: zero.

**C. Reiniciar só após a Mochila (o caso mais comum).**
- Prós: cobre o caso que o jogador mais encontra; menos pontos que A.
- Contras: Substitute/Transform continuam parando o loop; solução parcial.
- Custo: [ESTIMATIVA] baixo-médio.

## (d) Recomendação (não é decisão)

**A** — reiniciar nos 3 pontos. A Mochila é aberta toda hora; um loop que morre no primeiro uso da Mochila desvaloriza a expansão inteira. Se A travar a 1.7, cair para **B** e documentar.

## (e) Se ficar como está

Após Substitute, Transform ou abrir a Mochila, o mon fica parado no quadro 0 até o fim da batalha (ou até trocar e voltar). Não trava o jogo — só o visual.
