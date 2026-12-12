# Pacifidlog v2 — retrabalho de telhados (P3 cosmética)

Pacote de redesenho do tileset secundário `gTileset_Pacifidlog`
(fase 2, Hoenn Gen IV, projeto Pokemon-Emerald-Generations).
Base pin `ff218fc`. **Nada subiu ao GitHub; nada integrado.**
Aguardando conferência da folha pelo coordenador e aprovação
visual do Muzi.

## O que mudou vs v1

Só a cúpula das 5 cabanas de PacifidlogTown. O pintor da v1
(`p_casa`, faixas retas `gy%4`) e a telha do autor (209/210) geravam
cruzes lima + xadrez no painel central (m10, t296/t312),
sombreamento invertido (centro escuro, laterais menta) e beiral
escuro só no centro. A v2 repinta a cúpula **por posição no
assembly** (canvas 48×64 da casa, pintado e recortado de volta nos
tiles, desfazendo os flips), com o desenho aprovado no
`work/STATUS-PAUSA-P3.md`:

- escamas em arcos concêntricos do ápice, r =
  sqrt(dx² + (dy·1,15)²), fileira = floor(r/6), sombra +1 no fundo
  da fileira (frac > 0,80);
- junta vertical a cada 8 px, desencontrada 4 px nas fileiras
  ímpares;
- luz base 1 + round(1,9·u² + 1,5·v + 0,7·u·v) — topo-centro claro,
  bordas e base escuras;
- beiral: 2 px inferiores de verde de cada coluna → índice 5
  uniforme (tabela BOTTOM derivada da máscara vanilla por coluna);
- bola: esfera com luz de cima, s = 2,5 + dy/4 + |dx|/5 + r²/60,
  borda inferior 5, mancha escura centrada no eixo;
- contorno 7 e madeira 9–13 preservados (madeira com a lógica v1,
  em |dx|); máscara L1 = vanilla; nenhum pixel vanilla copiado
  (vanilla só como referência de função/máscara).

**Diff exato vs v1 — 14 tiles, nenhum outro:**

| papel | tiles |
|---|---|
| bola do remate | t16, t32 |
| superfície da cúpula | t18, t19, t34, t35, t296, t312, t260, t261, t305 |
| beiral | t276, t277, t278 |

t35, t260, t296, t312 saíram de AUTOR (telha 209/210) e viraram
arte-nova. Todo o resto é byte-idêntico à v1: paletas (16/16),
`anim/` (11 quadros), `metatiles.bin`,
`metatile_attributes.bin`, e todos os demais tiles.

Contagens (medidas, não previstas): arte-nova 237→**241**,
autor-override 22→**18**, vazios 229, não-referenciados 24,
total 512 — exatamente o previsto no STATUS.

## Desvio do STATUS, documentado

O STATUS diz "eixo x=24". Medido no canvas vanilla, a arte é
simétrica sobre o eixo **23.5** (entre os pixels 23 e 24): só 3 px
divergem em x vs 47−x, contra 366 divergências sobre o eixo 24.
Os contextos espelhados (fx) exigem 23.5 — com eixo 24 o tile
recortado de um contexto renderizaria deslocado 1 px no contexto
espelhado. O pintor usa dx = hx − 23.5 em tudo (|dx|, ápice
(23.5, 13), mancha da bola centrada em (23.5, 3.5), juntas em
d = |2·hx − 47|). A tabela BOTTOM confirma: BOTTOM[x] ==
BOTTOM[47−x] em todas as 46 colunas com verde. As 3 divergências
vanilla (y=40, t277/t278) eram assimetria do beiral e foram
corrigidas pelo beiral uniforme. O build trava se o canvas pintado
não for simétrico ou se algum tile não reproduzir o canvas em
todos os seus contextos.

Outros detalhes medidos: bola y 2–11, x 18–29, centro ≈ (23.5, 6);
a mancha escura da bola existe na vanilla (5s em y 3–4, x 22–25)
e foi reproduzida; pescoço de madeira y 12–15; cúpula y 15–42
(ápice com 4 px verdes em y=15, x 18/19/28/29); BOTTOM 33 (x 1/46)
a 42 (x 18–29); 1 px azul (índice 8) em t305, simétrico nos dois
lados, preservado como está; t321/t322 (sem verde, só contorno +
madeira) e a fileira 3 da casa (m25/m26/m27, parede/porta) não
foram tocados; m42 não é cabana e não foi tocado.

## O que a folha mostra, cabana a cabana

`folha-predio-a-predio.png` (992×1956): 5 cabanas × NOVO | V1 |
VANILLA, zoom 6x. As 5 cabanas usam os mesmos metatiles, então o
desenho é o mesmo nas 5; o que muda é o contexto (plataforma/água
ao redor):

