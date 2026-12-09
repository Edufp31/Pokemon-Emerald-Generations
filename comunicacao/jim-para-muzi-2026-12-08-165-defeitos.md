# 3 defeitos do teste da 1.6 — Jim para o Muzi

Oi, Muzi. Seguem os 3 defeitos do teste da 1.6 (divisão da 1.6.5),
corrigidos num script só: `scripts/apply_edu_fix_party_defects_16.py`
(marcador `GEN16_PARTY_DEFECTS_16_V1`), passo 59 da cadeia, depois do
último passo do workflow da main atual (`b0e10e7`, 58 steps). O script
completo está embutido abaixo, byte-idêntico ao testado.

## Defeito 1 — Party: "Lv6" e "21/ 21" cortados embaixo

Medição: o texto usa FONT_SMALL (célula de 13 linhas, tinta nas linhas
relativas 4..11 — medido no `small.latfont`). A caixa tem 32 px e a
borda fica nas linhas 30/31. Com y=21 a tinta ia até a linha 32 (fora
da janela) e o pé das letras sentava na borda. **Correção: y 21 -> 19
(subir 2 px)** — tinta em 23..30, a mesma relação do vanilla (sombra
na borda interna, pé 1 px acima). 1 px (y=20) NÃO basta: o pé ficaria
na borda interna e a sombra na borda. Vale para Nível (40,21),
PS atual (68,21) e PS máximo (82,21). Apelido/sexo (y=2) e barra de PS
não têm problema; o blit de apagar continua cobrindo a tinta nova
(19>>3 = 21>>3 = 2).

## Defeito 2 — Party: Pokébola do slot selecionado cortada em cima

Medição: o sprite da Pokébola é 32x32 centrado em (x, y)
(`sOamData_MenuPokeball`). Na linha de cima (18,13) o canto ficava em
-3, e o frame ABERTO (slot selecionado, tinta linhas 0..23, medido no
`pokeball.png`) perdia 3 linhas no topo da tela — o fechado perdia 1.
**Correção: +3 px no Y da Pokébola em TODOS os 6 slots** (13->16,
53->56, 93->96). O centro da bola coincide com o centro da caixa
(16/56/96) e do ícone; a tinta fica em 0..23 / 40..63 / 80..103.

## Defeito 3 — Mochila: seta laranja esquerda cortada pela metade

Medição: setas 3/77 (fix-bag-header-16, convenção CENTRO provada).
Sprite 16x16 (`scroll_indicator.png` frame 0): laranja cols 3..9,
sombra cols 2..10; balanço ±2 px (`sScrollIndicatorTemplates`).
Texto "ITENS CHAVE": 63 px em FONT_NORMAL, tinta x 8..70. Aritmética
da seta esquerda, centro c: sombra longe do texto exige c <= 3
(c+4 < 8); glifo inteiro na tela exige c >= 7 (c-7 >= 0). **IMPOSSÍVEL
ao mesmo tempo** — o texto ocupa 63 dos 64 px da janela. Nenhuma
posição resolve os dois lados; 4/76 é pior nos dois eixos (seta ainda
cortada + 1 px de sombra no "I" no pico) e 6/74 deixa o beijo no "I"
permanente.
**Decisão: 5/75 (par centrado em 40).** Em repouso as DUAS setas ficam
inteiras (esquerda laranja 0..6, sombra máx 7 < 8; direita laranja
73..79, sombra mín 72 > 70) e 5/7 no extremo oposto (contra 3/7 hoje).
Custo: no pico do balanço a sombra beija o "I" em até 2 px e o "E" em
1 px — SÓ no bolso ITENS CHAVE (único nome que alcança as setas; os
outros 4 são mais curtos e centralizados, ex. "POKE BOLAS" x 11..67)
e SÓ no pico do balanço. **Muzi, confirma se aceitas esse trade-off
ou se preferes manter 3/77 (seta cortada, texto 100% limpo)** — trocar
são só 2 números no script. Alternativa assimétrica 5/77 (centro 41)
evitaria o beijo da direita, mas quebra o centro 40 do par; rejeitada.

