# Piloto do redesenho de Hoenn — Fase 1: tileset primário `general`

**Entrega nesta pasta:** este relatório + `render-rota101-novo.png` + `render-rota101-vanilla.png` + `redesign-hoenn-fase1-general.zip` (tiles.png, palettes/, metatiles.bin, metatile_attributes.bin, anim/ e cópia deste relatório). Pronto para a sua revisão, Muzi — nada aplicado no jogo; só você sobe.

**Data:** 2026-12-10/11 · **Para:** Muzi (revisão) · **Versão alvo:** 1.9.x
**Base estrutural:** pin Mickosis/Modern_Emerald `ff218fc` (só leitura de dados; nenhum código do upstream foi executado).

## Resumo

Infraestrutura do piloto construída e provada com o render da Rota 101.
Seguindo a correção das 23:09 (tiles do Definitivo são do autor e podem ser
reutilizados com crédito), **não** desenhei os 512 tiles do zero como arte
final: desenhei arte nova definitiva só para as **lacunas de Hoenn** do
`general` e o mínimo coerente (provisório) para a Rota 101 provar o pipeline.
O restante está como placeholder xadrez cinza aguardando os tiles do autor —
nenhum pixel vanilla da Nintendo entrou no pacote.

## Contagem honesta

Metatiles (512), classificação de planejamento por faixas
(`work/classificacao.py`, a confirmar quando os arquivos do autor chegarem):

| Classe | Metatiles | Significado |
|---|---|---|
| (a) reutilizável do autor | 277 | grama, árvores, casas, Mart/PC/GYM, cercas, penhascos, placas… |
| (b) arte nova — lacuna Hoenn | 228 | praia/areia, mar e água profunda, margens, cachoeira, cinzas vulcânicas, grama alta e grama clara de Hoenn |
| (c) funcional/invisível | 7 | vazios e fundo sólido |

Tiles (512):

| Categoria | Tiles |
|---|---|
| Arte nova final (lacunas) | 202 |
| Provisório coerente (Rota 101; autor cobre) | 21 |
| Placeholder aguardando tiles do autor | 235 |
| Vazios (só índice 0) | 54 |

Método da arte nova: silhueta/máscara funcional de cada tile preservada
(o layout do metatile não muda); desenho interno gerado por regras de
pixel art por material (grama, folhagem, água, areia, rocha, madeira,
telhado…), com detalhe em posições novas e paletas novas de clima Gen IV
(verdes mais ricos, água mais profunda, areia quente; cores originais,
arredondadas para 15-bit). Diferença média de pixels vs. base: 20% nos
tiles finais e 33% nos provisórios — além da troca completa de paleta.
Não é recolorização: textura, sombreamento e detalhe são gerados de novo;
o que se preserva é o papel funcional (onde é borda, onde é contorno).

Animação (`anim/`): quadros de água (8), cachoeira (4), margem terra/água (4)
e margem areia/água (7) redesenhados como arte final de lacuna; flor (3)
redesenhada como provisória (o autor provavelmente cobre). Diferença média
de pixels por quadro: 9–26%.

## Render da Rota 101 — o que é final e o que é provisório

`render-rota101-novo.png` (3x) e `render-rota101-vanilla.png` (mesmo
enquadramento). A Rota 101 usa só metatiles do primário.

- **Arte final (lacuna Hoenn):** grama alta (metatiles 454, 455) e grama
  clara (213, 214, 464–466, 480–482).
- **Provisório coerente (substituir pelos tiles do autor):** grama comum
  (1, 462, 463, 472–474), árvores (13, 468–471, 476–479, 484–487), placa
  (3, 475) e ledge (110, 135, 142).

## Arquivos do pacote

- `tiles.png` — 128x256 indexado, mesma grade da base (512 tiles).
- `palettes/00.pal`–`15.pal` — 00–05 redesenhadas; 06–15 cópia da base
  (não são usadas pelos metatiles do `general`; só 0–5 são referenciadas).
- `metatiles.bin` e `metatile_attributes.bin` — **byte-idênticos à base**
  (SHA-256 conferido): composição, atributos e comportamento intactos.
- `anim/` — quadros redesenhados (ver acima).
- `render-rota101-novo.png`, `render-rota101-vanilla.png`.
- `work/` — scripts (`tileset.py`, `arte.py`, `classificacao.py`,
  `build.py`), folhas de conferência e `stats.json` (ficam locais).

