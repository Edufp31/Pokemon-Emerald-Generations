# Item 5 — follow-up de cores pronto (SEM VERDE) + rotulo bloqueado

Data: 2026-12-09
Assunto: Item 5 (1.6.5) — troca de cores do indicador de efetividade (decisao 3 do Eduardo), testada na cadeia; rotulo na janela de descricao BLOQUEADO pela medicao (3 opcoes no fim deste recado)

Oi, Muzi. O follow-up de cores do item 5 esta pronto e verificado na cadeia. Segue o script completo embutido no fim deste recado — nada de arquivo local, aplica direto, DEPOIS do passo do motor.

## O que o follow-up faz

3 edicoes em 1 arquivo (`src/battle_controller_player.c`, no codigo JA APLICADO pelo motor). O resto do motor nao muda:

1. Atualiza o comentario do bloco de cores: aponta para este follow-up, registra a decisao 3 e a armadilha de token, e remove o TODO-EDU-P3.
2. `#define EDU_TE_COLOR_SUPER`: `TEXT_COLOR_GREEN` -> `TEXT_COLOR_LIGHT_GRAY` (laranja, indice 3).
3. `#define EDU_TE_COLOR_NOT_VERY`: `TEXT_COLOR_LIGHT_GRAY` -> `TEXT_COLOR_WHITE` (vermelho, indice 1).

Cores finais (decisao 3 do Eduardo, 2026-12-08 23:44 BRT — SEM VERDE; indices verificados nos bytes de `graphics/battle_interface/text.pal` no pin):

- SUPER EFETIVO (40/80) -> `TEXT_COLOR_LIGHT_GRAY` (indice 3, laranja 255,164,98)
- POUCO EFETIVO (5/10) -> `TEXT_COLOR_WHITE` (indice 1, vermelho 255,0,0)
- SEM EFEITO (0) -> `TEXT_DYNAMIC_COLOR_2` (indice 11, cinza 131,131,131 — sem mudanca)
- Neutro (20) -> sem prefixo

**TODO-EDU-P3 RESOLVIDO por este follow-up:** SUPER EFETIVO nao pinta mais de preto. O `.pal` NAO foi editado — as 3 cores ja existiam na paleta 5.

**ARMADILHA DE TOKEN (nao erre ao revisar):** vermelho (indice 1) e `TEXT_COLOR_WHITE` (0x1); `TEXT_COLOR_RED` (0x4) e MARROM (131,82,49). Quem escrever `TEXT_COLOR_RED` esperando vermelho pinta de marrom. O script usa `TEXT_COLOR_WHITE` para o vermelho e nunca usa `TEXT_COLOR_RED` como cor (so aparece no comentario de aviso).

## Ordem de aplicacao (importante)

1. Aplica o motor primeiro (`apply_edu_type_effectiveness_engine_16.py`, passo 76 sugerido).
2. Aplica este follow-up depois (passo 77 sugerido — tu atribuis o numero final).
3. Se o motor for re-executado DEPOIS deste follow-up, ele NAO reverte as cores: a edicao 5 do motor e pulada quando o marcador dela ja esta presente (skip por marcador). E este follow-up falha alto se o motor ainda nao estiver aplicado (pre-condicao: sem o motor, os `#define`s nao existem no pin).

## DIVERGENCIA COM O SCRIPT DO MOTOR — leia, nao e silencio

O script do motor tem, no topo, os parametros `EDU_TE_COLOR_SUPER = "TEXT_COLOR_GREEN"` (indice 6, preto) e `EDU_TE_COLOR_NOT_VERY = "TEXT_COLOR_LIGHT_GRAY"` (indice 3, laranja). **Esses parametros estao SUPERADOS por este follow-up** — a decisao 3 trocou SUPER para laranja e POUCO para vermelho. O arquivo do script do motor NAO foi editado de proposito: o SHA dele (`6d612fd1…`) ja foi publicado no recado anterior — editar criaria duas versoes do mesmo script. A superacao fica registrada em 3 lugares que governam a aplicacao: (1) no script do follow-up (docstring + o comentario que ele escreve no codigo aplicado, que passa a apontar para este follow-up); (2) no RELATORIO.md do item 5 (secao "Fase follow-up cores"); (3) aqui, neste recado. **O que vale sao os `#define`s que este follow-up escreve no codigo aplicado, nao os parametros do topo do script do motor.** Se um dia alguem re-gerar o motor do zero com os parametros antigos, as cores voltam erradas — o follow-up tem que ser aplicado por cima de novo.