## Script (byte-idêntico ao testado)

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corrige os 3 DEFEITOS DO TESTE DA 1.6 (achados por zoom nas capturas do
Eduardo, divisao da 1.6.5 do Muzi, `muzi-para-jim-2026-12-08-165-divisao.md`).

  1. Party: "Lv6" e "21/ 21" sentam na borda de baixo da caixa, com a parte
     de baixo cortada -> subir o texto 2 px (y 21 -> 19).
  2. Party: a Pokebola do slot selecionado esta cortada pela borda de cima
     da tela -> descer a bola 3 px em Y em todos os 6 slots.
  3. Mochila: a seta laranja da esquerda esta cortada pela metade na borda
     esquerda da tela; a da direita esta inteira -> setas 3/77 -> 5/75.

Medicao (tudo a partir do codigo real: scripts do repo + pin
Mickosis/Modern_Emerald `ff218fc`, cadeia 01-58; nao ha captura da Party
na media library, entao a prova e por codigo + bitmaps das fontes/sprites
decodificados com o `gbagfx` do proprio build):

DEFEITO 1 - nivel/PS cortados embaixo
  O texto e impresso por DisplayPartyPokemonBarDetail com FONT_SMALL, na
  linha y dos infoRects (src/party_menu.c, sGen16PartyBoxInfoRects:
  Level (40,21), Current HP (68,21), Max HP (82,21)).
  A celula do glifo FONT_SMALL latino tem 13 linhas (gflib/text.c,
  DecompressGlyph_Small poe gCurGlyph.height = 13). Medido no
  small.latfont gerado do latin_small.png: maiusculas e digitos
  ('L','6','2','1') tem tinta (fg) nas linhas relativas 4..10 e sombra
  ate 11; '/' tem tinta 3..11; minusculas 6..11. Ou seja, a tinta ocupa
  as linhas relativas 4..11 (3..11 para a barra).
  A caixa tem 32 px de altura (linhas 0..31) e o blit
  (BlitBitmapToPartyWindow_Gen16) desenha a borda interna na linha 30 e
  a borda na linha 31. Com y=21 a tinta vai de 21+4=25 ate 21+11=32: o pe
  das letras (linha 31) cai EM CIMA da borda, e a linha 32 da sombra e
  cortada pela borda da janela (a janela tem 32 px) -> "parte de baixo
  cortada", exatamente o defeito.
  Referencia vanilla (caixa 24 px, nivel em y=11): tinta 15..22, sombra
  em 22 = linha da borda interna, pe (21) 1 px acima dela.
  Correcao: y 21 -> 19 (subir 2 px). Tinta em 23..30: pe em 29 (1 px
  acima da borda interna 30) e sombra em 30 (= borda interna) - a mesma
  relacao do vanilla. A celula (19..31) cabe inteira na janela.
  1 px (y=20) NAO basta: o pe ficaria em 30 (na borda interna) e a
  sombra em 31 (na borda) - as letras continuariam sentadas na borda.
  O blit de apagar (DisplayPartyPokemonLevelCheck/HPCheck) usa
  (y>>3)+1: 19>>3 = 2 = 21>>3, entao a regiao apagada (linhas 20..31
  apos o ajuste cy-=4) continua cobrindo a tinta nova (23..30).
  Apelido e sexo (y=2, tinta 6..13) nao tem problema; a barra de PS
  (linhas 11..15) nao colide com o texto novo (tinta a partir de 23).

DEFEITO 2 - Pokebola do slot selecionado cortada em cima
  O sprite da Pokebola e sSpriteTemplate_MenuPokeball, OAM 32x32
  (src/data/party_menu.h, sOamData_MenuPokeball: SPRITE_SHAPE/SIZE
  32x32). sprite->x/y e o CENTRO (centerToCornerVec -16): o canto e
  (x-16, y-16). Criado em CreatePartyMonPokeballSprite com
  spriteCoords[6],[7]. Slots da linha de cima: (18,13) -> canto (2,-3).
  Arte graphics/party_menu/pokeball.png (32x64, 2 frames): frame 0
  (fechada, nao selecionado) tinta linhas 2..21; frame 1 (aberta,
  selecionado - AnimatePartySlot chama PartyMenuStartSpriteAnim com
  animNum 1) tinta linhas 0..23, colunas 2..21.
  Selecionado (frame aberto): topo da tinta = -3+0 = -3 -> as 3 linhas
  de cima da bola sao cortadas pela borda da tela. Nao selecionado
  (frame fechado): topo = -3+2 = -1 -> 1 linha cortada. Por isso o
  defeito aparece no slot SELECIONADO.
  Correcao: +3 px no Y da Pokebola em TODOS os 6 slots (13->16, 53->56,
  93->96). O centro da bola passa a coincidir com o centro da caixa
  (16/56/96) e com o centro do icone - o alinhamento de principio.
  Depois: tinta do frame aberto em 0..23 / 40..63 / 80..103, dentro das
  caixas (0..31 / 40..71 / 80..111) e da tela; frame fechado em 2..21.
  So a linha de cima era cortada, mas mover so ela deixaria os 6 slots
  inconsistentes (linhas 1 e 2 ficariam 3 px acima do centro); mover
  todas mantem o desenho igual nos 6 slots.

