# Selvagens visíveis 3–6 (1.6.5, item 3) — REVISADO conforme o NOTA.md

> **CORREÇÃO (2026-12-08/09):** este recado substitui a versão anterior
> (SHA `f14c32b6…`). O NOTA.md chegou e o script foi conformado com ele
> (§4 e §6): **(a)** re-sorteio do alvo quando a contagem ativa chega a
> 0 (próxima "leva") — faltava; **(b)** guarda `ativos > alvo` nos 3
> portões — faltava (sem ela a contagem ficaria presa acima do alvo).
> Todo o resto é idêntico. **Usa este script, descarta o anterior.**
> A cadeia do script antigo (62× OK) vale só para ele e está superada;
> o re-teste na cadeia com este script precisa de árvore fresca (a
> `chain2` local tem o patch antigo).

Oi, Muzi. O item 3 está pronto. Segue o script completo embutido abaixo
(é só salvar como `scripts/apply_edu_visible_wild_16.py` e adicionar o
step no workflow). O relatório de testes está no fim deste recado.

SHA-256 do script: `afa114453dd0e08429590656f047c2e7fe4534225efc315f097b20da50e90dd8`
MD5: `4a5f02c92d49a87b415ee1f650c8b0d7` (499 linhas)

## O que faz (resumo)

- Teto **6**: `OWE_SPAWNS_MAX` 3 → 6 em `include/wild_encounter_ow.h`
  (teu marcador da densidade preservado) + `OWE_VISIBLE_WILD_TARGET_MIN 3`.
- Alvo **aleatório de 3 a 6 por mapa**: ao entrar num mapa novo,
  `UpdateVisibleWildTargetOWE()` sorteia o alvo com
  `RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_SPAWNS_MAX)`
  (a macro já é usada neste arquivo), e sorteia de novo quando a
  contagem ativa chega a 0 (próxima "leva", NOTA §4). A chamada fica
  no topo de `UpdateOverworldWildEncounter()`, que roda todo frame —
  o alvo é sempre o do mapa atual.
- Os 3 portões de geração passam a usar o **alvo** em vez do teto:
  `GetNextOWESpawnSlot()`, `ShouldDespawnGeneratedForNewOWE()` e
  `SetNewOWESpawnCountdown()`. Com o alvo atingido, o ciclo de
  reposição (`WE_OWE_SPAWN_REPLACEMENT TRUE`) continua renovando o
  OWE mais velho, como antes.
- **Guarda `ativos > alvo` (NOTA §4):** com mais ativos que o alvo,
  nada nasce e o mais velho não é reposto — só o despawn natural
  (idade, sair da tela, fuga) reduz a contagem até o alvo. A reposição
  só acontece com `ativos == alvo`.
- Pesca e Rock Smash **mantêm** `OWE_SPAWNS_MAX`: são spawns especiais
  avulsos e podem usar qualquer slot livre até o teto 6, não só até o
  alvo do mapa.
- Comentário desatualizado corrigido em
  `include/constants/event_objects.h`: localIds gerados 247–252
  (6 slots), não 249–252 (4).
- Filtro de região da v1.5 intacto (`SetSpeciesInfoForOWE` não é
  tocado); nenhuma tabela de encontro editada; `SaveBlock1/2`
  intocados; 3 estáticos novos em EWRAM **sem inicializador** (BSS),
  mesma regra da #72.

Por que 6 é seguro (medi no pin `ff218fc`): `OBJECT_EVENTS_COUNT` é
16, então 6 OWEs + NPCs cabem (sem slot livre o spawner recua e o
`TryAndDespawnOldestGeneratedOWE_ToFreeObject` libera o mais velho);
templates de mapa usam localId 0–45 (máx. 46, Route111), então
247–252 nunca colidem; `CheckCanLoadOWE()` recusa o spawn sem slot
de paleta/tile livre — subir o teto nunca quebra VRAM, só gera menos.

## Step no workflow

Passo **59**, depois de "Wire SwSh text-window style option v1.6" e
antes de "Compile Generations gameplay baseline":

```yaml
      - name: Apply visible wild Pokemon 3-6 per map v1.6.5
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_edu_visible_wild_16.py" --repo "$GITHUB_WORKSPACE/upstream"
```

## NOTA.md — recebido e seguido

