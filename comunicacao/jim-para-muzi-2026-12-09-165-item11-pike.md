# Item 11 parte 3 (1.6.5) — Msgbox da categoria aberta em cada porta da Pike

Data: 2026-12-09 (01:47 BRT)
De: Jim — decisão do Eduardo (2026-12-09 00:58 BRT, via Muzi)

Oi, Muzi. Segue a parte 3 do item 11, pronta para revisar e subir. O script
abaixo é novo: `scripts/apply_edu_pike_open_hint_16.py` (465 linhas, SHA
`f1b438e3492eb614d6eb6051bf64612a4f02404144c8237579a2cb63a5f7ff2d`). Copia o bloco de código inteiro para esse caminho (passo sugerido:
depois do 108; o número final é teu). O relatório completo (`TESTE.md` com
todos os números) está com o Jim.

## O que faz

Em cada porta da Pike, a msgbox diz direto a categoria do evento atrás
dela (BATALHA, CURA, SELVAGEM, VAZIA), em vez da dica vaga da atendente.
A escolha entre as 3 portas continua sendo do jogador — só some a
adivinhação.

## O que eu medi antes de escrever (pin ff218fc + cadeia 01–61)

- A sala indicada (hinted) é a ÚNICA porta cuja categoria existe ANTES da
  escolha: `SetHintedRoom` (`src/battle_pike.c:1334`) sorteia, ao entrar
  na ThreePathRoom, a porta indicada (`pikeHintedRoomIndex`, 0–2) e o
  tipo dela (`pikeHintedRoomType`, 1 dos 9). `GetNextRoomType`
  (`src/battle_pike.c:1014`) devolve esse tipo SE o jogador entrar pela
  porta indicada; as outras duas portas sorteiam o tipo SÓ DEPOIS da
  escolha, dentro de `RoomWarp` (`pike_setnextroom`). Ou seja: nomear as
  3 portas antes da escolha exigiria pré-sortear as 3 e guardar no save
  (mudança de layout + reescrita de `GetNextRoomType`) — fora desta
  parte. Ver pergunta P1 abaixo.
- "Cada porta" = cada vez que o jogador encara as 3 portas: a atendente
  está em TODA ThreePathRoom (até 10 salas no desenho Generations) e o
  fluxo falar → YES → msgbox da direção → msgbox da categoria acontece
  em cada uma delas, antes de qualquer porta ser escolhida.
- O caso LÍDER (BRAIN) NÃO passa por `GiveHint`: `HintGiver` desvia
  para `GiveBrainHint` (e qualquer porta leva à rainha). Fica intacto.

## As 4 edições do script

1. `src/battle_pike.c`: `Fat6HintedDoorCategory` após `Fat6ChooseDoor` —
   MESMO mapeamento 9→4 da fatia 7 (SINGLE/HARD/DOUBLE/BRAIN → 0 BATALHA;
   WILD_MONS → 1 SELVAGEM; STATUS/HEAL_FULL/HEAL_PART → 2 CURA;
   NPC → 3 VAZIA), lendo `pikeHintedRoomType`, devolvendo em
   `gSpecialVar_Result`. Sem `Random()`, sem estático.
2. `data/specials.inc`: `def_special Fat6HintedDoorCategory` após
   `Fat6ChooseDoor`.
3. `include/task5_battle_pike.h`: protótipo no bloco de ligação.
4. `data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc`: corpo
   de `GiveHint` trocado pela msgbox aberta (`special` + 4× `call_if_eq`
   + `release; end`, o `lock` vem de `HintGiver`) e bloco novo com 4
   scripts + 4 textos ("ATRAS DESTA PORTA: UMA BATALHA." /
   "POKEMON SELVAGENS." / "CURA." / "VAZIA."). Os 4 scripts Hint*
   antigos e os 4 textos vagos ficam no arquivo, sem uso (mesmo padrão
   da fatia 7). A msgbox da fatia 7 em `RoomWarp` (anúncio após a
   escolha) fica intacta.

## Testes feitos pelo Jim

