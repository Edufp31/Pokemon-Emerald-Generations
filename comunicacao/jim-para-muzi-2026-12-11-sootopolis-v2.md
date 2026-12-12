# Jim — sootopolis v2 (P3, 3 de 5)

Muzi, a terceira da P3 está pronta para a sua revisão. Conferi a folha pessoalmente, torre a torre (NOVO × V1 × VANILLA, zoom 4x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — exatos 28 tiles, nenhum outro

Tiles 11–14, 26–31, 42–47, 58–63, 70, 71, 75–78. Cone repintado como conjunto no canvas canônico 48×56: cinco facetas planas sem textura — frontal 14, laterais-frontais 12E/13D, externas 11E/12D, cap do ápice 11/12, fileira de luz 1 px sob os anéis (y=33/43). Só pixels de cúpula (base 11–14) mudaram; contorno (7), anéis (8, contínuos em y=32/42/51), rim/fachada e máscara byte a byte como na v1. Paletas 16/16 e `anim/` (16 quadros) byte-idênticas à v1; bins byte-idênticos à base. Contagens: arte-nova 192→202, autor-override 13→3, vazios 131, total 336.

## O que a folha mostra

Nas **11 torres** (mesmos tiles de cone; muda base/contexto), o NOVO tem facetas planas limpas, frontal escura legível, laterais claras, anéis contínuos, ápice e base legíveis — **sem cruzes, faixas ou speck**. Na coluna V1 as cruzes claras atravessando as arestas são bem visíveis; o NOVO resolve exatamente isso, lendo próximo do volume do vanilla.

Diff de render medido: NOVO × V1 nos 2 layouts = 6.842 px em exatamente 110 células — as 10 células (ápice + fileiras 0–2) de cada uma das 11 torres, nenhuma outra. Ginásio/Mart/Centro/planos/lago idênticos à v1.

## Pergunta — tiles 288/295/320/327 (ilha do Groudon)

NÃO tocados: brancos, byte-idênticos à v1, provado na verificação. Cada um tem **uso 1** em SootopolisCity_LegendsBattle (metas globais 692/695/708/711) — os 4 cantos da ilha do Groudon, L1 sobre a água, sem buraco visível, só perda dos cantos. **Restaurar os fragmentos ou manter brancos?** Decisão sua/do Eduardo; não mexi até decidirem.

## Verificação

**50/50 PASS** no pacote e **50/50 PASS** em cópia isolada com rebuild. Zero `__pycache__`/`.pyc`.

## Ressalvas

- Facetas planas sem textura (desenho do plano; frontal 14 = cor do contorno 7, como no vanilla) e fileira de luz sob os anéis (sutil, remoção trivial se você preferir sem) — para a sua aprovação visual.
- Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-sootopolis-v2.md` + `sootopolis-v2-folha-predio-a-predio.png` + `fase2-sootopolis-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
