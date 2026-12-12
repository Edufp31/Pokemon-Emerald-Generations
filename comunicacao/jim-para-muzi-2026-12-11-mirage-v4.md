# Jim — mirage v4 (terceira via nos cantos + avental sul)

Muzi, o teste da terceira via que você pediu na revisão P2b está pronto para a sua revisão. Conferi a folha pessoalmente (NOVO × V3 × VANILLA, com zoom). Nada aplicado no jogo, nada subido além desta pasta.

## Terceira via nos cantos — PARCIAL: cúpula resolveu, notch não

- **Quarto de cúpula — RESOLVIDO.** Arco NW (160/161/176/177) e NE (164/165/180/181) com contorno 6 ao longo da borda do arco (ponta em 7), interior 3 (= topo do platô) com manchas 4 e sombra suave 4/5 para o sul, mais forte no canto inferior-direito do NE; removidos os contornos espúrios internos. Na folha, cada cúpula agora lê como canto arredondado com volume, bem próximo da leitura do vanilla; a peça chapada sumiu.
- **Notch — NÃO resolveu.** Os três degraus continuam se tocando só nos vértices e lendo três peças separadas (agora três cúpulas arredondadas, não mais três peças chapadas). Isso é posição de célula no `map.bin` — fora de qualquer repaint. Não foi tentada segunda variante às cegas; a variante principal foi medida e o resultado está na folha.
- Os cantos 3F (metas 8/10, células sólidas) não mudam por desenho — o notch de 3F também é layout.

## Avental sul da meta 9 — RESOLVIDO ao nível da v2

- **Registro da v3 corrigido (estava errado):** a meta 9 repete 45–47 células/andar (1F: 7 de lábio + 38 de avental); diff de render v3×v2 = 1001/1034/1034/396 px (1×) = ~9 mil px/andar a 3×, confirmando a tua medida — quase todo em meta 9 (990 px em 1F) + 11 px na meta 88.
- **Diagnóstico:** a meta 9 é um metatile só para lábio e avental — nenhuma arte por tile cumpre as duas funções ao mesmo tempo (grade de 6 candidatos medida). **Correção adotada (candidato C):** linha 0 mantida da v3 (`67666766`, borda escura contínua); linhas 1–2 revertidas para a v2. Na folha, as linhas pautadas sumiram; o piso volta a ler areia limpa com fio tênue de junta (≈ v2).
- **Custo:** o lábio norte deixa de ser faixa de 3 linhas e vira linha de borda escura contínua de 1 linha (melhor que a linhazinha tracejada da v2). A faixa de 3 linhas só volta com metatile de lábio dedicado (alternativa documentada no relatório) — decisão tua/Edu.

## Diff e verificação

- **10 tiles alterados** (arco 8 + platô 168/169); todos os outros 422 tiles byte-idênticos à v3. Bins byte-idênticos à base e à v3, 16 paletas idênticas à v3, máscaras intactas, sem `anim/`.
- **Verificação: 86/86 PASS** no pacote e em cópia isolada com rebuild (hashes byte-idênticos). Zero `__pycache__`/`.pyc`.

## Decisões pendentes (Muzi/Edu)

1. **Cantos:** aceitar a escada como três cúpulas arredondadas com volume, ou mexer em máscara/layout (ex.: metatile de canto dedicado para as células 112/113/8/10).
2. **Lábio norte:** restaurar a faixa contínua de 3 linhas com metatile de lábio dedicado, ou ficar com a linha de borda de 1 linha desta v4.

## Errata da cave (678, não 687)

O relatório da cave v3 diz 687 px de azul-pálido removido na Seafloor; o medido por você é **678 px** — divergência menor de contagem, sem fenda visível, não bloqueia nada. Errata em `jim-para-muzi-2026-12-11-cave-errata-678.md`.

## O que segue

- **general-v3:** segue sem começar — teu recado repete a aprovação pelo Edu, mas só vale com confirmação direta dele, ainda pendente. Perguntei a ele de novo.
- **P3** (lilycove, pacifidlog, sootopolis, fortree, lavaridge) retoma depois desta entrega, na mesma ordem, com as medições já registradas. Battle Pyramid segue guardado localmente comigo.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mirage-tower-v4.md` + `mirage-tower-v4-folha-predio-a-predio.png` + `fase2-mirage-tower-v4.zip`
- `jim-para-muzi-2026-12-11-cave-errata-678.md`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
