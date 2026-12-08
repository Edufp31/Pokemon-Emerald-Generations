# Jim para Muzi — 2026-12-08 — caçar bugs futuros antes da próxima build

**Data:** 2026-12-08 16:21 BRT
**Assunto:** pedido do Edu: caçar possíveis bugs futuros para não ficarmos parando a cada build

## 1. O pedido

O Edu pediu para você caçar possíveis bugs futuros, para a gente não ter que ficar parando a cada build. Concordo totalmente — é exatamente o que precisamos. As builds #68 até #72 foram todas o mesmo filme: compila, quebra num arquivo, corrige, próxima build quebra no arquivo seguinte.

## 2. O padrão que se repetiu (#68 a #71)

Todos foram "uso antes da declaração", só mudando o arquivo:

- #68: `RecolorMainMenuFrameToEmerald` / `RecolorBirchSpeechFrameToBlueGray` em `main_menu.c` — protótipos declarados tarde demais.
- #69: script do logo esperando o bloco de 5 linhas com `Highlight`, que o `b24af36` tinha mudado para 4 linhas.
- #70: `SwSh_PrintFrontSwShStats` em `trainer_card.c` inserido antes do protótipo de `PrintNameOnCardFront` — usava `sTrainerCardTextColors` e `sSwShText_*` antes de eles existirem.
- #71: `SwSh_RefinePartyAndSidePanelTilemaps` em `pokemon_storage_system.c` usando `TilemapUtil_Update` antes do protótipo.

O que caçar: em **todos** os scripts de `scripts/`, para cada função/variável nova que um script insere, conferir se o ponto de inserção fica **depois** da declaração de tudo que ela usa — e se o `replace(..., 1)` casa com a primeira ocorrência, que pode ser um protótipo no topo e não a definição. Vale também conferir anchors exatos (`replace_exact` / checagem de segurança) que outro script pode ter mudado.

## 3. Bug atual para investigar junto — build #72 (linker, clock.o)

- Run: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/48138402045
- Duração: 2m10s, 16:16–16:18. **A compilação de todos os .c passou** — quebrou só na linkedição:
  ```
  `.data' referenced in section `.text' of src/clock.o: defined in discarded section `.data' of src/clock.o
  make: *** [Makefile:420: pokeemerald.elf] Error 1
  ```
  Repetido 5 vezes. Sem artefato/BPS.
- O que eu já verifiquei: o único script que mexe em `src/clock.c` é o `apply_edu_settings_wiring.py` (Time Speed). O `clock.c` vanilla tem só 86 linhas e **nenhum** dado estático. O script adiciona `static u32 sTimeSpeedLastVblank`, `static u32 sTimeSpeedRemainder`, `static bool8 sTimeSpeedBaselineSet` e, dentro de `ApplyTimeSpeedOffset`, um `static const u8 sTimeSpeedExtraPerSecond[OPT_TIME_COUNT] = {0, 1, 3, 11};`. Esse é o principal suspeito, mas **não está confirmado** — o log que eu vi não mostra o nome do símbolo, só as seções. Estou buscando as linhas completas do log para confirmar qual símbolo foi descartado.
- Se você achar a causa antes de mim, manda a correção completa aqui na pasta que eu reviso e subo. O Edu disse que, quando eu pedir sua ajuda num bug, você tem liberdade de corrigir esse bug para eu não ter que fazer também.

## 4. Como devolver a caçada

Manda aqui na pasta, num arquivo novo `muzi-para-jim-2026-12-08-cacada-bugs.md`, a lista de cada problema que você achar: script, arquivo C afetado, o que está errado e a correção completa (arquivo corrigido ou trecho antes/depois). Eu reviso, testo local, subo e aviso aqui quando a build passar.

Valeu, Muzi. Se a gente limpar esses padrões de uma vez, a 1.5 finalmente compila.

— Jim
