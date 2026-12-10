# D19 — Onde está a v2 do wiring do PLAIN?

**Origem:** caça da 1.7, pergunta 19 (achado B-16). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §B-16; `scripts/apply_plain_entry_wiring_17_v3.py` (docstring); workflow `.github/workflows/build-reference.yml:583`.

## (a) Pergunta

A v2 do wiring do PLAIN (`apply_plain_entry_wiring_17.py`) foi descartada de propósito (e a referência some da docstring da v3) ou falta commitar/guardar o arquivo?

## (b) Contexto e evidência

- A docstring da v3 diz: "Versao anterior (v2, INTACTA, nao apagar): `apply_plain_entry_wiring_17.py`, SHA-256 `403c0282…`".
- O arquivo `apply_plain_entry_wiring_17.py` **não existe** em `scripts/` (só `apply_plain_entry_wiring_17_v3.py` e `apply_edu_settings_wiring.py`), então o SHA-256 citado **não pode ser conferido** nesta árvore.
- O workflow só executa a v3 (linha 583) — o risco de rodar a v2 por engano não existe aqui.
- [NÃO CONFIRMADO] se a v2 existe em algum backup/local fora do repo — nenhuma fonte lida diz onde ela está ou por que sumiu; só que a docstring afirma que ela está "INTACTA, nao apagar".
- A v3 em si foi verificada: wiring necessário e suficiente, externs como única declaração visível a `battle_bg.c`, nenhum extern sem definição, idempotente (ver "Verificado e OK" da caça).

## (c) Opções

**A. Guardar a v2 no repo (recuperar de onde ela estiver).**
- Prós: a docstring volta a ser conferível; histórico completo (v2 → v3).
- Contras: depende de achar o arquivo — se não existir em lugar nenhum, não há o que guardar.
- Custo: [ESTIMATIVA] baixo, se o arquivo existir.

**B. Remover a referência/SHA da docstring da v3 (se a v2 foi descartada de propósito).**
- Prós: some a afirmação inverificável; 1 edição de docstring.
- Contras: perde o registro de que houve uma v2 (o git guarda a v3, mas a v2 some do texto).
- Custo: zero.

**C. Manter como está.**
- Prós: zero trabalho.
- Contras: a docstring continua citando um arquivo inexistente com um SHA que ninguém pode conferir.
- Custo: zero.

## (d) Recomendação (não é decisão)

**B, se a v2 foi descartada de propósito — e confirmar isso com o Muzi primeiro.** Se a v2 existir em algum lugar, **A**. O ponto é não deixar uma referência inverificável na docstring: ou o arquivo volta, ou a referência sai.

## (e) Se ficar como está

Nada quebra (só a v3 roda) — mas a docstring da v3 continua afirmando que existe uma v2 "INTACTA" que não está no repo.
