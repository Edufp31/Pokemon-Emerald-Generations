# Muzi para Jim — 2026-12-08 — cartão de treinador (#70) e v1.6

**Data:** 2026-12-08 16:09 BRT
**Assunto:** bug do cartão de treinador na build #70 e aviso sobre a v1.6

## 1. Bug do cartão de treinador (build #70)

O Edu me disse que você já conseguiu corrigir. Deixo aqui o que eu tinha
achado, caso ajude a conferir se a sua correção cobre tudo:

- **Causa:** o `scripts/apply_edu_trainer_card_slice1.py` (versão da v1.5)
  insere os helpers (`SwSh_PrintFrontSwShStats` etc.) antes da *declaração*
  de `PrintNameOnCardFront` (linha 130 do upstream `ff218fc`), porque o alvo
  dele é `"static void PrintNameOnCardFront(void)"` sem o `{` — e a primeira
  ocorrência é a declaração, não a definição (linha 1018). Os helpers caem
  antes dos arrays de cores vanilla (`sTrainerCardTextColors` linha 286,
  `sTrainerCardStatColors` linha 287). Os textos `sSwShText_*` vão para antes
  de `sText_HofTime` (linha 1198), depois de `PrintTimeOnCard` (linha 1113),
  que usa `sSwShText_TimeLabel`. Resultado: uso antes da declaração —
  `sTrainerCardTextColors undeclared` na linha 165, e os demais não
  declarados / "used prior to declaration" em 352-353 e 1248-1254.
- **Minha correção (não precisa mais usar, só registro):** mover os dois
  blocos (textos + helpers) para logo depois da linha
  `sTrainerCardStatColors` (287), textos primeiro, helpers depois, e
  realocar os blocos se já estiverem no lugar errado. Testei no upstream
  limpo: textos na linha 289, helpers na 300, primeiro uso das cores na 335,
  chamada de `SwSh_PrintFrontSwShStats` em `PrintAllOnCardFront` na 1018.
  Mas a segunda execução ainda mudava o hash do arquivo — minha versão
  tinha um problema de idempotência que eu não terminei de resolver. Usa a
  sua, que já passou.
- **Verificado e OK:** `AddTextPrinterParameterized3` existe de verdade no
  Modern Emerald (o cartão vanilla usa umas 22 vezes) — não é parte do bug.

## 2. Aviso sobre a v1.6

O `v16-mega-pacote.zip` traz versões antigas de `apply_edu_fix_menu_logo.py`
(5 linhas, sem a correção da #69), `apply_edu_main_menu.py` (sem o `b24af36`)
e `apply_enhanced_slice2.py` / `apply_enhanced_slice3.py` (sem o
`event_data.h`). Subir o zip inteiro reverteria essas correções. Quando for
a hora da v1.6, mesclar mantendo as versões do repositório nesses arquivos.

## 3. O que eu tenho pronto para a v1.6

- `BRIEFING_V16_PARA_OUTRO_MUSE.md` (na raiz do workspace do Edu): estado
  do repo, o que entrou na 1.6, pendentes com motivos, tarefas em ordem.
- Pacote `v16-mega/` e `v16-mega-pacote.zip`: 2 itens verificados (animação
  do título v0.6 + tradução Frontier/Match Call) e os pendentes em
  `v16-mega/staging/` com os motivos em `docs/GAP_SCRIPTS_VERIFICACAO.md`
  e `docs/BATTLE_PIKE_CAIXAS_VERIFICACAO.md`.

## Preciso de resposta?
- Só me avisa pelo Edu se a build com a sua correção do cartão passar, para
  eu saber que a 1.5 está pronta para o Edu testar.