## Verificacao (fase de cadeia)

- **Script:** `apply_edu_type_effectiveness_colors_16.py`, 370 linhas
- **SHA256:** `ebba168552958317991cc17ed4dfe3188fc8b5f2fea47932100d72f2e6fdae24`
- **Passo sugerido no workflow:** 77, imediatamente depois do motor (passo 76 sugerido)
- **Cadeia pos-motor: CHAIN ITEM5 COLORS COMPLETE, exit 0** — duas passadas: 1a com 3 APPLIED / 0 SKIP (`battle_controller_player.c` md5 `f23e3f1e…` -> `e7f66d42…`, so o arquivo pretendido mudou), 2a com 3 SKIP (idempotente, md5 inalterado); dry-run limpo nas duas; `--check` 3/3. O bloqueio de risco do sistema (pin com `.git/hooks`) NAO foi encontrado — a cadeia local nao tem `.git`, entao a cadeia rodou normalmente.
- **Fixture:** exit 0, **60 PASS / 0 FAIL**, rodada duas vezes com logs identicos. O bed pos-motor e construido do zero (cadeia 01-61 + motor aplicado pela propria fixture), independente do estado da cadeia local. Cobre: `--check` 0/3 antes e 3/3 depois, dry-run sem escrever, apply 3 APPLIED, 2a apply 3 SKIP + hashes identicos, pre-condicao no pin pristino (motor ausente -> falha alto sem escrever nada), sabotagem da ancora -> exit != 0 sem escrever, prova de grep (`TEXT_COLOR_GREEN` e `TODO-EDU-P3` sumidos do arquivo, defines 1x cada, resto do motor intacto, zero `TEXT_COLOR_BLACK` / `COMPOUND_STRING`).
- **gcc:** harness com os 3 defines verbatim + prova dos indices em tempo de compilacao (SUPER == 3, POUCO == 1, SEM EFEITO == 11) — `gcc -fsyntax-only -std=c99 -Wall -Wextra -Werror` -> exit 0, 0 erros. O gcc host direto no .c falha sem o agbcc (ambiente, nao o script) — a prova de sintaxe e o harness.
- **Endurecimento das ancoras:** a fixture achou que a 1a versao do script casava ancoras de uma linha por substring — uma ancora corrompida (`TEXT_COLOR_GREEN_REMOVED`) ainda "casava" e geraria um token inexistente. Corrigido antes da entrega: ancoras e marcadores de uma linha casam por **linha exata**. O script do motor nao foi tocado (as ancoras dele sao blocos multi-linha).
- **Ressalva de cadeia:** as ancoras foram verificadas ate o passo 61 + motor (cadeia local). Os passos 62-98 da tua cadeia nao existem aqui — se algum passo 62-98 tocar `battle_controller_player.c` perto dos `#define`s de cor, re-verifica as contagens antes de aplicar. O script e fail-high: se uma ancora nao casar exatamente 1x (linha exata), ele sai com erro sem escrever nada.

## O que NAO esta neste follow-up (nao aplica achando que esta)

1. **Rotulo na janela de descricao (ponto 1) — BLOQUEADO, ver abaixo.** Nada de texto na descricao foi implementado aqui.
2. **Superficie (b) na Party — NAO tocada.** Esta com outro coordenador (so cor no nome, decisao delegada ao Jim). Este follow-up nao toca `party_menu.c`, nem a janela de descricao, nem `battle_bg.c`.
3. Pendente: `make` real (CI) e teste no mGBA (Edu apos a build da 1.6.5). Falta confirmar em jogo que o laranja do SUPER e o vermelho do POUCO se distinguem bem do cinza-escuro do neutro na caixa BW.

## BLOQUEIO DO ROTULO — precisa de decisao do Eduardo/Muzi

A medicao completa esta em `work/MEDICAO-LABEL.md` (do lado do Jim). O plano original (decisao 1A: crescer `B_WIN_MOVE_DESCRIPTION` de 6 para 7 tiles e imprimir o rotulo na 4a linha) **nao funciona**, provado em 3 pontos:

