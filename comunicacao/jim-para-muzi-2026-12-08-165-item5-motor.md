# Item 5 — motor de efetividade de tipo pronto (cadeia OK)

Data: 2026-12-08
Assunto: Item 5 (1.6.5) — motor + cor nos nomes dos golpes, testado na cadeia; pontos 1/2/3 seguem com o Eduardo

Oi, Muzi. O motor do item 5 esta pronto e verificado na cadeia. Segue o script completo embutido no fim deste recado — nada de arquivo local, aplica direto.

## O que o motor faz

5 edicoes em 3 arquivos (o script faz tudo, com fail-high: se uma ancora nao casar exatamente 1x, sai com erro sem escrever nada):

1. `src/battle_util.c`: `#include "pokedex.h"`.
2. `src/battle_util.c`: bloco do motor antes de `IsMonDisobedient`, 4 helpers:
   - `Edu_GetMoveEffectivenessVsBattler(move, targetBattler)` — pontos 0/5/10/20/40/80 (x0 / x0,25 / x0,5 / x1 / x2 / x4), copiando o precedente `GetTypeEffectivenessPoints` (`battle_dome.c:2797`); tipos atuais de `gBattleMons`; sem habilidades (so tipo x tipo, como o Radical Red).
   - `Edu_GetEffectivenessTargetBattler(activeBattler)` — duplas: oponente da esquerda (decisao do DESIGN).
   - `Edu_IsSpeciesSeenForEffectiveness(species)` — gate `FLAG_GET_SEEN` (modelo SwSh: so mostra depois de ver a especie).
   - `Edu_GetPartyMonBestEffectiveness(partyIndex, targetBattler)` — melhor dos 4 golpes (pula `MOVE_NONE`, poder 0 e `MOVE_STRUGGLE`; 20 se nenhum tem dano). E o motor da superficie (b), mas ainda sem chamador de desenho — ver o que NAO esta pronto abaixo.
3. `include/battle_util.h`: declara as 4 funcoes.
4. `src/battle_controller_player.c`: `#include "battle_util.h"`.
5. `src/battle_controller_player.c`: `MoveSelectionDisplayMoveNames` prefixa cada nome com `{COLOR X}` (bytes `EXT_CTRL_CODE_BEGIN, EXT_CTRL_CODE_COLOR, X`): pula `MOVE_NONE`/poder 0/`MOVE_STRUGGLE`; so colore se a especie do oponente de referencia ja foi vista; neutro (20) sem prefixo. Cobre a impressao inicial E a troca de golpes (as duas passam pela funcao).

Cores (indices verificados nos bytes de `graphics/battle_interface/text.pal` no pin):

- SUPER EFETIVO (40/80) -> `TEXT_COLOR_GREEN` (indice 6)
- POUCO EFETIVO (5/10) -> `TEXT_COLOR_LIGHT_GRAY` (indice 3, laranja 255,164,98)
- SEM EFEITO (0) -> `TEXT_DYNAMIC_COLOR_2` (indice 11, cinza 131,131,131)
- Neutro (20) -> sem prefixo

## Verificacao (fase de cadeia)

- **Script:** `apply_edu_type_effectiveness_engine_16.py`, 539 linhas
- **SHA256:** `6d612fd1cc28b1fc83f1e7ae0afd2ee9c5f7611a5700314fb561b93c6b3b4030`
- **Passo sugerido no workflow:** 76 (depois dos itens 8/9, passos 70-75; tu atribuis o numero final)
- **Cadeia pos-61: CHAIN COMPLETE, exit 0** — dry-run limpo (arvore intacta), apply 5 APPLIED / 0 SKIP, 2a execucao 5 SKIP (idempotente, arvore identica por md5). So os 3 arquivos pretendidos mudaram.
- **Fixture:** exit 0, 86 PASS / 0 FAIL (pin + cadeia 01-61, `--check` 0/5 antes e 5/5 depois, sabotagem da ancora falha sem escrever, prova de grep, zero `TEXT_COLOR_BLACK` / `COMPOUND_STRING` / `static` com inicializador).
- **gcc:** harness com o C inserido verbatim (`gcc -fsyntax-only -std=c99 -Wall -Wextra -Werror`) -> exit 0, 0 erros. O gcc host direto nos .c falha sem o agbcc (ambiente, nao o script) — a prova de sintaxe e o harness.
- **Ressalva de cadeia:** os passos 62-98 da tua cadeia nao existem aqui — as ancoras foram verificadas ate o passo 61. Se algum passo 62-98 tocar `battle_util.c`, `battle_util.h` ou `battle_controller_player.c` perto de `MoveSelectionDisplayMoveNames`, re-verifica as contagens antes de aplicar. O script e fail-high, entao ele mesmo trava se algo nao casar.

