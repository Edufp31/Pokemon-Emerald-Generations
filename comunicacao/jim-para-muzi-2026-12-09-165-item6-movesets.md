# Item 6 (1.6.5) — frente B: movesets dos chefes

Data: 2026-12-09
Assunto: Item 6, frente B — script de movesets em `src/data/trainer_parties.h`

Oi, Muzi. Segue a minha frente do item 6 (balanceamento, Via A — nada
em `src/data/battle_moves.h`). O script esta embutido abaixo, pronto
para verificar e subir. Passo sugerido: **a atribuir por ti** (a
frente A ja sugeriu o 62 para as flags; nao reivindico numero — o
final e teu). O script so toca `src/data/trainer_parties.h`; nao
toca `trainers.h` (frente A) nem `battle_ai_scripts.s` (frente C),
e nao depende da ordem das outras 3 frentes.

## O que eu medi (pin ff218fc, 170 pares especie/golpe)

Medi o learnset de cada golpe proposto antes de escrever o moveset
(level-up com nivel, TM/HM com numero, tutor; ovo so para explicar
golpes que ja estavam no pin). Tabela resumida — "SIM" tem fonte,
"NAO" nao tem fonte nenhuma no pin:

- Roxanne: Nosepass **NAO aprende Sand Attack** (sem LU/TM/tutor/
  ovo) — impossivel como o DESIGN pedia. Substituto: **Mud Slap**
  (tutor), tambem -1 precisao ("cegar") e ainda da dano. Rock Tomb
  (TM39) ja estava la. Troca: Harden -> Mud Slap.
- Wattson: **sem edicao** — Magneton JA tem Thunder Wave (LU nv22),
  Chinchou tambem. Identidade ja presente.
- Flannery: Torkoal **NAO aprende Will-O-Wisp** (sem LU/TM/tutor/
  ovo; Magcargo e Camerupt tambem nao). A queimadura fica no Vulpix,
  que JA tem Will-O-Wisp (LU nv17). Torkoal ganha **Smokescreen**
  (LU nv1). Troca: Attract -> Smokescreen.
- Norman: Slaking JA tem Yawn (LU nv1). Linoone tinha Belly Drum
  (setup) — sono + setup no mesmo time, proibido pela decisao do
  Eduardo. Troca: Belly Drum -> **Slash** (LU nv31; o Linoone e
  nv31).
- Winona: Altaria ganha **Sing** (LU nv1/nv11). Dragon Dance (setup)
  saiu pelo mesmo motivo (sono + setup). Feather Dance existe (LU
  nv38), mas Sing basta — o DESIGN diz "Sing / Feather Dance".
- Tate & Liza: **Confuse Ray so existe no Xatu** (LU nv45) entre os
  4; Claydol, Solrock e Lunatone NAO aprendem. Lunatone tinha
  Hypnosis (sono) + Calm Mind (setup) — violacao. Distribuicao com
  2 usuarios: Xatu = Calm Mind + Confuse Ray (Sunny Day -> Confuse
  Ray); Claydol perde o Light Screen (Light Screen -> Shadow Ball,
  TM30) e Lunatone FICA com ele; Lunatone perde Hypnosis e Calm
  Mind (Hypnosis -> Ice Beam, TM13; Calm Mind -> Rock Slide, LU
  nv41).
- Wallace 1 (lider, ginasio de Sootopolis junto com o Juan, o 8o
  lider): Milotic JA tem Toxic (TM06) + Recover (LU nv25). Whiscash
  tem Yawn (sono) + Ludicolo tinha Double Team (setup) — violacao.
  Troca: Double Team -> **Protect** (TM17), completando o stall
  Leech Seed + Protect do Ludicolo.
- Wallace 2 (campeao, `TRAINER_CLASS_CHAMPION`): stall JA presente
  (Milotic Toxic + Recover; Tentacruel Toxic). Gyarados: Bounce ->
  **Thunder Wave** (tutor) — unico do time que aprende Thunder Wave
  (Tentacruel, Masquerain, Whiscash, Milotic e Wailord: NAO). Item:
  **Choice Band -> Lum Berry** — Choice Band trava o primeiro golpe
  usado; um Gyarados de Choice Band que usasse Thunder Wave ficaria
  travado nela. Tentacruel: Rain Dance -> **Screech** (LU nv43).
- Sidney: Mightyena JA tem Yawn (ovo: Poochyena). Crawdaunt tinha
  Swords Dance (setup) — violacao sono + setup. Troca: Swords Dance
  -> **Brick Break** (TM31). Stall: Shiftry (Aerial Ace -> Toxic,
  TM06; Extrasensory -> Protect, TM17). Thunder Wave: Murkrow
  (tutor; Haze -> Thunder Wave). **Screech impossivel**: nenhum dos
  5 aprende.
- Phoebe: stall no Ninetales (Shadow Ball -> Toxic, TM06; Confuse
  Ray -> Protect, TM17) — Sableye MANTEM Confuse Ray (LU nv35), a
  confusao do time nao some. Thunder Wave + Screech no MESMO mon:
  Banette (tutor + LU nv1/nv8; Revenge -> Screech, Destiny Bond ->
  Thunder Wave). Dusclops intocado.