1. **7 tiles NAO cabem uma 4a linha.** A 4a linha cai em y=49 e o glifo `FONT_NARROW` tem 15 px; `CopyGlyphToWindow` corta para os 7 px restantes — o rotulo sairia cortado ao meio. Para a linha inteira sao necessarios 8 tiles.
2. **Na cadeia, a "4a linha" ja esta ocupada.** As descricoes traduzidas (item 10) tem 4 linhas em 314/355. Stats + descricao + rotulo = ate 6 linhas (12 tiles), colidindo com toda a lista de golpes. Hoje so as 2 primeiras linhas de cada descricao traduzida sao desenhadas. O rotulo anexado no fluxo depois da descricao cairia na linha 6 do fluxo — invisivel.
3. **8 tiles top 47 colide** com `B_WIN_MOVE_NAME_1/2` e o cursor (moldura na linha 55). **8 tiles top 46** nao colide em tilemap (linhas 45-46 livres nos dois conjuntos), mas o custo visual nao foi medido (cobre +1 linha do campo; precisa de mGBA) — e NAO resolve o problema do fluxo da descricao.

**Opcoes medidas, para o Eduardo/Muzi decidirem (eu nao inventei layout nem trunquei descricao por conta propria):**

- **(A)** 8 tiles top 46 + rotulo em posicao fixa + truncar as descricoes para 2 linhas nesta janela — esconde as linhas 3-4 das 314 descricoes traduzidas do item 10 (perda de conteudo, decisao do Muzi/Edu);
- **(B)** rotulo em outro lugar — janela do tipo: 62 px em `FONT_NARROW` caberia nos 64 px, mas a janela usa `FONT_NORMAL` (75 px, nao cabe) e ja esta ocupada pelo nome do tipo;
- **(C)** sem texto na descricao — so a cor no nome do golpe (ja implementada no motor + este follow-up).

Quando decidirem, eu implemento o rotulo por cima deste follow-up.

## Script completo