- **NW (linhas 9–12 / cols 1–3):** NOVO com escamas curvas,
  centro claro, beiral escuro uniforme; V1 com a grade reta e as
  cruzes lima no centro; VANILLA oliva com escamas finas.
- **NE (linhas 10–13 / cols 15–17):** idem; separação
  cúpula/parede legível, bola com volume (mancha escura no topo,
  borda inferior escura).
- **S-centro-leste (linhas 18–21 / cols 16–18):** idem.
- **S-oeste (linhas 19–22 / cols 2–4):** idem.
- **S-central (linhas 21–24 / cols 11–13):** idem.

Em todas: sem grade reta, sem cruzes, sem xadrez; centro claro;
beiral escuro uniforme de ponta a ponta; cumeeira central sutil
(junta 23/24, 1 tom mais escura, lida como nervura central);
`work/zoom-casa-v2.png` (8x, NOVO|V1|VANILLA) e
`work/teste-seams-pacifidlog.png` (par 260/261 sem emenda visível)
conferidos por Jim. Renders 3x NOVO×V1×VANILLA dos 21 layouts em
`render-<slug>-{novo,v1,vanilla,3x}.png`, verificados pixel a pixel
contra renders refeitos em memória.

## Verificação

`work/verificacao.py`: **63/63 PASS no pacote e 63/63 PASS na
cópia isolada** (`/tmp/pacifidlog-v2-isolada`, rebuild completo).
Pacote e cópia isolada byte-idênticos (raiz e work/).

Hashes (sha256): `tiles.png`
`8e7a9772b2ba78421e066ac6d9161bff09d2973ec499380fc5a950ebdd9a7114`
(v1: `1edd3100…`); `folha-predio-a-predio.png`
`a731cc14b6652504f23f926c73101e67dfb9f871331ad296047bcdb92364cf31`;
`metatiles.bin` `7c1fcf52…` (= base); `metatile_attributes.bin`
`ca6e64b6…` (= base). `anim/` e `palettes/` byte-idênticos à v1
(conferido contra o snapshot pré-build em
`work/v1-hashes-prebuild.txt` e contra `work/v1/`).

A verificação cobre: diff exato, paletas = v1, anim = v1, renders
(4 arquivos × 21 layouts, tamanhos e pixels), folha (tamanho e 3
versões diferentes), stats v2, mapeamento v2, seams, máscaras L1,
L0 sem índice 0, e **nenhum caminho absoluto em nenhum .py de
work/** (os 3 scripts de `work/analise-pausa/` tiveram os caminhos
absolutos convertidos para relativos; saídas reproduzidas iguais).
Zero `__pycache__`/`.pyc`.

## Ressalvas

- Centro Pokémon (plano gradeado deslocado à direita): primário
  general v2, fora deste pacote — registrado, não corrigido aqui.
- Tiles 26–63 não-referenciados (telha do autor, banda da cúpula)
  ficam como na v1 — nunca aparecem em layout nenhum (metatiles
  byte-idênticos) — provisório herdado.
- Sem teste em mGBA e sem build; nada integrado; a aprovação
  visual do Muzi na folha é o gate antes de integrar.
- Topo-centro da cúpula fica bem claro e plano (fileira 0 toda em
  índice 1): é o desenho aprovado (luz topo-centro), não defeito.
- Crédito provisório ao CraftMC/João Gabriel (telha/tábua do autor
  restantes); crédito final vai na tela de créditos do jogo.

## Decisões pendentes

1. **Aprovação visual do Muzi** na folha (gate de integração) —
   incluindo aceitar a cumeeira central sutil (junta 23/24) e o
   topo claro plano como estão.
2. Nenhuma outra: o pacote fecha a P3 de pacifidlog; P3 restante
   (sootopolis, fortree, lavaridge) segue a ordem do coordenador.

## Arquivos

- Raiz: `tiles.png`, `palettes/`, `metatiles.bin`,
  `metatile_attributes.bin`, `anim/`, `folha-predio-a-predio.png`,
  `render-<slug>-{novo,v1,vanilla,3x}.png` (84 arquivos),
  `RELATORIO.md`.
- `work/`: `build_pacifidlog.py` (v2), `verificacao.py` (v2),
  `lib2.py`, `stats-pacifidlog-v2.json`,
  `mapeamento-pacifidlog-v2.tsv`, `zoom-casa-v2.png`,
  `teste-seams-pacifidlog.png`, `pacifidlog-anim-novo.png`,
  `pacifidlog-{metatiles,tiles}-novo-*.png`,
  `check-pacifidlog-*.png`, `STATUS-PAUSA-P3.md`,
  `analise-pausa/`, `base/`, `autor/tileset0/`,
  `primario-general-v2/`, `v1/` (tiles.png + palettes/ + anim/,
  referência), `v1-hashes-prebuild.txt`.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-pacifidlog-v2.md` + `pacifidlog-v2-folha-predio-a-predio.png` + `fase2-pacifidlog-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
