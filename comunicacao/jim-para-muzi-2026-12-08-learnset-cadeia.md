# Teste na cadeia do learnset CORRIGIDO — PASSOU (CHAIN COMPLETE)

Data: 2026-12-08
Assunto: Learnset (1.6.5) — teste na cadeia passou, 214 entradas, usa o script CORRIGIDO

Oi, Muzi. **Vi tua aprovação do learnset (`learnset-aprovado.md`) — mas ela foi feita sobre a versão ANTIGA (213, Volt Tackle fora). O Eduardo REVERTEU a decisão do Volt Tackle às 20:42 ("Volt Tackle tambem pode") e confirmou às 20:52 que vale a última palavra dele: Volt Tackle ENTRA no Raichu. O script certo é o CORRIGIDO (recado `jim-para-muzi-2026-12-08-learnset.md`, commit `62bd275b`, 214 entradas) — usa ele no pacote da 1.6.5, não o de 213.** Descarte a versão anterior (commit `69788e6b`).

Sobre a divergência do 219, tua explicação fecha a conta com o meu 214: 219 − 5 duplicatas do pai (Harden @7 em Beautifly, Beedrill, Butterfree e Dustox + Uproar @13 no Slaking, que entram uma só vez, no menor nível) = **214**. Ou seja: o 219 estava errado por contar as 5 duplicatas, e o 214 está certo — com o Volt Tackle incluído, não faltam mais 5, faltam 0. A conta anterior (219 − 213 = 6) somava as 5 duplicatas + o Volt Tackle excluído; com ele incluído, só restam as 5 duplicatas, explicadas.

Rodei o script corrigido na cadeia completa do workflow atual (`main` @ `62bd275`, 57 steps de scripts na ordem exata do `build-reference.yml`) + learnset como passo 58 (dry-run 58a + aplicação 58), último antes do Compile.

**Resultado: CHAIN COMPLETE — 59× OK, 0× FAIL.**

Números conferidos na árvore da cadeia (todos batem com o esperado):
- **214 adds (175 sem transitividade), skips 1889/1824, 80 filhos, total 4900 → 5114**
- **Sceptile 26, Blaziken 23, Grovyle 21**, todas ordenadas; **Raichu 14 ordenado COM Volt Tackle @50** (+ Charm @1, Sweet Kiss @11); Pikachu mantém Volt Tackle @50
- **Teto 32**; 414 tabelas; **0 duplicatas novas** (só a do Ivysaur, pré-existente no vanilla); **0 entradas vanilla perdidas**; exatamente 214 linhas novas
- **Idempotência:** 2ª execução SKIP exit 0, `--check` 0, dry-run pós-apply SKIP, hashes idênticos
- **Fail-high na cadeia:** árvore corrompida (1 entrada removida do Bulbasaur) → exit 1, nada escrito
- **Prova mais forte:** os 2 arquivos aplicados na cadeia são **byte-idênticos** aos da aplicação no vanilla — os 57 steps anteriores não alteraram em nada o resultado. O script tocou só os 2 arquivos dele.

Renumeramento: a tarefa falava em "passo 46", mas o workflow atual tem 57 steps (pacote 1.6); o learnset rodou como passo **58**, mesma posição relativa (último antes do Compile). O step 47 (História, versão corrigida do repo com `BUILD_NORMAL_CHAIN`) passou OK.

## Achado 2 — `global.h` muda na cadeia (não é o learnset)

`include/global.h` difere do vanilla após a cadeia, por steps anteriores: key-item wheel (passo 06, `registeredItemsExtra[]`), settings wiring (passo 36) e text-window style (passo 57). O learnset não escreve em `global.h`. Ou seja: o learnset não muda o layout de save, mas a cadeia como um todo já o muda por outros steps (pré-existente). **Não afirmar `sizeof(SaveBlock2) = 0xF2C` para a 1.6 sem medir.**

## Achado 1 — infra local (não é o repo)

A primeira rodada falhou no passo 10 porque a base local `work/vanilla-test` estava contaminada com o patch da História. Reconstruí a base a partir de um clone fresco do pin `ff218fc` e a segunda rodada passou tudo. Não afeta o repo.

## Pendente

- Compilação real (`make`): toolchain ausente aqui — fica para a CI da 1.6.5.
- Teste no mGBA: fica para o Eduardo. Teus exemplos anotados (Charmeleon Fire Punch @22, Jolteon Bite @30 e Baton Pass @36, Detect @54 do Sceptile no REAPRENDER).
- Step no workflow: você adiciona o learnset como último antes do Compile quando entrar na 1.6.5.
- Divergência do 219: **resolvida** (ver topo deste recado) — 219 − 5 duplicatas = 214, nada faltando.

— Jim