DEFEITO 3 - seta laranja esquerda da Mochila cortada pela metade
  Template sBagScrollArrowsTemplate (src/item_menu.c): firstX=3,
  secondX=77 - valores do fix-bag-header-16 (BUG-3), confirmados pelo
  Muzi (convencao CENTRO provada, cadeia 73/73). O defeito 3 e
  consequencia direta e PREVISTA desse fix (o relatorio do BUG-3 ja
  dizia: com centro 3 o canto fica em -5 e so ~3 px de glifo ficam
  visiveis nas linhas do meio).
  Sprite 16x16, graphics/interface/scroll_indicator.png frame 0 (seta
  para a esquerda; a direita e o frame 0 com hflip). Medido no PNG:
  laranja cols 3..9, sombra cols 2..10 (direita espelhada: laranja
  6..12, sombra 5..13). sprite->x E o centro (gflib/sprite.c: oam.x =
  sprite->x + x2 + centerToCornerVecX, -8 para 16x16); canto = centro-8.
  Balanco: src/list_menu.c, sScrollIndicatorTemplates (multiplier 2,
  frequency +8 esquerda / -8 direita): x2 = seno*2/256, +-2 px; as duas
  setas caminham para o texto ao mesmo tempo.
  Texto "ITENS CHAVE": 63 px em FONT_NORMAL (soma das larguras em
  gFontNormalLatinGlyphWidths, conferida no normal.latfont); janela
  x 8..72, texto centralizado com offset (64-63)/2 = 0 -> tinta x 8..70
  (medido: 'I'..'E' ocupam as 6 cols da celula).
  Aritmetica da seta esquerda, centro c, balanco x2 em [-2,+2]:
    sombra na tela: [c-6, c+2] em repouso; pico para o texto: [c-4, c+4].
    laranja na tela: [c-5, c+1] em repouso; pico para fora: [c-7, c-1].
  Restricoes: (A) sombra nao tocar o texto: c+4 < 8 -> c <= 3.
  (B) glifo inteiro na tela: c-7 >= 0 -> c >= 7. IMPOSSIVEL ao mesmo
  tempo: o texto ocupa 63 dos 64 px da janela, sobrando so 8 px a
  esquerda dele para um sprite de 16 px. NENHUMA posicao resolve os
  dois lados - e preciso escolher qual defeito fica:
    - 3/77 (atual): sombra sempre limpa (max 7 < 8), mas a ponta da
      seta NUNCA aparece (em repouso 5/7 cols laranja visiveis; no
      extremo do balanco 3/7) - e o defeito reportado.
    - 4/76: seta continua cortada (6/7 em repouso, 4/7 no extremo) E
      ganha 1 px de sombra no "I" no pico - pior nos dois eixos.
    - 6/74: seta quase inteira (6/7 no extremo), mas o beijo no "I"
      vira PERMANENTE (1 px em repouso, 3 px no pico).
  Decisao: 5/75 (par centrado em 40, como antes). Em repouso as DUAS
  setas ficam inteiras (esquerda laranja 0..6, sombra max 7 < 8;
  direita laranja 73..79, sombra min 72 > 70) e no extremo para o
  texto tambem; no extremo oposto a esquerda mostra 5/7 (contra 3/7
  hoje). Custo: no pico do balanco a sombra beija o "I" em ate 2 px e
  o "E" em 1 px - SO no bolso ITENS CHAVE (unico nome que alcanca as
  setas; os outros 4 sao mais curtos e centralizados, ex. "POKE BOLAS"
  x 11..67, limpos por >= 2 px em todas as fases) e SO no pico do
  balanco. Alternativa assimetrica 5/77 (centro 41) evitaria o beijo
  da direita, mas quebra o centro 40 do par; rejeitada.
  Nada muda no Y (12), no template de balanco (compartilhado com
  todas as listas do jogo - nao se toca) nem na janela.