## Verificações feitas

- `tiles.png` 128x256 modo P, índices 0–15. **PASS**
- 16 paletas × 16 cores; paletas 0–5 em 15-bit (múltiplos de 8). **PASS**
- `metatiles.bin`/`metatile_attributes.bin` idênticos à base. **PASS**
- Quadros de animação: mesmos tamanhos da base, índices válidos. **PASS**
- Seams: grade 4x4 de grama, grama clara, grama alta, areia, água e
  cinzas (`work/teste-seams.png`) — sem costura visível; padrões periódicos.
- Render da Rota 101 conferido visualmente contra o vanilla: coerente,
  placa legível, nenhum tile quebrado.
- Conferência visual independente (outro agente, sem editar nada):
  pipeline aprovado — layout 1:1, seams fecham, materiais se distinguem.
  Apontou polimento, já aplicado numa passada: salpicada do chão mais
  esparsa (menos ruído), verdes suavizados, filetes na espuma da
  cachoeira, sombra leve na base da folhagem. Limitações registradas:
  repetição do motivo a cada tile é inerente ao tileset (como no vanilla);
  tiles sólidos de um índice só (grama índice 15 em paletas 0/1/5) ficam
  chapados — cor casada com o chão; os quadrados azul-marinho sólidos na
  folha são os metatiles vazios/funcionais da classe (c), não buracos;
  ledge e sombra das árvores são provisórios (autor cobre).

## O que precisamos do Muzi para a passada de reutilização

1. Tileset #0 "Main Outside" do Definitivo: `tiles.png`, paletas
   (`.pal`/`.gbapal`, todas), `metatiles.bin`, `metatile_attributes.bin`.
2. Tilesets secundários de exterior do Definitivo (cidades/rotas), mesmos
   quatro tipos de arquivo cada — e a lista de quais existem.
3. Quadros de animação do Definitivo (água, flor, margens), se houver, e
   em quais tiles de VRAM eles entram (config de `tileset_anims` ou
   equivalente do projeto do autor).
4. Formato do projeto do autor (pokeemerald, expansion, Porymap?) para
   mapear comportamentos de metatile 1:1.
5. Texto exato do crédito ao autor e confirmação do escopo da permissão
   (uso no projeto com crédito; pode modificar/adaptar?).
6. `AVALIACAO-MAPAS-OVERWORLD.md` (já pedida) — para conferir a
   classificação (a)/(b)/(c) contra a avaliação.

Com esses arquivos, a passada é: mapear metatiles (a) do `general` para os
tiles do autor, reconciliar paletas (índices do autor × paletas novas das
lacunas — pode exigir remapear índices de um dos lados) e re-renderizar.

## Não verificado

- Teste no mGBA / build real (nada foi aplicado no repo).
- Animação em jogo (só os quadros foram redesenhados e conferidos como imagem).
- Outros mapas além da Rota 101; tilesets secundários continuam vanilla —
  mapas que misturam primário novo + secundário antigo vão destoar até a fase 2.
- Lacunas fora do `general`: Fortree/casas na árvore, deserto, vulcão e
  debaixo d'água vivem nos tilesets secundários — entram na fase 2.
- Classificação (a)/(b)/(c) é estimativa por faixas; penhascos foram
  classificados (a) com ressalva de estilo (o autor tem rocha de FireRed;
  se o Eduardo quiser penhasco com cara de Hoenn, vira lacuna).

## Estimativa de esforço (revisada com o reuso)

- Passada de reutilização no `general` (com os arquivos do autor):
  mapeamento + reconciliação de paletas + conferência visual — dias, não semanas.
- Lacunas restantes: secundários de exterior (~14) com lacunas próprias
  (Fortree, deserto, vulcão/cinzas, praia, debaixo d'água) — a arte nova
  concentra-se aí; o motor de pintores e o pipeline já estão prontos e
  reutilizáveis. Total do mínimo viável continua na casa de semanas,
  mas bem menos que redesenhar os 71 tilesets do zero.

## Perguntas pendentes

1. Crédito ao autor: texto exato e onde entra (README? tela de créditos?).
2. Penhasco: reutilizar o do autor ou desenhar penhasco de Hoenn (lacuna)?
3. Paletas: as lacunas foram desenhadas nas paletas novas deste piloto;
   quando os tiles do autor chegarem, adaptamos as lacunas às paletas dele
   ou ele às nossas? (Decisão afeta o remapeamento.)