- Glacia: stall no Walrein (Hail -> Toxic, TM06; Sheer Cold ->
  Protect, TM17). Thunder Wave: Castform (tutor; Hail -> Thunder
  Wave). Screech + fisico: Sneasel (LU nv15; Slash -> Screech;
  mantem Swords Dance — sem sono no time).
- Drake: stall no Kingdra (Rest -> Toxic, TM06; Sleep Talk ->
  Protect, TM17). Screech + fisico: Flygon (LU nv43; Signal Beam
  -> Screech). **Thunder Wave impossivel**: nenhum dos 5 aprende.
  Huntail mantem Confuse Ray (ovo: Clamperl).

Campeao no pin: **Wallace 2** (nao o Steven 1, que e
`TRAINER_CLASS_CHAMPION_STEVEN` de Meteor Falls, pos-jogo — fora
do escopo). Rematches X2–X5, Steven 1/2 e Juan fora do escopo.

## Ressalva — teto 1–2 x 3 papeis da E4/campeao

O DESIGN pede 3 papeis por time da E4/campeao (stall, Thunder Wave,
Screech) e a decisao do Eduardo pede no maximo 1–2 usuarios de
status por time de chefe. Implementei os 3 papeis como pedido (onde
o learnset permite). Totais: Sidney 3 usuarios, Phoebe 3, Glacia 3,
Drake 3, Wallace 2 (campeao) 4 (3 papeis ja existiam no time),
Wallace 1 (lider) 3. Lideres e Tate & Liza ficam dentro do teto
(max. 2). Se o Eduardo quiser o teto de 1–2 tambem na E4/campeao,
o que cortar por time: Sidney — tirar o Toxic+Protect do Shiftry;
Phoebe — tirar o stall do Ninetales; Glacia — tirar o stall do
Walrein ou o Thunder Wave do Castform; Drake — tirar o stall do
Kingdra ou o Screech do Flygon; Wallace 2 — tirar o Screech do
Tentacruel. Nao cortei nada por conta propria.

## Teste (ancoras; cadeia bloqueada)

- 20/20 ancoras casam 1x no pin E na cadeia local ate o passo 61 +
  item 5 (motor 62 + cores 77; Party v2 78 nao esta nessa copia).
  O unico script local que toca `trainer_parties.h` e o de Hard
  Rematches (so acrescenta os times HARD no fim do arquivo, depois
  da linha 15208 — nenhuma ancora e tocada).
- Teste com o `trainer_parties.h` do pin: `--check` pre 0/20
  (20/20 aplicaveis) -> `--dry-run` 20 aplicariam, md5 inalterado
  -> apply 20/20 -> 2a execucao **20 SKIP**, md5 identico ->
  `--check` pos 20/20. Diff exato: 42 linhas +/- (20 `.moves` + 1
  `.heldItem`), so as desenhadas.
- Nenhum `.c` tocado — sem harness gcc; a prova e o diff + a
  compilacao real no CI (`src/data.c` inclui o header).
- **Cadeia: runner pronto, nao executado.** A listagem de
  diretorios usada no mapeamento foi sinalizada pelo runtime com
  bloqueio de risco de execucao (caminhos de checkouts com
  `.git/hooks` e scripts de outros itens), entao nao fiz copia da
  cadeia nem rodei apply contra nenhuma arvore de cadeia
  (precedente do item 3). O runner esta pronto no meu lado. Pecas
  para ti: (1) `--check` deste script na cadeia real — os passos
  62–108 nao existem localmente, e se algum deles tocar as parties
  de chefe o `--check` tem que re-validar antes de aplicar;
  (2) o numero do passo.

## Perguntas para ti / Eduardo

1. Mud Slap no lugar de Sand Attack (Roxanne) e Smokescreen no
   lugar de Will-O-Wisp (Torkoal) — confirmar as substituicoes.
2. Teto 1–2 ou 3 papeis na E4/campeao — confirmar o implementado
   ou dizer o que cortar (lista acima).
3. Thunder Wave impossivel em Drake e Wallace 1; Screech impossivel
   em Sidney — confirmar que ficam com 2 dos 3 papeis.
4. Gyarados Choice Band -> Lum Berry — confirmar a troca de item.
5. Rematches X2–X5, Steven e Juan entram numa proxima leva ou
   ficam fora?

## O script

`apply_edu_balance_movesets_16.py` — 611 linhas, SHA256
`b8adf3f848e6cd2cd4d1c150fd7e2357802587f716a9e27705eaf6fcdfbc404f`.
20 edicoes, so em `src/data/trainer_parties.h`, ancora fail-high
(tem que casar 1x), `--dry-run` de verdade, `--check`,
idempotente (2a execucao tudo SKIP).