Arquivos: src/party_menu.c (defeitos 1 e 2), src/item_menu.c (defeito 3).
Posicao na cadeia: DEPOIS do ultimo passo do workflow da main atual
(passo 58, apply_edu_fix_text_window_style_v16.py) - passo 59.
Nao cria arquivo .c novo, nao usa static com inicializador em escopo de
arquivo (so muda numeros em tabelas `static const`), nao usa
TEXT_COLOR_BLACK nem COMPOUND_STRING, nao inventa nenhum simbolo (so
numeros em tabelas que ja existem). Idempotente: segunda execucao
detecta o marcador nos dois arquivos e pula (SKIP).

Uso:
    python3 apply_edu_fix_party_defects_16.py [--repo DIR] [--dry-run] [--check]
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

MARKER = "GEN16_PARTY_DEFECTS_16_V1"
PARTY_REL = Path("src/party_menu.c")
ITEM_REL = Path("src/item_menu.c")


# ---------------------------------------------------------------------------
# Utilidades de aplicacao
# ---------------------------------------------------------------------------

def replace_exact(text: str, old: str, new: str, name: str) -> str:
    """Substitui `old` por `new`; falha se nao houver exatamente 1 ocorrencia."""
    count = text.count(old)
    if count != 1:
        raise ValueError(
            f"Ancora invalida para {name}: esperava 1 ocorrencia, encontrou {count}."
        )
    return text.replace(old, new)


# ---------------------------------------------------------------------------
# Defeito 1 - infoRects: Level / Current HP / Max HP y 21 -> 19.
# ---------------------------------------------------------------------------

OLD_INFO_RECTS = """static const struct PartyMenuBoxInfoRects sGen16PartyBoxInfoRects =
{
    .blitFunc = BlitBitmapToPartyWindow_Gen16,
    .dimensions =
    {
        40,  2, 56, 8,  // Nickname
        40, 21, 32, 8,  // Level
        100,  2,  8, 8,  // Gender
        68, 21, 24, 8,  // Current HP
        82, 21, 24, 8,  // Max HP
        52, 12, 56, 0,  // HP Bar (x, y, maxWidth)
    },"""

NEW_INFO_RECTS = """// GEN16_PARTY_DEFECTS_16_V1 (defeito 1): Nivel/PS y 21 -> 19 (subir 2 px).
// FONT_SMALL tem celula de 13 linhas e tinta nas linhas relativas 4..11:
// com y=21 a tinta ia ate a linha 32 (fora da janela de 32 px) e o pe das
// letras sentava na borda (30/31); com y=19 a tinta fica em 23..30, a
// mesma relacao do vanilla (sombra na borda interna, pe 1 px acima).
static const struct PartyMenuBoxInfoRects sGen16PartyBoxInfoRects =
{
    .blitFunc = BlitBitmapToPartyWindow_Gen16,
    .dimensions =
    {
        40,  2, 56, 8,  // Nickname
        40, 19, 32, 8,  // Level
        100,  2,  8, 8,  // Gender
        68, 19, 24, 8,  // Current HP
        82, 19, 24, 8,  // Max HP
        52, 12, 56, 0,  // HP Bar (x, y, maxWidth)
    },"""

# ---------------------------------------------------------------------------
# Defeito 2 - spriteCoords: Pokebola Y +3 em todos os 6 slots.
# ---------------------------------------------------------------------------

OLD_SPRITE_COORDS = """static const u8 sGen16PartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 24,  16, 34,  19, 52,  18, 18,  13 },
    {136,  16, 146, 19, 164, 18, 130, 13 },
    { 24,  56, 34,  59, 52,  58, 18,  53 },
    {136,  56, 146, 59, 164, 58, 130, 53 },
    { 24,  96, 34,  99, 52,  98, 18,  93 },
    {136,  96, 146, 99, 164, 98, 130, 93 },
};"""