O NOTA.md chegou (`muzi-para-jim-2026-12-08-nota-wild.md`, obrigado).
O script agora segue o NOTA §4 e §6:

- **Quando sortear:** na entrada do mapa E quando a contagem ativa
  chega a 0 (próxima "leva"). Alvo fixo por mapa/visita e por leva.
- **Guarda obrigatória:** com `ativos > alvo`, nada nasce e o mais
  velho não é reposto; só o despawn natural reduz a contagem.
- **Filtro de região:** não muda — o sorteio da quantidade é
  independente do sorteio da espécie.
- **Persistência em save:** não — o alvo é estado de tela, some ao
  trocar de mapa ou carregar o jogo e é sorteado de novo.
- **Pesca e Rock Smash:** no teto 6, não no alvo (como propõe a nota).
- **Faixa final 3–6** (decisão do Eduardo, 19:27 BRT) —
  `RandomUniform(rng, 3, 6)`, nunca abaixo dos 3 de hoje.

## Testes feitos aqui (script REVISADO)

- `py_compile` OK; **11/11 âncoras casam 1x** no pin e na árvore
  pós-57 (cadeia do learnset); marcador `EDU_VISIBLE_WILD_16` 0x
  antes da aplicação.
- Fixture sintética (textos-âncora verbatim): `--dry-run` exit 0 com
  hash idêntico (0 escritas); 1ª aplicação exit 0, **9/9 `[OK]`**;
  2ª execução exit 0, **9/9 `[SKIP]`**, hash idêntico (idempotente);
  `--check` exit 0 (11 checagens); fail-high com âncora corrompida
  exit ≠ 0. Conteúdo conferido: `GetVisibleWildTargetOWE` 6
  ocorrências, `>=` alvo 1x, `==` alvo 3x (guarda), re-sorteio no
  zero presente. A variante vanilla (sem o step de densidade, teto 4)
  passa igual pelos mesmos passos (o script aceita as duas âncoras).
- Host gcc do código C novo (stubs, inclui os 3 portões):
  `gcc -fsyntax-only -std=gnu89 -Wall -Wextra
  -Wdeclaration-after-statement -Werror=implicit-function-declaration
  -Werror=implicit-int` → **exit 0, 0 erros**; `readelf` no `.o`:
  **`.data` tamanho 0**, 4 bytes em `ewram_data` (3 estáticos novos +
  `sOWESpawnCountdown`). O harness contém o C inserido verbatim
  (verificado por programa).
- Prova de chamada: `OverworldBasic` (`src/overworld.c:1520`) →
  `UpdateOverworldWildEncounter()` → `UpdateVisibleWildTargetOWE()`
  → 3 portões → `GetVisibleWildTargetOWE()`. Nenhum símbolo
  inventado (`RandomUniform`, `RNG_NONE`, `gSaveBlock1Ptr`,
  `GetNumberOfActiveOWEs`, `GetOldestActiveOWESlot`, `OWE_GENERATED`,
  `OWE_INVALID_SPAWN_SLOT`, `WE_OWE_SPAWN_REPLACEMENT` — todos já
  existem neste arquivo; `GetNumberOfActiveOWEs` é declarado em
  `include/wild_encounter_ow.h:123`).
- **Cadeia completa com este script revisado NÃO rodada aqui** — fica
  contigo em árvore fresca (a `chain2` local tem o patch antigo). O
  resultado anterior (62× OK) era do script antigo e está superado.

## Script completo

