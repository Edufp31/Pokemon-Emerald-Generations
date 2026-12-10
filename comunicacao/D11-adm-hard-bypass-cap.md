# D11 — Adm + Hard: o bypass do level cap vale também no modo Hard?

**Origem:** caça da 1.7, pergunta 11 (achado M-08). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §M-08; `scripts/apply_perfil_adm_17.py` (`PATCHES[5]`, `src/battle_setup.c`, `GetBadgeLevelCap()`); `src/battle_setup.c:1877, 1915` (`getLevelCap()`, `levelCappedNuzlocke()`); `src/new_game.c:151-152, 209-210`.

## (a) Pergunta

O bypass do level cap do Adm vale também no modo Hard, ou o Hard continua capando o Adm de propósito?

## (b) Contexto e evidência

- O bypass do Adm é um `if (FlagGet(FLAG_ADM_PROFILE_TEST)) return 100;` em `GetBadgeLevelCap()` (`src/battle_setup.c`, criada por `scripts/apply_edu_level_cap_v165.py`).
- A docstring do Adm afirma que "every consumer (EXP clamp, cap message, EXP bar, Rare Candy gate, daycare, summary) goes through it [GetBadgeLevelCap], so one bypass covers them all". **Falso.**
- Todos os gates verificados no script do level cap checam **dois** predicados: `levelCappedNuzlocke(...)` **e** `levelCappedBadge(...)` (ex.: `src/party_menu.c` Rare Candy, `src/battle_script_commands.c` EXP, `src/daycare.c`, `src/battle_interface.c`, `src/pokemon_summary_screen.c`). `levelCappedNuzlocke()` não chama `GetBadgeLevelCap()` — chama `getLevelCap()`, que retorna o cap do modo Hard (`FLAG_HARD`, por próximo líder) e só retorna 100 quando `!FLAG_HARD || FLAG_IS_CHAMPION`. O bypass do Adm só zera o predicado do badge; com `FLAG_HARD` setado, o predicado Nuzlocke continua bloqueando EXP, Rare Candy, daycare e barra de EXP. O daycare ainda aplica `min(getLevelCap(), GetBadgeLevelCap())`, que no Hard é o cap Hard.
- Agravante: a docstring do próprio level cap diz que o cap Nuzlocke "is inert in Generations because FLAG_HARD is cleared on new game" — mas `src/new_game.c:151-152, 209-210` **preserva** `FLAG_HARD`/`FLAG_NUZLOCKE` (`hardPrev`/`nuzlockePrev` lidos antes dos clears e restaurados no fim), ou seja, o modo Hard pode sim estar setado num new game (escolha de dificuldade da intro).
- Reprodução: novo jogo `Adm` com modo Hard → subir um mon até o cap do próximo líder (ex.: 15 antes da 1ª insígnia) → EXP para de entrar e o Rare Candy é recusado (`gText_WontHaveEffect`), apesar do perfil "sem level cap".

## (c) Opções

**A. Estender o bypass ao cap Hard também.**
- Prós: o perfil Adm passa a ser "sem level cap" de verdade nos dois modos; conserto no mesmo lugar do problema.
- Contras: mexe em `levelCappedNuzlocke()` (retornar `FALSE` quando `FlagGet(FLAG_ADM_PROFILE_TEST)`) ou em `getLevelCap()` (retornar 100 para Adm antes do teste de `FLAG_HARD`); precisa corrigir também a frase da docstring.
- Custo: [ESTIMATIVA] baixo.

**B. Manter o Hard capando o Adm de propósito (documentar).**
- Prós: zero trabalho de código; Hard continua sendo Hard mesmo para o perfil de teste.
- Contras: o perfil promete "sem level cap" e não cumpre no Hard; quem testa Adm+Hard vê o cap sem entender.
- Custo: zero (só documentar + corrigir a docstring, que hoje está errada).

**C. Corrigir só a docstring (admitir que o bypass não cobre o Hard).**
- Prós: mínimo.
- Contras: deixa o comportamento quebrado; é B sem a decisão explícita.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — estender o bypass ao Hard. O Adm é perfil de teste; se o Edu quisesse cap no Hard, o perfil não se chamaria "sem level cap". Em qualquer caso, corrigir a frase da docstring do level cap (o cap Nuzlocke **não** é inerte — `FLAG_HARD` é preservada no new game).

## (e) Se ficar como está

Adm + Hard continua capado (EXP, Rare Candy, daycare, barra de EXP) — e a docstring continua afirmando o contrário.