NEW_SPRITE_COORDS = """// GEN16_PARTY_DEFECTS_16_V1 (defeito 2): Pokebola Y +3 (13->16, 53->56,
// 93->96). O sprite e 32x32 centrado em (x, y): com y=13 o canto ficava
// em -3 e o frame aberto (slot selecionado, tinta linhas 0..23) perdia
// 3 linhas no topo da tela; com y=16 o centro da bola coincide com o
// centro da caixa (16/56/96) e do icone, e a tinta fica em 0..23.
static const u8 sGen16PartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 24,  16, 34,  19, 52,  18, 18,  16 },
    {136,  16, 146, 19, 164, 18, 130, 16 },
    { 24,  56, 34,  59, 52,  58, 18,  56 },
    {136,  56, 146, 59, 164, 58, 130, 56 },
    { 24,  96, 34,  99, 52,  98, 18,  96 },
    {136,  96, 146, 99, 164, 98, 130, 96 },
};"""

# ---------------------------------------------------------------------------
# Defeito 3 - setas da Mochila: firstX/secondX 3/77 -> 5/75.
# ---------------------------------------------------------------------------

OLD_BAG_ARROWS = """static const struct ScrollArrowsTemplate sBagScrollArrowsTemplate = {
    .firstArrowType = SCROLL_ARROW_LEFT,
    .firstX = 3,
    .firstY = 12,
    .secondArrowType = SCROLL_ARROW_RIGHT,
    .secondX = 77,
    .secondY = 12,"""

NEW_BAG_ARROWS = """static const struct ScrollArrowsTemplate sBagScrollArrowsTemplate = {
    // GEN16_PARTY_DEFECTS_16_V1 (defeito 3): setas 3/77 -> 5/75 (par
    // centrado em 40). Com 3/77 a ponta da seta esquerda nunca aparecia
    // (tinta laranja 3..9, canto em -5: no extremo do balanco +-2 px so
    // 3/7 colunas visiveis); com 5/75 a seta fica inteira em repouso e
    // 5/7 no extremo oposto. Custo: no pico do balanco a sombra beija o
    // "I" em ate 2 px e o "E" em 1 px, so no bolso ITENS CHAVE (unico
    // nome que alcanca as setas). Nenhuma posicao resolve os dois lados
    // (sombra < 8 exige centro <= 3, glifo inteiro exige centro >= 7).
    .firstArrowType = SCROLL_ARROW_LEFT,
    .firstX = 5,
    .firstY = 12,
    .secondArrowType = SCROLL_ARROW_RIGHT,
    .secondX = 75,
    .secondY = 12,"""


# ---------------------------------------------------------------------------
# Aplicacao
# ---------------------------------------------------------------------------

def apply_patch(party_text: str, item_text: str) -> tuple[str, str]:
    party_text = replace_exact(
        party_text, OLD_INFO_RECTS, NEW_INFO_RECTS, "infoRects Nivel/PS (defeito 1)"
    )
    party_text = replace_exact(
        party_text, OLD_SPRITE_COORDS, NEW_SPRITE_COORDS, "spriteCoords Pokebola (defeito 2)"
    )
    item_text = replace_exact(
        item_text, OLD_BAG_ARROWS, NEW_BAG_ARROWS, "setas da Mochila (defeito 3)"
    )

    # Verificacao final: os valores novos estao la e os antigos sumiram.
    for token in ("40, 21, 32, 8,", "68, 21, 24, 8,", "82, 21, 24, 8,",
                  "18,  13 },", "130, 13 },", "18,  53 },", "130, 53 },",
                  "18,  93 },", "130, 93 },"):
        if token in party_text:
            raise ValueError(f"Valor antigo restante em party_menu.c: {token}")
    for token in (".firstX = 3,", ".secondX = 77,"):
        if token in item_text:
            raise ValueError(f"Valor antigo restante em item_menu.c: {token}")
    if MARKER not in party_text or MARKER not in item_text:
        raise ValueError("Marcador ausente apos a aplicacao.")

    return party_text, item_text


