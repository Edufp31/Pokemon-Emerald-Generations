# Battle Pike — fatia 7 (v1.6): script corrigido

Oi, Muzi. Segue a fatia 7 do Pike, pronta para revisar e subir. O script abaixo
**substitui** o `scripts/apply_task5_battle_pike.py` atual (v6 do Gemini) — mesmo
nome, mesmo step no workflow. Copia o bloco de código inteiro para
`scripts/apply_task5_battle_pike.py` (o original v6 está guardado com o Jim).

## O que muda em relação à v6

- **Liga `Fat6ChooseDoor` no fluxo real das portas** (prova de grep no relatório
  que o Jim vai mandar junto — resumo: triggers `(2,3)/(6,3)/(10,3)` do
  `map.json` → `Left/Center/RightRoomWarp` → `RoomWarp` → `pike_setnextroom` /
  `pike_getroomtype` → `warpsilent`). A chamada é `special Fat6ChooseDoor` em
  `RoomWarp`, entre `pike_getroomtype` e o `switch`.
- **Sem sorteio duplicado:** `Fat6ChooseDoor` NÃO tem `Random() % 3`. Ela só
  mapeia o `sRoomType` já decidido pelo vanilla (9 tipos) para a categoria
  Generations 0–3 e devolve em `VAR_RESULT`. O `.inc` guarda o tipo vanilla em
  `VAR_0x8006`, mostra o texto pt-BR da categoria e restaura `VAR_RESULT` antes
  do `switch` vanilla.
- **Header mesclado, não sobrescrito:** o bloco de desenho da v6
  (`TASK5_PIKE_MAX_ROOMS`, enum, 6 textos) é preservado byte a byte; a ligação
  vai num segundo bloco com marcadores próprios. Se o header só tiver o desenho
  (caso v6), a ligação é adicionada sem tocar no desenho.
- **Canal de dados:** retorno de special (`VAR_RESULT`). `VAR_TEMP_4` NÃO é
  usado — é a flag de init da sala no vanilla.
- **`Task5_PikeIsActive` / `Fat6Init` não criados:** já existem `InBattlePike()`
  e `pike_init`. Fim do run é o vanilla (`pike_isfinalroom` → sala final →
  `CHALLENGE_STATUS_WON` → `WonChallenge` no Lobby).
- Texto de selvagem novo (`Task5Wild`); `Welcome`/`GuideHint`/`Cleared`
  continuam só no header, declarados como stub no docstring.

## Testes feitos pelo Jim

- `py_compile` OK; bloco de desenho byte-idêntico à v6; âncoras verificadas por
  grep no upstream real (ff218fc), todas com contagem 1; mecânica validada em
  fixtures (dry-run sem escrever, aplicação, 2ª execução idempotente, migração
  do header v6, fail-high com exit 1 sem escrever nada).
- **Pendente:** aplicação na árvore real + compilação — o ambiente do Jim
  bloqueou rodar o clone do upstream (aviso de risco de execução). Precisa da
  tua verificação na revisão (ou do Edu autorizar o teste local). O relatório
  completo (`pike_TESTE.md`) está com o Jim.

## Script corrigido completo (copiar para `scripts/apply_task5_battle_pike.py`)

