# AI Handoff — Pokémon Emerald: Generations

Updated: 2026-12-08. Read this file before editing the project.

## Repository
https://github.com/Edufp31/Pokemon-Emerald-Generations

The repository is private. Only work with it if the user has authorized access. Never ask the user to share passwords, personal access tokens, or secrets.

## Approved game requirements
- Pokémon Emerald / Hoenn expanded / GBA.
- Official Pokémon from Generations I–III only: 386 species.
- All 386 must eventually be obtainable within one save.
- No capture/evolution requiring link trade, external event, or another game.
- Nine starters: Bulbasaur, Charmander, Squirtle, Chikorita, Cyndaquil, Totodile, Treecko, Torchic, Mudkip.
- One fixed NORMAL difficulty. No difficulty picker.
- Bosses should be strategically stronger through improved AI, movesets and limited healing items; do not inflate levels arbitrarily.
- General game text in Brazilian Portuguese; move names displayed in English. Do not change move stats/effects.
- Keep coherent GBA / Generation III visual style.
- Party slot 1 Pokémon follows the player; visible overworld wild Pokémon remain enabled.
- Custom title screen identity: EDUFP.

## ROM reference fingerprints — never commit commercial ROMs
Clean USA/Europe BPEE retail ROM expected by build: SHA-1 `f3ae088181bf583e55daf962a92bb46f4f1d07b7`, CRC32 `1f1c08fb`.
Brazilian Zambrakas PT-BR reference: SHA-1 `18a2b0acdba046c71b8677bb58c9ee7d36f7a91f`, CRC32 `BD826A51`, SHA-256 `801dbb13523385676d129c837165806f12dcac04080a2272b994613831d385d9`.
The BR ROM is a translation reference only. Never patch the clean build with an IPS against the BR ROM.

## Last verified gameplay build
GitHub Actions run #25:
https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47971640783

Artifact `pokemon-emerald-generations-v0.1-test-build`, ID `16128378440`.
Patch: `Pokemon_Emerald_Generations_0.1_test.bps`.
BPS SHA-256: `f756f6c8ac4ac9e5e09dd4dd34153252b88c907333128d6644e885286a4dac4e`.
Patched ROM output SHA-256: `18db42d399c5dcbf558bc7d008b37ecfb27901cc699ab0af2d83647af228d395`.
This is a GAMEPLAY PROTOTYPE. It was compiled and the BPS checksum relationship was verified; a complete manual visual playtest by the user in mGBA is still pending.

## Gameplay changes in v0.1
Script: `scripts/apply_generations.py`.
- Nine starters in three pages (Kanto / Johto / Hoenn).
- Fixed Normal mode; initial difficulty picker removed.
- Improved AI flags for major trainers (build log reported 65 entries).
- Healing-item stocks for 17 boss groups.
- Follower and visible wild encounters come from Modern Emerald; the user previously confirmed these mechanics visually in an earlier test build.
- User still needs to test the 9-starter navigation and boss items in the current v0.1 BPS.

Not yet proven: all 386 species have an obtainable method; all trade evolutions are converted; each boss moveset has been individually balanced.

## Title screen request and asset status
User wants a Hoenn-inspired background, letters falling one-by-one from top to bottom, then a blinking PRESS START prompt, with EDUFP branding. Also requested a Full HD image.

Assets exist locally in the handoff ZIP and the GBA asset pack is committed in the repository:
- Full HD artwork: `Edufp_Emerald_Generations_Title_FullHD_1920x1080.png` (1920x1080).
- GBA background: `Edufp_Emerald_Generations_GBA_Background_240x160.png`.
- 16-colour preview: `Edufp_Emerald_Generations_GBA_16color_preview.png`.
- GBA asset pack in repo: `assets/edu_fp_title/Edufp_Title_GBA_Assets_16color.zip` (commit `c3a6e92c99e235c42c377015c4b3cdddf255a3cd`).

Important: the GBA renders at 240x160. The 1920x1080 PNG is for Full HD preview/external use; the ROM must use the reduced 240x160/tiled palette assets. mGBA can upscale the native output to the monitor resolution.

### Title integration status — not built
- Draft script: `scripts/apply_edu_title.py` (commit `95b841e5be793da7884c2439a9d34135155b737b`).
- It expects the GBA pack at `assets/edu_fp_title/Edufp_Title_GBA_Assets_16color.zip`.
- It attempts to draw the custom background, animate individual letters falling, and then show the blinking PRESS START banner.
- **The current workflow does not call this script.**
- **The title script has not been compiled or tested.**
- **The v0.1 patch does not contain the new title artwork or animation.**
- The next AI must inspect the script against the exact upstream APIs, sprite allocation/tile tags, GBA VRAM, tilemap, palette, and agbcc limits before integrating it into CI. Do not claim it works until CI and mGBA testing pass.

## Localization
- Translation reference is the exact Zambrakas PT-BR Emerald ROM identified above.
- `docs/LOCALIZATION.md` describes the porting strategy.
- Full PT-BR localization has not been ported.
- Keep move names English while localizing all other game text to Brazilian Portuguese.
- Do not blindly apply the translation IPS to Modern Emerald; port string data deliberately.

## Key files
- `.github/workflows/build-reference.yml`: currently applies `scripts/apply_generations.py`, compiles, rebuilds/verifies vanilla base, generates BPS. Does not call title script.
- `scripts/apply_generations.py`: gameplay prototype.
- `scripts/apply_edu_title.py`: unverified title integration draft.
- `assets/edu_fp_title/Edufp_Title_GBA_Assets_16color.zip`: GBA-ready graphics pack (not yet integrated into successful build).
- `docs/FEATURES.md`, `docs/ROADMAP.md`, `docs/LOCALIZATION.md`, `docs/ROM_REFERENCE.md`.

## Next recommended work
1. Read and audit `scripts/apply_edu_title.py` before running it.
2. Verify GBA sprite/graphics APIs and VRAM use against pinned upstream commit `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`.
3. Fix title animation and ensure the existing intro/title-to-main-menu callbacks still work.
4. Only then wire `apply_edu_title.py` into `.github/workflows/build-reference.yml` after `apply_generations.py` and before compilation.
5. Run Actions; fix errors; only produce a new versioned BPS after successful compilation.
6. Verify BPS source/result/patch checksums.
7. Have the user test in mGBA with a fresh save.
8. Port PT-BR while preserving English move names.
9. Audit all 386 capture methods and special evolutions.
10. Review boss movesets and improve regular sprites consistently.

## Distribution and safety
- Never upload or redistribute commercial ROM files.
- Distribute BPS/UPS patch files, not a full retail ROM.
- Do not overwrite v0.1; version subsequent builds separately.
- Commit changes in small, reviewable steps and distinguish implemented, compiled, checksum-verified and manually tested states.