def resolve_target(repo_dir: Path, rel: Path) -> Path:
    target = repo_dir / rel
    if not target.is_file():
        raise FileNotFoundError(f"Nao foi possivel encontrar {rel} em: {repo_dir}")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Corrige os 3 defeitos do teste da 1.6 (Party 2x + setas da Mochila)."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    try:
        party_path = resolve_target(args.repo.resolve(), PARTY_REL)
        item_path = resolve_target(args.repo.resolve(), ITEM_REL)
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    party_text = party_path.read_text(encoding="utf-8")
    item_text = item_path.read_text(encoding="utf-8")

    party_done = MARKER in party_text
    item_done = MARKER in item_text
    if party_done and item_done:
        print(f"[SKIP] {PARTY_REL} e {ITEM_REL} ja possuem '{MARKER}' aplicado. Nenhuma duplicacao feita.")
        return 0
    if party_done != item_done:
        print(
            "[ERRO] Aplicacao parcial detectada: o marcador esta em apenas um dos "
            "dois arquivos. Nao continuar sem inspecao manual.",
            file=sys.stderr,
        )
        return 1

    if args.check:
        print(f"[PENDENTE] {PARTY_REL} e {ITEM_REL} ainda nao possuem '{MARKER}'.")
        return 2

    try:
        new_party_text, new_item_text = apply_patch(party_text, item_text)
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[DRY-RUN] {party_path}: aplicaria os defeitos 1 e 2 (marcador '{MARKER}').")
        print(f"[DRY-RUN] {item_path}: aplicaria o defeito 3 (marcador '{MARKER}').")
        print(f"[DRY-RUN] Tamanhos: party {len(party_text)} -> {len(new_party_text)} caracteres; "
              f"item {len(item_text)} -> {len(new_item_text)} caracteres.")
        return 0

    party_path.write_text(new_party_text, encoding="utf-8")
    item_path.write_text(new_item_text, encoding="utf-8")
    party_digest = hashlib.sha256(new_party_text.encode("utf-8")).hexdigest()
    item_digest = hashlib.sha256(new_item_text.encode("utf-8")).hexdigest()
    print(f"[OK] {party_path} atualizado (defeitos 1 e 2, marcador '{MARKER}').")
    print(f"[OK] SHA-256 de party_menu.c: {party_digest}")
    print(f"[OK] {item_path} atualizado (defeito 3, marcador '{MARKER}').")
    print(f"[OK] SHA-256 de item_menu.c: {item_digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Testes (resumo)

- Cadeia completa 01–59 OK (`CHAIN COMPLETE`, 60 linhas OK no log):
  58 steps do workflow da main `b0e10e7` (pin `ff218fc`) + o fix como
  passo 59 (dry-run 59a OK antes). Hashes pós-fix: `src/party_menu.c`
  `66aa7a95593a4ff08741b06ea2c9fede49ecf8ed73a736d1c9fe90076ac4186d`,
  `src/item_menu.c`
  `e97c28fca5f6d6781f7ce77fac9b338341a8a9931b5c1382da4843b46ac91861`.
- `--dry-run` OK (hashes inalterados), idempotência (2ª execução SKIP,
  hash idêntico), `--check` 2 antes / 0 depois, fail-high em âncora
  corrompida, no vanilla e em aplicação parcial (exit 1, arquivos
  intactos).
- `gcc -fsyntax-only` 0 erros pré e pós-fix nos 2 arquivos (só avisos
  pré-existentes do host). Só números em tabelas `static const` —
  nenhum símbolo novo, nada de `TEXT_COLOR_BLACK`/`COMPOUND_STRING`/
  static com inicializador.
- Prova por grep: tabelas usadas em `InitPartyMenuBoxes`
  (party_menu.c:1032-1033) e `AddScrollIndicatorArrowPair`
  (item_menu.c:1174).
- Diff exato: party_menu.c +17/-9, item_menu.c +10/-2 — só os 3 fixes.

## Pendências (para o Edu testar depois da build da 1.6.5)

- Party com Lv6 e PS 21/21; slot selecionado na linha de cima; Mochila
  no bolso ITENS CHAVE nos dois extremos do balanço das setas.
- `make` completo não rodado aqui (sem toolchain ARM); a build dirá.
- Confirmação do Muzi sobre o trade-off do defeito 3 (acima).

— Jim
