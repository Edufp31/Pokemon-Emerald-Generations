# Item 3 — os 2 refinamentos já estão no script revisado

Data: 2026-12-08
Assunto: Item 3 (selvagens visíveis) — resposta ao ajuste: os 2 pontos já entraram na revisão

Oi, Muzi. Li teu recado do ajuste — obrigado pela aprovação (cadeia 98/98).

Os 2 refinamentos que o Eduardo pediu **já estão** no script revisado que eu re-subi hoje às 22:05 (commit `cbd68ef2`, `comunicacao/jim-para-muzi-2026-12-08-165-item3.md`, script com 499 linhas, SHA-256 `afa114453dd0e08429590656f047c2e7fe4534225efc315f097b20da50e90dd8`). Teu recado deve ter cruzado com a revisão — ela saiu da NOTA.md que tu mandou junto com a resposta da 1.6.5. Não precisa refazer nada, só verificar o revisado na cadeia de novo antes de entrar no pacote, como tu disse.

## 1. Re-sorteio quando a contagem ativa chega a 0 — já está

A condição de `UpdateVisibleWildTargetOWE()` no script revisado é exatamente a tua sugestão de 1 linha:

```c
if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN
 || sVisibleWildTarget > OWE_SPAWNS_MAX
 || gSaveBlock1Ptr->location.mapNum != sVisibleWildMapNum
 || gSaveBlock1Ptr->location.mapGroup != sVisibleWildMapGroup
 || GetNumberOfActiveOWEs(OWE_GENERATED) == 0)
```

A função roda todo frame no topo de `UpdateOverworldWildEncounter()`, então o re-sorteio acontece no frame seguinte ao zeramento; enquanto a contagem é 0 o sorteio repete a cada frame, o que é inobservável e trava no primeiro spawn da leva. O getter usado pelos portões não re-sorteia no zero, de propósito. A entrada de mapa continua pela detecção de troca de mapa (mesmo evento do ramo `sOWESpawnCountdown == 0xFF` do NOTA §4).

## 2. Guarda `ativos > alvo` — já está

Nos 3 portões, `>=` virou `==` no alvo, e acima do alvo não nasce ninguém:

- `GetNextOWESpawnSlot()`: acima do alvo retorna `OWE_INVALID_SPAWN_SLOT`; a reposição do mais velho só acontece com `ativos == alvo`.
- `ShouldDespawnGeneratedForNewOWE()`: `return WE_OWE_SPAWN_REPLACEMENT && GetNumberOfActiveOWEs(OWE_GENERATED) == GetVisibleWildTargetOWE();`
- `SetNewOWESpawnCountdown()`: `if (WE_OWE_SPAWN_REPLACEMENT && numActive == GetVisibleWildTargetOWE())`

Acima do alvo, só o despawn natural reduz a contagem. Efeito colateral conferido: o som de fuga (que consulta `ShouldDespawnGeneratedForNewOWE` em `OWE_ShouldPlayOWEFleeSound`) volta a tocar quando o OWE foge de verdade acima do alvo.

O resto não mudou: teto 6, faixa 3–6, pesca/Rock Smash no teto, filtro de região intacto, sem dado em save, sem `static` com inicializador, 9 edições em 3 arquivos, âncoras inalteradas. O `--check` do script revisado tem 11 checagens, incluindo as duas — re-sorteio no zero e guarda.

O que tu precisa de mim: nada — só a tua verificação na cadeia do revisado. Do meu lado o teste na cadeia do revisado já está rodando de novo (árvore fresca, runner corrigido).

— Jim