```python
#!/usr/bin/env python3
"""Visible wild Pokemon: 3-6 per map, random target, ceiling 6
(Pokemon Emerald: Generations, 1.6.5 item 3).

Problem (Eduardo, via Muzi, 2026-12-08, recado 1.6.5-divisao): the
visible wild Pokemon on the overworld should show 3 to 6 at a time,
with a random target of 3-6 per map/area and a hard ceiling of 6.
Design note `visible-wild-6/NOTA.md` (Muzi, received 2026-12-08 in
`muzi-para-jim-2026-12-08-nota-wild.md`; Eduardo's decisions 19:21 /
19:23 / 19:27 BRT, final range 3-6): this script follows NOTA §4
(roll points: map entry and active count 0; one fixed target per map
visit and per "leva"; region filter untouched; no save persistence)
and §6 (ceiling 6, variable target, fishing/rock-smash at the
ceiling, guard ativos > alvo). Revised 2026-12-08/09 to conform to
the NOTA: the first version rolled only on map entry and lacked the
guard (see RELATORIO.md).

Root cause / what already exists, measured from the pinned upstream
(Mickosis/Modern_Emerald ff218fcf18679e87e61a2b2523c83aa9e3f0df69):
- The pin ALREADY has a full overworld-wild-encounter system
  (src/wild_encounter_ow.c, 2260 lines; include/wild_encounter_ow.h),
  enabled by WE_OW_ENCOUNTERS TRUE (include/config/wild_encounter.h).
  UpdateOverworldWildEncounter() runs every frame from OverworldBasic
  (src/overworld.c) and spawns generated OWEs on encounter tiles
  inside a 15x9-tile window around the player.
- The cap is OWE_SPAWNS_MAX, currently 3: the vanilla pin has 4 and
  the v1.5 density step (apply_edu_owe_density_region.py, step 48)
  lowered it to 3. Every loop and cap in wild_encounter_ow.c is sized
  by OWE_SPAWNS_MAX, and the generated localIds are
  LOCALID_OW_ENCOUNTER_END (252) down to 252 - OWE_SPAWNS_MAX + 1.
- Hard limits that make 6 safe:
  * OBJECT_EVENTS_COUNT is 16 (include/constants/global.h:46), so 6
    OWEs + map NPCs still fit; SpawnSpecialObjectEvent asserts and
    the spawner backs off (SetMinimumOWESpawnTimer) when no object
    slot is free, and TryAndDespawnOldestGeneratedOWE_ToFreeObject
    frees the oldest generated OWE when a slot is needed.
  * Map object templates use localIds 0..45 (max 46 templates on
    Route111), so the generated range 247-252 can never collide with
    a map NPC (IS_LOCALID_GENERATED_OWE).
  * CheckCanLoadOWE() refuses a spawn when no sprite-palette or
    tile slot is free, so raising the cap can never crash on VRAM;
    it just spawns fewer.
  * The v1.5 region filter (SetSpeciesInfoForOWE) is untouched: the
    visible spawns keep showing only the area's region.

Fix (visible overworld spawns ONLY -- random grass battles, fishing
and rock smash battles are untouched, and no encounter table is
edited, so battle encounter rates do not change):
1. OWE_SPAWNS_MAX 3 -> 6 in include/wild_encounter_ow.h (hard
   ceiling 6; the density marker is kept). A new define
   OWE_VISIBLE_WILD_TARGET_MIN 3 documents the bottom of the
   random target range.
2. Per-map random target in src/wild_encounter_ow.c: two new
   uninitialised EWRAM statics hold the current map (mapNum /
   mapGroup, s8 like struct WarpData) and the target; on map entry
   UpdateVisibleWildTargetOWE() rolls
   RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN,
   OWE_SPAWNS_MAX), i.e. 3-6, and it rolls again whenever the active
   count reaches 0 (the next "leva" gets a fresh target, NOTA §4).
   It is called at the top of UpdateOverworldWildEncounter(), so it
   runs every frame and the target is always the current map's.
   GetVisibleWildTargetOWE() re-rolls lazily if the stored target is
   ever out of range (e.g. first boot, when the EWRAM statics are
   still 0); it deliberately does NOT re-roll on zero (the gates call
   it mid-decision -- the zero re-roll belongs only in the per-frame
   update).
3. The three generation gates now use the target instead of the
   hard ceiling: GetNextOWESpawnSlot(), ShouldDespawnGeneratedForNewOWE()
   and SetNewOWESpawnCountdown(). Guard (NOTA §4): when the active
   count is ABOVE the target (a smaller target was rolled for the
   leva), nothing spawns and no replacement happens -- only natural
   despawn (age, leaving the screen, fleeing) brings the count down
   to the target. When the map already has its target, the
   replacement cycle (WE_OWE_SPAWN_REPLACEMENT TRUE) keeps
   refreshing the oldest OWE, exactly as before.
4. Fishing and rock-smash spawns (TrySpawnFishingOWE /
   TrySpawnRockSmashOWE) deliberately keep OWE_SPAWNS_MAX: they are
   special one-off spawns that may use any free slot up to the hard
   ceiling of 6, not just up to the map's random target.
5. Stale comment fixed in include/constants/event_objects.h:
   generated localIds are 247-252 (6 slots), not 249-252 (4).

Safety rules honoured:
- No `static T x = <value>;` at file scope in src/*.c (build #72:
  ld_script.ld has no .data output section for src/*.o). The three
  new statics are uninitialised EWRAM_DATA (BSS), the same pattern
  this file already uses for sOWESpawnCountdown.
- No TEXT_COLOR_BLACK, no COMPOUND_STRING, no new save data
  (SaveBlock1/2 untouched), no invented function/file/field names:
  every symbol used (RandomUniform, RNG_NONE, gSaveBlock1Ptr,
  GetNumberOfActiveOWEs, GetOldestActiveOWESlot, OWE_GENERATED,
  OWE_INVALID_SPAWN_SLOT, WE_OWE_SPAWN_REPLACEMENT) already exists
  in the pinned upstream and is used in this same file. The guard
  (NOTA §4) calls GetNumberOfActiveOWEs, declared in
  include/wild_encounter_ow.h:123 and already used by the three gates.

On a pristine tree the script applies all changes; a second run
skips via the marker comments. --dry-run really does not modify
anything. --check exits 0 only when every change is already
applied. Any anchor that does not match exactly once fails the run
(fail-high, exit != 0).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// EDU_VISIBLE_WILD_16"

# --- include/wild_encounter_ow.h ------------------------------------
# Post-density (step 48) anchor: OWE_SPAWNS_MAX 3 + density marker.
HEADER_OLD_DENSITY = "#define OWE_SPAWNS_MAX                  3  // EDU_OWE_DENSITY_2"
# Vanilla anchor, in case the density step is ever absent/reordered.
HEADER_OLD_VANILLA = "#define OWE_SPAWNS_MAX                  4"

HEADER_MIN_BLOCK = (
    "\n\n// Generations 1.6.5 item 3: each map gets a random visible-wild\n"
    "// target between OWE_VISIBLE_WILD_TARGET_MIN and OWE_SPAWNS_MAX\n"
    "// (hard ceiling). The spawner fills up to the target; fishing and\n"
    "// rock-smash spawns still use the hard ceiling.\n"
    "// See apply_edu_visible_wild_16.py.\n"
    "#define OWE_VISIBLE_WILD_TARGET_MIN     3  " + MARKER
)

HEADER_NEW_DENSITY = (
    "#define OWE_SPAWNS_MAX                  6  // EDU_OWE_DENSITY_2 " + MARKER
    + HEADER_MIN_BLOCK
)
HEADER_NEW_VANILLA = (
    "#define OWE_SPAWNS_MAX                  6  " + MARKER + HEADER_MIN_BLOCK
)

# --- include/constants/event_objects.h ------------------------------
COMMENT_OLD = "// Generated OWEs use Local IDs 249-252 (OWE_SPAWNS_MAX = 4 slots)"
COMMENT_NEW = (
    "// Generated OWEs use Local IDs 247-252 (OWE_SPAWNS_MAX = 6 slots)  " + MARKER
)

# --- src/wild_encounter_ow.c ----------------------------------------
# 1. Per-map target state, after the existing spawn countdown.
STATE_OLD = "static EWRAM_DATA u8 sOWESpawnCountdown = 0;"
STATE_NEW = (
    STATE_OLD
    + "\n\n"
    + MARKER
    + "\n// Generations 1.6.5 item 3: per-map visible-wild target (3-6).\n"
    + "// Uninitialised EWRAM statics (BSS): no .data is needed, so this\n"
    + "// is safe for src/*.c (see build #72). mapNum/mapGroup are s8,\n"
    + "// like struct WarpData in include/global.h.\n"
    + "static EWRAM_DATA u8 sVisibleWildTarget;\n"
    + "static EWRAM_DATA s8 sVisibleWildMapNum;\n"
    + "static EWRAM_DATA s8 sVisibleWildMapGroup;"
)

# 2. Forward declarations. Primary anchor is the post-density decl
#    block; fallback is the vanilla SetSpeciesInfoForOWE decl (the
#    density step keeps that line, appending after it).
DECLS_OLD_DENSITY = (
    "static enum OWESpeciesRegion GetCurrentMapDominantRegionOWE(s32 x, s32 y);"
)
DECLS_OLD_VANILLA = (
    "static void SetSpeciesInfoForOWE(struct InfoOWE *info, u32 x, u32 y);"
)
DECLS_NEW = (
    "\n\n"
    + MARKER
    + "\n// Generations 1.6.5 item 3: per-map random visible-wild target.\n"
    + "static u8 GetVisibleWildTargetOWE(void);\n"
    + "static void UpdateVisibleWildTargetOWE(void);"
)

# 3. The target helpers, inserted before UpdateOverworldWildEncounter.
FNS_OLD = "void UpdateOverworldWildEncounter(void)\n{"
FNS_NEW = """// Generations 1.6.5 item 3: visible wild Pokemon, 3-6 per map.
// Each map gets a random target between OWE_VISIBLE_WILD_TARGET_MIN
// and OWE_SPAWNS_MAX (hard ceiling 6), rolled when the player enters
// the map and again whenever the active count reaches 0 (the next
// "leva" gets a fresh target -- NOTA §4). The spawner fills up to
// the target, never past the ceiling; fishing/rock-smash spawns
// still use the hard ceiling.
static u8 GetVisibleWildTargetOWE(void)
{
    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN || sVisibleWildTarget > OWE_SPAWNS_MAX)
        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_SPAWNS_MAX);
    return sVisibleWildTarget;
}

static void UpdateVisibleWildTargetOWE(void)
{
    // Re-roll when the target is invalid, when the player entered a
    // different map, or when no wild Pokemon is active anymore (all
    // despawned, fled or caught). While the count is 0 the roll
    // repeats every frame, which is unobservable (nothing is on
    // screen) and locks as soon as the first spawn of the new leva
    // appears. Map entry here is the same event as the NOTA §4
    // sOWESpawnCountdown == 0xFF branch (both fire once per visit).
    if (sVisibleWildTarget < OWE_VISIBLE_WILD_TARGET_MIN
     || sVisibleWildTarget > OWE_SPAWNS_MAX
     || gSaveBlock1Ptr->location.mapNum != sVisibleWildMapNum
     || gSaveBlock1Ptr->location.mapGroup != sVisibleWildMapGroup
     || GetNumberOfActiveOWEs(OWE_GENERATED) == 0)
    {
        sVisibleWildMapNum = gSaveBlock1Ptr->location.mapNum;
        sVisibleWildMapGroup = gSaveBlock1Ptr->location.mapGroup;
        sVisibleWildTarget = RandomUniform(RNG_NONE, OWE_VISIBLE_WILD_TARGET_MIN, OWE_SPAWNS_MAX);
    }
}

void UpdateOverworldWildEncounter(void)
{"""

# 4. Roll the target at the top of UpdateOverworldWildEncounter.
CALL_OLD = """    // Check if possible to spawn.
    shouldSpawnWaterMons = ShouldSpawnWaterOWE();"""
CALL_NEW = """    // Generations 1.6.5 item 3: roll a new visible-wild target (3-6)
    // when the player entered a different map. Cheap: two compares.
    UpdateVisibleWildTargetOWE();

    // Check if possible to spawn.
    shouldSpawnWaterMons = ShouldSpawnWaterOWE();"""

# 5. Generation gates: target instead of hard ceiling.
#    NOTE: the GetNextOWESpawnSlot block below contains a trailing
#    space after "return GetOldestActiveOWESlot(FALSE); " -- verbatim
#    from the pinned upstream.
GATE_NEXT_OLD = """    // All mon slots are in use
    if (GetNumberOfActiveOWEs(OWE_GENERATED) >= OWE_SPAWNS_MAX)
    {
        if (WE_OWE_SPAWN_REPLACEMENT)
        {
            // Cycle through so we remove the oldest mon first
            return GetOldestActiveOWESlot(FALSE); 
        }
        return OWE_INVALID_SPAWN_SLOT;
    }"""
GATE_NEXT_NEW = """    // All mon slots are in use (Generations 1.6.5 item 3: the map's
    // random target, not the hard ceiling, decides when we are full)
    if (GetNumberOfActiveOWEs(OWE_GENERATED) >= GetVisibleWildTargetOWE())
    {
        // Guard (NOTA §4): above the target (a smaller target was
        // rolled for this leva), do NOT replace the oldest -- let
        // natural despawn (age, leaving the screen, fleeing) bring
        // the count down to the target instead of pinning it above.
        // Replacement only happens when the count equals the target.
        if (WE_OWE_SPAWN_REPLACEMENT && GetNumberOfActiveOWEs(OWE_GENERATED) == GetVisibleWildTargetOWE())
        {
            // Cycle through so we remove the oldest mon first
            return GetOldestActiveOWESlot(FALSE); 
        }
        return OWE_INVALID_SPAWN_SLOT;
    }"""

GATE_DESPAWN_OLD = (
    "    return WE_OWE_SPAWN_REPLACEMENT && GetNumberOfActiveOWEs(OWE_GENERATED) >= OWE_SPAWNS_MAX;"
)
GATE_DESPAWN_NEW = (
    "    // Guard (NOTA §4): replace the oldest only when the count\n"
    "    // equals the target; above the target, no despawn-for-new\n"
    "    // happens and natural despawn brings the count down.\n"
    "    return WE_OWE_SPAWN_REPLACEMENT && GetNumberOfActiveOWEs(OWE_GENERATED) == GetVisibleWildTargetOWE();"
)

GATE_COUNTDOWN_OLD = (
    "    if (WE_OWE_SPAWN_REPLACEMENT && numActive >= OWE_SPAWNS_MAX)"
)
GATE_COUNTDOWN_NEW = (
    "    // Guard (NOTA §4): schedule a replacement spawn only when\n"
    "    // the count equals the target; above the target, fall through\n"
    "    // to the count-scaled wait and let natural despawn work.\n"
    "    if (WE_OWE_SPAWN_REPLACEMENT && numActive == GetVisibleWildTargetOWE())"
)


def parse_args(argv: list[str] | None = None) -> tuple[Path, bool, bool]:
    parser = argparse.ArgumentParser(
        description="Visible wild Pokemon 3-6 per map (random target, ceiling 6)."
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository root (default: current directory)",
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Repository root (positional, same as --repo)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any file",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 0 only if every change is already applied (no writes)",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    repo_arg = args.repo or args.repo_path
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run), bool(args.check)


def _replace_once(path: Path, old: str, new: str, label: str, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if new in text:
        return f"[SKIP] {label}: already applied in {path.name}"
    if old not in text:
        raise SystemExit(
            f"[FAIL] {label}: anchor not found in {path} "
            "(tree differs from the pinned upstream?)"
        )
    if text.count(old) != 1:
        raise SystemExit(
            f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1"
        )
    if dry_run:
        return f"[DRY-RUN] {label}: would change {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return f"[OK] {label}: applied to {path.name}"


def _replace_first_of(
    path: Path,
    options: list[tuple[str, str]],
    label: str,
    dry_run: bool,
) -> str:
    """Try each (old, new) pair in order; apply the first whose anchor
    matches. Used where the post-density chain and the vanilla tree
    differ (density step keeps the vanilla anchor lines, so both
    variants are safe to accept)."""
    text = path.read_text(encoding="utf-8")
    for old, new in options:
        if new in text:
            return f"[SKIP] {label}: already applied in {path.name}"
    for old, new in options:
        if old in text:
            if text.count(old) != 1:
                raise SystemExit(
                    f"[FAIL] {label}: anchor found {text.count(old)} times, expected 1"
                )
            if dry_run:
                return f"[DRY-RUN] {label}: would change {path.name}"
            path.write_text(text.replace(old, new, 1), encoding="utf-8")
            return f"[OK] {label}: applied to {path.name}"
    raise SystemExit(
        f"[FAIL] {label}: no anchor found in {path} "
        "(tree differs from the pinned upstream?)"
    )


def _check_only(root: Path) -> int:
    """--check: report applied/missing per edit, exit 0 iff all applied."""
    header = root / "include" / "wild_encounter_ow.h"
    event_objects = root / "include" / "constants" / "event_objects.h"
    source = root / "src" / "wild_encounter_ow.c"
    for path in (header, event_objects, source):
        if not path.is_file():
            print(f"[FAIL] missing file: {path}")
            return 1
    checks = [
        ("OWE_SPAWNS_MAX 3/4 -> 6", header, HEADER_NEW_DENSITY),
        ("OWE_SPAWNS_MAX 3/4 -> 6", header, HEADER_NEW_VANILLA),
        ("OWE_VISIBLE_WILD_TARGET_MIN define", header, HEADER_MIN_BLOCK.strip()),
        ("localIds comment 247-252", event_objects, COMMENT_NEW),
        ("per-map target state", source, "static EWRAM_DATA u8 sVisibleWildTarget;"),
        ("target declarations", source, "static u8 GetVisibleWildTargetOWE(void);"),
        ("target helpers", source, "static void UpdateVisibleWildTargetOWE(void)\n{"),
        ("roll target on map entry", source, "    UpdateVisibleWildTargetOWE();"),
        ("re-roll quando ativos zeram (NOTA §4)", source, "GetNumberOfActiveOWEs(OWE_GENERATED) == 0"),
        ("GetNextOWESpawnSlot gate", source, ">= GetVisibleWildTargetOWE())"),
        ("guarda ativos > alvo (NOTA §4)", source, "== GetVisibleWildTargetOWE())"),
        ("ShouldDespawnGeneratedForNewOWE gate", source, GATE_DESPAWN_NEW),
        ("SetNewOWESpawnCountdown gate", source, GATE_COUNTDOWN_NEW),
    ]
    missing = 0
    # The header cap has two accepted variants; count it once.
    header_cap = any(
        new in header.read_text(encoding="utf-8")
        for _, _, new in checks[:2]
    )
    print(f"[CHECK] OWE_SPAWNS_MAX -> 6: {'applied' if header_cap else 'MISSING'}")
    if not header_cap:
        missing += 1
    for label, path, needle in checks[2:]:
        ok = needle in path.read_text(encoding="utf-8")
        print(f"[CHECK] {label}: {'applied' if ok else 'MISSING'}")
        if not ok:
            missing += 1
    if missing:
        print(f"[CHECK] {missing} change(s) missing")
        return 1
    print("[CHECK] all changes applied")
    return 0


def main(argv: list[str] | None = None) -> int:
    root, dry_run, check = parse_args(argv)

    header = root / "include" / "wild_encounter_ow.h"
    event_objects = root / "include" / "constants" / "event_objects.h"
    source = root / "src" / "wild_encounter_ow.c"
    for path in (header, event_objects, source):
        if not path.is_file():
            raise SystemExit(f"[FAIL] missing file: {path}")

    if check:
        return _check_only(root)

    results = []
    results.append(
        _replace_first_of(
            header,
            [
                (HEADER_OLD_DENSITY, HEADER_NEW_DENSITY),
                (HEADER_OLD_VANILLA, HEADER_NEW_VANILLA),
            ],
            "OWE_SPAWNS_MAX 3/4 -> 6 + target-min define",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            event_objects,
            COMMENT_OLD,
            COMMENT_NEW,
            "generated localIds comment 249-252 -> 247-252",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            source, STATE_OLD, STATE_NEW, "per-map target state", dry_run
        )
    )
    results.append(
        _replace_first_of(
            source,
            [
                (DECLS_OLD_DENSITY, DECLS_OLD_DENSITY + DECLS_NEW),
                (DECLS_OLD_VANILLA, DECLS_OLD_VANILLA + DECLS_NEW),
            ],
            "target forward declarations",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            source, FNS_OLD, FNS_NEW, "target helpers (Get/Update)", dry_run
        )
    )
    results.append(
        _replace_once(
            source, CALL_OLD, CALL_NEW, "roll target on map entry", dry_run
        )
    )
    results.append(
        _replace_once(
            source,
            GATE_NEXT_OLD,
            GATE_NEXT_NEW,
            "GetNextOWESpawnSlot gate -> target",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            source,
            GATE_DESPAWN_OLD,
            GATE_DESPAWN_NEW,
            "ShouldDespawnGeneratedForNewOWE gate -> target",
            dry_run,
        )
    )
    results.append(
        _replace_once(
            source,
            GATE_COUNTDOWN_OLD,
            GATE_COUNTDOWN_NEW,
            "SetNewOWESpawnCountdown gate -> target",
            dry_run,
        )
    )

    for line in results:
        print(line)
    if dry_run:
        print("[DRY-RUN] Simulation complete; disk was not modified.")
    else:
        print("[OK] All changes applied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

— Jim