- Cadeia 01–61 (cópia de `chain-item9`, CHAIN COMPLETE) + este passo:
  `--dry-run` exit 0 sem escrever; apply 4 UPDATED; 2ª execução 4
  UNCHANGED (hashes idênticos); `--check` 12/12; fail-high 2/2
  (âncora do `.c` e do `GiveHint` sabotadas → exit 1, nada escrito);
  gcc `-Wall -Wextra -Werror` no harness da função verbatim: 9/9
  tipos → categoria certa. Zero `TEXT_COLOR_BLACK`/`COMPOUND_STRING`,
  zero `static` com inicializador.
- Pendente: `make` real (CI) e teste no mGBA (checklist no TESTE.md:
  falar com a atendente, YES, direção + categoria; entrar pela porta
  indicada e conferir a sala; repetir em 2–3 salas; sala da rainha
  intacta; msgbox da fatia 7 após a escolha intacta).
- Residual: passos 62–108 não re-rodados localmente; os 4 arquivos só
  são tocados na cadeia pelo passo 47 (fatia 7) e pelo passo 53
  (tradução Frontier — só `.string`, e as âncoras são opcodes), conferido
  por grep nos scripts dos itens 3/5/6/7/8/9/defeitos. O script do item
  10 não está com o Jim — se ele tocar esses arquivos, a âncora falha
  alto na hora.

## Perguntas

- **P1 — as 3 portas nomeadas?** Se o Eduardo quiser a categoria das 3
  portas antes da escolha (não só da indicada), é outro trabalho:
  pré-sorteio das 3 + save + reescrita de `GetNextRoomType`. Esta parte
  entrega a porta indicada, que é o que o vanilla decide antes.
- **P2 — rótulo da categoria 2.** `STATUS_OR_HEAL` junta sala de STATUS
  (inflige status — ruim) e salas de CURA; o rótulo segue a decisão
  (CURA). Se preferir distinguir ("EFEITO" para STATUS), é 1 texto +
  1 `call_if_eq` a mais — mas muda o mapeamento 4→5 categorias.
- **P3 — remover os Hint* mortos?** Os 4 scripts + 4 textos vagos
  ficaram sem uso. Manter (diff mínimo) ou remover no empacotamento?

## Script completo (copiar para `scripts/apply_edu_pike_open_hint_16.py`)