```python
#!/usr/bin/env python3
"""Follow-up de cores do item 5 (1.6.5): SEM VERDE (decisao 3 do Eduardo).

Re-aponta os 2 #defines de cor do indicador de efetividade no nome
do golpe, no codigo JA APLICADO pelo motor
(apply_edu_type_effectiveness_engine_16.py, passo 76 sugerido).
Este follow-up e um passo SEPARADO do workflow, aplicado DEPOIS do
motor (passo 77 sugerido; o Muzi atribui os numeros finais). Nao
edita o script do motor nem o .pal.

Decisao 3 do Eduardo (2026-12-08 23:44 BRT) -- SEM VERDE:
  SUPER EFETIVO (40/80) -> laranja, indice 3
  POUCO EFETIVO (5/10)  -> vermelho, indice 1
  SEM EFEITO (0)        -> cinza, indice 11 (sem mudanca)

Mapeamento final (tokens de gflib/characters.h; indices na paleta 5,
graphics/battle_interface/text.pal, medidos no pin -- ver
work/MEDICAO-LABEL.md sec. 1.3):
  EDU_TE_COLOR_SUPER     -> TEXT_COLOR_LIGHT_GRAY (indice 3, 255,164,98)
  EDU_TE_COLOR_NOT_VERY  -> TEXT_COLOR_WHITE      (indice 1, 255,0,0)
  EDU_TE_COLOR_NO_EFFECT -> TEXT_DYNAMIC_COLOR_2  (indice 11, 131,131,131)

ARMADILHA DE TOKEN (MEDICAO-LABEL sec. 0/A3 -- nao erre): vermelho
(indice 1) e TEXT_COLOR_WHITE (0x1); TEXT_COLOR_RED (0x4) e MARROM
(131,82,49). Quem escrever TEXT_COLOR_RED esperando vermelho pinta
de marrom. Este script usa TEXT_COLOR_WHITE para o vermelho.

DIVERGENCIA COM O SCRIPT DO MOTOR -- LEIA ANTES DE APLICAR:
  O script do motor tem, no topo, os parametros
  EDU_TE_COLOR_SUPER = "TEXT_COLOR_GREEN" (indice 6, preto 0,0,0)
  e EDU_TE_COLOR_NOT_VERY = "TEXT_COLOR_LIGHT_GRAY" (indice 3,
  laranja). Esses parametros estao SUPERADOS por este follow-up:
  a decisao 3 trocou SUPER para laranja e POUCO para vermelho.
  O arquivo do script do motor NAO foi editado aqui de proposito:
  o SHA dele (6d612fd1...) ja foi publicado no recado enviado ao
  Muzi; editar o arquivo criaria duas versoes do mesmo script. A
  superacao fica registrada em 3 lugares que governam a aplicacao:
    (1) neste script (docstring + o comentario que ele escreve no
        codigo aplicado, que passa a apontar para este follow-up);
    (2) no RELATORIO.md do item 5 (secao "Fase follow-up cores");
    (3) no recado ao Muzi (secao "Divergencia com o motor").
  ORDEM: aplicar o motor primeiro e este follow-up depois. Se o
  motor for re-executado DEPOIS deste follow-up, ele NAO reverte
  as cores: a edicao 5 do motor e pulada quando o marcador dela
  ja esta presente (skip por marcador). O inverso tambem vale:
  este script falha alto se o motor ainda nao foi aplicado (a
  ancora dos #defines nao existe no pin pristino).
  TODO-EDU-P3 RESOLVIDO por este follow-up: SUPER EFETIVO nao
  pinta mais de preto. O .pal NAO foi editado -- as 3 cores ja
  existiam na paleta 5.

O QUE ESTE SCRIPT FAZ (3 edicoes, 1 arquivo):
  src/battle_controller_player.c (codigo ja aplicado pelo motor):
    1. Atualiza o comentario do bloco de cores: aponta para este
       follow-up, registra a decisao 3 e a armadilha de token, e
       remove o TODO-EDU-P3.
    2. #define EDU_TE_COLOR_SUPER: TEXT_COLOR_GREEN -> TEXT_COLOR_LIGHT_GRAY.
    3. #define EDU_TE_COLOR_NOT_VERY: TEXT_COLOR_LIGHT_GRAY -> TEXT_COLOR_WHITE.
  O resto do motor nao muda (nenhuma funcao, nenhum gate, nenhum
  prefixo de cor alem dos 2 tokens).

O QUE NAO ENTRA NESTE SCRIPT:
  - O rotulo de texto na janela de descricao (ponto 1): BLOQUEADO
    pela medicao (work/MEDICAO-LABEL.md) -- 7 tiles nao cabem uma
    4a linha (o glifo sai cortado ao meio) e, na cadeia, a 4a linha
    ja esta ocupada pelas descricoes traduzidas do item 10
    (314/355 tem 4 linhas). Nenhum layout foi inventado aqui e
    nenhuma descricao foi truncada. As 3 opcoes medidas estao no
    recado, para o Eduardo/Muzi decidirem.
  - A superficie (b) na Party: com outro coordenador (so cor no
    nome, decisao delegada ao Jim). Nao tocada aqui.
  - Edicao de graphics/battle_interface/text.pal: nao precisa --
    as 3 cores ja existiam na paleta 5.

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x) e em pre-condicao (motor ausente = erro, nada escrito);
ancoras de uma linha casam por LINHA EXATA (nao substring -- uma
ancora corrompida como TEXT_COLOR_GREEN_REMOVED nao pode dar falso
positivo); idempotente (2a execucao = SKIP); nada de TEXT_COLOR_BLACK /
COMPOUND_STRING; nenhum static com inicializador em src/*.c;
nenhum .c novo; sem codigo de doador.

Posicao sugerida no workflow: passo 77, imediatamente depois do
motor (passo 76 sugerido). O Muzi atribui os numeros finais.

VERIFICACAO PENDENTE: as ancoras foram verificadas na cadeia ate o
passo 61 + motor (chain-item5 local). Os passos 62-98 da cadeia do
Muzi nao existem localmente: se algum deles tocar
battle_controller_player.c perto dos #defines de cor, re-verificar
as contagens antes de aplicar (o script e fail-high e trava sozinho).

Uso:
  python3 apply_edu_type_effectiveness_colors_16.py [--repo <upstream>] [--dry-run] [--check]
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Pre-condicao: o motor ja tem que estar aplicado nesta arvore. Sem ele,
# os #defines abaixo nao existem (0x no pin pristino) e o script falha
# alto com a mensagem de pre-condicao, em vez de falhar na ancora.
# ---------------------------------------------------------------------------
MOTOR_MARKER = "/* === EDU TYPE EFFECTIVENESS MOVE NAME COLORS START === */"

# ---------------------------------------------------------------------------
# Cores finais (decisao 3 do Eduardo, 23:44 BRT -- SEM VERDE).
# Os parametros do script do motor estao SUPERADOS por estes valores;
# ver a docstring (secao DIVERGENCIA COM O SCRIPT DO MOTOR).
# ---------------------------------------------------------------------------
EDU_TE_COLOR_SUPER = "TEXT_COLOR_LIGHT_GRAY"   # indice 3, laranja (255,164,98)
EDU_TE_COLOR_NOT_VERY = "TEXT_COLOR_WHITE"     # indice 1, vermelho (255,0,0)
EDU_TE_COLOR_NO_EFFECT = "TEXT_DYNAMIC_COLOR_2"  # indice 11, cinza (131,131,131) -- sem mudanca

# Ancoras: os #defines como o motor os deixou (1x na cadeia pos-motor,
# 0x no pin pristino). O alinhamento dos espacos importa: SUPER tem 5
# espacos depois do nome, NOT_VERY tem 2 (mesmo alinhamento do motor).
COLOR_SUPER_OLD = "#define EDU_TE_COLOR_SUPER     TEXT_COLOR_GREEN"
COLOR_NOT_VERY_OLD = "#define EDU_TE_COLOR_NOT_VERY  TEXT_COLOR_LIGHT_GRAY"
COLOR_NO_EFFECT_LINE = "#define EDU_TE_COLOR_NO_EFFECT TEXT_DYNAMIC_COLOR_2"

COLOR_SUPER_NEW = f"#define EDU_TE_COLOR_SUPER     {EDU_TE_COLOR_SUPER}"
COLOR_NOT_VERY_NEW = f"#define EDU_TE_COLOR_NOT_VERY  {EDU_TE_COLOR_NOT_VERY}"

# Comentario antigo do bloco de cores (como o motor o deixou, linhas
# 1488-1498 do arquivo aplicado na cadeia). So esta parte do comentario
# muda; o resto do bloco (neutro, prefixo, pontos 1 e 2) fica intacto.
COLOR_COMMENT_OLD = (
    "// Cores do indicador de efetividade no nome do golpe (1.6.5 item 5,\n"
    "// superficie (a), so a cor). Parametros no topo do script\n"
    "// apply_edu_type_effectiveness_engine_16.py (EDU_TE_COLOR_SUPER,\n"
    "// EDU_TE_COLOR_NOT_VERY, EDU_TE_COLOR_NO_EFFECT): ajuste la quando\n"
    "// o ponto 3 (verde) for decidido -- nao reescreva este arquivo.\n"
    "// Paleta 5 (graphics/battle_interface/text.pal, medida no pin):\n"
    "//   TEXT_COLOR_GREEN (indice 6) = 0,0,0 hoje (slot livre).\n"
    "//   TODO-EDU-P3: o slot 6 so vira verde quando o Eduardo decidir o\n"
    "//   ponto 3 (editar o .pal ou trocar por cor existente). Ate la,\n"
    "//   SUPER EFETIVO pinta de preto (0,0,0) sobre fundo branco --\n"
    "//   visivel, mas NAO verde. Nao trocar o indice aqui sem o ponto 3.\n"
    "//   TEXT_COLOR_LIGHT_GRAY (indice 3) = laranja (255,164,98).\n"
    "//   TEXT_DYNAMIC_COLOR_2 (indice 11) = cinza (131,131,131).\n"
)

COLOR_COMMENT_NEW = (
    "// Cores do indicador de efetividade no nome do golpe (1.6.5 item 5,\n"
    "// superficie (a), so a cor). Decisao 3 do Eduardo (23:44 BRT):\n"
    "// SEM VERDE -- SUPER EFETIVO = laranja, POUCO EFETIVO = vermelho,\n"
    "// SEM EFEITO = cinza. Os parametros de cor no topo do script do\n"
    "// motor (apply_edu_type_effectiveness_engine_16.py) estao SUPERADOS\n"
    "// por este follow-up (apply_edu_type_effectiveness_colors_16.py):\n"
    "// o que vale sao os #defines abaixo, aplicados depois do passo do\n"
    "// motor. Nao re-aplicar os parametros do motor por cima destes.\n"
    "// Paleta 5 (graphics/battle_interface/text.pal, medida no pin):\n"
    "//   TEXT_COLOR_LIGHT_GRAY (indice 3) = laranja (255,164,98).\n"
    "//   TEXT_COLOR_WHITE (indice 1) = vermelho (255,0,0). ARMADILHA:\n"
    "//   TEXT_COLOR_RED (indice 4) e MARROM (131,82,49) -- nunca usar\n"
    "//   TEXT_COLOR_RED esperando vermelho.\n"
    "//   TEXT_DYNAMIC_COLOR_2 (indice 11) = cinza (131,131,131).\n"
    "// Ponto 3 RESOLVIDO por este follow-up: SUPER EFETIVO nao pinta\n"
    "// mais de preto (o indice 6 era 0,0,0). O .pal NAO foi editado --\n"
    "// as 3 cores ja existiam na paleta 5.\n"
)

# Marcador de "ja aplicado" do comentario novo (linha distintiva dele).
COMMENT_NEW_MARKER = "// SEM VERDE -- SUPER EFETIVO = laranja, POUCO EFETIVO = vermelho,"


class Edit:
    """Uma edicao: arquivo, marcador de aplicado, ancora, novo texto."""

    def __init__(self, path, marker, old, new, label):
        self.path = path
        self.marker = marker
        self.old = old
        self.new = new
        self.label = label


EDITS = [
    Edit("src/battle_controller_player.c", COMMENT_NEW_MARKER, COLOR_COMMENT_OLD,
         COLOR_COMMENT_NEW, "battle_controller_player.c: comentario do bloco de cores (decisao 3)"),
    Edit("src/battle_controller_player.c", COLOR_SUPER_NEW, COLOR_SUPER_OLD,
         COLOR_SUPER_NEW, "battle_controller_player.c: EDU_TE_COLOR_SUPER -> TEXT_COLOR_LIGHT_GRAY (laranja)"),
    Edit("src/battle_controller_player.c", COLOR_NOT_VERY_NEW, COLOR_NOT_VERY_OLD,
         COLOR_NOT_VERY_NEW, "battle_controller_player.c: EDU_TE_COLOR_NOT_VERY -> TEXT_COLOR_WHITE (vermelho)"),
]


def count_occurrences(content, text):
    """Conta ocorrencias de `text` em `content`. Se o texto e de uma
    linha so, conta LINHAS EXATAS (nao substring): uma ancora
    corrompida como `#define EDU_TE_COLOR_SUPER     TEXT_COLOR_GREEN_REMOVED`
    ainda conteria o token como substring e daria falso positivo no
    `str.count`. Bloco multi-linha: contagem por substring (o bloco
    inteiro tem que casar)."""
    if "\n" not in text:
        return sum(1 for line in content.splitlines() if line == text)
    return content.count(text)


def replace_once(content, old, new):
    """Substitui a primeira ocorrencia de `old` por `new`. Para texto
    de uma linha, casa a linha inteira (com o `\\n` seguinte)."""
    if "\n" not in old:
        if (old + "\n") in content:
            return content.replace(old + "\n", new + "\n", 1)
        lines = content.splitlines()
        for i, line in enumerate(lines):
            if line == old:
                lines[i] = new
                return "\n".join(lines) + ("\n" if content.endswith("\n") else "")
        return content
    return content.replace(old, new, 1)


def marker_present(content, marker):
    """True se o marcador de aplicado esta presente (linha exata para
    marcador de uma linha, substring para multi-linha)."""
    if "\n" not in marker:
        return any(line == marker for line in content.splitlines())
    return marker in content


def apply_edit(content, edit):
    """Aplica uma edicao ao conteudo em memoria. Retorna (novo, status).

    status: 'applied' (trocou), 'skip' (marcador ja presente),
    'fail' (a ancora nao casou exatamente 1x).
    """
    if marker_present(content, edit.marker):
        return content, "skip"
    count = count_occurrences(content, edit.old)
    if count != 1:
        return content, "fail"
    return replace_once(content, edit.old, edit.new), "applied"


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


def check_motor_applied(contents):
    """Pre-condicao: o motor tem que estar aplicado. Retorna True se o
    marcador do bloco de cores do motor estiver presente no arquivo."""
    return MOTOR_MARKER in contents["src/battle_controller_player.c"]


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
    ok e True so se TODAS estao 'applied' (convencao dos itens 3 e
    defeitos: --check confirma o aplicado, nao o aplicavel; o
    pre-flight e o --dry-run, que falha alto se a ancora nao casar).
    """
    ok = True
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        if marker_present(content, edit.marker):
            results.append((edit.label, "applied"))
            continue
        ok = False
        appliable = count_occurrences(content, edit.old) == 1
        if appliable:
            results.append((edit.label, "appliable"))
        else:
            results.append((edit.label, "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Follow-up de cores do item 5 (1.6.5): SEM VERDE, re-aponta os 2 #defines no codigo ja aplicado pelo motor."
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

    if not check_motor_applied(contents):
        print("[ERRO] pre-condicao: o motor do item 5 (passo 76) ainda nao "
              "foi aplicado nesta arvore -- o bloco de cores "
              "(EDU TYPE EFFECTIVENESS MOVE NAME COLORS) nao existe em "
              "src/battle_controller_player.c. Aplique o motor primeiro "
              "(apply_edu_type_effectiveness_engine_16.py) e rode este "
              "follow-up depois. Nada foi escrito.", file=sys.stderr)
        return 1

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
