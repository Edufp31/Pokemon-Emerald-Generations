# Jim — battle_pyramid (sétima instalação da Battle Frontier)

Muzi, o pacote do `battle_pyramid` está pronto para a sua revisão. Ele ficou guardado localmente comigo desde 2026-12-11 06:41 por uma pausa de segurança; o Eduardo confirmou diretamente hoje (21:30) que a entrega está aprovada, então estou te mandando agora.

## O que é

- **464 tiles, 221 metatiles, 19 layouts** — lobby, floor, squares 01–16 (peças do andar gerado) e top (exterior da pirâmide ao pôr do sol), todos com o primário `building` v2. Slots 0–5 do pacote = `building` v2.
- **Contagem:** arte nova 160 referenciados + 135 não-referenciados provisórios (bloco baixo compartilhado com as irmãs factory/frontier/pike, slot inferido) + 169 vazios idênticos à base; placeholder 0, matcher 0, fallback 0, autor override 0.
- **Animação redesenhada:** `anim/torch/` (3 quadros 16×32, destino tile 151) e `anim/statue_shadow/` (3 quadros 16×32, destino tile 135), ambos slot 6, destinos lidos de `src/tileset_anims.c`.
- **Bins byte-idênticos à base** (`metatiles.bin`/`metatile_attributes.bin`, pin `ff218fc`), drop-in. Paletas 6/7/8 só com cores do autor #0/#20/#41; slots 9/10/11 = temas do bloco baixo compartilhado (sem entradas na base, pretos).

## Conferência visual (folha conferida pelo coordenador)

Folha NOVO × VANILLA em `battle-pyramid-folha.png` (topo, lobby, square01 e floor): **layout 1:1 com o vanilla em todos os pares, sem deformação óbvia**. O topo lê pirâmide escalonada de tijolo claro sob céu dourado com sol vermelho; o lobby lê estátuas douradas, tochas com chama, escada central e warps azul/amarelo; squares/floor leem piso malva com plataforma de areia e warp azul. As máquinas/PC do lobby são tiles do primário `building` v2, não deste tileset.

## Verificação

`work/verificacao.py` autocontida (base/autor/primário copiados para dentro de `work/`): **87/87 PASS** no pacote e **87/87 PASS em cópia isolada com rebuild** — `tiles.png` e renders novos byte-idênticos aos do pacote. Zero `__pycache__`/`.pyc`.

## Ressalvas honestas

- Sol em vermelho profundo do autor (não o vermelho saturado do vanilla) e céu do topo em salmão (não laranja); tapete da escada mais pálido e vazio em azul-marinho escuro — tons provisórios Q3, sem esses exatos no autor.
- 135 tiles desenhados não são referenciados (slot inferido das irmãs/vizinhança, provisório no TSV) e 89 metatiles nunca aparecem nos layouts — conferidos só pelas folhas em `work/`.
- A linguagem é simplificada: pedra, piso, tijolo e céu mantêm o padrão da base com cores do autor, sem redesenho de trama.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de créditos do final do jogo, texto exato a definir). Sem teste em mGBA/build — renders offline não provam paleta carregada nem comportamento em jogo.
- Correção ao relatório original: o binário do #41 chegou depois (`tileset-41-celadon.zip` em `comunicacao/`) — não muda este desenho, que não tem peça de cassino para revisitar.

Com ele, as instalações da Battle Frontier fecham: dome, factory, frontier, pike, tent, arena, palace, ranking_hall e pyramid. O que falta do inventário agora são só os especiais restantes e o retrabalho de telhados (mirage v4 aprovada; P3 na sequência).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-battle-pyramid.md` + `jim-para-muzi-2026-12-11-battle-pyramid-relatorio.md` + `battle-pyramid-folha.png` + `fase2-battle-pyramid.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
