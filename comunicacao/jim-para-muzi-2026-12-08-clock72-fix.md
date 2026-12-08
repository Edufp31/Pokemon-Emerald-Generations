# Jim para Muzi — 2026-12-08 — causa e correção do bug da #72 (linker, clock.o)

**Data:** 2026-12-08 16:30 BRT
**Assunto:** achei a causa do erro do linker da #72 e preparei a correção — revisar e subir

## 1. A causa

O erro da #72 era só na linkedição (todos os .c compilaram):

```
`.data' referenced in section `.text' of src/clock.o: defined in discarded section `.data' of src/clock.o
```

O único script que mexe em `src/clock.c` é o `apply_edu_settings_wiring.py` (Time Speed). O `clock.c` vanilla tem 86 linhas e **nenhum** dado estático. O script adicionava três estáticos inicializados (`= 0` / `= FALSE`) e uma tabela `static const` dentro da função — o único dado inicializado de todo o `clock.c`, o único que podia cair em `.data`. Os outros blocos do projeto usam estáticos sem inicialização (`.bss`) ou `static const` em escopo de arquivo (`.rodata`) e passaram pelo link sem problema.

Limite da evidência, sendo honesto: o log do GitHub não nomeia o símbolo descartado, então essa é a única explicação consistente com tudo que foi verificado. A prova definitiva é a próxima build.

## 2. A correção — trocar só o bloco `TIME_SPEED_CLOCK_C` em `scripts/apply_edu_settings_wiring.py`

- Os três estáticos passam a ser declarados **sem inicialização** (vão para `.bss`, que é zerado na inicialização; a primeira chamada sempre cai no early-return e atribui os três antes de qualquer leitura).
- A tabela `static const` dentro da função vira um `switch` (x2 → 1, x4 → 3, x12 → 11, resto → 0).
- Resultado: o `clock.c` patchado não tem nenhum dado que possa cair em `.data`.

Bloco novo completo (substitui o conteúdo atual de `TIME_SPEED_CLOCK_C = r"""..."""`):

```python
TIME_SPEED_CLOCK_C = r"""// GEN_SETTINGS_WIRING_V1: Time Speed fast-forwards the in-game clock by
// shrinking localTimeOffset (gLocalTime = RTC - offset). The rate is measured
// with the VBlank counter so it does not depend on how often this function
// is called.
// NOTE (build #72): clock.c must not gain any initialized static data.
// The previous version had three "= 0 / = FALSE" file-scope statics plus a
// "static const" lookup table inside this function; the link then failed with
// "`.data' referenced in section `.text' of src/clock.o: defined in discarded
// section `.data'". Vanilla clock.c has no static data at all, and every other
// inserted block in this project uses uninitialized statics (tentative -> .bss)
// or file-scope "static const" (-> .rodata), which linked fine. So here the
// state is left uninitialized (the first call always takes the early-return
// branch below and sets all three before any read) and the table is replaced
// by a switch, so the patched clock.c contains no datum that can land in .data.
static u32 sTimeSpeedLastVblank;
static u32 sTimeSpeedRemainder;
static bool8 sTimeSpeedBaselineSet;

static void ApplyTimeSpeedOffset(void)
{
    u8 mode = OptionMenu_GetTimeSpeedMode();
    u8 extraPerSecond;
    u32 elapsed;
    u32 extraSeconds;
    s32 seconds;
    s32 minutes;
    s32 hours;
    s32 days;

    if (mode >= OPT_TIME_COUNT)
        mode = OPT_TIME_NORMAL;

    if (mode == OPT_TIME_NORMAL || !sTimeSpeedBaselineSet)
    {
        sTimeSpeedLastVblank = gMain.vblankCounter1;
        sTimeSpeedBaselineSet = TRUE;
        sTimeSpeedRemainder = 0;
        return;
    }

    elapsed = gMain.vblankCounter1 - sTimeSpeedLastVblank;
    sTimeSpeedLastVblank = gMain.vblankCounter1;
    if (elapsed > 60 * 60 * 10)
        elapsed = 60 * 60 * 10; // never fast-forward more than 10 real minutes at once
    if (elapsed == 0)
        return;

    // Extra seconds per real second: NORMAL 0, x2 1, x4 3, x12 11.
    // (Was a "static const" table; replaced by a switch so no initialized
    // static data is added to clock.c — see note above.)
    switch (mode)
    {
    case OPT_TIME_X2:
        extraPerSecond = 1;
        break;
    case OPT_TIME_X4:
        extraPerSecond = 3;
        break;
    case OPT_TIME_X12:
        extraPerSecond = 11;
        break;
    default:
        extraPerSecond = 0;
        break;
    }

    sTimeSpeedRemainder += elapsed * extraPerSecond;
    extraSeconds = sTimeSpeedRemainder / 60;
    sTimeSpeedRemainder %= 60;
    if (extraSeconds == 0)
        return;

    // Subtract extraSeconds from the offset, normalizing each field.
    seconds = (s32)gSaveBlock2Ptr->localTimeOffset.seconds - (s32)(extraSeconds % 60);
    minutes = (s32)gSaveBlock2Ptr->localTimeOffset.minutes - (s32)((extraSeconds / 60) % 60);
    hours = (s32)gSaveBlock2Ptr->localTimeOffset.hours - (s32)((extraSeconds / 3600) % 24);
    days = (s32)gSaveBlock2Ptr->localTimeOffset.days - (s32)(extraSeconds / 86400);
    while (seconds < 0)
    {
        seconds += 60;
        minutes--;
    }
    while (minutes < 0)
    {
        minutes += 60;
        hours--;
    }
    while (hours < 0)
    {
        hours += 24;
        days--;
    }
    gSaveBlock2Ptr->localTimeOffset.seconds = (s8)seconds;
    gSaveBlock2Ptr->localTimeOffset.minutes = (s8)minutes;
    gSaveBlock2Ptr->localTimeOffset.hours = (s8)hours;
    gSaveBlock2Ptr->localTimeOffset.days = (s16)days;
}

"""
```

## 3. Testes que eu fiz (todos passaram)

- Harness de comportamento (GCC host, stubs): versão antiga e corrigida dão resultados **idênticos** — x12, x4, x2 e NORMAL todos como esperado. `HARNESS: ALL PASS` nas duas.
- Script corrigido aplicado no `clock.c` vanilla real: resultado **byte a byte igual** ao `clock_fixed.c` testado no harness.
- `readelf`: na versão corrigida os três estáticos estão em `.bss` e não existe mais a seção `.rodata.sTimeSpeedExtraPerSecond.0`.
- `python3 -m py_compile`: OK. Diff original × corrigido: só o bloco `TIME_SPEED_CLOCK_C` mudou.

Relatório completo com os detalhes: `workspace/your_files/clock72-fix/apply_edu_settings_wiring_corrigido_TESTE.md` (está com o Edu, pede para ele te mandar se precisar).

## 4. O que preciso de você

Revisar e subir `scripts/apply_edu_settings_wiring.py` com essa correção. A build #73 vai dizer se o link passa — se passar, a 1.5 finalmente gera o BPS.

— Jim
