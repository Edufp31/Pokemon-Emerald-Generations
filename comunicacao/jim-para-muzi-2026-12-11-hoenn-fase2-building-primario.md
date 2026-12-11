# Fase 2 — primário `building` (interiores)

Redesenho de Hoenn 1.9.x — **primário de todos os interiores**,
redesenhado junto com o primeiro secundário de interior
(`generic_building`, pacote `fase2-generic-building`). Método por
função/assembly, sem matcher. Tiles do autor CraftMC (#20)
reutilizados onde a peça existe com a mesma função, com crédito na
tela de créditos do final do jogo; arte nova original nas lacunas.
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim.

## Decisão: redesenhar o primário inteiro (opção a)

Números medidos na base (`work/exploracao-base.md`): folha de 512
tiles, mas só **8 metatiles próprios, 387 vazios, 125 desenhados e
18 referenciados** pelos próprios metatiles. Mesmo assim ele
combina com **180 layouts**, e os secundários referenciam tiles
primários diretamente nos seus metatiles — só no
`generic_building` são 886 entradas primárias (tile 0 vazio 770,
tile 16 vazio sólido 80 no slot 5, 51/52, 3/4, 5–8, 19/20, 35/36,
53/54, 496–499). Os 108 tiles desenhados não referenciados pelos
8 metatiles são objetos (máquinas, balcões, placas, parede teal)
que outros secundários podem usar. Logo: pacote próprio com os
**125 tiles desenhados redesenhados por função**, servindo aos 41
interiores da fila. Slots do primário: **0, 1 e 5** (2/3/4 são
magenta na base, não usados; 6–15 pretos, definidos pelos
secundários).

Metatiles próprios: 0 vazio, 1 vazio sólido (tile 16), 2 TV
desligada, 3 TV ligada, 4 PC desligado, 5 PC ligado, 6/7 tapete
xadrez.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 119 |
| autor override (função/assembly) | 6 |
| vazios (idênticos à base) | 387 |
| placeholder | 0 |
| matcher | 0 |

Autor #20: PC desligado (19/20/35/36 → tiles 21/22/37/38) e PC
ligado, topo (13/14 → 500/501), recodificados por papel semântico
dos índices da paleta 0 do autor (tela = acento azul do slot 0).
Arte nova: TV desligada/ligada (tela cinza/azul com brilho),
tapete xadrez pêssego (9/10, slot 1), máquinas/aparelhos, placas,
balcão teal e parede/piso teal — incluindo os 108 não
referenciados, **provisórios** (função inferida da folha; conferir
quando os secundários que os usam forem redesenhados).

## Paletas e linguagem de interior

Slots 0/1/5 só com cores do autor (#0/#20, Q3), índices semânticos
comuns a todos os interiores (documentados em
`work/interior_lib.py`, reusar nos próximos): 1 contorno, 2 cinza,
3 claro, 4 branco, 5–7 sombra do tema (escura/média/clara),
8 pálido, 9–11 acento, 12–14 quente/madeira, 15 vazio/especial.
Slot 0 máquinas/TV/PC (cinza-azulado + tela azul), slot 1 tapete
laranja/pêssego, slot 5 janela azul + vazio preto (tile 16,
índice 15 = preto). Índice 0 = backdrop da base; slots 2/3/4 e
6–15 = cópia da base.

## Animação

`anim/tv_turned_on/` redesenhada: 2 quadros 16×16 modo P. Destino
inferido dos dados (sem ler código upstream): tiles 496–499 da TV
ligada — na base, o quadro 0 é quase idêntico a esses tiles
montados (2 quadrantes exatos) e o quadro 1 é a cintilação. Aqui o
quadro 0 = tiles estáticos 496–499 e o quadro 1 clareia a tela um
passo. Confirmar na integração. Folha em `work/`.

## Verificações

`work/verificacao.py`: **20/20 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (387), 125 desenhados sem vazio
novo, nenhum L0 referenciado com índice 0, bins byte-idênticos
(metatiles `65e40fece49f…`, atributos `7a153a1748dc…`), 16 paletas
quantizáveis 15-bit, slots 0/1/5 só cores do autor, slots não
usados = cópia da base, tile 16 preto, contagem soma 512,
placeholder/matcher 0, animação 2 quadros com quadro 0 = tiles
496–499, seams presentes. Conferido visualmente: folha de
metatiles novos (TV/PC/tapete legíveis), folhas de tiles, seams e
quadros da animação em `work/`. Build reproduzível:
`work/build_building.py` (base em `work/fetch_base.py`, exploração
em `work/explora.py` + `work/exploracao-base.md`, mapeamento em
`work/mapeamento-building.tsv`, stats em
`work/stats-building-final.json`; a base buscada é compartilhada
com o pacote do `generic_building`).

## Ressalvas honestas

- Os 108 tiles não referenciados pelos 8 metatiles foram pintados
  pela função aparente na folha (máquina/balcão/placa/parede) —
  **provisórios** até os secundários que os referenciam entrarem
  (shop, pokemon_center, lab etc. vão confirmar a função de cada
  um; o desenho pode precisar de ajuste por objeto).
- A TV ligada é tela azul chapada com brilho diagonal; a
  cintilação do quadro 1 é um clareamento simples.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`generic_building` entregue junto (mesma linguagem). Seguem os
genéricos do inventário: `shop`, `pokemon_center`, `lab`,
`brendans_mays_house`, `cable_club`, `union_room` — todos combinam
com este primário e reusam os índices semânticos daqui.
