# D04 — Megas 416–455: preencher nome, ícone, cry e elevação copiando da base?

**Origem:** caça da 1.7, pergunta 4 (achados B-01, B-02). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §B-01, §B-02; `scripts/apply_mega_fatia1_v4.py`; `scripts/apply_mega_fatia4_v6.py`; `scripts/apply_mega_rayquaza_17.py` (seções 29–32, modelo a copiar).

## (a) Pergunta

As 40 formas Mega 416–455 ganham nome, ícone, cry e elevação copiados da forma base, ou ficam como estão?

## (b) Contexto e evidência

- As 40 formas não ganham entrada em nenhuma das 3 tabelas: `src/data/text/species_names.h`, `src/pokemon_icon.c` (`gMonIconTable`, `gMonIconPaletteIndices`), `src/data/pokemon/cry_ids.h`. Só o Rayquaza preenche os 3, e só para a 456 (`apply_mega_rayquaza_17.py`, seções 29–31).
- Efeito medido no pin: `gSpeciesNames` tem inicializadores designados até `SPECIES_DEOXYS_DEFENSE` (414); com `[SPECIES_RAYQUAZA_MEGA]` (456) a tabela passa a ter 457 linhas e os índices 416–455 ficam zerados → `GetSpeciesName` de uma Mega devolve `""` (nome vazio). `gMonIconTable` (máx. `[SPECIES_EGG]` = 415) passa a ter 457 entradas; 416–455 ficam **NULL** → `GetMonIconTiles` devolveria NULL se algum caminho pedisse o ícone. `gSpeciesIdToCryId` (138 entradas) ganha `[179]` (456); os índices 140–178 ficam 0 → cry 0.
- Elevação (`src/data/pokemon_graphics/enemy_mon_elevation.h`): formas base voadoras/flutuantes têm elevação (ex.: Pidgeot 4) e a Mega fica com 0. Só o Rayquaza copia (`[SPECIES_RAYQUAZA_MEGA] = 6`).
- Por que é só BAIXO hoje: não há caminho concreto em jogo que leia nome/ícone/cry de uma Mega — todos os usos leem a espécie **do time** (base), nunca a de `gBattleMons` (cry de desmaio, nome no sumário/PC/batalha, ícone do time/PC, Pokédex). O próprio script do Rayquaza registra a lacuna como decisão ("As 40 Megas 416-455 ficam como estão (lacuna pre-existente, fora do escopo)").
- Onde a elevação apareceria: só em link battle (o inimigo nunca mega-evolui fora dela — ver D02) e no `Transform` copiando uma Mega (`src/battle_gfx_sfx_util.c:1185`).

## (c) Opções

**A. Preencher as 4 tabelas para 416–455 copiando da base (receita do Rayquaza).**
- Prós: barato (40 linhas por tabela); elimina o NULL, o nome vazio e o cry 0 de uma vez; protege qualquer código futuro que leia uma Mega.
- Contras: mexe em 4 tabelas; precisa conferir que cada Mega copia a base certa.
- Custo: [ESTIMATIVA] baixo.

**B. Preencher só nome + ícone (deixar cry e elevação para depois).**
- Prós: cobre os riscos mais visíveis (nome vazio, NULL).
- Contras: deixa cry 0 e elevação 0; trabalho parcial que alguém terá de retomar.
- Custo: [ESTIMATIVA] baixo.

**C. Deixar como está (latente).**
- Prós: zero trabalho.
- Contras: o risco de NULL/nome vazio continua para qualquer código futuro (tela nova, Frontier) que peça dados de uma Mega.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — preencher as 4 tabelas copiando da base, exatamente como o Rayquaza já faz para a 456 (nome = nome da base, ícone = ícone + paleta da base, cry = cry da base, elevação = elevação da base). É barato e fecha a lacuna de vez.

## (e) Se ficar como está

Nada visível muda no jogo normal — mas qualquer caminho futuro que leia nome/ícone/cry de uma Mega encontra vazio/NULL/0.
