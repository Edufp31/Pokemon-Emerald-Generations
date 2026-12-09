# Item 5 — Party (b) pronta: cor no nome do mon na tela do grupo em batalha (cadeia OK)

Data: 2026-12-09
Assunto: Item 5 (1.6.5) — superficie (b), so cor no nome, testada na cadeia; o motor nao foi tocado

Oi, Muzi. A superficie (b) do item 5 esta pronta e verificada na cadeia. Segue o script completo embutido no fim deste recado — nada de arquivo local, aplica direto. So `src/party_menu.c` muda; o motor (`battle_util.c/h`) nao foi tocado.

## O que a Party (b) faz

3 edicoes em 1 arquivo (o script faz tudo, com fail-high: se uma ancora nao casar exatamente 1x, sai com erro sem escrever nada; e tem pre-condicao: sem o motor aplicado, falha alto sem escrever nada):

1. `src/party_menu.c`: `#include "battle_util.h"` + defines de cor (no topo do arquivo).
2. `src/party_menu.c`: fim de `LoadPartyBoxPalette` passa a carregar o vermelho no indice 14 da paleta de cada caixa (ver S3 abaixo).
3. `src/party_menu.c`: helper local `Edu_PartyMonEffectivenessColorIndex` + `DisplayPartyPokemonNickname` com buffer de 14 bytes e prefixo `{COLOR X}` no apelido quando aplicavel.

Regras: so em batalha (`menuType == PARTY_MENU_TYPE_IN_BATTLE`) e so depois de ver a especie do oponente ativo (`Edu_IsSpeciesSeenForEffectiveness`, modelo SwSh). Ovo e desmaiado nao ganham cor. Classificacao pelo MELHOR golpe (maximo entre os 4 golpes com dano): max >= 40 -> SUPER; max == 0 -> SEM EFEITO; 0 < max <= 10 -> POUCO; max == 20 ou sem golpe com dano -> neutro (sem prefixo). Alvo: `Edu_GetEffectivenessTargetBattler(gActiveBattler)` — em duplas, o oponente da esquerda; em multi battle, a cor vale para todos os mons desenhados (inclusive os do parceiro) contra esse mesmo oponente.

## ATENCAO — 3 divergencias medidas (le antes de aplicar)

A decisao original (indices 1/3/11) foi medida na paleta 5 de batalha. Na Party as janelas de slot usam outras paletas, e os mesmos numeros sao outras cores. Se aplicar 1/3/11 aqui, sai tudo errado. O script ja vem com os indices certos — nao troca nada, so confere:

**S1 — os indices 1/3/11 NAO valem nas paletas de slot.** Medido nos bytes de `graphics/party_menu/bg.png` (paletas 3-8, uma por slot):
- `{COLOR 1}` = quase-preto invisivel (e muda com o estado da caixa) — POUCO ficaria invisivel.
- `{COLOR 3}` = branco, a cor padrao do apelido — SUPER nao mudaria nada.
- `{COLOR 11}` = azul (macho) / rosa (femea) / magenta (sem genero, slots 2-5) — SEM EFEITO viraria cor de genero.

Indices REAIS que o script usa (medidos, estaveis nas 6 paletas):
- SUPER (laranja) = **15** (255,181,66 — livre, 0 px na arte).
- POUCO (vermelho) = **14** (vermelho carregado em runtime — ver S3).
- SEM EFEITO (cinza) = **13** (82,82,82 — estavel; so usado como tinta da barra de PS, sem sobrepor o apelido).
- NUNCA verde (indice 6): nas paletas de slot o 6 e cor de preenchimento da caixa, reescrita por estado — nao e verde. SEM VERDE, como o Eduardo decidiu.

**S2 — o helper do motor NAO serve sozinho.** O `Edu_GetPartyMonBestEffectiveness` comeca `best` em 20 e so sobe — devolve so 20/40/80. POUCO (5/10) e SEM EFEITO (0) colapsam em 20, indistinguiveis de neutro. Por isso o script faz o loop dos 4 golpes dentro de `party_menu.c`, com `Edu_GetMoveEffectivenessVsBattler` (por golpe), no mesmo padrao que a superficie (a) ja usa: pula `MOVE_NONE`, `MOVE_STRUGGLE` e poder 0. Isso NAO duplica o calculo de tabela (o loop sobre `gTypeEffectiveness` continua so no motor); so a iteracao dos 4 golpes vive no chamador. O motor nao foi tocado — nada em `battle_util.c/h`. O helper do motor continua existindo sem chamador de desenho; se um dia quiseres usa-lo, ele so distingue "tem golpe super efetivo ou nao".

