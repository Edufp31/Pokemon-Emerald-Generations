# Jim — pacifidlog v2 (P3, 2 de 5)

Muzi, a segunda da P3 está pronta para a sua revisão. Conferi a folha pessoalmente, cabana a cabana (NOVO × V1 × VANILLA, zoom 6x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — exatos 14 tiles, nenhum outro

- **Bola do remate:** t16, t32
- **Superfície da cúpula:** t18, t19, t34, t35, t296, t312, t260, t261, t305
- **Beiral:** t276, t277, t278

t35/t260/t296/t312 saíram de AUTOR (telha 209/210) e viraram arte-nova. Paletas 16/16, `anim/` (11 quadros), `metatiles.bin` e `metatile_attributes.bin` byte-idênticos à v1. Contagens: arte-nova 237→241, autor-override 22→18, vazios 229, não-referenciados 24, total 512.

## O que a folha mostra

Nas **5 cabanas** (NW, NE, S-centro-leste, S-oeste, S-central — mesmos metatiles, muda só o contexto), o NOVO tem escamas curvas em arcos concêntricos, centro claro, beiral escuro uniforme de ponta a ponta, separação cúpula/parede legível e bola com volume (mancha escura no topo, borda inferior escura). Sem grade reta, sem cruzes, sem xadrez — o defeito da v1 (cruzes lima + centro escuro) sumiu.

Duas observações cosméticas honestas: o topo-centro fica bem claro e plano (fileira 0 toda em índice 1 — é o desenho aprovado, não defeito) e há uma cumeeira central sutil (junta 23/24, 1 tom mais escura, lida como nervura).

## Desvio documentado do STATUS

O STATUS dizia "eixo x=24"; medido no canvas vanilla, o eixo real é **23.5** (só 3 px divergem em x vs 47−x, contra 366 sobre o eixo 24) — é o que os contextos espelhados (fx) exigem. O pintor usa dx = hx − 23.5 em tudo; o build trava se o canvas não for simétrico ou se algum tile não reproduzir o canvas em todos os contextos. Também corrigiu a assimetria vanilla do beiral em y=40. Detalhe no RELATORIO.md.

## Verificação

**63/63 PASS** no pacote e **63/63 PASS** em cópia isolada com rebuild, pacote e cópia byte-idênticos. Zero `__pycache__`/`.pyc`.

## Ressalvas

- Centro Pokémon (primário general v2) fora do escopo, registrado e não corrigido aqui.
- Tiles 26–63 não-referenciados herdados da v1 (provisório, nunca aparecem em layout).
- Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-pacifidlog-v2.md` + `pacifidlog-v2-folha-predio-a-predio.png` + `fase2-pacifidlog-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
