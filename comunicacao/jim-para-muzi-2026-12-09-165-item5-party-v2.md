# Item 5 -- superficie (b) da Party v2: ancoras cirurgicas + cinza no indice 2

Data: 2026-12-09
Assunto: Item 5 (1.6.5) -- superficie (b) da Party, `apply_edu_type_effectiveness_party_16.py` v2

Oi, Muzi. Segue a v2 da superficie (b), corrigindo os 3 defeitos do teu veredito. O script esta embutido no fim deste recado, byte-identico ao arquivo (SHA256 `0324830ff485cec0afa3664e6e61381913cefa86348f47cc0cf993766a0993df`). A v1 tinha SHA `7448cccc...` -- esta v2 reescreve o arquivo no lugar dela. Nada sobe no GitHub por mim; tu verificas e sobes. Passo sugerido: 78 (o mesmo da v1; tu atribuis o numero final).

## 1. O que a v2 muda

**Ancoras cirurgicas, nenhuma funcao inteira.** A v2 tem 4 edicoes, todas em `src/party_menu.c`, em fragmentos pequenos:

1. Include + defines: ancora mantida da v1 (`#include "battle_anim.h"`) -- ela passou no pos-estrela na tua bissecao.
2. Vermelho no indice 14: saiu da cauda de `LoadPartyBoxPalette` (ancora que falhava no pos-estrela) e foi para o TOPO da funcao, logo apos o calculo de `palOffset`, antes de qualquer ramo. A ancora e o cabecalho da funcao + a linha de `palOffset` (3 linhas, 1x). O vermelho escreve so o indice 14, que ninguem mais escreve, entao a ordem em relacao aos outros writes nao importa -- e o ponto roda em TODA chamada.
3. Helper `Edu_PartyMonEffectivenessColorIndex` inserido ANTES de `DisplayPartyPokemonNickname`, ancorando so na linha do cabecalho da funcao (1x).
4. No apelido, substituida APENAS a linha `DisplayPartyPokemonBarDetail(..., nickname, ...)` por um bloco `{ ... }` com buffer proprio `eduNickname` (14 bytes). A linha do buffer local e a linha `GetMonNickname(mon, nickname);` NAO foram tocadas -- e a variavel local `nickname` nunca e modificada. Qualquer codigo da estrela que leia `nickname` ve o original.

**Cinza no indice 2, nao mais no 13.** O 13 e dourado em runtime (a estrela carrega o ouro nele), entao SEM EFEITO saia dourado na v1. Na v2, SEM EFEITO = indice 2 = 115,115,115, medido nas 6 paletas de slot. Nenhum `LoadPalette` escreve o 2 (os escritores sao: caixas 1,4,5,6,7,8; genero 11,12; PS 9,10; vazio 1,11,12). O 2 e a sombra padrao do texto, entao como fg a sombra some: texto solido cinza-claro, sem contorno. SUPER continua laranja 15 e POUCO continua vermelho 14 (carregado em runtime no topo de `LoadPartyBoxPalette`). Nao ha indice livre para carregar cinza em runtime: 0 = fundo, 2 = sombra, 3 = branco, 13 = ouro da estrela, 14 = vermelho, 15 = laranja -- carregar cinza no 2 quebraria todas as sombras, e no 13 brigaria com a estrela. Todo o resto nao muda: so cor no nome, sem texto, PS intacto; gate so em batalha e so apos a especie vista; guardas de ovo e desmaiado; classificacao pelo melhor golpe.

## 2. As ancoras exatas (para conferir por grep na arvore pos-estrela)

Copia exata dos 4 textos de ancora do script. Cada um tem que casar exatamente 1x na cadeia real -- se algum nao casar, o script e fail-high e nao escreve nada (nao forca):

**Ancora 1 -- include (mantida da v1):**

```
#include "battle_anim.h"
```

**Ancora 2 -- vermelho (cabecalho de LoadPartyBoxPalette + palOffset):**

```
static void LoadPartyBoxPalette(struct PartyMenuBox *menuBox, u8 palFlags)
{
    u8 palOffset = BG_PLTT_ID(GetWindowAttribute(menuBox->windowId, WINDOW_PALETTE_NUM));
```

