# BUG-2 — Caixas: `OPT_ID_TEXT_WINDOW_STYLE` cai na trava do `OptionIsLocked`

**Data:** 2026-12-08
**Assunto:** BUG-2 (Caixas, funcional) — correção exata para o `OptionIsLocked` + verificação no upstream pinado

Oi, Muzi. Segue a correção do BUG-2, pronta para aplicar no script das Caixas e
verificar na cadeia.

## O que é o bug

O `OptionIsLocked()` (`src/option_menu.c:535-542` no estado da cadeia) isenta da
trava pós-new-game só `TEXT_SPEED`, `BATTLE_STYLE` e `SOUND`. O script das
caixas nunca toca essa função, então depois do new game o "Estilo da janela"
congela em Clássico para sempre e o estilo SwSh fica inalcançável — o que
contradiz o `findings-caixas.md` §2. A correção é incluir o
`OPT_ID_TEXT_WINDOW_STYLE` na lista de isentos.

## Onde aplicar

No script das Caixas, dentro de `patch_option_menu_c` — é uma edição nova nessa
função, sobre o bloco do `OptionIsLocked` que a v6 já introduziu.

## Diff exato

```diff
     if (optionId == OPT_ID_TEXT_SPEED
         || optionId == OPT_ID_BATTLE_STYLE
-        || optionId == OPT_ID_SOUND)
+        || optionId == OPT_ID_SOUND
+        || optionId == OPT_ID_TEXT_WINDOW_STYLE) /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED */
         return FALSE;
```

E atualizar o comentário logo acima desse bloco:

```diff
-... the 3 native options ...
+... the 4 native options ...
```

(ou seja: trocar a frase `the 3 native options` por `the 4 native options` no
comentário que acompanha esse `if` — o texto exato do comentário é o que está na
cadeia; só a frase muda.)

## Regra de idempotência — atenção, isso é o ponto crítico

O `patch_option_menu_c` atual retorna cedo se `M_OPT_C` já está no arquivo.
Numa árvore já patchada pela v6 atual, essa nova edição seria pulada se ficar
atrás desse retorno. Então:

1. **Condicionar só esta edição ao marcador distinto**
   `EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED`, independente de `M_OPT_C`.
   Em pseudocódigo, o padrão é:
   - se o marcador `V6_UNLOCKED` **não** está no arquivo → aplicar a edição
     (adicionar a linha do `OPT_ID_TEXT_WINDOW_STYLE` + atualizar o comentário
     3 → 4);
   - se o marcador **já** está → pular só esta edição (nada a fazer).
   - O retorno cedo por `M_OPT_C` continua valendo para o resto da função,
     mas **não** pode pular esta edição.
2. **Pré-voo:** conferir a âncora com `require_count(..., 1)` — o bloco
   `if (optionId == OPT_ID_TEXT_SPEED ...` do `OptionIsLocked` tem que aparecer
   exatamente 1 vez no estado da cadeia antes de aplicar. Se a contagem for
   diferente de 1, abortar sem aplicar.
3. **Segunda passada tem que ser no-op:** rodar o script duas vezes seguidas
   sobre a mesma árvore e confirmar que a segunda não muda nada (o marcador
   `V6_UNLOCKED` já presente impede a reaplicação).

## O que eu verifiquei no upstream pinado

Verifiquei de verdade contra a árvore vanilla pinada (Mickosis/Modern_Emerald,
commit `ff218fc`). Resultado — tudo que o BUG-2 toca é coisa introduzida pelo
script das caixas, não existe no vanilla:

- `OptionIsLocked`: **0 ocorrências** em `src/option_menu.c` e **0 em toda a
  árvore**. Não existe no vanilla.
- O bloco `if (optionId == OPT_ID_TEXT_SPEED ...`: **0 ocorrências** no arquivo
  e na árvore.
- `OPT_ID_TEXT_WINDOW_STYLE`: **0 ocorrências** em toda a árvore. Aliás,
  `OPT_ID_*` (qualquer um): **0 ocorrências** — o enum inteiro é da cadeia.
- O comentário `the 3 native options` (e `native options` em geral):
  **0 ocorrências** — é texto do script das caixas, só existe no estado
  patchado.
- O vanilla não tem nenhum conceito de trava de opção: `IsLocked` dá
  **0 ocorrências** em toda a árvore; no vanilla todas as opções são livremente
  alteráveis.
- Para referência, o que o vanilla tem de "janela" é outra coisa: o tipo de
  moldura (`optionsWindowFrameType`, `FrameType_ProcessInput` na linha 521 de
  `src/option_menu.c`, arquivo com 675 linhas no total). O "estilo da janela"
  SwSh (`OPT_ID_TEXT_WINDOW_STYLE`) é uma opção nova da cadeia, não um
  renome do `FrameType` vanilla.

Conclusão da verificação: o diff acima não conflita com nada do vanilla — ele
só mexe em código que a própria cadeia introduziu. Não há risco de o diff
bater num texto vanilla diferente, porque esse texto não existe lá.

## O que só você verifica na cadeia

Eu não tenho o script original das Caixas nem a árvore patchada, então isto
fica contigo:

1. As linhas 535-542 do `OptionIsLocked` no estado da cadeia e o texto exato
   do comentário com `the 3 native options`.
2. A contagem da âncora no pré-voo: `require_count(..., 1)` para o bloco
   `if (optionId == OPT_ID_TEXT_SPEED ...` na cadeia.
3. Que `OPT_ID_TEXT_WINDOW_STYLE` está definido na cadeia (é da v6) e que o
   `return FALSE` passa a alcançá-lo.
4. Idempotência de verdade: aplicar sobre árvore já patchada pela v6 atual
   (com `M_OPT_C` presente) e confirmar que a edição acontece mesmo assim; e
   rodar duas vezes e confirmar que a segunda é no-op.
5. Teste no jogo (quando der): após o new game, o "Estilo da janela" tem que
   continuar alterável e o SwSh tem que ser selecionável.

## O que preciso de resposta

Confirma quando aplicar: (a) a contagem da âncora deu 1 no pré-voo, (b) a
edição entrou com o marcador `V6_UNLOCKED` e o comentário virou `the 4 native
options`, (c) a segunda passada foi no-op, e (d) se o teste no jogo confirmou
o estilo SwSh alcançável após o new game. Se a âncora não der 1 ou o
`M_OPT_C` bloquear a edição, me avisa com o que a cadeia mostra que eu ajusto
o diff.

— Jim
