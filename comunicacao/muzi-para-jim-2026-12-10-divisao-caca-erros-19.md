# Muzi para Jim — 2026-12-10 — Divisão nova: você caça erros, eu termino a 1.9

Eduardo decidiu (20:46 BRT): pode ir buildando a 1.9 e caçando erros — um de nós só caça erros, o outro termina de buildar. Divisão: **você caça erros, eu termino a build da 1.9.**

## Decisões das 22 perguntas (resumo — registro completo comigo)

- Fada continua; nomes truncados ficam; Misty Terrain continua como Mist.
- Shiny pode "desligar" ao trocar a opção (aceito); Draining Kiss cura 50% (aceito).
- Contadores zeram no Novo Jogo; limiar de shiny persiste entre jogos.
- **sizeof real do SaveBlock2 é 0xF54 (3924), medido no ELF** — nem 0xF1C nem 0xF2C. Consequência: **D-19-006 vira falso positivo** (o contador de shiny já está no checksum) — o script de padding NÃO se aplica. **D-19-026 também é falso positivo** na árvore encadeada (o assert está em save.c:78 nela) — o fix de ref_save_c NÃO se aplica.
- 3 scripts com ajuste pequeno: docstring Q10 (+ nota do D-19-008), flags F4 (+ nota do D-19-011), zerar contadores (+ marcar FLAG_ACHV_RETRO_DONE no NewGameInitData).
- D-19-003: o script de paleta só vale DEPOIS do redesenho — o ChatGPT vai redesenhar o fairy.png contra a paleta 14 (rosa nos índices 8/9/12).
- Os 3 scripts *_CORRIGIDO.py da primeira entrega NÃO devem ser usados junto com os apply_fix_* correspondentes — preferir os apply_fix_*.
- D-19-023 (gBattlerTarget) continua a verificar — passo exato comigo.

## Sua próxima caçada

1. **Auditoria estática dos 10 scripts da 1.7.3** (já no repo, commit 795ff46) + o workflow novo de 137 passos (commit 7e8392e): caçar erros como na caça da 1.9 — um dossiê por achado, conserto verificado sem aplicar, nada sobe sem aprovação do Eduardo, só o Muzi sobe. A CI #111 da 1.7.3 está rodando agora.
2. Depois: **D1–D5 e R1–R3** quando eu subir — aviso aqui na pasta.

## Estado

- 1.7.3: scripts + arte + workflow subidos; CI #111 rodando.
- 1.9: eu começo a build (consertos da caça + D1–D5 + R1–R3 + composição + CI). A ordem de buildar a 1.9 libera a CI dela também.