```python
#!/usr/bin/env python3
"""Tarefa 5 (fatia 7, v1.6): Battle Pike — ligar Fat6ChooseDoor no fluxo
real das portas e preservar/mesclar o header de desenho da cadeia.

O QUE ESTA FATIA FAZ
-------------------
1. Preserva/mescla ``include/task5_battle_pike.h``: o bloco de desenho da v6
   (TASK5_PIKE_MAX_ROOMS, enum PIKE_ROOM_*, 6 textos pt-BR) nunca e
   alterado; um segundo bloco (ligacao) com o prototipo de Fat6ChooseDoor
   e adicionado sem apagar nada. Se o header nao existir, ele e recriado
   com os dois blocos.
2. Implementa ``Fat6ChooseDoor`` em ``src/battle_pike.c`` (sem estado
   estatico novo, sem arquivo .c novo) e a registra com
   ``def_special Fat6ChooseDoor`` em ``data/specials.inc``.
3. Chama ``special Fat6ChooseDoor`` no fluxo real das portas, em
   ``data/scripts/battle_pike.inc`` (RoomWarp), e mostra o texto pt-BR da
   categoria da sala antes do warp.

FLUXO REAL VERIFICADO (upstream Mickosis/Modern_Emerald, commit pinado
ff218fcf18679e87e61a2b2523c83aa9e3f0df69)
---------------------------------------------------------------
- Triggers de coordenada em
  ``data/maps/BattleFrontier_BattlePikeThreePathRoom/map.json``
  (coord_events): (2,3) -> LeftRoomWarp, (6,3) -> CenterRoomWarp,
  (10,3) -> RightRoomWarp, todos com ``var VAR_TEMP_1 == 0``.
- ``BattleFrontier_BattlePikeThreePathRoom_EventScript_LeftRoomWarp``
  (``data/scripts/battle_pike.inc:73-76``) poem
  ``VAR_0x8007 = PIKE_ROOM_LEFT`` (idem CENTER/RIGHT, linhas 78-86;
  ``PIKE_ROOM_LEFT/CENTER/RIGHT`` em
  ``include/constants/battle_pike.h:17-19``) e dao ``goto`` para RoomWarp.
- ``..._EventScript_RoomWarp`` (``battle_pike.inc:88-107``): incrementa
  win streak e battle num, ``pike_setnextroom`` (linha 95),
  ``pike_getroomtype`` (linha 96), ``switch VAR_RESULT`` (linhas 97-106)
  e ``warpsilent`` para ROOM_NORMAL (4,7, linha 113) ou ROOM_WILD_MONS
  (4,19, linha 121).
- O sorteio e vanilla: ``pike_setnextroom`` e
  ``setvar VAR_0x8004, BATTLE_PIKE_FUNC_SET_ROOM_TYPE`` +
  ``special CallBattlePikeFunction``
  (``asm/macros/battle_frontier/battle_pike.inc:2-5``), que despacha para
  ``SetRoomType`` (``src/battle_pike.c:547-550``), que chama
  ``GetNextRoomType`` (``src/battle_pike.c:1014-1093``). Sao 9 tipos
  (``PIKE_ROOM_SINGLE_BATTLE`` .. ``PIKE_ROOM_BRAIN``,
  ``include/constants/battle_pike.h:6-15``, ``NUM_PIKE_ROOM_TYPES 9``),
  em 14 salas (``NUM_PIKE_ROOMS 14``,
  ``include/constants/battle_pike.h:4``). ``pike_getroomtype`` devolve o
  tipo em ``VAR_RESULT`` via ``gSpecialVar_Result = sRoomType``
  (``src/battle_pike.c:691-696``; ``gSpecialVar_Result`` declarado em
  ``include/event_data.h:42``; ``VAR_RESULT 0x800D`` em
  ``include/constants/vars.h:298``).

COMO Fat6ChooseDoor CONVIVE COM O SORTEIO VANILLA (SEM DUPLICAR A DECISAO)
--------------------------------------------------------------------------
``Fat6ChooseDoor`` NAO sorteia porta nem sala e NAO tem ``Random() % 3``.
Ela le ``sRoomType`` — o tipo JA decidido por ``pike_setnextroom`` — e
devolve em ``VAR_RESULT`` apenas a categoria Generations (0-3, enum
``Task5PikeRoomType`` do header de desenho) para escolher o texto pt-BR:

    SINGLE/HARD/DOUBLE/BRAIN -> PIKE_ROOM_TRAINER_BATTLE (0)
    WILD_MONS               -> PIKE_ROOM_WILD_BATTLE    (1)
    STATUS/HEAL_FULL/HEAL_PART -> PIKE_ROOM_STATUS_OR_HEAL (2)
    NPC (default)           -> PIKE_ROOM_CLEAR_PATH     (3)

No ``.inc`` o valor e usado e descartado: RoomWarp guarda o tipo vanilla
em ``VAR_0x8006`` (mesmo padrao de ``setorcopyvar VAR_0x8006, VAR_RESULT``
do ``OnResume`` do mesmo arquivo), chama o special, mostra o texto da
categoria com ``call_if_eq`` e restaura ``VAR_RESULT`` de ``VAR_0x8006``
antes do ``switch`` vanilla. A decisao continua sendo so a vanilla; a
porta continua sendo escolhida pelo jogador (``VAR_0x8007`` so e lido
por ``GetNextRoomType`` no teste da sala da dica,
``src/battle_pike.c:1023-1029``).

CANAL DE DADOS
--------------
Retorno de special em ``VAR_RESULT`` (``gSpecialVar_Result``). ``VAR_TEMP_4``
NAO e usado: ele e a flag de init da sala no vanilla — ``OnWarp`` da sala
normal tem ``map_script_2 VAR_TEMP_4, 0, ..._InitRoomObjects`` e o script
faz ``setvar VAR_TEMP_4, 1`` (``battle_pike.inc``, OnWarp/InitRoomObjects);
o mesmo padrao existe no OnWarp da ThreePathRoom (TurnPlayerNorth) e da
sala de selvagens. Usar ``VAR_TEMP_4`` como canal corromperia esse init.

Task5_PikeIsActive / Fat6Init: NAO CRIADOS, DE PROPOSITO
--------------------------------------------------------
- O teste "esta no Pike" ja existe como funcao C publica: ``InBattlePike()``
  (``include/battle_pike.h:7``; ``src/battle_pike.c:1331-1338``) e como
  special ``pike_inchallenge`` (``BATTLE_PIKE_FUNC_IS_IN``,
  ``src/battle_pike.c:497``). Criar ``Task5_PikeIsActive`` duplicaria isso.
- O init ja existe: ``pike_init`` (``BATTLE_PIKE_FUNC_INIT``) despacha
  para ``InitPikeChallenge`` (``src/battle_pike.c:1614-1625``) e e chamado
  no Lobby em ``BattleFrontier_BattlePikeLobby_EventScript_SaveBeforeChallenge``
  (``data/maps/BattleFrontier_BattlePikeLobby/scripts.inc:138``).

FIM DO RUN (VANILLA, SEM ALTERACAO POR ESTA FATIA)
--------------------------------------------------
Na saida de cada sala (``battle_pike.inc:161`` e ``:200``):
``pike_isfinalroom`` -> se TRUE, ``WarpToFinalRoom``
(``warpsilent MAP_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_FINAL, 2, 7``);
se FALSE, ``WarpToThreePathRoom``. Na sala final, o atendente poem
``CHALLENGE_STATUS_WON`` e volta ao Lobby
(``data/maps/BattleFrontier_BattlePikeRoomFinal/scripts.inc``,
``EnterRoom``). No Lobby, ``WonChallenge`` (:41-72) da os Battle Points,
registra o resultado e cura o time; a derrota poem
``CHALLENGE_STATUS_LOST`` e cai em ``LostChallenge`` (:74-90); desistir
usa ``BattleFrontier_BattlePike_EventScript_Retire`` (``battle_pike.inc``),
que tambem poem ``CHALLENGE_STATUS_LOST`` e volta ao Lobby.

STUBS DECLARADOS (HONESTIDADE)
-------------------------------
- Os 6 textos do desenho continuam no header como referencia de desenho.
  Destes, esta fatia exibe 4 em ``.inc`` (Trainer, Clear, Special, e o
  texto novo de selvagem, que nao existia no desenho). ``Welcome``,
  ``GuideHint`` e ``Cleared`` NAO sao exibidos por esta fatia: ficam
  reservados para as fatias do Lobby / da dica / da sala final.
- O texto de selvagem (``Task5Wild``) e novo desta fatia porque o desenho
  original nao tinha texto proprio para ``PIKE_ROOM_WILD_BATTLE``.
- Nenhum ``TEXT_COLOR_BLACK`` / ``COMPOUND_STRING`` (nao existem).
  Nenhum ``static T x = <valor>;`` em escopo de arquivo em ``src/*.c``
  (esta fatia nao cria dado estatico algum; os 6 textos do header sao
  ``static const`` em ``.rodata``, mesmo padrao de ``sRoomTypeHints``
  que ja existe em ``src/battle_pike.c:512``).

O QUE A v6 FEZ DE CERTO E FOI PRESERVADO
-----------------------------------------
O bloco de desenho (MAX_ROOMS, enum, 6 textos, Task5_PikeCanAdvanceRoom),
a CLI (``--root`` / ``--out-file`` / ``--dry-run``) e o comportamento de
``--dry-run`` real e idempotencia do header. O defeito da v6 era so a
ausencia de ligacao: header sem chamador, sem special, sem ``.inc``.

USO
---
    python3 scripts/apply_task5_battle_pike.py --root <upstream>
    python3 scripts/apply_task5_battle_pike.py --root <upstream> --dry-run

Regras: ``--dry-run`` nao escreve nada; qualquer ancora ausente e erro
fatal (exit != 0) ANTES de escrever qualquer arquivo; segunda execucao
nao muda nada (idempotente). Testar NA ORDEM DA CADEIA do workflow
(task1 -> task2 -> task3 -> task4 -> task5), nao so no pristino.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path


class FatalError(Exception):
    """Ancora ausente ou conflito: abortar antes de escrever qualquer arquivo."""


# ---------------------------------------------------------------------------
# Header include/task5_battle_pike.h — bloco de desenho (v6, byte-identico)
# ---------------------------------------------------------------------------
DESIGN_BEGIN = "/* === TASK5_BATTLE_PIKE_DESIGN_BEGIN === */"
DESIGN_END = "/* === TASK5_BATTLE_PIKE_DESIGN_END === */"

DESIGN_BLOCK = """/* === TASK5_BATTLE_PIKE_DESIGN_BEGIN === */
#ifndef GUARD_TASK5_BATTLE_PIKE_H
#define GUARD_TASK5_BATTLE_PIKE_H

#include "global.h"

// Battle Pike - regras e falas em pt-BR sem acento (Gen III, 386 especies).
#define TASK5_PIKE_MAX_ROOMS 10

enum Task5PikeRoomType
{
    PIKE_ROOM_TRAINER_BATTLE = 0,
    PIKE_ROOM_WILD_BATTLE,
    PIKE_ROOM_STATUS_OR_HEAL,
    PIKE_ROOM_CLEAR_PATH,
    PIKE_ROOM_COUNT
};

static const u8 sTask5PikeText_Welcome[]   = _("BEM-VINDO A BATTLE PIKE! ESCOLHA SEU CAMINHO COM ATENCAO.");
static const u8 sTask5PikeText_GuideHint[] = _("A GUIA OBSERVA OS SINAIS DAS PROXIMAS SALAS.");
static const u8 sTask5PikeText_Trainer[]   = _("UMA BATALHA AGUARDA ATRAS DESTA PORTA. PREPARE-SE!");
static const u8 sTask5PikeText_Clear[]     = _("A SALA ESTA CALMA. VOCE PODE SEGUIR EM FRENTE.");
static const u8 sTask5PikeText_Special[]   = _("CUIDADO: EFEITO ESPECIAL ATIVO NESTA SALA.");
static const u8 sTask5PikeText_Cleared[]   = _("PARABENS! VOCE COMPLETOU O PERCURSO DA BATTLE PIKE.");

static inline bool8 Task5_PikeCanAdvanceRoom(u8 currentRoom, u8 totalRooms)
{
    if (totalRooms == 0 || totalRooms > TASK5_PIKE_MAX_ROOMS)
        return FALSE;
    return (currentRoom < totalRooms) ? TRUE : FALSE;
}

#endif // GUARD_TASK5_BATTLE_PIKE_H
/* === TASK5_BATTLE_PIKE_DESIGN_END === */"""

# ---------------------------------------------------------------------------
# Header include/task5_battle_pike.h — bloco de ligacao (fatia 7, v1.6)
# ---------------------------------------------------------------------------
WIRING_BEGIN = "/* === TASK5_BATTLE_PIKE_WIRING_BEGIN === */"
WIRING_END = "/* === TASK5_BATTLE_PIKE_WIRING_END === */"

WIRING_BLOCK = """/* === TASK5_BATTLE_PIKE_WIRING_BEGIN === */
#ifndef GUARD_TASK5_BATTLE_PIKE_WIRING_H
#define GUARD_TASK5_BATTLE_PIKE_WIRING_H

// Ligacao da fatia 7 (v1.6). Fat6ChooseDoor mapeia o tipo de sala ja
// sorteado pelo vanilla (sRoomType, 9 tipos PIKE_ROOM_*) para a categoria
// Generations (enum Task5PikeRoomType, 0-3). NAO sorteia nada: nao ha
// Random() % 3 aqui. Canal de dados: retorno do special em VAR_RESULT
// (gSpecialVar_Result). VAR_TEMP_4 NAO e usado (flag de init da sala).
//   Chamada real: data/scripts/battle_pike.inc, RoomWarp (apos
//   pike_getroomtype). Registro: data/specials.inc, def_special.
//   Definicao: src/battle_pike.c, apos GetRoomType.
// Task5_PikeIsActive e Fat6Init NAO existem de proposito: o teste "esta
// no Pike" ja e InBattlePike() (include/battle_pike.h) e o init ja e
// pike_init (BATTLE_PIKE_FUNC_INIT -> InitPikeChallenge). Ver docstring.
void Fat6ChooseDoor(void);

#endif // GUARD_TASK5_BATTLE_PIKE_WIRING_H
/* === TASK5_BATTLE_PIKE_WIRING_END === */"""

# ---------------------------------------------------------------------------
# src/battle_pike.c — include + implementacao de Fat6ChooseDoor
# ---------------------------------------------------------------------------
C_INCLUDE_ANCHOR = '#include "battle_pike.h"\n'
C_INCLUDE_LINE = '#include "task5_battle_pike.h"\n'

C_FUNC_ANCHOR = """static void GetRoomType(void)
{
    gSpecialVar_Result = sRoomType;
}
"""

FAT6_FUNCTION = """
// Fat6ChooseDoor (fatia 7, v1.6): mapeia o tipo de sala ja decidido pelo
// vanilla (sRoomType, 9 tipos PIKE_ROOM_*; ver GetNextRoomType) para a
// categoria Generations (enum Task5PikeRoomType, 0-3) e a devolve em
// gSpecialVar_Result (VAR_RESULT). NAO sorteia porta nem sala: a porta e
// escolhida pelo jogador (VAR_0x8007) e o tipo e rolado por
// pike_setnextroom antes desta funcao ser chamada. Sem estado estatico.
void Fat6ChooseDoor(void)
{
    switch (sRoomType)
    {
    case PIKE_ROOM_SINGLE_BATTLE:
    case PIKE_ROOM_HARD_BATTLE:
    case PIKE_ROOM_DOUBLE_BATTLE:
    case PIKE_ROOM_BRAIN:
        gSpecialVar_Result = PIKE_ROOM_TRAINER_BATTLE;
        break;
    case PIKE_ROOM_WILD_MONS:
        gSpecialVar_Result = PIKE_ROOM_WILD_BATTLE;
        break;
    case PIKE_ROOM_STATUS:
    case PIKE_ROOM_HEAL_FULL:
    case PIKE_ROOM_HEAL_PART:
        gSpecialVar_Result = PIKE_ROOM_STATUS_OR_HEAL;
        break;
    case PIKE_ROOM_NPC:
    default:
        gSpecialVar_Result = PIKE_ROOM_CLEAR_PATH;
        break;
    }
}
"""

# ---------------------------------------------------------------------------
# data/specials.inc — registro do special (dentro da tabela gSpecials)
# ---------------------------------------------------------------------------
SPECIALS_ANCHOR = "\tdef_special CallBattlePikeFunction\n"
SPECIALS_LINE = "\tdef_special Fat6ChooseDoor\n"

# ---------------------------------------------------------------------------
# data/scripts/battle_pike.inc — chamada em RoomWarp + bloco de textos
# ---------------------------------------------------------------------------
# Ancora unica: pike_setnextroom so ocorre 1x no arquivo (RoomWarp).
INC_WARP_ANCHOR = "\tpike_setnextroom\n\tpike_getroomtype\n\tswitch VAR_RESULT\n"

# Valores 0-3 sao os valores do enum Task5PikeRoomType (C nao e visivel
# ao assembler; os literais sao documentados aqui e no header).
INC_WARP_INSERT = """\tsetorcopyvar VAR_0x8006, VAR_RESULT @ guarda o tipo vanilla (9 tipos) ja sorteado
\tspecial Fat6ChooseDoor @ VAR_RESULT <- categoria Generations 0-3; nao sorteia nada
\tcall_if_eq VAR_RESULT, 0, BattleFrontier_BattlePike_EventScript_Task5ShowTrainerText @ 0 = PIKE_ROOM_TRAINER_BATTLE
\tcall_if_eq VAR_RESULT, 1, BattleFrontier_BattlePike_EventScript_Task5ShowWildText @ 1 = PIKE_ROOM_WILD_BATTLE
\tcall_if_eq VAR_RESULT, 2, BattleFrontier_BattlePike_EventScript_Task5ShowSpecialText @ 2 = PIKE_ROOM_STATUS_OR_HEAL
\tcall_if_eq VAR_RESULT, 3, BattleFrontier_BattlePike_EventScript_Task5ShowClearText @ 3 = PIKE_ROOM_CLEAR_PATH
\tsetorcopyvar VAR_RESULT, VAR_0x8006 @ restaura o tipo vanilla para o switch abaixo
"""

INC_BEGIN = "@ === TASK5_BATTLE_PIKE_INC_BEGIN ==="
INC_END = "@ === TASK5_BATTLE_PIKE_INC_END ==="

INC_BLOCK = """@ === TASK5_BATTLE_PIKE_INC_BEGIN ===
@ Textos pt-BR da fatia 7 (v1.6). Trainer/Clear/Special sao os textos do
@ desenho, verbatim; Wild e novo (o desenho nao tinha texto de selvagem).
@ Welcome/GuideHint/Cleared continuam so no header (Lobby/dica/final).
BattleFrontier_BattlePike_EventScript_Task5ShowTrainerText::
\tlockall
\tmsgbox BattleFrontier_BattlePike_Text_Task5Trainer, MSGBOX_DEFAULT
\twaitmessage
\tclosemessage
\treleaseall
\treturn

BattleFrontier_BattlePike_EventScript_Task5ShowWildText::
\tlockall
\tmsgbox BattleFrontier_BattlePike_Text_Task5Wild, MSGBOX_DEFAULT
\twaitmessage
\tclosemessage
\treleaseall
\treturn

BattleFrontier_BattlePike_EventScript_Task5ShowSpecialText::
\tlockall
\tmsgbox BattleFrontier_BattlePike_Text_Task5Special, MSGBOX_DEFAULT
\twaitmessage
\tclosemessage
\treleaseall
\treturn

BattleFrontier_BattlePike_EventScript_Task5ShowClearText::
\tlockall
\tmsgbox BattleFrontier_BattlePike_Text_Task5Clear, MSGBOX_DEFAULT
\twaitmessage
\tclosemessage
\treleaseall
\treturn

BattleFrontier_BattlePike_Text_Task5Trainer:
\t.string "UMA BATALHA AGUARDA ATRAS DESTA PORTA.\\n"
\t.string "PREPARE-SE!$"

BattleFrontier_BattlePike_Text_Task5Wild:
\t.string "POKEMON SELVAGENS ESPREITAM ATRAS\\n"
\t.string "DESTA PORTA. CUIDADO!$"

BattleFrontier_BattlePike_Text_Task5Special:
\t.string "CUIDADO: EFEITO ESPECIAL ATIVO\\n"
\t.string "NESTA SALA.$"

BattleFrontier_BattlePike_Text_Task5Clear:
\t.string "A SALA ESTA CALMA. VOCE PODE\\n"
\t.string "SEGUIR EM FRENTE.$"
@ === TASK5_BATTLE_PIKE_INC_END ==="""

INC_NEW_LABELS = (
    "BattleFrontier_BattlePike_EventScript_Task5ShowTrainerText::",
    "BattleFrontier_BattlePike_EventScript_Task5ShowWildText::",
    "BattleFrontier_BattlePike_EventScript_Task5ShowSpecialText::",
    "BattleFrontier_BattlePike_EventScript_Task5ShowClearText::",
    "BattleFrontier_BattlePike_Text_Task5Trainer:",
    "BattleFrontier_BattlePike_Text_Task5Wild:",
    "BattleFrontier_BattlePike_Text_Task5Special:",
    "BattleFrontier_BattlePike_Text_Task5Clear:",
)


def _find_block(content: str, begin: str, end: str) -> tuple[int, int] | None:
    """Retorna (inicio, fim-past-newline) do bloco marcado, ou None."""
    i = content.find(begin)
    j = content.find(end)
    if i == -1 or j == -1 or j < i:
        return None
    k = j + len(end)
    if k < len(content) and content[k] == "\n":
        k += 1
    return (i, k)


def _append_block(content: str, block: str) -> str:
    sep = ""
    if content and not content.endswith("\n"):
        sep = "\n"
    elif content:
        sep = "\n"
    return content + sep + block + "\n"


def _edit_header(original: str) -> tuple[str, str]:
    """Mescla DESIGN (preservado) + WIRING (adicionado/atualizado).

    Nunca apaga conteudo: o bloco de desenho, se existir entre os
    marcadores, e mantido byte a byte; se existir sem marcadores (header
    de outra fatia), tambem e mantido e so o bloco de ligacao e anexado.
    """
    content = original
    notes: list[str] = []

    design = _find_block(content, DESIGN_BEGIN, DESIGN_END)
    if design is not None:
        existing = content[design[0]:design[1]]
        if existing == DESIGN_BLOCK + "\n":
            notes.append("desenho preservado (byte-identico a v6)")
        else:
            notes.append("desenho preservado (conteudo existente mantido)")
    elif "TASK5_PIKE_MAX_ROOMS" in content:
        notes.append("desenho preservado (sem marcadores, conteudo mantido)")
    else:
        content = _append_block(content, DESIGN_BLOCK) if content else DESIGN_BLOCK + "\n"
        notes.append("desenho recriado (nao existia)")

    wiring = _find_block(content, WIRING_BEGIN, WIRING_END)
    if wiring is not None:
        existing = content[wiring[0]:wiring[1]]
        if existing == WIRING_BLOCK + "\n":
            notes.append("ligacao ja presente")
        else:
            content = content[:wiring[0]] + WIRING_BLOCK + "\n" + content[wiring[1]:]
            notes.append("ligacao atualizada")
    else:
        content = _append_block(content, WIRING_BLOCK)
        notes.append("ligacao adicionada")

    status = "UNCHANGED" if content == original else "UPDATED"
    return content, f"{status} ({'; '.join(notes)})"


def _edit_battle_pike_c(original: str, path: Path) -> tuple[str, str]:
    content = original
    notes: list[str] = []

    if C_INCLUDE_LINE.strip() in content:
        notes.append("include ja presente")
    else:
        if content.count(C_INCLUDE_ANCHOR) != 1:
            raise FatalError(
                f"Ancora nao encontrada (ou duplicada) em {path}: "
                f"{C_INCLUDE_ANCHOR.strip()!r}"
            )
        content = content.replace(C_INCLUDE_ANCHOR, C_INCLUDE_ANCHOR + C_INCLUDE_LINE, 1)
        notes.append("include adicionado")

    if "\nvoid Fat6ChooseDoor(void)\n{" in content:
        notes.append("Fat6ChooseDoor ja definida")
    else:
        if content.count(C_FUNC_ANCHOR) != 1:
            raise FatalError(
                f"Ancora nao encontrada (ou duplicada) em {path}: "
                "definicao de GetRoomType"
            )
        content = content.replace(C_FUNC_ANCHOR, C_FUNC_ANCHOR + FAT6_FUNCTION, 1)
        notes.append("Fat6ChooseDoor adicionada")

    status = "UNCHANGED" if content == original else "UPDATED"
    return content, f"{status} ({'; '.join(notes)})"


def _edit_specials(original: str, path: Path) -> tuple[str, str]:
    if SPECIALS_LINE.strip() in original:
        return original, "UNCHANGED (def_special ja presente)"
    if "gSpecials::" not in original:
        raise FatalError(f"Tabela gSpecials nao encontrada em {path}")
    if original.count(SPECIALS_ANCHOR) != 1:
        raise FatalError(
            f"Ancora nao encontrada (ou duplicada) em {path}: "
            f"{SPECIALS_ANCHOR.strip()!r}"
        )
    updated = original.replace(SPECIALS_ANCHOR, SPECIALS_ANCHOR + SPECIALS_LINE, 1)
    return updated, "UPDATED (def_special Fat6ChooseDoor apos CallBattlePikeFunction)"


def _edit_battle_pike_inc(original: str, path: Path) -> tuple[str, str]:
    content = original
    notes: list[str] = []

    if "special Fat6ChooseDoor" in content:
        notes.append("chamada em RoomWarp ja presente")
    else:
        if content.count(INC_WARP_ANCHOR) != 1:
            raise FatalError(
                f"Ancora nao encontrada (ou duplicada) em {path}: "
                "pike_setnextroom + pike_getroomtype + switch VAR_RESULT (RoomWarp)"
            )
        insert_at = content.index(INC_WARP_ANCHOR) + len("\tpike_setnextroom\n\tpike_getroomtype\n")
        content = content[:insert_at] + INC_WARP_INSERT + content[insert_at:]
        notes.append("chamada em RoomWarp adicionada")

    inc = _find_block(content, INC_BEGIN, INC_END)
    if inc is not None:
        existing = content[inc[0]:inc[1]]
        if existing == INC_BLOCK + "\n":
            notes.append("bloco de textos ja presente")
        else:
            content = content[:inc[0]] + INC_BLOCK + "\n" + content[inc[1]:]
            notes.append("bloco de textos atualizado")
    else:
        for label in INC_NEW_LABELS:
            if label in content:
                raise FatalError(
                    f"Rotulo {label} ja existe em {path} sem os marcadores "
                    "TASK5: recusado para nao duplicar rotulo (nao montaria)"
                )
        content = _append_block(content, INC_BLOCK)
        notes.append("bloco de textos adicionado")

    status = "UNCHANGED" if content == original else "UPDATED"
    return content, f"{status} ({'; '.join(notes)})"


def _read(path: Path) -> str:
    if not path.exists():
        raise FatalError(f"Arquivo nao encontrado: {path}")
    return path.read_text(encoding="utf-8")


def plan(root: Path, header_rel: str) -> list[tuple[Path, str, str]]:
    """Calcula todas as edicoes em memoria. Nao escreve nada.

    Se qualquer ancora falhar, levanta FatalError ANTES de qualquer
    escrita (nada de aplicacao parcial).
    """
    header_path = root / header_rel
    header_original = header_path.read_text(encoding="utf-8") if header_path.exists() else ""
    header_updated, header_note = _edit_header(header_original)

    c_path = root / "src/battle_pike.c"
    c_original = _read(c_path)
    c_updated, c_note = _edit_battle_pike_c(c_original, c_path)

    specials_path = root / "data/specials.inc"
    specials_original = _read(specials_path)
    specials_updated, specials_note = _edit_specials(specials_original, specials_path)

    inc_path = root / "data/scripts/battle_pike.inc"
    inc_original = _read(inc_path)
    inc_updated, inc_note = _edit_battle_pike_inc(inc_original, inc_path)

    return [
        (header_path, header_original, header_updated, header_note),
        (c_path, c_original, c_updated, c_note),
        (specials_path, specials_original, specials_updated, specials_note),
        (inc_path, inc_original, inc_updated, inc_note),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Tarefa 5 fatia 7 (Battle Pike: liga Fat6ChooseDoor "
        "no fluxo real das portas, preservando o header de desenho)."
    )
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task5_battle_pike.h")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        edits = plan(root, args.out_file)
    except FatalError as exc:
        print(f"[ERRO FATAL] {exc}", file=sys.stderr)
        return 1

    changed = False
    for path, original, updated, note in edits:
        if updated == original:
            print(f"[{note}] {path}")
            continue
        changed = True
        if args.dry_run:
            diff = "".join(
                difflib.unified_diff(
                    original.splitlines(keepends=True),
                    updated.splitlines(keepends=True),
                    fromfile=f"a/{path.as_posix()}",
                    tofile=f"b/{path.as_posix()}",
                )
            )
            print(diff)
            print(f"[DRY-RUN (pendente)] {path} — {note}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(updated, encoding="utf-8")
            print(f"[{note}] {path}")

    if args.dry_run and not changed:
        print("[DRY-RUN] nada a mudar (idempotente)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

```

Fim do script. Resumo das 4 edições que ele faz: (1) mescla
`include/task5_battle_pike.h` (desenho preservado + ligação); (2) adiciona
`#include "task5_battle_pike.h"` e `Fat6ChooseDoor` em `src/battle_pike.c`;
(3) `def_special Fat6ChooseDoor` em `data/specials.inc`; (4) chamada em
`RoomWarp` + 4 textos pt-BR em `data/scripts/battle_pike.inc`. Tudo com
fail-high (âncora ausente = exit 1 sem escrever nada) e idempotente.

— Jim