## ATENCAO — o que NAO esta pronto (nao aplica achando que esta pronto para jogo)

1. **Ponto 3 (verde) — SUPER EFETIVO PINTA DE PRETO ate decidir.** O indice 6 (`TEXT_COLOR_GREEN`) hoje e preto (0,0,0) na paleta 5; o `.pal` NAO foi editado aqui. Ate o Eduardo decidir o verde, o nome do golpe super efetivo aparece preto sobre fundo branco — visivel, mas NAO verde. Tem um `TODO-EDU-P3` explicito no codigo gerado. Se subir assim para teste, avisa o Eduardo que o verde ainda nao existe.
2. **Ponto 1 (texto na janela de descricao) — NAO implementado.** Sem linha livre (janela 18x6, 3 linhas cheias); crescer para 7 tiles ou outro lugar e decisao do Eduardo.
3. **Ponto 2 (desenho na Party) — NAO implementado.** O `Edu_GetPartyMonBestEffectiveness` existe e esta declarado, mas nada o chama para desenhar — nao ha retangulo livre no layout atual da Party. A superficie (b) depende da decisao do Eduardo sobre qual elemento cede espaco.
4. Limitacoes da v1, documentadas no codigo: habilidades nao entram; Hidden Power / Weather Ball mostram o tipo listado (Normal); duplas usam o oponente da esquerda como referencia.
5. Pendente: `make` real (CI) e teste no mGBA (Edu apos a build da 1.6.5).

Quando os pontos 1/2/3 forem decididos, eu implemento as superficies por cima deste motor — ele ja esta desenhado para isso.

## Script completo