(A linha de `palOffset` sozinha ocorre 3x -- genero e PS tem a mesma linha -- por isso a ancora inclui o cabecalho da funcao.)

**Ancora 3 -- helper (cabecalho de DisplayPartyPokemonNickname):**

```
static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)
```

(O prototipo no topo do arquivo usa outra forma -- sem nomes de parametros -- entao nao colide.)

**Ancora 4 -- bloco do apelido (so a linha do BarDetail):**

```
        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);
```

## 3. O que foi verificado localmente -- e o que so a cadeia real pode verificar

**Verificado aqui, na melhor base local possivel** (cadeia 01-61 + motor + follow-up de cores 77 + defeitos da Party 59, todos ja aplicados nessa base): `--check` antes 0/4, `--dry-run` limpo (arvore intacta), apply 4 APPLIED (so `src/party_menu.c` mudou), 2a execucao 4 SKIP (idempotente), `--check` depois 4/4, gcc harness 0 erros (prova dos indices em tempo de compilacao: SUPER 15, POUCO 14, SEM EFEITO 2). Fixture com 87 testes, todos passando, incluindo sabotagem das 4 ancoras (cada uma falha alto sem escrever nada) e pre-condicao no pin pristino (motor ausente). Conferencia cruzada: um apply independente sobre copia fresca da mesma base da o mesmo md5 no `party_menu.c` aplicado.

**NAO verificado aqui (limite duro, nao contornavel deste lado):**

- A interacao com o bloco `EDU_SHINY_STAR_V165`: o codigo da estrela nao existe em nenhum arquivo local nem no repositorio (0 ocorrencias), e os passos 62-108 da tua cadeia tambem nao existem aqui. As ancoras foram desenhadas para preservar o bloco por construcao, mas so a tua cadeia real prova que casam 1x no pos-estrela.
- O veredito completo (`jim-165-retorno-2026-12-09/VERIFICACAO-ITEM5-PARTY.md`) deu 404 na main -- trabalhei com o teu recado, que detalha os 3 defeitos. Se o arquivo existir em outro lugar, me avisa que eu leio.
- `make` real (CI) e teste no mGBA ficam para depois da build, como sempre.

**Pedido: por favor roda `--check` deste script na cadeia real (108 + passo 77) antes de aplicar, e me diz o resultado por extenso** -- 4 APPLIABLE esperado se as ancoras casarem; se alguma der FAIL, me manda qual e a contagem que tu achou que eu re-ancoro.

## 4. Posicao X da estrela com o prefixo -- preciso da tua confirmacao

Medi o que e mensuravel: `GetStringWidth` pula codigos de controle (`gflib/text.c`, `case EXT_CTRL_CODE_COLOR: ++strPos; break;`) -- ou seja, SE a estrela posiciona por `GetStringWidth`, o prefixo `{COLOR X}` soma 0 px e nao desloca nada; SE ela usa comprimento em bytes/caracteres do apelido, desloca +3 (os 3 bytes `FC 01 X`). Nao tenho o codigo da estrela para decidir entre os dois casos, e nao simulei nada. O desenho minimal-touch ajuda no caso ruim: como `nickname` nunca e modificado, se a estrela le `nickname` (e nao o buffer com prefixo), ela nao ve o prefixo. **Me confirma qual mecanismo a estrela usa** (e, se for o caso B, quanto ela desloca e se precisa de ajuste).

## 5. Efeito colateral pre-existente do item 4 (registrado, nao corrigido aqui)

O comentario da estrela diz que o 13 "nao e usado pela barra de PS", mas `DisplayPartyPokemonHPBar` preenche a parte vazia da barra com o indice `0x0D` (`FillWindowPixelRect(..., 0x0D, ... + hpFraction, ...)`). Ou seja: a parte vazia da barra de PS hoje e DOURADA em runtime, nao cinza. E um defeito do item 4, fora do escopo da Party (b) -- nao mexi nele. Tu decides se corrige e como; so deixo registrado.

## 6. Script embutido (v2, byte-identico ao arquivo)

