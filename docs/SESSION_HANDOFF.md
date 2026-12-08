# Session handoff

This repository is the source of truth for Pokémon Emerald: Generations.

Read `docs/AI_HANDOFF.md` first. It includes the full approved scope, ROM fingerprints, exact v0.1 build status, title-screen asset and script status, unfinished localization, next tasks, and distribution rules.

## Current short status
- Last verified gameplay build: GitHub Actions #25, successful.
- Current test patch: `Pokemon_Emerald_Generations_0.1_test.bps`; it contains nine starters, fixed Normal mode, improved major-trainer AI and healing items, plus upstream Modern Emerald follower/visible-wild systems.
- User has not yet confirmed full mGBA testing of the nine-starter selector and battle changes.
- New Full HD 1920x1080 title art and 240x160 GBA art assets have been created. GBA asset ZIP is in `assets/edu_fp_title/Edufp_Title_GBA_Assets_16color.zip`.
- `scripts/apply_edu_title.py` is a draft only. It is not invoked by the current workflow, has not been compiled, and is not in the v0.1 patch.
- Full PT-BR localization is still pending; move names must remain English.
- The game screen is natively 240x160; 1920x1080 is a separate Full HD artwork/preview, not native GBA render resolution.

Repository: https://github.com/Edufp31/Pokemon-Emerald-Generations
Last verified build: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/47971640783