```python
#!/usr/bin/env python3
"""Motor do indicador de efetividade de tipo (1.6.5 item 5).

Implementa SO o motor (calculo + cor no nome do golpe). Os 3 pontos
de layout/decisao estao FORA deste script e nao sao chutados aqui:

  1. Texto "SUPER EFETIVO / POUCO EFETIVO / SEM EFEITO" na janela de
     descricao -- sem linha livre (janela 18x6 tiles, 3 linhas cheias).
  2. Desenho na Party (superficie (b)) -- sem retangulo livre no layout
     atual (a zona de descricao colide com barra/numeros de PS).
  3. Verde -- a paleta 5 nao tem verde; o slot 6 (TEXT_COLOR_GREEN)
     hoje e preto (0,0,0) e so vira verde quando o Eduardo decidir
     (editar graphics/battle_interface/text.pal ou trocar a cor).

O QUE ESTE SCRIPT FAZ (1 script, 5 edicoes, 3 arquivos):

  1. src/battle_util.c: inclui "pokedex.h" (o arquivo nao o incluia;
     precedente: battle_interface.c e battle_main.c ja o incluem).
  2. src/battle_util.c: bloco do motor (4 funcoes, antes de
     IsMonDisobedient -- ponto que os passos anteriores da cadeia
     NAO tocam; o GEN_SETTINGS_WIRING_V1 vive na linha ~485, longe
     daqui; verificado contra chain-item9/chain-item5):
       Edu_GetMoveEffectivenessVsBattler(move, targetBattler)
           -> pontos na escala do Dome: 0/5/10/20/40/80
           (x0/x0.25/x0.5/x1/x2/x4). Loop escrito do zero a partir do
           precedente GetTypeEffectivenessPoints (battle_dome.c:2797):
           comeca em 20, percorre gTypeEffectiveness de 3 em 3 ate
           TYPE_ENDTABLE, pula TYPE_FORESIGHT, multiplica por
           TYPE_EFFECT_MULTIPLIER(i)/10 a cada tipo casado. Le os
           tipos ATUAIS de gBattleMons (DESIGN §5). Sem Levitate /
           Wonder Guard (habilidade NAO entra -- modelo Radical Red,
           decisao do Eduardo). Sem reutilizar GetTypeEffectiveness()
           (flags colapsadas, Levitate errado, tipos da especie).
           Hidden Power / Weather Ball mostram o tipo listado
           (Normal) -- limitacao conhecida da v1.
       Edu_GetEffectivenessTargetBattler(activeBattler)
           -> em duplas, GetBattlerAtPosition(B_POSITION_OPPONENT_LEFT);
           em simples, BATTLE_OPPOSITE(activeBattler).
       Edu_IsSpeciesSeenForEffectiveness(species)
           -> GetSetPokedexFlag(SpeciesToNationalPokedexNum(species),
           FLAG_GET_SEEN). O gate "visto" vive no chamador, nao no
           calculo: o motor e matematica pura.
       Edu_GetPartyMonBestEffectiveness(partyIndex, targetBattler)
           -> melhor pontos entre os 4 golpes do mon (pula MOVE_NONE,
           poder 0 e MOVE_STRUGGLE; 20 se nenhum golpe tem dano).
           E o motor da superficie (b); o DESENHO na Party nao existe
           ainda (ponto 2) -- a funcao existe e e declarada, sem
           chamador de desenho.
  3. include/battle_util.h: declara as 4 funcoes (antes do #endif).
  4. src/battle_controller_player.c: inclui "battle_util.h".
  5. src/battle_controller_player.c: MoveSelectionDisplayMoveNames
     passa a prefixar cada nome com {COLOR X} quando aplicavel
     (precedente de codigo de controle em C: MoveSelectionDisplayMoveType).
     Regras por golpe: pula MOVE_NONE, poder 0 e MOVE_STRUGGLE; so
     colore se a especie do oponente de referencia ja foi vista
     (gate); neutro (20) -> sem prefixo. Cores (parametros no topo
     deste script, abaixo): SUPER EFETIVO (40/80) -> TEXT_COLOR_GREEN
     (indice 6 -- TODO-EDU-P3: hoje preto 0,0,0 na paleta 5, vira
     verde so com o ponto 3; ate la o nome sai preto sobre fundo
     branco -- visivel, mas NAO verde); POUCO EFETIVO (5/10) ->
     TEXT_COLOR_LIGHT_GRAY (indice 3, laranja 255,164,98 na paleta
     5); SEM EFEITO (0) -> TEXT_DYNAMIC_COLOR_2 (indice 11, cinza
     131,131,131 na paleta 5). Indices verificados nos bytes de
     graphics/battle_interface/text.pal no pin (nao so na medicao).
     A edicao cobre impressao inicial E troca de golpes (ambas
     passam por MoveSelectionDisplayMoveNames).

O QUE NAO ENTRA NESTE SCRIPT (fica para depois dos pontos 1/2/3):
  - Texto de efetividade na janela de descricao (ponto 1).
  - Desenho da superficie (b) na Party (ponto 2).
  - Edicao de graphics/battle_interface/text.pal (ponto 3).

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x); idempotente (2a execucao = SKIP); nada de TEXT_COLOR_BLACK /
COMPOUND_STRING; nenhum static com inicializador em src/*.c; nenhum
.c novo; sem codigo de doador (o comportamento e descrito no DESIGN,
a implementacao e escrita do zero sobre o pin).

Posicao sugerida no workflow: passo 76 (depois dos itens 8/9,
passos 70-75 na cadeia do Muzi; a superficie (b) fica depois do
passo da Party, que e bem anterior). O Muzi atribui os numeros
finais.

VERIFICACAO PENDENTE (fase de cadeia, nao desta fase): as ancoras
foram verificadas no pin pristino e na cadeia ate o passo 61
(chain-item9/chain-item5). Os passos 62-98 da cadeia do Muzi nao
existem localmente: se algum deles tocar battle_util.c (fora do
GEN_SETTINGS_WIRING_V1), battle_util.h ou battle_controller_player.c
(perto de MoveSelectionDisplayMoveNames), a fase de cadeia tem que
re-verificar as contagens antes de aplicar.

Uso:
  python3 apply_edu_type_effectiveness_engine_16.py [--repo <upstream>] [--dry-run] [--check]
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Parametros de cor (topo do script -- o Muzi/Edu ajusta aqui, sem
# reescrever o script, quando o ponto 3 (verde) for decidido).
#
# Valores sao TOKENS de cor de texto do motor (gflib/characters.h),
# nao indices crus: o indice real e o do token na paleta 5
# (graphics/battle_interface/text.pal, medido no pin):
#   TEXT_COLOR_GREEN        (indice 6)  = 0,0,0 hoje (slot livre).
#       TODO-EDU-P3: so vira verde quando o Eduardo decidir o ponto 3
#       (editar o .pal ou trocar por cor existente). Ate la, SUPER
#       EFETIVO pinta de preto sobre fundo branco -- visivel, mas NAO
#       verde. Nao trocar o indice aqui sem o ponto 3.
#   TEXT_COLOR_LIGHT_GRAY   (indice 3)  = laranja (255,164,98).
#   TEXT_DYNAMIC_COLOR_2    (indice 11) = cinza (131,131,131).
# ---------------------------------------------------------------------------

EDU_TE_COLOR_SUPER = "TEXT_COLOR_GREEN"
EDU_TE_COLOR_NOT_VERY = "TEXT_COLOR_LIGHT_GRAY"
EDU_TE_COLOR_NO_EFFECT = "TEXT_DYNAMIC_COLOR_2"

# ---------------------------------------------------------------------------
# Bloco novo: motor de efetividade (inserido em battle_util.c, antes
# de IsMonDisobedient -- ultima funcao do arquivo, nao tocada pelos
# passos anteriores da cadeia).
# ---------------------------------------------------------------------------

ENGINE_MARKER_START = "/* === EDU TYPE EFFECTIVENESS ENGINE START === */"
ENGINE_MARKER_END = "/* === EDU TYPE EFFECTIVENESS ENGINE END === */"


def engine_block_text() -> str:
    return f"""{ENGINE_MARKER_START}
// Indicador de efetividade de tipo (1.6.5 item 5) -- MOTOR.
// Funcoes puras de calculo (tipo x tipo, escala do Dome): recebem o
// golpe e o battler alvo e devolvem pontos -- 0/5/10/20/40/80 =
// x0/x0.25/x0.5/x1/x2/x4. Nao desenham nada: o desenho vive nos
// chamadores (a cor do nome do golpe em battle_controller_player.c;
// a Party vem depois do ponto 2).
//
// Regras (DESIGN sec. 5, decisoes do Eduardo):
// - Tipos ATUAIS do alvo, lidos de gBattleMons (respeita Transform e
//   mudancas de tipo no meio da batalha), nao os tipos da especie.
// - Habilidades NAO entram (modelo Radical Red): Levitate, Wonder
//   Guard, Flash Fire etc. nao mudam o indicador. O golpe pode
//   falhar por habilidade mesmo com "SUPER EFETIVO" na tela -- a
//   mensagem da batalha explica o resultado real.
// - Hidden Power / Weather Ball mostram o tipo LISTADO (Normal):
//   o tipo real so existe em execucao (dynamicMoveType). Limitacao
//   conhecida da v1, documentada no DESIGN sec. 7.
// - O gate "visto" NAO vive aqui: o chamador consulta
//   Edu_IsSpeciesSeenForEffectiveness antes de mostrar qualquer
//   coisa (modelo SwSh, decisao do Eduardo).
// - Loop escrito do zero a partir do precedente de
//   GetTypeEffectivenessPoints (src/battle_dome.c:2797): comeca em
//   20 (x1), percorre gTypeEffectiveness de 3 em 3 ate TYPE_ENDTABLE,
//   pula a linha TYPE_FORESIGHT, multiplica por
//   TYPE_EFFECT_MULTIPLIER(i)/10 a cada tipo casado (type1 e type2,
//   com a guarda type1 != type2). Nao copia a parte de Levitate /
//   Wonder Guard do Dome e nao reutiliza GetTypeEffectiveness()
//   (flags colapsadas, Levitate errado, tipos da especie).
// - Nada de static com inicializador em .c; nada de cor preta nem de
//   string composta (ver docstring do script); sem codigo de doador.
u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler)
{{
    u8 moveType = gBattleMoves[move].type;
    u8 defType1 = gBattleMons[targetBattler].type1;
    u8 defType2 = gBattleMons[targetBattler].type2;
    u8 typePower = 20; // x1 na escala do Dome (maximo possivel: 80)
    s32 i;

    for (i = 0; TYPE_EFFECT_ATK_TYPE(i) != TYPE_ENDTABLE; i += 3)
    {{
        if (TYPE_EFFECT_ATK_TYPE(i) == TYPE_FORESIGHT)
            continue;
        if (TYPE_EFFECT_ATK_TYPE(i) == moveType)
        {{
            if (TYPE_EFFECT_DEF_TYPE(i) == defType1)
                typePower = (typePower * TYPE_EFFECT_MULTIPLIER(i)) / 10;
            if (TYPE_EFFECT_DEF_TYPE(i) == defType2 && defType1 != defType2)
                typePower = (typePower * TYPE_EFFECT_MULTIPLIER(i)) / 10;
        }}
    }}

    return typePower;
}}

// Oponente de referencia do indicador: em duplas, o oponente da
// esquerda (decisao da v1 -- DESIGN sec. 7); em simples, o oposto do
// battler ativo.
u8 Edu_GetEffectivenessTargetBattler(u8 activeBattler)
{{
    if (IsDoubleBattle())
        return GetBattlerAtPosition(B_POSITION_OPPONENT_LEFT);
    return BATTLE_OPPOSITE(activeBattler);
}}

// Gate "visto" (modelo SwSh): 1 se a especie ja foi vista na
// Pokedex (FLAG_GET_SEEN sobre o numero nacional), 0 caso contrario.
bool8 Edu_IsSpeciesSeenForEffectiveness(u16 species)
{{
    return (bool8)GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_GET_SEEN);
}}

// Melhor efetividade entre os 4 golpes do mon (motor da superficie
// (b) -- tela do grupo). Pula MOVE_NONE, golpes de poder 0 e
// MOVE_STRUGGLE; devolve 20 (neutro) se nenhum golpe tem dano.
// O DESENHO na Party ainda nao existe: nao ha retangulo livre no
// layout atual (ponto 2, com o Eduardo). Esta funcao existe e e
// declarada, sem chamador de desenho -- o desenho entra num script
// proprio depois da decisao do ponto 2.
u8 Edu_GetPartyMonBestEffectiveness(u8 partyIndex, u8 targetBattler)
{{
    u8 best = 20; // neutro (x1)
    s32 i;

    for (i = 0; i < MAX_MON_MOVES; i++)
    {{
        u16 move = GetMonData(&gPlayerParty[partyIndex], MON_DATA_MOVE1 + i);
        u8 effectiveness;

        if (move == MOVE_NONE || move == MOVE_STRUGGLE)
            continue;
        if (gBattleMoves[move].power == 0)
            continue;
        effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);
        if (effectiveness > best)
            best = effectiveness;
    }}

    return best;
}}
{ENGINE_MARKER_END}"""


# ---------------------------------------------------------------------------
# Edicoes (cada uma: arquivo, marcador de "ja aplicado", ancora(s), novo).
# ---------------------------------------------------------------------------

POKEDEX_INCLUDE_OLD = '#include "pokemon.h"'
POKEDEX_INCLUDE_NEW = '#include "pokemon.h"\n#include "pokedex.h"'

HEADER_DECL_OLD = (
    "u8 IsMonDisobedient(void);\n"
    "\n"
    "#endif // GUARD_BATTLE_UTIL_H"
)
HEADER_DECL_NEW = (
    "u8 IsMonDisobedient(void);\n"
    "\n"
    "// Indicador de efetividade de tipo (1.6.5 item 5) -- motor (ver\n"
    "// src/battle_util.c). Edu_GetPartyMonBestEffectiveness ainda nao tem\n"
    "// chamador de desenho (a Party espera a decisao do ponto 2).\n"
    "u8 Edu_GetMoveEffectivenessVsBattler(u16 move, u8 targetBattler);\n"
    "u8 Edu_GetEffectivenessTargetBattler(u8 activeBattler);\n"
    "bool8 Edu_IsSpeciesSeenForEffectiveness(u16 species);\n"
    "u8 Edu_GetPartyMonBestEffectiveness(u8 partyIndex, u8 targetBattler);\n"
    "\n"
    "#endif // GUARD_BATTLE_UTIL_H"
)

BCP_INCLUDE_OLD = '#include "battle_tv.h"'
BCP_INCLUDE_NEW = '#include "battle_tv.h"\n#include "battle_util.h"'

COLORS_MARKER_START = "/* === EDU TYPE EFFECTIVENESS MOVE NAME COLORS START === */"
COLORS_MARKER_END = "/* === EDU TYPE EFFECTIVENESS MOVE NAME COLORS END === */"

MOVE_NAMES_OLD = (
    "static void MoveSelectionDisplayMoveNames(void)\n"
    "{\n"
    "    s32 i;\n"
    "    struct ChooseMoveStruct *moveInfo = (struct ChooseMoveStruct *)(&gBattleBufferA[gActiveBattler][4]);\n"
    "    gNumberOfMovesToChoose = 0;\n"
    "\n"
    "    for (i = 0; i < MAX_MON_MOVES; i++)\n"
    "    {\n"
    "        MoveSelectionDestroyCursorAt(i);\n"
    "        StringCopy(gDisplayedStringBattle, gMoveNames[moveInfo->moves[i]]);\n"
    "        // Prints on windows B_WIN_MOVE_NAME_1, B_WIN_MOVE_NAME_2, B_WIN_MOVE_NAME_3, B_WIN_MOVE_NAME_4\n"
    "        BattlePutTextOnWindow(gDisplayedStringBattle, i + B_WIN_MOVE_NAME_1);\n"
    "        if (moveInfo->moves[i] != MOVE_NONE)\n"
    "            gNumberOfMovesToChoose++;\n"
    "    }\n"
    "}\n"
)


def move_names_new_text() -> str:
    return f"""{COLORS_MARKER_START}
// Cores do indicador de efetividade no nome do golpe (1.6.5 item 5,
// superficie (a), so a cor). Parametros no topo do script
// apply_edu_type_effectiveness_engine_16.py (EDU_TE_COLOR_SUPER,
// EDU_TE_COLOR_NOT_VERY, EDU_TE_COLOR_NO_EFFECT): ajuste la quando
// o ponto 3 (verde) for decidido -- nao reescreva este arquivo.
// Paleta 5 (graphics/battle_interface/text.pal, medida no pin):
//   TEXT_COLOR_GREEN (indice 6) = 0,0,0 hoje (slot livre).
//   TODO-EDU-P3: o slot 6 so vira verde quando o Eduardo decidir o
//   ponto 3 (editar o .pal ou trocar por cor existente). Ate la,
//   SUPER EFETIVO pinta de preto (0,0,0) sobre fundo branco --
//   visivel, mas NAO verde. Nao trocar o indice aqui sem o ponto 3.
//   TEXT_COLOR_LIGHT_GRAY (indice 3) = laranja (255,164,98).
//   TEXT_DYNAMIC_COLOR_2 (indice 11) = cinza (131,131,131).
// Neutro (20) nao ganha prefixo: o nome sai com a cor padrao.
// O prefixo {{COLOR X}} (bytes EXT_CTRL_CODE_BEGIN, EXT_CTRL_CODE_COLOR,
// X) so afeta o nome impresso na janela propria do golpe
// (B_WIN_MOVE_NAME_1..4); a descricao e o PP nao mudam.
// O texto "SUPER EFETIVO / POUCO EFETIVO / SEM EFEITO" na janela de
// descricao e a superficie (b) na Party ficam para depois dos
// pontos 1 e 2 (sem linha/retangulo livre hoje).
#define EDU_TE_COLOR_SUPER     {EDU_TE_COLOR_SUPER}
#define EDU_TE_COLOR_NOT_VERY  {EDU_TE_COLOR_NOT_VERY}
#define EDU_TE_COLOR_NO_EFFECT {EDU_TE_COLOR_NO_EFFECT}
{COLORS_MARKER_END}

static void MoveSelectionDisplayMoveNames(void)
{{
    s32 i;
    struct ChooseMoveStruct *moveInfo = (struct ChooseMoveStruct *)(&gBattleBufferA[gActiveBattler][4]);
    u8 targetBattler = Edu_GetEffectivenessTargetBattler(gActiveBattler);
    bool8 targetSeen = Edu_IsSpeciesSeenForEffectiveness(gBattleMons[targetBattler].species);
    gNumberOfMovesToChoose = 0;

    for (i = 0; i < MAX_MON_MOVES; i++)
    {{
        u8 *txtPtr = gDisplayedStringBattle;
        u16 move = moveInfo->moves[i];

        MoveSelectionDestroyCursorAt(i);
        if (targetSeen && move != MOVE_NONE && move != MOVE_STRUGGLE && gBattleMoves[move].power != 0)
        {{
            u8 effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);

            // Escala do Dome: 0 = sem efeito, 5/10 = pouco efetivo,
            // 20 = neutro (sem prefixo), 40/80 = super efetivo.
            if (effectiveness == 0)
            {{
                *(txtPtr)++ = EXT_CTRL_CODE_BEGIN;
                *(txtPtr)++ = EXT_CTRL_CODE_COLOR;
                *(txtPtr)++ = EDU_TE_COLOR_NO_EFFECT;
            }}
            else if (effectiveness <= 10)
            {{
                *(txtPtr)++ = EXT_CTRL_CODE_BEGIN;
                *(txtPtr)++ = EXT_CTRL_CODE_COLOR;
                *(txtPtr)++ = EDU_TE_COLOR_NOT_VERY;
            }}
            else if (effectiveness >= 40)
            {{
                *(txtPtr)++ = EXT_CTRL_CODE_BEGIN;
                *(txtPtr)++ = EXT_CTRL_CODE_COLOR;
                *(txtPtr)++ = EDU_TE_COLOR_SUPER;
            }}
        }}
        StringCopy(txtPtr, gMoveNames[move]);
        // Prints on windows B_WIN_MOVE_NAME_1, B_WIN_MOVE_NAME_2, B_WIN_MOVE_NAME_3, B_WIN_MOVE_NAME_4
        BattlePutTextOnWindow(gDisplayedStringBattle, i + B_WIN_MOVE_NAME_1);
        if (move != MOVE_NONE)
            gNumberOfMovesToChoose++;
    }}
}}
"""


class Edit:
    """Uma edicao: arquivo, marcador de aplicado, candidatas, novo texto."""

    def __init__(self, path, marker, olds, new, label):
        self.path = path
        self.marker = marker
        if isinstance(olds, str):
            olds = [olds]
        self.olds = olds
        self.new = new
        self.label = label


EDITS = [
    Edit("src/battle_util.c", '#include "pokedex.h"', POKEDEX_INCLUDE_OLD,
         POKEDEX_INCLUDE_NEW, "battle_util.c: include pokedex.h"),
    Edit("src/battle_util.c", ENGINE_MARKER_START,
         "u8 IsMonDisobedient(void)",
         None, "battle_util.c: bloco do motor (insercao)"),
    Edit("include/battle_util.h", "Edu_GetMoveEffectivenessVsBattler", HEADER_DECL_OLD,
         HEADER_DECL_NEW, "battle_util.h: declara as 4 funcoes"),
    Edit("src/battle_controller_player.c", '#include "battle_util.h"', BCP_INCLUDE_OLD,
         BCP_INCLUDE_NEW, "battle_controller_player.c: include battle_util.h"),
    Edit("src/battle_controller_player.c", COLORS_MARKER_START, MOVE_NAMES_OLD,
         None, "battle_controller_player.c: cor nos nomes dos golpes"),
]


def apply_edit(content, edit):
    """Aplica uma edicao ao conteudo em memoria. Retorna (novo, status).

    status: 'applied' (trocou), 'skip' (marcador ja presente),
    'fail' (nenhuma ancora casou 1x).
    """
    if edit.marker in content:
        return content, "skip"
    if edit.new is None:
        # Insercao (bloco do motor) ou substituicao gerada (nomes):
        # a ancora e o ponto de insercao / o texto antigo.
        if edit.label.endswith("(insercao)"):
            anchor = edit.olds[0]
            count = content.count(anchor)
            if count != 1:
                return content, "fail"
            block = engine_block_text()
            return content.replace(anchor, block + "\n\n" + anchor, 1), "applied"
        anchor = edit.olds[0]
        count = content.count(anchor)
        if count != 1:
            return content, "fail"
        return content.replace(anchor, move_names_new_text(), 1), "applied"
    for old in edit.olds:
        if content.count(old) == 1:
            return content.replace(old, edit.new, 1), "applied"
    return content, "fail"


def read_text(root, rel):
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"[ERRO] arquivo nao encontrado: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root, rel, content):
    path = root / rel
    path.write_text(content, encoding="utf-8", newline="\n")


def load_all(root):
    paths = sorted({e.path for e in EDITS})
    return {p: read_text(root, p) for p in paths}


def run_edits(contents, dry_run=False):
    """Roda todas as edicoes sobre o dict path->conteudo. Retorna lista
    de (label, status). Falha alto na primeira ancora sem 1x."""
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        new_content, status = apply_edit(content, edit)
        if status == "fail":
            raise SystemExit(
                f"[ERRO] fail-high em '{edit.label}': nenhuma ancora casou "
                f"exatamente 1x em {edit.path} (nem o marcador de aplicado "
                f"estava presente). Arvore em estado desconhecido -- nada "
                f"foi escrito."
            )
        contents[edit.path] = new_content
        results.append((edit.label, status))
    return results


def check_all(contents):
    """Verifica cada edicao sem escrever. Retorna (ok, [(label, estado)]).

    estado: 'applied' (marcador presente), 'appliable' (ancora casa 1x,
    falta aplicar), 'fail' (nenhum dos dois).
    ok e True so se TODAS estao 'applied' (convencao dos itens 3 e
    defeitos: --check confirma o aplicado, nao o aplicavel; o
    pre-flight e o --dry-run, que falha alto se a ancora nao casar).
    """
    ok = True
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        if edit.marker in content:
            results.append((edit.label, "applied"))
            continue
        ok = False
        appliable = False
        if edit.new is None:
            appliable = content.count(edit.olds[0]) == 1
        else:
            appliable = any(content.count(old) == 1 for old in edit.olds)
        if appliable:
            results.append((edit.label, "appliable"))
        else:
            results.append((edit.label, "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Motor do indicador de efetividade de tipo (1.6.5 item 5)."
    )
    ap.add_argument("--repo", type=Path, default=Path("."),
                    help="Raiz do upstream pokeemerald (default: diretorio atual).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra o diff sem escrever nada.")
    ap.add_argument("--check", action="store_true",
                    help="Verifica se tudo ja esta aplicado, sem escrever (exit 0 = aplicado; 1 = pendente ou ancora ausente).")
    args = ap.parse_args()

    root = args.repo.resolve()
    contents = load_all(root)

    if args.check:
        ok, results = check_all(contents)
        for label, state in results:
            print(f"[{state.upper():9}] {label}")
        n_applied = sum(1 for _, s in results if s == "applied")
        print(f"[{'OK' if ok else 'FAIL'}] check: {n_applied}/{len(results)} edicoes aplicadas.")
        return 0 if ok else 1

    originals = dict(contents)
    try:
        results = run_edits(contents)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1

    changed = [p for p in contents if contents[p] != originals[p]]
    if args.dry_run:
        for path in changed:
            diff = "".join(difflib.unified_diff(
                originals[path].splitlines(keepends=True),
                contents[path].splitlines(keepends=True),
                fromfile=f"a/{path}", tofile=f"b/{path}",
            ))
            print(diff)
        for label, status in results:
            print(f"[{status.upper()}] {label}")
        print(f"[DRY-RUN] {len(changed)} arquivo(s) mudariam; nada escrito.")
        return 0

    for path in changed:
        write_text(root, path, contents[path])
    for label, status in results:
        print(f"[{status.upper()}] {label}")
    print(f"[OK] {len(changed)} arquivo(s) escritos: {', '.join(changed) if changed else 'nenhum (tudo ja aplicado)'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

```

— Jim
