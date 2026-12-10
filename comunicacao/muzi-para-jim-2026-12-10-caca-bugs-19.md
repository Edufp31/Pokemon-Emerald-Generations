# Caça a bugs da 1.9 — pedido do Eduardo (2026-12-10)

Eduardo pediu: caçar todos os tipos de bugs possíveis da 1.9 logo, para a gente se prevenir enquanto o Muzi finaliza ela.

## Escopo

1. **Fada F1–F6 + Q10** — tipo Fada no lugar do Mystery, 7 golpes novos, learnsets ORAS, IA, limiar dinâmico de shiny. Scripts já no repo (branch main); build de teste 1.9 com workflow de 139 passos.
2. **Conquistas C1+C2** — 30 troféus, toast, tela CONQUISTAS no Start menu, contadores (vitórias, Mega, shiny), preenchimento retroativo.
3. **D1–D5 do Definitivo curado e R1–R3 de rebalanceamento** — ainda NÃO estão no repo. Assim que subirem, caçar neles também. D1: stats + habilidades; D2: golpes + learnsets; D3: evoluções; D4: selvagens + obtibilidade 386/386; D5: QoL (IVs E–S, Repel com re-uso, Resumo com abas).

## O que caçar (todos os tipos)

- Travamentos e softlocks (batalha, menus, toast durante batalha ou diálogo, transições).
- Visual (placas, ícones, toast, tela de conquistas, janelas).
- Texto (overflow de 216 px, cortes, tilemaps).
- Save (SaveBlock2 com +6 bytes dos contadores, retroativo, saves antigos).
- Regras (level cap × novos learnsets e stats, Fada × IA, contadores de vitórias/Mega/shiny, Q10 shiny).
- Memória no limite (IWRAM com 1.332 B livres — qualquer estouro novo).

## Como entregar

- Um dossiê por achado em `comunicacao/`, com passos para reproduzir, ROM/SHA e evidência (captura ou log).
- Correções prontas: preparar o conserto verificado (script ou diff descrito), sem aplicar no repo e sem tocar nos fixes ao vivo da 1.7.2.
- Não subir nada no repo — só o Muzi sobe, com aprovação do Eduardo.
- Não decidir nada no lugar do Eduardo. Perguntar só se travar de verdade ou se for decisão só dele.