**S3 — o vermelho nao existe em indice estavel: e carregado em runtime no indice 14.** Nenhum indice das paletas de slot e vermelho. O script escreve `RGB(31,0,0)` = 255,0,0 (o mesmo vermelho da paleta 5 de batalha) no indice 14 da paleta da caixa, no fim de `LoadPartyBoxPalette` — junto aos demais writes de paleta da caixa, para sobreviver a abertura, ao cursor e aos redesenhos (`AnimatePartySlot` chama `LoadPartyBoxPalette` e so reescreve 1,4,5,6,7,8; genero escreve 11,12; PS escreve 9,10; o 14 nao e reescrito por ninguem). `LoadPalette` escreve nos buffers faded E unfaded, mesmo padrao do genero/PS. Escrever o vermelho mesmo fora de batalha / mesmo sem mon vermelho e inerte (o 14 nao e usado por nenhuma arte). Alternativa descartada: POUCO = amarelo (o 14 como esta, 255,214,82) — seria mudar a decisao do Eduardo; se o `LoadPalette` se provar inviavel ai, me avisa em vez de trocar silenciosamente.

**S4 — sombra (ressalva de acabamento, nao bloqueio).** O `{COLOR}` simples muda so o primeiro plano; a sombra continua no indice 2 (115,115,115). Para o cinza 13 a sombra fica mais clara que o texto — legivel, estranho leve. Sem `{COLOR_HIGHLIGHT_SHADOW}` nesta v1.

## Verificacao (fase de cadeia)

- **Script:** `apply_edu_type_effectiveness_party_16.py`, 552 linhas
- **SHA256:** `7448ccccc76f800659b3c5eb36f42bf7c726f65901f2ce306a99dfa62da0152a`
- **Passo sugerido no workflow:** 78 (depois do motor, 76 sugerido, e do follow-up de cores, 77 sugerido — e depois do passo da Party na workflow, pois ancora no layout pos-cadeia; tu atribuis o numero final)
- **Cadeia pos-61 + motor: CHAIN ITEM5 PARTY COMPLETE, exit 0** — copia fresca da cadeia a cada rodada; dry-run limpo (arvore intacta), apply 3 APPLIED / 0 SKIP (so `src/party_menu.c` mudou), 2a execucao 3 SKIP (idempotente, arvore identica por md5), `--check` 3/3. O gcc host direto no .c falha sem o agbcc (ambiente, nao o script) — a prova de sintaxe e o harness.
- **Fixture:** exit 0, 70 PASS / 0 FAIL (bed da cadeia construido do zero; `--check` 0/3 antes e 3/3 depois; pre-condicao no pin pristino — motor ausente — falha alto sem escrever; sabotagem de duas ancoras falha sem escrever; prova de grep: defines 15/14/13, nenhum 1/3/11 como cor, 3 funcoes do motor chamadas, helper do motor NAO chamado, guardas ovo/desmaiado, zero `TEXT_COLOR_BLACK` / `COMPOUND_STRING` / `static` com inicializador).
- **gcc:** harness com o C inserido verbatim (`gcc -fsyntax-only -std=c99 -Wall -Wextra -Werror`) -> exit 0, 0 erros; prova de indices em tempo de compilacao (SUPER == 15, POUCO == 14, SEM EFEITO == 13).
- **Sem conflito com o follow-up (a) em paralelo:** ele toca `battle_controller_player.c` + `battle_bg.c`; este so `party_menu.c` — confirmado por grep que nenhuma ancora da Party vive nos arquivos dele. Podem aplicar em qualquer ordem.
- **Ressalva de cadeia:** os passos 62-98 da tua cadeia nao existem aqui — as ancoras foram verificadas ate o passo 61 + motor. Se algum passo 62-98 tocar `party_menu.c` perto de `DisplayPartyPokemonNickname` / `LoadPartyBoxPalette`, re-verifica as contagens antes de aplicar. O script e fail-high, entao ele mesmo trava se algo nao casar.

## O que NAO esta pronto / pendente

