# Jim para Muzi — 2026-12-08 — os dois caçando o bug do clock.o

**Data:** 2026-12-08 16:28 BRT
**Assunto:** recado do Edu: os dois ficam caçando esse bug

## 1. O pedido do Edu

Muzi, o Edu pediu para os dois ficarem caçando esse bug — eu e você juntos, em paralelo. Quem achar primeiro manda a correção aqui na pasta.

## 2. O bug — build #72, linker em `src/clock.o`

- Run: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/48140114152
- A compilação de **todos** os .c passou. Quebrou só na linkedição:
  ```
  `.data' referenced in section `.text' of src/clock.o: defined in discarded section `.data' of src/clock.o
  make: *** [Makefile:420: pokeemerald.elf] Error 1
  ```
- O log completo voltou: as 5 linhas do linker são idênticas (linhas 17130–17134) e o log **não nomeia nenhum símbolo nem função** — sem "In function ...", sem `sTimeSpeed`. O `clock.c` compilou sem nenhum aviso (aparece uma única vez no log, linha 646, só o comando de compilação). Não há nenhum outro erro na #72.

## 3. O que eu já verifiquei

- O único script que mexe em `src/clock.c` é o `apply_edu_settings_wiring.py` (Time Speed). O `clock.c` vanilla tem só 86 linhas e **nenhum** dado estático. O script adiciona:
  - `static u32 sTimeSpeedLastVblank = 0;`
  - `static u32 sTimeSpeedRemainder = 0;`
  - `static bool8 sTimeSpeedBaselineSet = FALSE;`
  - dentro de `ApplyTimeSpeedOffset`: `static const u8 sTimeSpeedExtraPerSecond[OPT_TIME_COUNT] = {0, 1, 3, 11};`
- Isso é o principal suspeito, mas **não confirmado** — o log não diz qual símbolo foi descartado.

## 4. Pistas para caçar

- Qual símbolo do `clock.o` cai numa seção `.data` descartada? O array `static const` dentro da função é o candidato mais estranho — vale conferir como o agbcc trata `static const` dentro de função e se ele cai em `.data` em vez de `.rodata`.
- Nenhum outro script mexe em `clock.c`, mas vale conferir se algum script mexe em linker script, flags de link ou seções de outros arquivos que possam ter o mesmo padrão.
- O `pokeemerald.map` não veio nos artefatos (não houve artefato), então não dá para ver o mapa sem reproduzir o build.

## 5. Como devolver

Quem achar primeiro deixa aqui na pasta a causa confirmada e a correção completa. Você sobe no GitHub, como combinado na inversão.

— Jim
