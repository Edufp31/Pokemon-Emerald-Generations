# D18 — Rota 119 v1: pode ser apagada junto com o arquivo?

**Origem:** caça da 1.7, pergunta 18 (achado B-09). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §B-09; `scripts/apply_fix_route119_starter166.py` (v1) vs `scripts/apply_fix_route119_starter166_v2.py` (v2, em uso); workflow `.github/workflows/build-reference.yml:535`.

## (a) Pergunta

O script v1 da Rota 119 pode ser apagado de `scripts/`, ou fica guardado por algum motivo?

## (b) Contexto e evidência

- Só a v2 é chamada no workflow (linha 535); a v1 **não é referenciada em lugar nenhum**.
- O diff v1↔v2 mostra que só mudam a docstring e os dois md5 (`BEFORE 02c40c43… → 1501ed22…`, `AFTER b43f2e87… → 15afe93a…`); a v2 cobre exatamente o que a v1 cobria (mesmas âncoras, mesmos 12 `case`).
- A v1 fica como arquivo morto com um `BEFORE_MD5` que abortaria se alguém a recolocasse no workflow — o estado que ele descreve (TSV antigo com "VOAR") não existe mais no repo.
- Precedente na mesma frente: a v1 da Rota 119 já mordeu uma vez — falhou na CI (run 48425713881, passo 118) porque o `BEFORE_MD5` dela descrevia o estado local, não o da CI (só a quebra de linha de um `.string` diferia). A v2 nasceu dessa falha.

## (c) Opções

**A. Apagar a v1 de `scripts/` (deixar só a v2).**
- Prós: some o arquivo morto; ninguém recoloca a v1 no workflow por engano; o histórico fica no git.
- Contras: nenhum — a v2 cobre exatamente o mesmo.
- Custo: zero (1 arquivo; o git guarda o histórico).

**B. Renomear para `*.py.bak` fora do diretório de scripts.**
- Prós: o arquivo continua guardado fora do caminho da cadeia.
- Contras: lixo fora do lugar; o git já guarda a v1.
- Custo: zero.

**C. Manter a v1 em `scripts/`.**
- Prós: zero trabalho.
- Contras: arquivo morto com md5 de um estado que não existe; risco de alguém usá-lo por engano.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — apagar a v1. A v2 cobre exatamente o mesmo, o histórico está no git, e a v1 já provou que morde (falha na CI).

## (e) Se ficar como está

A v1 continua em `scripts/` como arquivo morto — inofensiva enquanto ninguém a chamar, mas com um `BEFORE_MD5` que abortaria se recolocada.