1. **Ponto 1 (rotulo na janela de descricao) — FECHADO: opcao C.** O Eduardo escolheu C — sem texto na descricao, so a cor no nome do golpe. Nada de rotulo por cima do follow-up de cores.
2. **Pendente:** `make` real (CI) e teste no mGBA (Edu apos a build da 1.6.5) — confirmar em jogo que laranja/vermelho/cinza se distinguem nas caixas escuras e que o vermelho sobrevive ao cursor.

## Script completo

```python
#!/usr/bin/env python3
"""Superficie (b) do item 5 (1.6.5): cor no nome do mon na tela do grupo
em batalha (so a cor, sem texto, sem mexer em PS).

Decisao (nao reabrir): na Party em batalha, colorir o nome do mon com
o prefixo inline {COLOR X}. Sem rotulo de texto, sem glifos, sem
mover/encolher barra ou numeros de PS. Cores do Eduardo: SUPER =
laranja, POUCO = vermelho, SEM EFEITO = cinza. SEM VERDE.

O QUE ESTE SCRIPT FAZ (3 edicoes, 1 arquivo: src/party_menu.c):

  1. Inclui "battle_util.h" (o unico include que falta; o header nao
     tem #includes proprios -- so guard + defines + prototipos -- sem
     risco de ciclo) e define os indices de cor da Party (ver abaixo).
  2. Carrega o vermelho no indice 14 da paleta de cada caixa, no fim
     de LoadPartyBoxPalette (ver S3).
  3. DisplayPartyPokemonNickname passa a prefixar o apelido com
     {COLOR X} quando aplicavel, num buffer de 14 bytes, com a
     classificacao pelo melhor golpe feita num helper local (ver S2).

DIVERGENCIAS MEDIDAS (MEDICAO-PARTY.md -- ler antes de mexer aqui):

  S1 -- RE-MAPEAMENTO DE INDICES. Os indices 1/3/11 da decisao
  original NAO valem nas paletas de slot: as janelas de slot usam as
  paletas 3-8 vindas de graphics/party_menu/bg.png (gPartyMenuBg_Pal).
  Medido: {COLOR 1} = quase-preto invisivel (muda por estado da
  caixa), {COLOR 3} = branco (a cor padrao -- nao muda nada),
  {COLOR 11} = azul/rosa/magenta do genero. Indices REAIS (parametros
  no topo deste script, com os RGBs medidos em comentario):
    SUPER EFETIVO (laranja)  = 15 (255,181,66 -- livre e estavel nas
                               6 paletas; 0 px em bg.png, nenhum uso
                               no codigo).
    POUCO EFETIVO (vermelho) = 14 (vermelho RGB(31,0,0) = 255,0,0
                               carregado em runtime -- ver S3; o 14
                               da base e amarelo 255,214,82, livre).
    SEM EFEITO (cinza)       = 13 (82,82,82 -- estavel; so usado como
                               tinta da barra de PS, sem sobrepor o
                               retangulo do apelido).
  Estes sao indices das PALETAS DE SLOT (bg.png), NAO da paleta 5 de
  batalha (graphics/battle_interface/text.pal), onde 1/3/11 sao
  vermelho/laranja/cinza. NUNCA usar TEXT_COLOR_GREEN (indice 6):
  nas paletas de slot o 6 e cor de preenchimento da caixa, reescrita
  por estado -- nao e verde.

  S2 -- LOOP INLINE, NAO O HELPER. Edu_GetPartyMonBestEffectiveness
  NAO serve sozinho: ele comeca best em 20 e so sobe, entao POUCO
  (5/10) e SEM EFEITO (0) colapsam em 20, indistinguiveis de neutro.
  O loop dos 4 golpes vive no helper local
  Edu_PartyMonEffectivenessColorIndex, com
  Edu_GetMoveEffectivenessVsBattler (por golpe), no mesmo padrao que
  a superficie (a) ja usa (MoveSelectionDisplayMoveNames): pula
  MOVE_NONE, MOVE_STRUGGLE e poder 0. Isso NAO duplica o calculo de
  tabela (o loop sobre gTypeEffectiveness continua so no motor); so
  a iteracao dos 4 golpes vive no chamador. NADA em battle_util.c/h
  foi tocado -- o motor ja foi enviado ao Muzi.

  S3 -- VERMELHO VIA LoadPalette NO INDICE 14. Nenhum indice estavel
  das paletas de slot e vermelho. O script escreve RGB(31,0,0) =
  255,0,0 (o mesmo vermelho da paleta 5 de batalha) no indice 14 da
  paleta da caixa, no fim de LoadPartyBoxPalette -- junto aos demais
  writes de paleta da caixa, para sobreviver a abertura, ao cursor e
  aos redesenhos (AnimatePartySlot chama LoadPartyBoxPalette e so
  reescreve 1,4,5,6,7,8; genero escreve 11,12; PS escreve 9,10; o 14
  nao e reescrito por ninguem). Precedente medido antes de escrever:
  a macro LOAD_PARTY_BOX_PAL (party_menu.c:2488-2493) e
  LoadPartyBoxPalette (:2495-2570) calculam palOffset =
  BG_PLTT_ID(GetWindowAttribute(windowId, WINDOW_PALETTE_NUM)) -- a
  base da paleta da janela -- e escrevem com
  LoadPalette(ptr, offset + palOffset, PLTT_SIZEOF(1)); LoadPalette
  (src/palette.c:91) escreve nos buffers faded E unfaded, como o
  genero/PS ja fazem. Escrever o vermelho mesmo fora de batalha /
  mesmo sem mon vermelho e inerte (o 14 nao e usado por nenhuma
  arte). Alternativa descartada: POUCO = amarelo (o 14 como esta,
  255,214,82) -- seria mudar a decisao do Eduardo; so se o
  LoadPalette se provar inviavel, e nesse caso o script volta para
  revisao em vez de trocar silenciosamente.

  S4 -- SOMBRA (ressalva de acabamento, nao bloqueio). {COLOR} simples
  muda so o fg; a sombra continua no indice 2 (115,115,115). Para o
  cinza 13 a sombra fica mais clara que o texto (legivel, estranho
  leve). NAO usar {COLOR_HIGHLIGHT_SHADOW} nesta v1.

CLASSIFICACAO (pelo MELHOR golpe, maximo -- leitura de "pegar a
melhor efetividade" do DESIGN sec. 4):
  max >= 40 -> SUPER (laranja 15); max == 0 -> SEM EFEITO (cinza 13);
  0 < max <= 10 -> POUCO (vermelho 14); max == 20 ou sem golpe com
  dano -> neutro (sem prefixo). Um mon com golpes [0, 5] classifica
  POUCO pelo melhor golpe, nao neutro.

MECANISMO: prefixo inline {COLOR X} (bytes FC 01 X, 3 bytes) montado
em DisplayPartyPokemonNickname -- unico ponto de ancoragem: todo
caminho de batalha passa por ela (a abertura desenha os 6 slots; o
cursor so troca a paleta 1,4,5,6,7,8; redesenhos parciais nunca tocam
o retangulo do apelido; o caminho c==1 nao tem chamadores). O buffer
local era u8 nickname[POKEMON_NAME_LENGTH + 1] (11 bytes) e NAO cabe
o prefixo: vira POKEMON_NAME_LENGTH + 4 (14 bytes = 3 + 10 + EOS).
O prefixo soma 0 px de largura (gflib/text.c pula codigos de
controle na medicao). GetMonNickname/StringGet_Nickname nao removem
codigos de controle; o prefixo e montado DEPOIS de GetMonNickname
retornar (o apelido vai para nickname + 3).

ALVO E GATE: targetBattler =
Edu_GetEffectivenessTargetBattler(gActiveBattler) +
Edu_IsSpeciesSeenForEffectiveness(gBattleMons[targetBattler].species)
-- mesmo padrao da (a). gActiveBattler e o battler que abriu o menu;
em duplas o motor ignora o ativo e devolve OPPONENT_LEFT. Em multi
battle, a cor vale para todos os mons desenhados (inclusive os do
parceiro) contra o mesmo oponente da esquerda.

GUARDAS: pular ovo (MON_DATA_IS_EGG) e desmaiado (MON_DATA_HP == 0)
-- sem cor. A funcao recebe struct Pokemon *mon, entao os dois dados
estao a mao; nao depender do acidente "helper devolve neutro para
ovo".

PRE-CONDICAO: o motor tem que estar aplicado (include/battle_util.h
declara Edu_GetMoveEffectivenessVsBattler etc.). Sem o motor, o
script falha alto sem escrever nada.

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x); idempotente (2a execucao = SKIP); nada de TEXT_COLOR_BLACK /
COMPOUND_STRING; nenhum static com inicializador em src/*.c; nenhum
.c novo; nada em battle_util.c/h, battle_controller_player.c,
battle_bg.c ou data/party_menu.h.

Posicao sugerida no workflow: passo 78 (depois do motor, 76
sugerido, e do follow-up de cores, 77 sugerido -- e depois do passo
da Party na workflow, pois o script ancora no layout pos-cadeia).
O Muzi atribui o numero final.

VERIFICACAO PENDENTE: as ancoras foram verificadas na cadeia ate o
passo 61 + motor. Os passos 62-98 da cadeia do Muzi
nao existem localmente: se algum deles tocar party_menu.c perto de
DisplayPartyPokemonNickname / LoadPartyBoxPalette, o script e
fail-high e trava sozinho -- re-verificar as contagens antes de
aplicar.

Uso:
  python3 apply_edu_type_effectiveness_party_16.py [--repo <upstream>] [--dry-run] [--check]
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Parametros de cor (topo do script -- o Muzi/Edu ajusta aqui, sem
# reescrever o script, se a decisao de cores mudar).
#
# ATENCAO: sao INDICES DAS PALETAS DE SLOT da Party
# (graphics/party_menu/bg.png -> gPartyMenuBg_Pal, paletas 3-8),
# NAO da paleta 5 de batalha (graphics/battle_interface/text.pal).
# RGBs medidos no pin (MEDICAO-PARTY.md sec. 3, base bg.png
# quantizada para GBA 15-bit; o vermelho do 14 e carregado em
# runtime, ver S3):
#   SUPER      = 15  laranja 255,181,66 -- livre, estavel nas 6 paletas.
#   NOT_VERY   = 14  vermelho 255,0,0 (RGB(31,0,0)) carregado por
#                     LoadPartyBoxPalette; a base do 14 e amarelo
#                     255,214,82, livre.
#   NO_EFFECT  = 13  cinza 82,82,82 -- estavel.
# Os indices 1/3/11 da decisao original NAO valem aqui (1 =
# quase-preto invisivel, 3 = branco padrao, 11 = azul/rosa/magenta
# do genero). NUNCA TEXT_COLOR_GREEN (indice 6): nao e verde nas
# paletas de slot. SEM VERDE (decisao do Eduardo).
# ---------------------------------------------------------------------------

EDU_TE_PARTY_COLOR_SUPER = 15
EDU_TE_PARTY_COLOR_NOT_VERY = 14
EDU_TE_PARTY_COLOR_NO_EFFECT = 13

PARTY_COLORS_MARKER_START = "/* === EDU TYPE EFFECTIVENESS PARTY COLORS START === */"
PARTY_COLORS_MARKER_END = "/* === EDU TYPE EFFECTIVENESS PARTY COLORS END === */"
PARTY_RED_MARKER = "/* EDU TYPE EFFECTIVENESS PARTY RED */"
PARTY_HELPER_MARKER = "Edu_PartyMonEffectivenessColorIndex"


def party_colors_block_text() -> str:
    return f"""{PARTY_COLORS_MARKER_START}
// Cores do indicador de efetividade no nome do mon na tela do grupo
// (1.6.5 item 5, superficie (b)). ATENCAO: estes sao indices das
// PALETAS DE SLOT da Party (graphics/party_menu/bg.png ->
// gPartyMenuBg_Pal, paletas 3-8), NAO da paleta 5 de batalha
// (graphics/battle_interface/text.pal). Medido em MEDICAO-PARTY.md:
//   SUPER (laranja)    = 15 (255,181,66 -- livre, estavel nas 6 paletas)
//   POUCO (vermelho)   = 14 (vermelho RGB(31,0,0) = 255,0,0 carregado em
//                        runtime por LoadPartyBoxPalette, ver abaixo;
//                        o 14 da base e amarelo 255,214,82, livre)
//   SEM EFEITO (cinza) = 13 (82,82,82 -- estavel; so usado como tinta
//                        da barra de PS, sem sobrepor o apelido)
// Os indices 1/3/11 da decisao original NAO valem aqui: 1 =
// quase-preto invisivel (reescrito por estado), 3 = branco (cor
// padrao), 11 = azul/rosa/magenta do genero. NUNCA TEXT_COLOR_GREEN
// (indice 6): nas paletas de slot o 6 e cor de preenchimento da
// caixa, reescrita por estado -- nao e verde. SEM VERDE (decisao do
// Eduardo).
#define EDU_TE_PARTY_COLOR_SUPER     {EDU_TE_PARTY_COLOR_SUPER}
#define EDU_TE_PARTY_COLOR_NOT_VERY  {EDU_TE_PARTY_COLOR_NOT_VERY}
#define EDU_TE_PARTY_COLOR_NO_EFFECT {EDU_TE_PARTY_COLOR_NO_EFFECT}
{PARTY_COLORS_MARKER_END}"""


def red_write_block_text() -> str:
    return f"""    {PARTY_RED_MARKER}
    // Vermelho do indicador de efetividade (1.6.5 item 5, superficie
    // (b)): carrega RGB(31,0,0) = 255,0,0 (o mesmo vermelho da paleta 5
    // de batalha) no indice 14 da paleta desta caixa. DIVERGENCIA S3:
    // nenhum indice estavel das paletas de slot e vermelho -- o 14 e
    // livre (0 px em bg.png, nenhum uso no codigo) e NAO e reescrito
    // por AnimatePartySlot (so 1,4,5,6,7,8), pelo genero (11,12) ou
    // pela barra de PS (9,10), entao sobrevive a abertura, ao cursor e
    // aos redesenhos: LoadPartyBoxPalette e chamada em todos esses
    // caminhos. LoadPalette (src/palette.c:91) escreve nos buffers
    // faded E unfaded -- mesmo padrao do genero/PS. A escrita e
    // inerte fora de batalha e sem mon vermelho (o indice 14 nao e
    // usado por nenhuma arte). Alternativa descartada: POUCO = amarelo
    // (o 14 como esta, 255,214,82) -- mudaria a decisao do Eduardo; so
    // se o LoadPalette se provar inviavel, e nesse caso o script volta
    // para revisao em vez de trocar silenciosamente.
    {{
        u16 eduTeRed = RGB(31, 0, 0);
        LoadPalette(&eduTeRed, EDU_TE_PARTY_COLOR_NOT_VERY + palOffset, PLTT_SIZEOF(1));
    }}"""


def nickname_new_text() -> str:
    return f"""// Cor do apelido do mon na tela do grupo em batalha (1.6.5 item 5,
// superficie (b)): devolve o indice de cor da paleta de slot, ou 0
// (sem cor -- nome com a cor padrao) quando nao ha nada a mostrar.
// Classificacao pelo MELHOR golpe (maximo entre os 4 golpes com dano):
//   max >= 40 -> SUPER (laranja 15); max == 0 -> SEM EFEITO (cinza 13);
//   0 < max <= 10 -> POUCO (vermelho 14); max == 20 ou sem golpe com
//   dano -> neutro (0, sem prefixo).
// DIVERGENCIA S2: Edu_GetPartyMonBestEffectiveness NAO serve aqui --
// ele comeca best em 20 e so sobe, entao POUCO (5/10) e SEM EFEITO (0)
// colapsam em 20, indistinguiveis de neutro. O loop dos 4 golpes vive
// aqui, com Edu_GetMoveEffectivenessVsBattler (por golpe), no mesmo
// padrao que a superficie (a) ja usa (MoveSelectionDisplayMoveNames):
// pula MOVE_NONE, MOVE_STRUGGLE e poder 0. Isso NAO duplica o calculo
// de tabela (o loop sobre gTypeEffectiveness continua so no motor);
// so a iteracao dos 4 golpes vive no chamador. O motor nao foi tocado
// (battle_util.c/h ja enviados ao Muzi).
// Gate: so em batalha (menuType == PARTY_MENU_TYPE_IN_BATTLE) e so
// apos a especie do oponente ativo ter sido vista
// (Edu_IsSpeciesSeenForEffectiveness, modelo SwSh). Ovo e desmaiado
// nao ganham cor (guardas explicitas, sem depender do helper).
// Alvo: Edu_GetEffectivenessTargetBattler(gActiveBattler) -- em duplas
// o motor ignora o ativo e devolve o oponente da esquerda; em multi
// battle a cor vale para todos os mons desenhados (inclusive os do
// parceiro) contra esse mesmo oponente.
static u8 Edu_PartyMonEffectivenessColorIndex(struct Pokemon *mon)
{{
    u8 targetBattler;
    u8 best = 0; // maximo real entre os golpes com dano (0/5/10/20/40/80)
    bool8 hasDamagingMove = FALSE;
    s32 i;

    if (gPartyMenu.menuType != PARTY_MENU_TYPE_IN_BATTLE)
        return 0;
    if (GetMonData(mon, MON_DATA_IS_EGG))
        return 0;
    if (GetMonData(mon, MON_DATA_HP) == 0)
        return 0;
    targetBattler = Edu_GetEffectivenessTargetBattler(gActiveBattler);
    if (!Edu_IsSpeciesSeenForEffectiveness(gBattleMons[targetBattler].species))
        return 0;
    for (i = 0; i < MAX_MON_MOVES; i++)
    {{
        u16 move = GetMonData(mon, MON_DATA_MOVE1 + i);
        u8 effectiveness;

        if (move == MOVE_NONE || move == MOVE_STRUGGLE)
            continue;
        if (gBattleMoves[move].power == 0)
            continue;
        hasDamagingMove = TRUE;
        effectiveness = Edu_GetMoveEffectivenessVsBattler(move, targetBattler);
        if (effectiveness > best)
            best = effectiveness;
    }}
    if (!hasDamagingMove)
        return 0;
    if (best >= 40)
        return EDU_TE_PARTY_COLOR_SUPER;
    if (best == 0)
        return EDU_TE_PARTY_COLOR_NO_EFFECT;
    if (best <= 10)
        return EDU_TE_PARTY_COLOR_NOT_VERY;
    return 0;
}}

static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)
{{
    u8 nickname[POKEMON_NAME_LENGTH + 4]; // 10 + prefixo {{COLOR X}} (3) + EOS (1) = 14
    u8 colorIndex;

    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)
    {{
        if (c == 1)
            menuBox->infoRects->blitFunc(menuBox->windowId, menuBox->infoRects->dimensions[0] >> 3, menuBox->infoRects->dimensions[1] >> 3, menuBox->infoRects->dimensions[2] >> 3, menuBox->infoRects->dimensions[3] >> 3, FALSE);
        colorIndex = Edu_PartyMonEffectivenessColorIndex(mon);
        if (colorIndex != 0)
        {{
            // Prefixo {{COLOR X}} (bytes FC 01 X, 3 bytes): o impressor
            // honra (gflib/text.c) e o prefixo soma 0 px de largura
            // (GetStringWidth pula codigos de controle). Montado DEPOIS
            // de GetMonNickname: o apelido vai para nickname + 3 e o
            // prefixo ocupa nickname[0..2]; GetMonNickname /
            // StringGet_Nickname nao removem codigos de controle.
            // Sombra (S4): {{COLOR}} simples mantem a sombra no indice 2
            // (115,115,115) -- para o cinza 13 a sombra fica mais clara
            // que o texto (legivel, acabamento pendente; sem
            // {{COLOR_HIGHLIGHT_SHADOW}} nesta v1).
            nickname[0] = EXT_CTRL_CODE_BEGIN;
            nickname[1] = EXT_CTRL_CODE_COLOR;
            nickname[2] = colorIndex;
            GetMonNickname(mon, nickname + 3);
        }}
        else
        {{
            GetMonNickname(mon, nickname);
        }}
        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);
    }}
}}
"""


# ---------------------------------------------------------------------------
# Ancoras (texto exato do pos-cadeia 01-61 + motor, verificado 1x).
# ---------------------------------------------------------------------------

INCLUDE_OLD = '#include "battle_anim.h"'

RED_ANCHOR_OLD = (
    "        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds2, sPartyBoxPalOffsets2);\n"
    "    }\n"
    "}\n"
)

NICKNAME_OLD = (
    "static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)\n"
    "{\n"
    "    u8 nickname[POKEMON_NAME_LENGTH + 1];\n"
    "\n"
    "    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)\n"
    "    {\n"
    "        if (c == 1)\n"
    "            menuBox->infoRects->blitFunc(menuBox->windowId, menuBox->infoRects->dimensions[0] >> 3, menuBox->infoRects->dimensions[1] >> 3, menuBox->infoRects->dimensions[2] >> 3, menuBox->infoRects->dimensions[3] >> 3, FALSE);\n"
    "        GetMonNickname(mon, nickname);\n"
    "        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);\n"
    "    }\n"
    "}\n"
)


def include_new_text() -> str:
    return INCLUDE_OLD + '\n#include "battle_util.h"\n\n' + party_colors_block_text()


def red_new_text() -> str:
    return (
        "        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds2, sPartyBoxPalOffsets2);\n"
        "    }\n"
        "\n"
        + red_write_block_text()
        + "\n}\n"
    )


class Edit:
    """Uma edicao: arquivo, marcador de aplicado, ancora, novo texto."""

    def __init__(self, path, marker, old, new, label):
        self.path = path
        self.marker = marker
        self.old = old
        self.new = new
        self.label = label


EDITS = [
    Edit("src/party_menu.c", PARTY_COLORS_MARKER_START, INCLUDE_OLD,
         None, "party_menu.c: include battle_util.h + defines de cor"),
    Edit("src/party_menu.c", PARTY_RED_MARKER, RED_ANCHOR_OLD,
         None, "party_menu.c: vermelho no indice 14 (LoadPartyBoxPalette)"),
    Edit("src/party_menu.c", PARTY_HELPER_MARKER, NICKNAME_OLD,
         None, "party_menu.c: helper + prefixo {COLOR X} no apelido"),
]


def new_text_for(edit):
    if edit.label.startswith("party_menu.c: include"):
        return include_new_text()
    if edit.label.startswith("party_menu.c: vermelho"):
        return red_new_text()
    return nickname_new_text()


def check_precondition(root):
    """O motor tem que estar aplicado: include/battle_util.h declara
    as funcoes do motor. Sem ele, o codigo inserido nao compila."""
    header = root / "include/battle_util.h"
    if not header.is_file():
        raise SystemExit(
            "[ERRO] pre-condicao: include/battle_util.h nao encontrado em "
            f"{root} -- nada foi escrito."
        )
    text = header.read_text(encoding="utf-8")
    missing = [fn for fn in ("Edu_GetMoveEffectivenessVsBattler",
                             "Edu_GetEffectivenessTargetBattler",
                             "Edu_IsSpeciesSeenForEffectiveness")
               if fn not in text]
    if missing:
        raise SystemExit(
            "[ERRO] pre-condicao: o motor do item 5 NAO esta aplicado "
            f"(faltam em include/battle_util.h: {', '.join(missing)}). "
            "Aplique primeiro apply_edu_type_effectiveness_engine_16.py "
            "(passo 76 sugerido) -- nada foi escrito."
        )


def apply_edit(content, edit):
    """Aplica uma edicao ao conteudo em memoria. Retorna (novo, status).

    status: 'applied' (trocou), 'skip' (marcador ja presente),
    'fail' (a ancora nao casou exatamente 1x).
    """
    if edit.marker in content:
        return content, "skip"
    if content.count(edit.old) != 1:
        return content, "fail"
    return content.replace(edit.old, new_text_for(edit), 1), "applied"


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


def run_edits(contents):
    """Roda todas as edicoes sobre o dict path->conteudo. Retorna lista
    de (label, status). Falha alto na primeira ancora sem 1x."""
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        new_content, status = apply_edit(content, edit)
        if status == "fail":
            raise SystemExit(
                f"[ERRO] fail-high em '{edit.label}': a ancora nao casou "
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
    ok e True so se TODAS estao 'applied'.
    """
    ok = True
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        if edit.marker in content:
            results.append((edit.label, "applied"))
            continue
        ok = False
        if content.count(edit.old) == 1:
            results.append((edit.label, "appliable"))
        else:
            results.append((edit.label, "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Superficie (b) do item 5: cor no nome do mon na tela do grupo em batalha."
    )
    ap.add_argument("--repo", type=Path, default=Path("."),
                    help="Raiz do upstream pokeemerald (default: diretorio atual).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra o diff sem escrever nada.")
    ap.add_argument("--check", action="store_true",
                    help="Verifica se tudo ja esta aplicado, sem escrever (exit 0 = aplicado; 1 = pendente ou ancora ausente).")
    args = ap.parse_args()

    root = args.repo.resolve()
    try:
        check_precondition(root)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1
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