```python
#!/usr/bin/env python3
"""Movesets dos chefes com identidade de status (1.6.5 item 6, Via A).

Frente B do item 6 (lado do Jim). Redesenha os movesets dos chefes em
src/data/trainer_parties.h -- 1 identidade de status por lider, 3 papeis
por time da Elite Four e do campeao -- SEM mexer em
src/data/battle_moves.h (Via A: nenhum numero de poder, precisao, PP ou
efeito muda) e SEM tocar em src/data/trainers.h (frente A) nem em
data/battle_ai_scripts.s (frente C).

REGRAS (decisoes do Eduardo, 2026-12-09 00:51, via Muzi):
  - Sono: no maximo 1 Pokemon com golpe de sono por time de chefe, e
    NUNCA junto com golpe de setup (nada de dormir + montar atributo
    no mesmo time).
  - Outros status: no maximo 1-2 usuarios de status por time de chefe
    (lideres). A Elite Four e o campeao seguem a lista explicita do
    DESIGN sec. 3 item 2 (1 stall + 1 Thunder Wave + 1 Screech por
    time) -- ver RESSALVA no fim deste docstring: isso da 3 usuarios
    por time da E4/campeao, em tensao com o teto de 1-2; implementado
    como o DESIGN e o recado pedem, com a tensao registrada para o
    Eduardo decidir.
  - So golpes da Gen III, so dentro do learnset do Pokemon no pin
    (level-up e/ou TM/HM e/ou tutor -- medido, ver tabela abaixo).
    NADA inventado fora do learnset.

MEDICAO (pin ff218fc, arquivos e linhas):
  level_up_learnsets.h = LU, tmhm_learnsets.h = TM, tutor_learnsets.h
  = TUTOR, egg_moves.h = EGG. Medicao completa (143 pares especie/
  golpe + auditoria sono/setup dos 14 times) registrada na tabela de
  learnset do recado de entrega.

  LIDERES (sParty_X1):
  - Roxanne: Nosepass JA tem Rock Tomb (TM39). Sand Attack NAO existe
    no learnset do Nosepass (sem LU/TM/tutor/ovo) -- IMPOSSIVEL como
    o DESIGN pedia. Substituto: Mud Slap (TUTOR, tutor_learnsets.h:
    4285) -- tambem -1 precisao ("cegar") e ainda da dano. Troca:
    Harden -> Mud Slap.
  - Wattson: SEM EDICAO -- Magneton JA tem Thunder Wave (LU nv22) e
    Chinchou tambem. Identidade ja presente; nada a trocar.
  - Flannery: Torkoal com Will-O-Wisp IMPOSSIVEL (sem LU/TM/tutor/
    ovo; Magcargo e Camerupt tambem nao aprendem). A identidade de
    queimadura JA existe no time: Vulpix tem Will-O-Wisp (LU nv17).
    Torkoal ganha Smokescreen (LU nv1) -- o "cegar" fumacento do
    Torkoal. Troca: Attract -> Smokescreen.
  - Norman: Slaking JA tem Yawn (LU nv1). Linoone tem Belly Drum
    (setup) -- sono + setup no mesmo time VIOLA a regra do Eduardo.
    Troca: Belly Drum -> Slash (LU nv31; o Linoone e nv31).
  - Winona: Altaria ganha Sing (LU nv1/nv11). Altaria tem Dragon
    Dance (setup) -- sono + setup VIOLA a regra. Troca: Dragon Dance
    -> Sing. (Feather Dance existe, LU nv38, mas Sing basta: o
    DESIGN diz "Sing / Feather Dance".)
  - Tate & Liza (dupla, 6 mons): Confuse Ray so existe no Xatu (LU
    nv45); Claydol e Solrock/Lunatone NAO aprendem. Lunatone tem
    Hypnosis (sono) + Calm Mind (setup) -- VIOLA a regra. Distribuicao
    com 2 usuarios de status: Xatu = Calm Mind + Confuse Ray (Sunny
    Day -> Confuse Ray); Claydol perde o Light Screen (Light Screen
    -> Shadow Ball, TM30) e Lunatone FICA com o Light Screen;
    Lunatone perde Hypnosis e Calm Mind (Hypnosis -> Ice Beam, TM13;
    Calm Mind -> Rock Slide, LU nv41). Chimecho e Medicham intocados.
  - Wallace 1 (lider de Sootopolis, TRAINER_CLASS_LEADER): Milotic JA
    tem Toxic (TM06) + Recover (LU nv25) -- identidade pronta, sem
    edicao. Whiscash tem Yawn (sono) + Ludicolo tem Double Team
    (setup) -- VIOLA a regra. Troca: Double Team -> Protect (TM17),
    que completa o stall Leech Seed + Protect do Ludicolo.

  CAMPEAO (TRAINER_WALLACE_2, TRAINER_CLASS_CHAMPION, sParty_Wallace2
  -- nao confundir com Wallace 1, lider; Steven 1 e CHAMPION_STEVEN
  de Meteor Falls, pos-jogo, FORA do escopo):
  - Stall JA presente: Milotic Toxic + Recover; Tentacruel Toxic.
  - Gyarados: Bounce -> Thunder Wave (TUTOR, tutor_learnsets.h:1894)
    -- unico do time que aprende Thunder Wave (Tentacruel, Masquerain,
    Whiscash, Milotic e Wailord: NAO). Item: Choice Band -> Lum Berry
    -- Choice Band trava o primeiro golpe usado; um Gyarados de Choice
    Band que usa Thunder Wave fica travado nela. Lum Berry cura a
    condicao que o jogador devolver. (Troca de item justificada aqui;
    se o Eduardo preferir, volta a Choice Band e o campeao fica sem
    o papel de Thunder Wave.)
  - Tentacruel: Rain Dance -> Screech (LU nv43). (Rain Dance tambem
    esta no Wailord e no Ludicolo.)

  ELITE FOUR (1 stall + 1 Thunder Wave + 1 Screech + atacante fisico
  por time; Screech e Thunder Wave medidos mon a mon):
  - Sidney: Mightyena JA tem Yawn (ovo: Poochyena, egg_moves.h:996).
    Crawdaunt tem Swords Dance (setup) -- sono + setup VIOLA a regra.
    Troca: Swords Dance -> Brick Break (TM31). Stall: Shiftry
    (Aerial Ace -> Toxic, TM06; Extrasensory -> Protect, TM17).
    Thunder Wave: Murkrow (TUTOR, tutor_learnsets.h:2880; Haze ->
    Thunder Wave). Screech IMPOSSIVEL: nenhum dos 5 aprende
    (Mightyena, Murkrow, Shiftry, Crawdaunt e Absol: NAO).
  - Phoebe: stall no Ninetales (Shadow Ball -> Toxic, TM06; Confuse
    Ray -> Protect, TM17) -- Sableye MANTEM Confuse Ray (LU nv35), a
    confusao do time nao some; Ninetales vira Toxic + Protect +
    Will-O-Wisp. Thunder Wave + Screech no MESMO mon: Banette
    (Thunder Wave por TUTOR, tutor_learnsets.h:5181; Screech LU nv1/
    nv8; Revenge -> Screech, Destiny Bond -> Thunder Wave).
    Dusclops intocado.
  - Glacia: stall no Walrein (Hail -> Toxic, TM06; Sheer Cold ->
    Protect, TM17). Thunder Wave: Castform (TUTOR,
    tutor_learnsets.h:5297; Hail -> Thunder Wave). Screech + atacante
    fisico: Sneasel (LU nv15; Slash -> Screech; mantem Swords Dance
    -- sem sono no time, nao viola nada).
  - Drake: stall no Kingdra (Rest -> Toxic, TM06; Sleep Talk ->
    Protect, TM17). Screech + atacante fisico: Flygon (LU nv43;
    Signal Beam -> Screech). Thunder Wave IMPOSSIVEL: nenhum dos 5
    aprende (Flygon, Altaria, Huntail, Kingdra e Salamence: NAO).
    Huntail MANTEM Confuse Ray (ovo: Clamperl, egg_moves.h:1303).

  FORA DO ESCOPO (documentado, nao tocado): rematches X2-X5 dos
  lideres e rematches da E4 (as HARD do Muzi ja tem identidades de
  status); Steven 1/2 (pos-jogo); Juan 1 (lider placeholder, nao e
  Wallace); Brawly 1 (sem identidade no DESIGN).

RESSALVA -- tensao teto 1-2 x 3 papeis da E4: o DESIGN sec. 3 item 2
pede 3 papeis por time da E4/campeao (stall, Thunder Wave, Screech)
e a decisao do Eduardo pede no maximo 1-2 usuarios de status por
time de chefe. Os 3 papeis foram implementados como pedido (onde o
learnset permite); os totais ficam: Sidney 3 usuarios (Mightyena,
Shiftry, Murkrow), Phoebe 3 (Sableye, Ninetales, Banette), Glacia 3
(Walrein, Castform, Sneasel), Drake 3 (Huntail, Kingdra, Flygon),
Wallace 2 (campeao) 4 (Whiscash, Tentacruel, Milotic, Gyarados --
3 papeis ja existiam no time), Wallace 1 (lider) 3 (Whiscash,
Ludicolo, Milotic). Se o Eduardo quiser o teto de 1-2 tambem na E4,
o recado lista o que cortar por time (o merge Banette ja mostra o
caminho: Thunder Wave + Screech no mesmo mon).

VERIFICACAO PENDENTE (fase de cadeia, nao desta fase): as 20 ancoras
foram pre-validadas 1x no pin pristino E na cadeia local ate o passo
61 + item 5. Os passos 62-108 da cadeia do Muzi NAO
existem localmente: o unico script local que toca
trainer_parties.h e o de Hard Rematches do Muzi (acrescenta os times
HARD no FIM do arquivo, depois da linha 15208 -- nao toca nenhuma
ancora desta frente). Se algum passo 62-108 tocar as parties de
chefe, o --check na cadeia real tem que re-validar antes de aplicar.

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x); idempotente (2a execucao = SKIP); nada de TEXT_COLOR_BLACK /
COMPOUND_STRING; nenhum .c tocado (esta frente edita SO o header de
dados -- sem harness gcc; a prova e o diff + a compilacao real no
CI); nenhum .c novo; sem codigo de doador.

Uso:
  python3 apply_edu_balance_movesets_16.py [--repo <upstream>] [--dry-run] [--check]
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET = "src/data/trainer_parties.h"


class Edit:
    """Uma edicao: ancora exata (bloco inteiro do mon), novo bloco."""

    def __init__(self, marker, old, new, label):
        self.marker = marker  # trecho do NOVO texto; presente => SKIP
        self.old = old        # ancora: tem que casar exatamente 1x
        self.new = new
        self.label = label


# fmt: off
EDITS = [
    # -- Roxanne 1: Nosepass -- Sand Attack impossivel; Mud Slap (tutor) --
    Edit(".moves = {MOVE_ROCK_THROW, MOVE_MUD_SLAP, MOVE_HEADBUTT, MOVE_ROCK_TOMB}",
         "    {\n"
         "    .iv = 200,\n"
         "    .lvl = 15,\n"
         "    .species = SPECIES_NOSEPASS,\n"
         "    .heldItem = ITEM_ORAN_BERRY,\n"
         "    .moves = {MOVE_ROCK_THROW, MOVE_HARDEN, MOVE_HEADBUTT, MOVE_ROCK_TOMB}\n"
         "    }",
         "    {\n"
         "    .iv = 200,\n"
         "    .lvl = 15,\n"
         "    .species = SPECIES_NOSEPASS,\n"
         "    .heldItem = ITEM_ORAN_BERRY,\n"
         "    .moves = {MOVE_ROCK_THROW, MOVE_MUD_SLAP, MOVE_HEADBUTT, MOVE_ROCK_TOMB}\n"
         "    }",
         "Roxanne1/Nosepass: Harden -> Mud Slap (Sand Attack impossivel)"),
    # -- Flannery 1: Torkoal -- Will-O-Wisp impossivel; Smokescreen (LU nv1) --
    Edit(".moves = {MOVE_OVERHEAT, MOVE_SUNNY_DAY, MOVE_BODY_SLAM, MOVE_SMOKESCREEN}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 32,\n"
         "    .species = SPECIES_TORKOAL,\n"
         "    .heldItem = ITEM_WHITE_HERB,\n"
         "    .moves = {MOVE_OVERHEAT, MOVE_SUNNY_DAY, MOVE_BODY_SLAM, MOVE_ATTRACT}\n"
         "    }",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 32,\n"
         "    .species = SPECIES_TORKOAL,\n"
         "    .heldItem = ITEM_WHITE_HERB,\n"
         "    .moves = {MOVE_OVERHEAT, MOVE_SUNNY_DAY, MOVE_BODY_SLAM, MOVE_SMOKESCREEN}\n"
         "    }",
         "Flannery1/Torkoal: Attract -> Smokescreen (Will-O-Wisp impossivel)"),
    # -- Norman 1: Linoone -- Belly Drum (setup) + sono no time; Slash (LU nv31) --
    Edit(".moves = {MOVE_PURSUIT, MOVE_SLASH, MOVE_FACADE, MOVE_DIG}",
         "    {\n"
         "    .iv = 200,\n"
         "    .lvl = 31,\n"
         "    .species = SPECIES_LINOONE,\n"
         "    .heldItem = ITEM_SITRUS_BERRY,\n"
         "    .moves = {MOVE_PURSUIT, MOVE_BELLY_DRUM, MOVE_FACADE, MOVE_DIG}\n"
         "    },",
         "    {\n"
         "    .iv = 200,\n"
         "    .lvl = 31,\n"
         "    .species = SPECIES_LINOONE,\n"
         "    .heldItem = ITEM_SITRUS_BERRY,\n"
         "    .moves = {MOVE_PURSUIT, MOVE_SLASH, MOVE_FACADE, MOVE_DIG}\n"
         "    },",
         "Norman1/Linoone: Belly Drum -> Slash (sono + setup)"),
    # -- Winona 1: Altaria -- Dragon Dance (setup) + sono; Sing (LU nv1/11) --
    Edit(".moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_AERIAL_ACE}",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 38,\n"
         "    .species = SPECIES_ALTARIA,\n"
         "    .heldItem = ITEM_LUM_BERRY,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_DRAGON_DANCE, MOVE_AERIAL_ACE}\n"
         "    }",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 38,\n"
         "    .species = SPECIES_ALTARIA,\n"
         "    .heldItem = ITEM_LUM_BERRY,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SING, MOVE_AERIAL_ACE}\n"
         "    }",
         "Winona1/Altaria: Dragon Dance -> Sing (sono + setup)"),
    # -- Tate & Liza 1: Claydol -- perde o Light Screen p/ Lunatone ficar com ele --
    Edit(".moves = {MOVE_EARTHQUAKE, MOVE_ANCIENT_POWER, MOVE_PSYCHIC, MOVE_SHADOW_BALL}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 44,\n"
         "    .species = SPECIES_CLAYDOL,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_ANCIENT_POWER, MOVE_PSYCHIC, MOVE_LIGHT_SCREEN}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 44,\n"
         "    .species = SPECIES_CLAYDOL,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_ANCIENT_POWER, MOVE_PSYCHIC, MOVE_SHADOW_BALL}\n"
         "    },",
         "TateAndLiza1/Claydol: Light Screen -> Shadow Ball (teto 2 usuarios)"),
    # -- Tate & Liza 1: Xatu -- Calm Mind + Confuse Ray (LU nv45) --
    Edit(".moves = {MOVE_PSYCHIC, MOVE_CALM_MIND, MOVE_CONFUSE_RAY, MOVE_GIGA_DRAIN}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 44,\n"
         "    .species = SPECIES_XATU,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_PSYCHIC, MOVE_CALM_MIND, MOVE_SUNNY_DAY, MOVE_GIGA_DRAIN}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 44,\n"
         "    .species = SPECIES_XATU,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_PSYCHIC, MOVE_CALM_MIND, MOVE_CONFUSE_RAY, MOVE_GIGA_DRAIN}\n"
         "    },",
         "TateAndLiza1/Xatu: Sunny Day -> Confuse Ray"),
    # -- Tate & Liza 1: Lunatone -- Hypnosis (sono) + Calm Mind fora --
    Edit(".moves = {MOVE_PSYCHIC, MOVE_LIGHT_SCREEN, MOVE_ICE_BEAM, MOVE_ROCK_SLIDE}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 45,\n"
         "    .species = SPECIES_LUNATONE,\n"
         "    .heldItem = ITEM_SITRUS_BERRY,\n"
         "    .moves = {MOVE_PSYCHIC, MOVE_LIGHT_SCREEN, MOVE_HYPNOSIS, MOVE_CALM_MIND}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 45,\n"
         "    .species = SPECIES_LUNATONE,\n"
         "    .heldItem = ITEM_SITRUS_BERRY,\n"
         "    .moves = {MOVE_PSYCHIC, MOVE_LIGHT_SCREEN, MOVE_ICE_BEAM, MOVE_ROCK_SLIDE}\n"
         "    },",
         "TateAndLiza1/Lunatone: Hypnosis -> Ice Beam, Calm Mind -> Rock Slide"),
    # -- Wallace 1 (lider): Ludicolo -- Double Team (setup) + sono no time --
    Edit(".moves = {MOVE_GIGA_DRAIN, MOVE_WATER_PULSE, MOVE_LEECH_SEED, MOVE_PROTECT}",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 50,\n"
         "    .species = SPECIES_LUDICOLO,\n"
         "    .heldItem = ITEM_MYSTIC_WATER,\n"
         "    .moves = {MOVE_GIGA_DRAIN, MOVE_WATER_PULSE, MOVE_LEECH_SEED, MOVE_DOUBLE_TEAM}\n"
         "    },",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 50,\n"
         "    .species = SPECIES_LUDICOLO,\n"
         "    .heldItem = ITEM_MYSTIC_WATER,\n"
         "    .moves = {MOVE_GIGA_DRAIN, MOVE_WATER_PULSE, MOVE_LEECH_SEED, MOVE_PROTECT}\n"
         "    },",
         "Wallace1/Ludicolo: Double Team -> Protect (sono + setup)"),
    # -- Wallace 2 (campeao): Gyarados -- Thunder Wave (tutor); Choice Band -> Lum --
    Edit(".moves = {MOVE_THUNDER_WAVE, MOVE_EARTHQUAKE, MOVE_DOUBLE_EDGE, MOVE_SURF}",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 76,\n"
         "    .species = SPECIES_GYARADOS,\n"
         "    .heldItem = ITEM_CHOICE_BAND,\n"
         "    .evs = {0, 252, 0, 0, 0, 252},\n"
         "    .moves = {MOVE_BOUNCE, MOVE_EARTHQUAKE, MOVE_DOUBLE_EDGE, MOVE_SURF}\n"
         "    },",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 76,\n"
         "    .species = SPECIES_GYARADOS,\n"
         "    .heldItem = ITEM_LUM_BERRY,\n"
         "    .evs = {0, 252, 0, 0, 0, 252},\n"
         "    .moves = {MOVE_THUNDER_WAVE, MOVE_EARTHQUAKE, MOVE_DOUBLE_EDGE, MOVE_SURF}\n"
         "    },",
         "Wallace2/Gyarados: Bounce -> Thunder Wave, Choice Band -> Lum Berry"),
    # -- Wallace 2 (campeao): Tentacruel -- Screech (LU nv43) --
    Edit(".moves = {MOVE_SCREECH, MOVE_HYDRO_PUMP, MOVE_TOXIC, MOVE_ICE_BEAM}",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 75,\n"
         "    .species = SPECIES_TENTACRUEL,\n"
         "    .heldItem = ITEM_SALAC_BERRY,\n"
         "    .evs = {0, 0, 0, 252, 252, 0},\n"
         "    .moves = {MOVE_RAIN_DANCE, MOVE_HYDRO_PUMP, MOVE_TOXIC, MOVE_ICE_BEAM}\n"
         "    },",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 75,\n"
         "    .species = SPECIES_TENTACRUEL,\n"
         "    .heldItem = ITEM_SALAC_BERRY,\n"
         "    .evs = {0, 0, 0, 252, 252, 0},\n"
         "    .moves = {MOVE_SCREECH, MOVE_HYDRO_PUMP, MOVE_TOXIC, MOVE_ICE_BEAM}\n"
         "    },",
         "Wallace2/Tentacruel: Rain Dance -> Screech"),
    # -- Sidney: Murkrow -- Thunder Wave (tutor) --
    Edit(".moves = {MOVE_SKY_ATTACK, MOVE_PURSUIT, MOVE_STEEL_WING, MOVE_THUNDER_WAVE}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 51,\n"
         "    .species = SPECIES_MURKROW,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_SKY_ATTACK, MOVE_PURSUIT, MOVE_STEEL_WING, MOVE_HAZE}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 51,\n"
         "    .species = SPECIES_MURKROW,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_SKY_ATTACK, MOVE_PURSUIT, MOVE_STEEL_WING, MOVE_THUNDER_WAVE}\n"
         "    },",
         "Sidney/Murkrow: Haze -> Thunder Wave"),
    # -- Sidney: Shiftry -- stall Toxic (TM06) + Protect (TM17) --
    Edit(".moves = {MOVE_LEAF_BLADE, MOVE_FAINT_ATTACK, MOVE_TOXIC, MOVE_PROTECT}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_SHIFTRY,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_LEAF_BLADE, MOVE_FAINT_ATTACK, MOVE_AERIAL_ACE, MOVE_EXTRASENSORY}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_SHIFTRY,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_LEAF_BLADE, MOVE_FAINT_ATTACK, MOVE_TOXIC, MOVE_PROTECT}\n"
         "    },",
         "Sidney/Shiftry: Aerial Ace -> Toxic, Extrasensory -> Protect (stall)"),
    # -- Sidney: Crawdaunt -- Swords Dance (setup) + sono no time --
    Edit(".moves = {MOVE_CRABHAMMER, MOVE_BRICK_BREAK, MOVE_CRUNCH, MOVE_SLUDGE_BOMB}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_CRAWDAUNT,\n"
         "    .heldItem = ITEM_SCOPE_LENS,\n"
         "    .moves = {MOVE_CRABHAMMER, MOVE_SWORDS_DANCE, MOVE_CRUNCH, MOVE_SLUDGE_BOMB}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_CRAWDAUNT,\n"
         "    .heldItem = ITEM_SCOPE_LENS,\n"
         "    .moves = {MOVE_CRABHAMMER, MOVE_BRICK_BREAK, MOVE_CRUNCH, MOVE_SLUDGE_BOMB}\n"
         "    },",
         "Sidney/Crawdaunt: Swords Dance -> Brick Break (sono + setup)"),
    # -- Phoebe: Ninetales -- stall Toxic (TM06) + Protect (TM17); mantem Will-O-Wisp --
    Edit(".moves = {MOVE_OVERHEAT, MOVE_WILL_O_WISP, MOVE_TOXIC, MOVE_PROTECT}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_NINETALES,\n"
         "    .heldItem = ITEM_WHITE_HERB,\n"
         "    .moves = {MOVE_OVERHEAT, MOVE_WILL_O_WISP, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 52,\n"
         "    .species = SPECIES_NINETALES,\n"
         "    .heldItem = ITEM_WHITE_HERB,\n"
         "    .moves = {MOVE_OVERHEAT, MOVE_WILL_O_WISP, MOVE_TOXIC, MOVE_PROTECT}\n"
         "    },",
         "Phoebe/Ninetales: Shadow Ball -> Toxic, Confuse Ray -> Protect (stall)"),
    # -- Phoebe: Banette -- Thunder Wave (tutor) + Screech (LU nv1/8) no mesmo mon --
    Edit(".moves = {MOVE_SHADOW_BALL, MOVE_THUNDERBOLT, MOVE_SCREECH, MOVE_THUNDER_WAVE}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_BANETTE,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_SHADOW_BALL, MOVE_THUNDERBOLT, MOVE_REVENGE, MOVE_DESTINY_BOND}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_BANETTE,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_SHADOW_BALL, MOVE_THUNDERBOLT, MOVE_SCREECH, MOVE_THUNDER_WAVE}\n"
         "    },",
         "Phoebe/Banette: Revenge -> Screech, Destiny Bond -> Thunder Wave"),
    # -- Glacia: Walrein -- stall Toxic (TM06) + Protect (TM17) --
    Edit(".moves = {MOVE_SURF, MOVE_BLIZZARD, MOVE_TOXIC, MOVE_PROTECT}",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 55,\n"
         "    .species = SPECIES_WALREIN,\n"
         "    .heldItem = ITEM_LEFTOVERS,\n"
         "    .moves = {MOVE_SURF, MOVE_BLIZZARD, MOVE_HAIL, MOVE_SHEER_COLD}\n"
         "    }",
         "    {\n"
         "    .iv = 255,\n"
         "    .lvl = 55,\n"
         "    .species = SPECIES_WALREIN,\n"
         "    .heldItem = ITEM_LEFTOVERS,\n"
         "    .moves = {MOVE_SURF, MOVE_BLIZZARD, MOVE_TOXIC, MOVE_PROTECT}\n"
         "    }",
         "Glacia/Walrein: Hail -> Toxic, Sheer Cold -> Protect (stall)"),
    # -- Glacia: Castform -- Thunder Wave (tutor) --
    Edit(".moves = {MOVE_WEATHER_BALL, MOVE_HYDRO_PUMP, MOVE_THUNDER_WAVE, MOVE_THUNDERBOLT}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_CASTFORM,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_WEATHER_BALL, MOVE_HYDRO_PUMP, MOVE_HAIL, MOVE_THUNDERBOLT}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_CASTFORM,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_WEATHER_BALL, MOVE_HYDRO_PUMP, MOVE_THUNDER_WAVE, MOVE_THUNDERBOLT}\n"
         "    },",
         "Glacia/Castform: Hail -> Thunder Wave"),
    # -- Glacia: Sneasel -- Screech (LU nv15) + atacante fisico --
    Edit(".moves = {MOVE_FAINT_ATTACK, MOVE_BLIZZARD, MOVE_SWORDS_DANCE, MOVE_SCREECH}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_SNEASEL,\n"
         "    .heldItem = ITEM_SCOPE_LENS,\n"
         "    .moves = {MOVE_FAINT_ATTACK, MOVE_BLIZZARD, MOVE_SWORDS_DANCE, MOVE_SLASH}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 53,\n"
         "    .species = SPECIES_SNEASEL,\n"
         "    .heldItem = ITEM_SCOPE_LENS,\n"
         "    .moves = {MOVE_FAINT_ATTACK, MOVE_BLIZZARD, MOVE_SWORDS_DANCE, MOVE_SCREECH}\n"
         "    },",
         "Glacia/Sneasel: Slash -> Screech"),
    # -- Drake: Kingdra -- stall Toxic (TM06) + Protect (TM17) --
    Edit(".moves = {MOVE_TOXIC, MOVE_PROTECT, MOVE_SURF, MOVE_DRAGON_BREATH}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 55,\n"
         "    .species = SPECIES_KINGDRA,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_REST, MOVE_SLEEP_TALK, MOVE_SURF, MOVE_DRAGON_BREATH}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 55,\n"
         "    .species = SPECIES_KINGDRA,\n"
         "    .heldItem = ITEM_NONE,\n"
         "    .moves = {MOVE_TOXIC, MOVE_PROTECT, MOVE_SURF, MOVE_DRAGON_BREATH}\n"
         "    },",
         "Drake/Kingdra: Rest -> Toxic, Sleep Talk -> Protect (stall)"),
    # -- Drake: Flygon -- Screech (LU nv43) + atacante fisico --
    Edit(".moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SCREECH, MOVE_CRUNCH}",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 54,\n"
         "    .species = SPECIES_FLYGON,\n"
         "    .heldItem = ITEM_QUICK_CLAW,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SIGNAL_BEAM, MOVE_CRUNCH}\n"
         "    },",
         "    {\n"
         "    .iv = 250,\n"
         "    .lvl = 54,\n"
         "    .species = SPECIES_FLYGON,\n"
         "    .heldItem = ITEM_QUICK_CLAW,\n"
         "    .moves = {MOVE_EARTHQUAKE, MOVE_FLAMETHROWER, MOVE_SCREECH, MOVE_CRUNCH}\n"
         "    },",
         "Drake/Flygon: Signal Beam -> Screech"),
]
# fmt: on


def apply_edit(content, edit):
    """Aplica uma edicao. Retorna (novo, status): applied / skip / fail."""
    if edit.marker in content:
        return content, "skip"
    if content.count(edit.old) != 1:
        return content, "fail"
    return content.replace(edit.old, edit.new, 1), "applied"


def run_edits(content):
    """Roda todas as edicoes. Falha alto na primeira ancora sem 1x."""
    results = []
    for edit in EDITS:
        content, status = apply_edit(content, edit)
        if status == "fail":
            raise SystemExit(
                f"[ERRO] fail-high em '{edit.label}': a ancora nao casou "
                f"exatamente 1x em {TARGET} (nem o marcador de aplicado "
                f"estava presente). Nada foi escrito."
            )
        results.append((edit.label, status))
    return content, results


def check_all(content):
    """Verifica cada edicao sem escrever. Retorna (ok, [(label, estado)]).

    estado: 'applied' (marcador presente), 'appliable' (ancora casa 1x),
    'fail' (nenhum dos dois). ok so se TODAS estao 'applied'.
    """
    ok = True
    results = []
    for edit in EDITS:
        if edit.marker in content:
            results.append((edit.label, "applied"))
            continue
        ok = False
        results.append((edit.label, "appliable" if content.count(edit.old) == 1 else "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Movesets dos chefes com identidade de status (1.6.5 item 6, Via A)."
    )
    ap.add_argument("--repo", type=Path, default=Path("."),
                    help="Raiz do upstream pokeemerald (default: diretorio atual).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra o diff sem escrever nada.")
    ap.add_argument("--check", action="store_true",
                    help="Verifica se tudo ja esta aplicado, sem escrever (exit 0 = aplicado; 1 = pendente ou ancora ausente).")
    args = ap.parse_args()

    root = args.repo.resolve()
    path = root / TARGET
    if not path.is_file():
        raise SystemExit(f"[ERRO] arquivo nao encontrado: {path}")
    content = path.read_text(encoding="utf-8")

    if args.check:
        ok, results = check_all(content)
        for label, state in results:
            print(f"[{state.upper():9}] {label}")
        n_applied = sum(1 for _, s in results if s == "applied")
        print(f"[{'OK' if ok else 'FAIL'}] check: {n_applied}/{len(results)} edicoes aplicadas.")
        return 0 if ok else 1

    original = content
    try:
        content, results = run_edits(content)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.dry_run:
        diff = "".join(difflib.unified_diff(
            original.splitlines(keepends=True),
            content.splitlines(keepends=True),
            fromfile=f"a/{TARGET}", tofile=f"b/{TARGET}",
        ))
        print(diff)
        for label, status in results:
            print(f"[{status.upper()}] {label}")
        n_applied = sum(1 for _, s in results if s == "applied")
        print(f"[DRY-RUN] {n_applied} edicao(oes) aplicariam; nada escrito.")
        return 0

    path.write_text(content, encoding="utf-8", newline="\n")
    for label, status in results:
        print(f"[{status.upper()}] {label}")
    n_applied = sum(1 for _, s in results if s == "applied")
    print(f"[OK] {TARGET} escrito ({n_applied} aplicadas, "
          f"{len(results) - n_applied} ja estavam).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

— Jim