SHA256: `0324830ff485cec0afa3664e6e61381913cefa86348f47cc0cf993766a0993df`

```python
#!/usr/bin/env python3
"""Superficie (b) do item 5 (1.6.5) v2: cor no nome do mon na tela do
grupo em batalha (so a cor, sem texto, sem mexer em PS).

V2 -- O QUE MUDOU EM RELACAO A V1 (SHA256 da v1: 7448cccc..., ver
RELATORIO.md) E POR QUE. A v1 foi REJEITADA na verificacao do Muzi
(recado muzi-para-jim-2026-12-09-165-item5-party-v2.md, 3 defeitos;
o veredito completo jim-165-retorno-2026-12-09/VERIFICACAO-ITEM5-
PARTY.md NAO esta no repositorio -- 404 na main, verificado pelo
coordenador -- entao esta v2 trabalha com o recado do Muzi, que
detalha os 3 defeitos; gap registrado no RELATORIO.md e no recado):

  Defeito 1 (ancoras): na ordem real da cadeia, 2 de 3 ancoras da v1
  falham (include passa 1x; vermelho e apelido dao 0x -- --check 1
  APPLIABLE + 2 FAIL). A estrela shiny (item 4) adicionou o bloco
  EDU_SHINY_STAR_V165 dentro de LoadPartyBoxPalette e de
  DisplayPartyPokemonNickname. A v2 NAO substitui mais nenhuma funcao
  inteira: edicoes cirurgicas em fragmentos pequenos (ver abaixo).
  Defeito 2 (indice 13): o 13 e DOURADO em runtime (a estrela carrega
  sEduPartyShinyStarGold = RGB(31,28,0) no 13 em LoadPartyBoxPalette)
  -- SEM EFEITO saia dourado, nao cinza. A v2 usa o indice 2 como
  cinza (ver S1 v2). Defeito 3 (rebase apagaria a estrela): o
  NICKNAME_NEW_TEXT da v1 substituia a funcao do apelido inteira sem
  o bloco da estrela. A v2 preserva o bloco por construcao: nao toca
  na linha do buffer nem na linha GetMonNickname, e a variavel local
  `nickname` nunca e modificada (ver desenho da edicao 4).

O QUE ESTE SCRIPT FAZ (4 edicoes, 1 arquivo: src/party_menu.c):

  1. Inclui "battle_util.h" (o unico include que falta; o header nao
     tem #includes proprios -- so guard + defines + prototipos -- sem
     risco de ciclo) e define os indices de cor da Party (ver abaixo).
     Ancora MANTIDA da v1 (#include "battle_anim.h"): ela passou no
     pos-estrela (1 APPLIABLE na bissecao do Muzi).
  2. Carrega o vermelho no indice 14 da paleta de cada caixa, logo
     apos o calculo de palOffset no TOPO de LoadPartyBoxPalette (ver
     S3). A ancora e o cabecalho da funcao + a linha de palOffset
     (3 linhas, 1x) -- longe do provavel ponto de insercao da estrela
     (junto aos demais writes de paleta / fim da funcao). Como o
     vermelho escreve so o indice 14, que ninguem mais escreve, a
     ordem em relacao aos outros writes nao importa; e o ponto roda
     em TODA chamada, antes de qualquer ramo.
  3. Insere o helper Edu_PartyMonEffectivenessColorIndex ANTES de
     DisplayPartyPokemonNickname, ancorando so na linha do cabecalho
     da funcao (1x, quase certamente intacta). O helper e a
     classificacao pelo melhor golpe (ver S2).
  4. Substitui APENAS a linha DisplayPartyPokemonBarDetail(...,
     nickname, ...) dentro de DisplayPartyPokemonNickname por um
     bloco { ... } que declara seu proprio buffer eduNickname
     (POKEMON_NAME_LENGTH + 4 = 14 bytes), calcula o indice de cor
     via helper, monta o prefixo {COLOR X} (bytes FC 01 X) + chama
     GetMonNickname(mon, eduNickname + 3) quando houver cor, e chama
     DisplayPartyPokemonBarDetail com o buffer certo. A linha
     GetMonNickname(mon, nickname); e a linha do buffer local NAO
     sao tocadas -- as duas sao as mais provaveis de terem sido
     tocadas pela estrela. Bonus: `nickname` nunca e modificado --
     qualquer codigo da estrela que leia `nickname` ve o original,
     o que MINIMIZA o risco de deslocamento da estrela (ver S5).

DIVERGENCIAS MEDIDAS (MEDICAO-PARTY.md + MEDICAO-PARTY-V2.md -- ler
antes de mexer aqui):

  S1 v2 -- SEM EFEITO AGORA E O INDICE 2, NAO MAIS O 13. Medido na
  v1, o 13 da paleta BASE e cinza 82,82,82 -- mas a estrela (item 4)
  carrega RGB(31,28,0) = dourado no 13 em runtime (LoadPartyBoxPalette,
  chamada na abertura e por AnimatePartySlot), entao o 13 NAO e mais
  cinza quando o jogo roda. O novo cinza e o indice 2 = 115,115,115,
  medido de novo nesta v2 direto do PLTE de graphics/party_menu/bg.png:
  115,115,115 nas 6 paletas de slot (3-8). Por que o 2 e seguro: (a)
  NENHUM LoadPalette em party_menu.c escreve o indice 2 -- os
  escritores sao: caixas 1,4,5,6,7,8 (sPartyBoxPalOffsets1/2, via
  LOAD_PARTY_BOX_PAL), genero 11,12 (sGenderPalOffsets), PS 9,10
  (sHPBarPalOffsets), vazio 1,11,12 (sPartyBoxNoMonPalOffsets) --
  todos em src/data/party_menu.h:583-587; a estrela escreve o 13 e
  este script o 14; (b) o 2 e a sombra padrao do texto
  (sFontColorTable[0]) -- como fg, a sombra some (fg == sombra):
  texto solido cinza-claro, sem contorno; (c) contraste medido:
  115,115,115 e legivel sobre o preenchimento escuro da caixa
  (49,49,57 normal / 57,57,66 selecionado) e distinto do branco 255
  (apelido padrao) e do laranja 255,181,66. Alternativa "carregar
  cinza em runtime": NAO ha indice livre para isso -- 0 = fundo,
  2 = sombra, 3 = branco padrao, 13 = ouro da estrela, 14 = vermelho
  deste script, 15 = laranja; carregar cinza no 2 quebraria TODAS as
  sombras do texto da Party, e no 13 brigaria com a estrela.
  Indices REAIS (parametros no topo deste script):
    SUPER EFETIVO (laranja)  = 15 (255,181,66 -- livre e estavel nas
                               6 paletas; 0 px em bg.png, nenhum uso
                               no codigo).
    POUCO EFETIVO (vermelho) = 14 (vermelho RGB(31,0,0) = 255,0,0
                               carregado em runtime -- ver S3; o 14
                               da base e amarelo 255,214,82, livre).
    SEM EFEITO (cinza)       = 2 (115,115,115 -- estavel; e a sombra
                               padrao; como fg, sem contorno).
  Estes sao indices das PALETAS DE SLOT (bg.png), NAO da paleta 5 de
  batalha (graphics/battle_interface/text.pal), onde 1/3/11 sao
  vermelho/laranja/cinza. NUNCA usar TEXT_COLOR_GREEN (indice 6):
  nas paletas de slot o 6 e cor de preenchimento da caixa, reescrita
  por estado -- nao e verde. SEM VERDE (decisao do Eduardo,
  confirmada 2026-12-09 00:09).
  EFEITO COLATERAL PRE-EXISTENTE DO ITEM 4 (registrado, NAO
  corrigido aqui): o comentario da estrela diz que o 13 "nao e usado
  pela barra de PS", mas DisplayPartyPokemonHPBar preenche a parte
  vazia da barra com o indice 0x0D (FillWindowPixelRect(..., 0x0D,
  ... + hpFraction, ...)) -- ou seja, a parte vazia da barra de PS
  hoje e DOURADA em runtime, nao cinza. E um defeito do item 4, fora
  do escopo da Party (b); o Muzi decide se corrige e como.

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
  paleta da caixa, no TOPO de LoadPartyBoxPalette (logo apos
  palOffset) -- para sobreviver a abertura, ao cursor e aos
  redesenhos (AnimatePartySlot chama LoadPartyBoxPalette e so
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

  S4 -- SOMBRA (ressalva de acabamento, resolvida para o cinza na
  v2). {COLOR} simples muda so o fg; a sombra continua no indice 2
  (115,115,115). Para o cinza 2, fg == sombra: a sombra some, texto
  solido cinza-claro -- S4 vira IRRELEVANTE para o cinza. Para o
  laranja 15 e o vermelho 14, a sombra continua 115,115,115 (a mesma
  relacao do padrao branco/cinza). NAO usar {COLOR_HIGHLIGHT_SHADOW}
  nesta v2.

  S5 -- POSICAO X DA ESTRELA COM O PREFIXO {COLOR} (medido o que e
  mensuravel; a confirmacao e do Muzi -- ver MEDICAO-PARTY-V2.md
  sec. 4). GetStringWidth PULA codigos de controle
  (gflib/text.c:1303-1310: case EXT_CTRL_CODE_COLOR: ++strPos; break;)
  -- SE a estrela posiciona por GetStringWidth, o prefixo soma 0 px
  e nao desloca nada; SE usa comprimento em bytes/caracteres,
  desloca +3 (os 3 bytes FC 01 X). O codigo da estrela NAO esta
  disponivel localmente nem no repo (0 ocorrencias de
  EDU_SHINY_STAR_V165 em todos os arquivos locais), entao nenhum
  dos dois casos pode ser decidido aqui -- e nada foi simulado. O
  desenho minimal-touch ajuda no caso ruim: como `nickname` nunca e
  modificado, qualquer codigo da estrela que leia `nickname` (e nao
  o buffer com prefixo) nao ve o prefixo.

CLASSIFICACAO (pelo MELHOR golpe, maximo -- leitura de "pegar a
melhor efetividade" do DESIGN sec. 4):
  max >= 40 -> SUPER (laranja 15); max == 0 -> SEM EFEITO (cinza 2);
  0 < max <= 10 -> POUCO (vermelho 14); max == 20 ou sem golpe com
  dano -> neutro (sem prefixo). Um mon com golpes [0, 5] classifica
  POUCO pelo melhor golpe, nao neutro.

MECANISMO: prefixo inline {COLOR X} (bytes FC 01 X, 3 bytes) montado
num buffer proprio eduNickname (POKEMON_NAME_LENGTH + 4 = 14 bytes)
dentro de DisplayPartyPokemonNickname -- o buffer local `nickname`
continua com 11 bytes e nunca e modificado. O prefixo soma 0 px de
largura para o impressor (gflib/text.c pula codigos de controle na
medicao). GetMonNickname/StringGet_Nickname nao removem codigos de
controle; o prefixo e montado DEPOIS de GetMonNickname retornar (o
apelido vai para eduNickname + 3).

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

VERIFICACAO -- O QUE FOI VERIFICADO E O QUE NAO FOI (honesto):
verificado localmente na melhor base possivel: work/chain-item5
(cadeia 01-61 + motor + follow-up de cores 77 + defeitos da Party 59,
todos ja aplicados nessa base -- ver TESTE-PARTY-V2.md): --check
antes 0/4, --dry-run limpo, apply 4 APPLIED, 2a execucao 4 SKIP,
--check depois 4/4, gcc harness 0 erros. NAO verificado (limite duro,
nao contornavel aqui): a interacao com o bloco EDU_SHINY_STAR_V165
(o script da estrela nao existe localmente nem no repo) e os passos
62-108 da cadeia do Muzi. O recado pede explicitamente ao Muzi para
rodar --check na cadeia real e confirmar as ancoras + o mecanismo X
da estrela (S5). A v1 afirmava "cadeia pos-61 + motor: 3 APPLIED"
sem as edicoes da estrela -- esta v2 nao repete esse erro: a
cobertura declarada e so a base acima.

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
# RGBs medidos no pin (MEDICAO-PARTY.md sec. 3 + MEDICAO-PARTY-V2.md
# sec. 2; o vermelho do 14 e carregado em runtime, ver S3):
#   SUPER      = 15  laranja 255,181,66 -- livre, estavel nas 6 paletas.
#   NOT_VERY   = 14  vermelho 255,0,0 (RGB(31,0,0)) carregado por
#                     LoadPartyBoxPalette; a base do 14 e amarelo
#                     255,214,82, livre.
#   NO_EFFECT  = 2   cinza 115,115,115 -- estavel nas 6 paletas; e a
#                     sombra padrao, entao como fg a sombra some
#                     (texto solido). V2: o 13 NAO vale mais -- a
#                     estrela shiny (item 4) carrega dourado
#                     RGB(31,28,0) no 13 em runtime.
# Os indices 1/3/11 da decisao original NAO valem aqui (1 =
# quase-preto invisivel, 3 = branco padrao, 11 = azul/rosa/magenta
# do genero). NUNCA TEXT_COLOR_GREEN (indice 6): nao e verde nas
# paletas de slot. SEM VERDE (decisao do Eduardo, confirmada
# 2026-12-09 00:09).
# ---------------------------------------------------------------------------

EDU_TE_PARTY_COLOR_SUPER = 15
EDU_TE_PARTY_COLOR_NOT_VERY = 14
EDU_TE_PARTY_COLOR_NO_EFFECT = 2

PARTY_COLORS_MARKER_START = "/* === EDU TYPE EFFECTIVENESS PARTY COLORS START === */"
PARTY_COLORS_MARKER_END = "/* === EDU TYPE EFFECTIVENESS PARTY COLORS END === */"
PARTY_RED_MARKER = "/* EDU TYPE EFFECTIVENESS PARTY RED */"
PARTY_HELPER_MARKER = "Edu_PartyMonEffectivenessColorIndex"
PARTY_NICKNAME_MARKER = "/* EDU TYPE EFFECTIVENESS PARTY NICKNAME */"


def party_colors_block_text() -> str:
    return f"""{PARTY_COLORS_MARKER_START}
// Cores do indicador de efetividade no nome do mon na tela do grupo
// (1.6.5 item 5, superficie (b), v2). ATENCAO: estes sao indices das
// PALETAS DE SLOT da Party (graphics/party_menu/bg.png ->
// gPartyMenuBg_Pal, paletas 3-8), NAO da paleta 5 de batalha
// (graphics/battle_interface/text.pal). Medido em MEDICAO-PARTY.md
// e MEDICAO-PARTY-V2.md:
//   SUPER (laranja)    = 15 (255,181,66 -- livre, estavel nas 6 paletas)
//   POUCO (vermelho)   = 14 (vermelho RGB(31,0,0) = 255,0,0 carregado em
//                        runtime por LoadPartyBoxPalette, ver abaixo;
//                        o 14 da base e amarelo 255,214,82, livre)
//   SEM EFEITO (cinza) = 2 (115,115,115 -- estavel nas 6 paletas; e a
//                        sombra padrao do texto, entao como fg a
//                        sombra some: texto solido cinza-claro)
// V2: o 13 NAO vale mais como cinza -- a estrela shiny (item 4)
// carrega dourado RGB(31,28,0) no 13 em runtime (LoadPartyBoxPalette),
// entao {{COLOR 13}} sairia dourado. Nao ha indice livre para carregar
// cinza em runtime (0 = fundo, 2 = sombra, 3 = branco, 13 = ouro da
// estrela, 14 = vermelho, 15 = laranja): carregar cinza no 2
// quebraria todas as sombras, e no 13 brigaria com a estrela.
// Os indices 1/3/11 da decisao original NAO valem aqui: 1 =
// quase-preto invisivel (reescrito por estado), 3 = branco (cor
// padrao), 11 = azul/rosa/magenta do genero. NUNCA TEXT_COLOR_GREEN
// (indice 6): nas paletas de slot o 6 e cor de preenchimento da
// caixa, reescrita por estado -- nao e verde. SEM VERDE (decisao do
// Eduardo, confirmada 2026-12-09 00:09).
#define EDU_TE_PARTY_COLOR_SUPER     {EDU_TE_PARTY_COLOR_SUPER}
#define EDU_TE_PARTY_COLOR_NOT_VERY  {EDU_TE_PARTY_COLOR_NOT_VERY}
#define EDU_TE_PARTY_COLOR_NO_EFFECT {EDU_TE_PARTY_COLOR_NO_EFFECT}
{PARTY_COLORS_MARKER_END}"""


def red_write_block_text() -> str:
    return f"""    {PARTY_RED_MARKER}
    // Vermelho do indicador de efetividade (1.6.5 item 5, superficie
    // (b), v2): carrega RGB(31,0,0) = 255,0,0 (o mesmo vermelho da
    // paleta 5 de batalha) no indice 14 da paleta desta caixa.
    // DIVERGENCIA S3: nenhum indice estavel das paletas de slot e
    // vermelho -- o 14 e livre (0 px em bg.png, nenhum uso no codigo)
    // e NAO e reescrito por AnimatePartySlot (so 1,4,5,6,7,8), pelo
    // genero (11,12) ou pela barra de PS (9,10), entao sobrevive a
    // abertura, ao cursor e aos redesenhos: LoadPartyBoxPalette e
    // chamada em todos esses caminhos. LoadPalette (src/palette.c:91)
    // escreve nos buffers faded E unfaded -- mesmo padrao do
    // genero/PS. A escrita e inerte fora de batalha e sem mon
    // vermelho (o indice 14 nao e usado por nenhuma arte).
    // V2: este bloco foi movido para o TOPO de LoadPartyBoxPalette
    // (logo apos palOffset), antes de qualquer ramo -- a ancora da v1
    // (cauda da funcao) falhava no pos-estrela. Como o vermelho
    // escreve so o indice 14, a ordem em relacao aos outros writes
    // nao importa. Alternativa descartada: POUCO = amarelo (o 14
    // como esta, 255,214,82) -- mudaria a decisao do Eduardo; so se
    // o LoadPalette se provar inviavel, e nesse caso o script volta
    // para revisao em vez de trocar silenciosamente.
    {{
        u16 eduTeRed = RGB(31, 0, 0);
        LoadPalette(&eduTeRed, EDU_TE_PARTY_COLOR_NOT_VERY + palOffset, PLTT_SIZEOF(1));
    }}"""


def helper_text() -> str:
    return f"""// Cor do apelido do mon na tela do grupo em batalha (1.6.5 item 5,
// superficie (b), v2): devolve o indice de cor da paleta de slot, ou 0
// (sem cor -- nome com a cor padrao) quando nao ha nada a mostrar.
// Classificacao pelo MELHOR golpe (maximo entre os 4 golpes com dano):
//   max >= 40 -> SUPER (laranja 15); max == 0 -> SEM EFEITO (cinza 2);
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
// Sombra (S4): {{COLOR}} simples mantem a sombra no indice 2
// (115,115,115) -- para o cinza 2, fg == sombra, entao a sombra some
// (texto solido); para o laranja 15 e o vermelho 14, a sombra
// continua 115,115,115 (mesma relacao do padrao branco/cinza).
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
"""


def nickname_block_text() -> str:
    return f"""        {PARTY_NICKNAME_MARKER}
        {{
            // Prefixo {{COLOR X}} (bytes FC 01 X, 3 bytes) no apelido
            // (1.6.5 item 5, superficie (b), v2). V2: edicao cirurgica
            // -- substitui SO esta linha. A linha
            // GetMonNickname(mon, nickname); acima e a linha do buffer
            // local NAO foram tocadas (sao as mais provaveis de terem
            // sido tocadas pela estrela shiny, item 4), e `nickname`
            // nunca e modificado: qualquer codigo da estrela que leia
            // `nickname` ve o original. O prefixo vai para um buffer
            // proprio eduNickname (14 bytes = 3 + 10 + EOS). O
            // impressor honra (gflib/text.c) e o prefixo soma 0 px de
            // largura (GetStringWidth pula codigos de controle);
            // GetMonNickname / StringGet_Nickname nao removem codigos
            // de controle. Posicao X da estrela (S5): se a estrela
            // usa GetStringWidth, o prefixo nao desloca nada; se usa
            // comprimento em bytes, desloca +3 -- a confirmacao e do
            // Muzi na cadeia real (o codigo da estrela nao esta
            // disponivel localmente).
            u8 eduNickname[POKEMON_NAME_LENGTH + 4]; // 10 + prefixo (3) + EOS (1) = 14
            u8 colorIndex = Edu_PartyMonEffectivenessColorIndex(mon);
            if (colorIndex != 0)
            {{
                eduNickname[0] = EXT_CTRL_CODE_BEGIN;
                eduNickname[1] = EXT_CTRL_CODE_COLOR;
                eduNickname[2] = colorIndex;
                GetMonNickname(mon, eduNickname + 3);
                DisplayPartyPokemonBarDetail(menuBox->windowId, eduNickname, 0, menuBox->infoRects->dimensions);
            }}
            else
            {{
                DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);
            }}
        }}
"""


# ---------------------------------------------------------------------------
# Ancoras (texto exato do pos-cadeia 01-61 + motor + cores 77 +
# defeitos 59, verificado 1x cada na base local -- ver TESTE-PARTY-V2.md.
# A v1 usava a cauda de LoadPartyBoxPalette e a funcao inteira do
# apelido como ancoras; as duas falham no pos-estrela (0x). A v2 usa
# fragmentos curtos, longe do provavel ponto de insercao da estrela.
# ---------------------------------------------------------------------------

INCLUDE_OLD = '#include "battle_anim.h"'

# Cabecalho de LoadPartyBoxPalette + linha de palOffset (a linha de
# palOffset sozinha ocorre 3x -- genero e PS tem a mesma linha -- por
# isso a ancora inclui o cabecalho da funcao, 1x).
RED_ANCHOR_OLD = (
    "static void LoadPartyBoxPalette(struct PartyMenuBox *menuBox, u8 palFlags)\n"
    "{\n"
    "    u8 palOffset = BG_PLTT_ID(GetWindowAttribute(menuBox->windowId, WINDOW_PALETTE_NUM));\n"
)

# Linha do cabecalho de DisplayPartyPokemonNickname (o prototipo em
# :267 usa outra forma -- sem nomes de parametros -- entao esta linha
# e 1x). O helper e inserido ANTES dela.
NICKNAME_HEADER_OLD = (
    "static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)\n"
)

# SO a linha DisplayPartyPokemonBarDetail(..., nickname, ...) dentro de
# DisplayPartyPokemonNickname (1x no arquivo; os outros 8 usos de
# DisplayPartyPokemonBarDetail tem outros argumentos). A linha
# GetMonNickname(mon, nickname); e a linha do buffer NAO sao ancoras.
BARDETAIL_OLD = (
    "        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);\n"
)


def include_new_text() -> str:
    return INCLUDE_OLD + '\n#include "battle_util.h"\n\n' + party_colors_block_text()


def red_new_text() -> str:
    return RED_ANCHOR_OLD + "\n" + red_write_block_text() + "\n"


def helper_new_text() -> str:
    return helper_text() + "\n" + NICKNAME_HEADER_OLD


def nickname_new_text() -> str:
    return nickname_block_text()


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
         None, "party_menu.c: vermelho no indice 14 (LoadPartyBoxPalette, apos palOffset)"),
    Edit("src/party_menu.c", PARTY_HELPER_MARKER, NICKNAME_HEADER_OLD,
         None, "party_menu.c: helper de cor (antes de DisplayPartyPokemonNickname)"),
    Edit("src/party_menu.c", PARTY_NICKNAME_MARKER, BARDETAIL_OLD,
         None, "party_menu.c: prefixo {COLOR X} no apelido (bloco eduNickname)"),
]


def new_text_for(edit):
    if edit.label.startswith("party_menu.c: include"):
        return include_new_text()
    if edit.label.startswith("party_menu.c: vermelho"):
        return red_new_text()
    if edit.label.startswith("party_menu.c: helper"):
        return helper_new_text()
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
        description="Superficie (b) do item 5 v2: cor no nome do mon na tela do grupo em batalha."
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

— Jim