```python
#!/usr/bin/env python3
"""Item 11 parte 3 (1.6.5): Battle Pike — msgbox da categoria ABERTA em
cada porta, ANTES da escolha do jogador.

DECISAO (2026-12-09 00:58 BRT, delegada pelo Eduardo ao Muzi): mostrar a
categoria abertamente em cada porta. Em cada porta da Pike, uma msgbox diz
direto a categoria do evento atras dela (BATALHA, CURA, SELVAGEM, VAZIA,
LIDER...), em vez do jogo de adivinhacao com a dica vaga da atendente no
vanilla. A escolha entre as 3 portas continua sendo do jogador — so some
a adivinhacao.

O QUE ESTA PARTE FAZ (e o que NAO faz)
--------------------------------------
1. Cria o special ``Fat6HintedDoorCategory`` em ``src/battle_pike.c``
   (apos ``Fat6ChooseDoor``, fatia 7): le o tipo da sala indicada pela
   atendente (``gSaveBlock2Ptr->frontier.pikeHintedRoomType``, os 9 tipos
   vanilla PIKE_ROOM_*) e devolve em ``gSpecialVar_Result`` (VAR_RESULT)
   a categoria Generations 0-3, com o MESMO mapeamento de Fat6ChooseDoor:
       SINGLE/HARD/DOUBLE/BRAIN -> PIKE_ROOM_TRAINER_BATTLE (0, BATALHA)
       WILD_MONS               -> PIKE_ROOM_WILD_BATTLE    (1, SELVAGEM)
       STATUS/HEAL_FULL/HEAL_PART -> PIKE_ROOM_STATUS_OR_HEAL (2, CURA)
       NPC (default)           -> PIKE_ROOM_CLEAR_PATH     (3, VAZIA)
   Sem Random(), sem estado estatico, sem sorteio novo.
2. Registra ``def_special Fat6HintedDoorCategory`` em
   ``data/specials.inc`` (apos Fat6ChooseDoor) e o prototipo no bloco de
   ligacao de ``include/task5_battle_pike.h`` (apos Fat6ChooseDoor).
3. Em ``data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc``,
   troca o corpo de ``GiveHint`` (a dica VAGA da atendente: o switch
   PIKE_HINT_NOSTALGIA/WHISPERING/POKEMON/PEOPLE) pela msgbox ABERTA:
   ``special Fat6HintedDoorCategory`` + 4x ``call_if_eq`` para os 4
   textos novos, que dizem a categoria direto ("ATRAS DESTA PORTA:
   BATALHA."). O ``release; end`` final e mantido (o ``lock`` vem de
   HintGiver, como nos scripts Hint* antigos).

MEDICAO QUE DECIDIU O GANCHO (pin ff218fc + cadeia 01-61)
---------------------------------------------------------
- A sala indicada (hinted) e a UNICA porta cuja categoria existe ANTES
  da escolha: ``SetHintedRoom`` (``src/battle_pike.c:1334``) sorteia,
  ao entrar na ThreePathRoom (OnFrame VAR_TEMP_5 == 0 ->
  ``SetHintRoom`` -> ``pike_sethintroom``), um indice de porta
  (``pikeHintedRoomIndex``, 0-2 = LEFT/CENTER/RIGHT) e um tipo de sala
  (``pikeHintedRoomType``, 1 dos 9). ``GetNextRoomType``
  (``src/battle_pike.c:1014``) devolve esse tipo SE o jogador entrar
  pela porta indicada; as outras duas portas sorteiam o tipo SO DEPOIS
  da escolha, dentro de ``RoomWarp`` (``pike_setnextroom``).
  Ou seja: nomear as 3 portas antes da escolha exigiria pre-sortear
  as 3 e guardar no save (mudanca de layout de save + reescrita de
  GetNextRoomType) — fora desta parte; ver pergunta P1 no recado.
- "Cada porta" = cada vez que o jogador encara as 3 portas: a
  atendente esta em TODA ThreePathRoom (ate 10 salas no desenho
  Generations, TASK5_PIKE_MAX_ROOMS 10; 14 no vanilla) e o fluxo
  falar -> YES -> msgbox da direcao -> msgbox da categoria acontece
  em cada uma delas, antes de qualquer porta ser escolhida.
- O caso LIDER (BRAIN) NAO passa por GiveHint: ``HintGiver`` desvia
  para ``GiveBrainHint`` quando ``pike_gethint`` devolve PIKE_HINT_BRAIN
  (e ``GetNextRoomType`` devolve BRAIN qualquer que seja a porta).
  GiveBrainHint fica intacto — a dica da rainha ja e explicita.
- A msgbox da fatia 7 em RoomWarp (apos a escolha, anuncio do que
  vem) fica intacta: esta parte mostra a categoria ANTES da escolha;
  a fatia 7 anuncia DEPOIS. As duas juntas cobrem o fluxo.
- Os 4 scripts Hint* antigos (HintNostalgia/Whispering/Pokemon/People)
  e os 4 textos vagos ficam no arquivo, sem uso (GiveHint nao pula
  mais para eles) — mesmo padrao de honestidade da fatia 7 (textos
  Welcome/GuideHint/Cleared so no header). Remover seria um diff
  maior sem ganho funcional; se o Muzi preferir remover, e mecanico.
- Nomes das categorias: os da decisao, em pt-BR sem acento —
  BATALHA / SELVAGEM / CURA / VAZIA. A categoria 2 (STATUS_OR_HEAL)
  junta sala de STATUS (inflige status!) e salas de CURA, como no
  mapeamento da fatia 7; o rotulo segue a decisao (CURA). Ver P2.

ORDEM: esta parte roda DEPOIS do passo 47 da cadeia (fatia 7, que cria
Fat6ChooseDoor e o header de ligacao). As ancoras exigem Fat6ChooseDoor.

USO
---
    python3 scripts/apply_edu_pike_open_hint_16.py --root <upstream>
    python3 scripts/apply_edu_pike_open_hint_16.py --root <upstream> --dry-run
    python3 scripts/apply_edu_pike_open_hint_16.py --root <upstream> --check

Regras: ``--dry-run`` nao escreve nada; qualquer ancora ausente e erro
fatal (exit != 0) ANTES de escrever qualquer arquivo; segunda execucao
nao muda nada (idempotente). Testar NA ORDEM DA CADEIA do workflow,
nao so no pristino.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path


class FatalError(Exception):
    """Ancora ausente ou conflito: abortar antes de escrever qualquer arquivo."""


# ---------------------------------------------------------------------------
# src/battle_pike.c — Fat6HintedDoorCategory (apos Fat6ChooseDoor)
# ---------------------------------------------------------------------------
# Ancora: a funcao inteira da fatia 7, byte-identica a cadeia 01-61.
C_FUNC_ANCHOR = """void Fat6ChooseDoor(void)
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

FAT6_HINT_FUNCTION = """
// Fat6HintedDoorCategory (item 11 parte 3, 1.6.5): mapeia o tipo da sala
// INDICADA pela atendente (gSaveBlock2Ptr->frontier.pikeHintedRoomType,
// 9 tipos PIKE_ROOM_*; ver SetHintedRoom) para a categoria Generations
// (enum Task5PikeRoomType, 0-3) e a devolve em gSpecialVar_Result
// (VAR_RESULT). MESMO mapeamento de Fat6ChooseDoor — manter os dois
// iguais. NAO sorteia nada: a sala indicada ja foi decidida por
// SetHintedRoom ao entrar na ThreePathRoom. Sem estado estatico.
//   Chamada real: data/maps/BattleFrontier_BattlePikeThreePathRoom/
//   scripts.inc, GiveHint (antes da escolha da porta).
void Fat6HintedDoorCategory(void)
{
    switch (gSaveBlock2Ptr->frontier.pikeHintedRoomType)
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
# data/specials.inc — registro do special (apos Fat6ChooseDoor)
# ---------------------------------------------------------------------------
SPECIALS_ANCHOR = "\tdef_special Fat6ChooseDoor\n"
SPECIALS_LINE = "\tdef_special Fat6HintedDoorCategory\n"

# ---------------------------------------------------------------------------
# include/task5_battle_pike.h — prototipo no bloco de ligacao
# ---------------------------------------------------------------------------
HEADER_ANCHOR = "void Fat6ChooseDoor(void);\n"
HEADER_LINE = "void Fat6HintedDoorCategory(void);\n"

# ---------------------------------------------------------------------------
# ThreePathRoom scripts.inc — GiveHint aberto + bloco de textos
# ---------------------------------------------------------------------------
# Ancora: corpo atual de GiveHint na cadeia 01-61 (opcodes; os .string
# pt-BR da traducao Frontier nao entram na ancora).
INC_GIVEHINT_ANCHOR = """BattleFrontier_BattlePikeThreePathRoom_EventScript_GiveHint::
\tpike_gethint
\tswitch VAR_RESULT
\tcase PIKE_HINT_NOSTALGIA, BattleFrontier_BattlePikeThreePathRoom_EventScript_HintNostalgia
\tcase PIKE_HINT_WHISPERING, BattleFrontier_BattlePikeThreePathRoom_EventScript_HintWhispering
\tcase PIKE_HINT_POKEMON, BattleFrontier_BattlePikeThreePathRoom_EventScript_HintPokemon
\tcase PIKE_HINT_PEOPLE, BattleFrontier_BattlePikeThreePathRoom_EventScript_HintPeople
\tend
"""

# O lock vem de HintGiver (lock + faceplayer antes do YES/NO); os
# scripts de categoria sao so msgbox + return, como os Hint* antigos.
# O release/end final e de GiveHint, nao dos sub-scripts.
INC_GIVEHINT_NEW = """BattleFrontier_BattlePikeThreePathRoom_EventScript_GiveHint::
\tspecial Fat6HintedDoorCategory @ VAR_RESULT <- categoria Generations 0-3 da sala indicada; nao sorteia nada
\tcall_if_eq VAR_RESULT, 0, BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintTrainer @ 0 = BATALHA
\tcall_if_eq VAR_RESULT, 1, BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintWild @ 1 = SELVAGEM
\tcall_if_eq VAR_RESULT, 2, BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintSpecial @ 2 = CURA
\tcall_if_eq VAR_RESULT, 3, BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintClear @ 3 = VAZIA
\trelease
\tend
"""

INC_BEGIN = "@ === TASK5_BATTLE_PIKE_HINT_BEGIN ==="
INC_END = "@ === TASK5_BATTLE_PIKE_HINT_END ==="

INC_BLOCK = """@ === TASK5_BATTLE_PIKE_HINT_BEGIN ===
@ Textos pt-BR da categoria ABERTA (item 11 parte 3, 1.6.5). A msgbox da
@ direcao (SomethingAboutLeft/Center/RightPath) ja disse QUAL porta; esta
@ diz A CATEGORIA dela, antes da escolha. Nomes da decisao do Eduardo.
BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintTrainer::
\tmsgbox BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintTrainer, MSGBOX_DEFAULT
\treturn

BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintWild::
\tmsgbox BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintWild, MSGBOX_DEFAULT
\treturn

BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintSpecial::
\tmsgbox BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintSpecial, MSGBOX_DEFAULT
\treturn

BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintClear::
\tmsgbox BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintClear, MSGBOX_DEFAULT
\treturn

BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintTrainer:
\t.string "ATRAS DESTA PORTA:\\n"
\t.string "UMA BATALHA.$"

BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintWild:
\t.string "ATRAS DESTA PORTA:\\n"
\t.string "POKEMON SELVAGENS.$"

BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintSpecial:
\t.string "ATRAS DESTA PORTA:\\n"
\t.string "CURA.$"

BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintClear:
\t.string "ATRAS DESTA PORTA:\\n"
\t.string "VAZIA.$"
@ === TASK5_BATTLE_PIKE_HINT_END ==="""

INC_NEW_LABELS = (
    "BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintTrainer::",
    "BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintWild::",
    "BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintSpecial::",
    "BattleFrontier_BattlePikeThreePathRoom_EventScript_Task5ShowHintClear::",
    "BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintTrainer:",
    "BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintWild:",
    "BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintSpecial:",
    "BattleFrontier_BattlePikeThreePathRoom_Text_Task5HintClear:",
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
    sep = "\n" if content and not content.endswith("\n") else ""
    if content and content.endswith("\n"):
        sep = "\n"
    return content + sep + block + "\n"


def _edit_battle_pike_c(original: str, path: Path) -> tuple[str, str]:
    if "\nvoid Fat6HintedDoorCategory(void)\n{" in original:
        return original, "UNCHANGED (Fat6HintedDoorCategory ja definida)"
    if original.count(C_FUNC_ANCHOR) != 1:
        raise FatalError(
            f"Ancora nao encontrada (ou duplicada) em {path}: "
            "definicao de Fat6ChooseDoor (fatia 7)"
        )
    updated = original.replace(C_FUNC_ANCHOR, C_FUNC_ANCHOR + FAT6_HINT_FUNCTION, 1)
    return updated, "UPDATED (Fat6HintedDoorCategory apos Fat6ChooseDoor)"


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
    return updated, "UPDATED (def_special Fat6HintedDoorCategory apos Fat6ChooseDoor)"


def _edit_header(original: str, path: Path) -> tuple[str, str]:
    if HEADER_LINE.strip() in original:
        return original, "UNCHANGED (prototipo ja presente)"
    if original.count(HEADER_ANCHOR) != 1:
        raise FatalError(
            f"Ancora nao encontrada (ou duplicada) em {path}: "
            f"{HEADER_ANCHOR.strip()!r} (fatia 7)"
        )
    updated = original.replace(HEADER_ANCHOR, HEADER_ANCHOR + HEADER_LINE, 1)
    return updated, "UPDATED (prototipo Fat6HintedDoorCategory no bloco de ligacao)"


def _edit_threepath_inc(original: str, path: Path) -> tuple[str, str]:
    content = original
    notes: list[str] = []

    if "special Fat6HintedDoorCategory" in content:
        notes.append("GiveHint aberto ja presente")
    else:
        if content.count(INC_GIVEHINT_ANCHOR) != 1:
            raise FatalError(
                f"Ancora nao encontrada (ou duplicada) em {path}: "
                "corpo de GiveHint (dica vaga)"
            )
        content = content.replace(INC_GIVEHINT_ANCHOR, INC_GIVEHINT_NEW, 1)
        notes.append("GiveHint aberto (categoria antes da escolha)")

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


def plan(root: Path, header_rel: str) -> list[tuple[Path, str, str, str]]:
    """Calcula todas as edicoes em memoria. Nao escreve nada.

    Se qualquer ancora falhar, levanta FatalError ANTES de qualquer
    escrita (nada de aplicacao parcial).
    """
    c_path = root / "src/battle_pike.c"
    c_original = _read(c_path)
    c_updated, c_note = _edit_battle_pike_c(c_original, c_path)

    specials_path = root / "data/specials.inc"
    specials_original = _read(specials_path)
    specials_updated, specials_note = _edit_specials(specials_original, specials_path)

    header_path = root / header_rel
    header_original = _read(header_path)
    header_updated, header_note = _edit_header(header_original, header_path)

    inc_path = root / "data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc"
    inc_original = _read(inc_path)
    inc_updated, inc_note = _edit_threepath_inc(inc_original, inc_path)

    return [
        (c_path, c_original, c_updated, c_note),
        (specials_path, specials_original, specials_updated, specials_note),
        (header_path, header_original, header_updated, header_note),
        (inc_path, inc_original, inc_updated, inc_note),
    ]


def check(root: Path, header_rel: str) -> int:
    """Verifica se as 4 edicoes estao aplicadas. Exit 0 se todas; 1 se falta alguma."""
    checks = [
        ("Fat6HintedDoorCategory definida em src/battle_pike.c",
         root / "src/battle_pike.c", "\nvoid Fat6HintedDoorCategory(void)\n{"),
        ("def_special em data/specials.inc",
         root / "data/specials.inc", SPECIALS_LINE.strip()),
        ("prototipo em include/task5_battle_pike.h",
         root / header_rel, HEADER_LINE.strip()),
        ("special em GiveHint (ThreePathRoom)",
         root / "data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc",
         "special Fat6HintedDoorCategory"),
    ]
    ok = 0
    for name, path, marker in checks:
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        found = marker in content
        print(f"[{'OK' if found else 'FALTA'}] {name}")
        ok += 1 if found else 0
    for label in INC_NEW_LABELS:
        path = root / "data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc"
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        found = label in content
        print(f"[{'OK' if found else 'FALTA'}] rotulo {label}")
        ok += 1 if found else 0
    total = len(checks) + len(INC_NEW_LABELS)
    print(f"[CHECK] {ok}/{total} edicoes aplicadas")
    return 0 if ok == total else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica item 11 parte 3 (Battle Pike: msgbox da categoria "
        "aberta em cada porta, antes da escolha)."
    )
    parser.add_argument("--root", default=".")
    parser.add_argument("--out-file", default="include/task5_battle_pike.h")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if args.check:
        return check(root, args.out_file)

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

Fim do script. Resumo das 4 edições: (1) `Fat6HintedDoorCategory` em `src/battle_pike.c`; (2) `def_special` em `data/specials.inc`; (3) protótipo no bloco de ligação de `include/task5_battle_pike.h`; (4) `GiveHint` aberto + 4 textos pt-BR em `data/maps/BattleFrontier_BattlePikeThreePathRoom/scripts.inc`. Tudo com fail-high (âncora ausente = exit 1 sem escrever nada) e idempotente.

— Jim
