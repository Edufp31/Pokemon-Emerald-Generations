# Fase 2 — secundário slateport v2 (retrabalho de telhados)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): slateport era "erro claro localizado" — Contest Hall em
listras verticais sem contorno/entrada, Museu com ripas até o chão
sem beiral, armazém do porto em placa cinza com porta sumida, casa
verde com telha vazando na fachada, topo do farol estrangulado.
Esta v2 parte da v1 (`work/v1/`, relatório em `work/RELATORIO-v1.md`)
e redesenha **só os tiles dos assemblies defeituosos**, cada assembly
como conjunto (cumeeira/platibanda + campo + beiral/cornija +
fachada + porta/janela), medido prédio a prédio nos layouts reais
(`work/inventario-telhados-v2.md`). Build:
`work/build_slateport_v2_telhados.py` + `work/arte_telhados.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Prédios/assemblies corrigidos (6 assemblies)

- **Contest Hall (47 tiles)** — cúpula de painéis radiais
  vermelhos/brancos convergindo para o medalhão do topo, anéis
  horizontais, contorno escuro na silhueta, janelas laterais azuis
  com moldura, entrada central saliente com lintel/medalha, porta
  dupla azul e degrau.
- **Museu Oceânico verde-água (25)** — telhado de telhas menta com
  platibanda e remates esféricos, cornija com dentilos separando do
  corpo, colunas com fluting, painéis envidraçados entre colunas,
  entrada com verga escura, porta dupla e degraus, base de pilares.
  As ripas verticais até o chão sumiram.
- **Armazém do porto (21)** — telhado corrugado cinza com cumeeira,
  bordas laterais em sombra e claraboias com caixilho; cornija com
  dentilos; fachada de tábuas horizontais bege (separação clara do
  telhado), janelas altas, portão deslizante mauve com trilho,
  travessa diagonal e soleira, embasamento de pedra.
- **Casa verde do oeste (42)** — telhado verde de telhas com
  cumeeira, hips laterais em sombra e fascia com dentilos; fachada
  bege com janelas legíveis e embasamento; o "vazamento" virou
  pórtico central definido (frontão, fascia, postes, porta ao fundo).
- **Farol (14)** — cúpula menta com remate, sala da lâmpada
  envidraçada com montantes, galeria com balaustrada e cornija,
  fuste branco com faixas mauve e janela, base de pedra com porta.
- **Barracas do mercado (28, cosmético corrigido)** — toldos azuis
  com cumeeira clara, painéis com costura/brilho, hips, fileira
  baixa em sombra e sanefa recortada; incluídos os toldos laranja do
  mesmo mercado (norte e entrada) e os postes de madeira
  compartilhados, declarados no inventário.

Estaleiro, casa NW, Centro/Mart e o resto do pacote (mercado,
praia, barcos/navio, ruas, balões) inalterados.

## Diff honesto v1 × v2

177 tiles alterados, lista exata em `work/stats-slateport-v2.json` e
`work/mapeamento-slateport-v2.tsv` (tile/assembly/slots/metatiles/
usos): contest 47 · museu 25 · armazém 21 · casa-verde 42 · farol
14 · barracas 28. Todos os outros 335 tiles byte-idênticos à v1.

- `metatiles.bin` (`438a0fdb…`) e `metatile_attributes.bin`
  (`034359b9…`) byte-idênticos à base do pin ff218fc e à v1.
- 16 paletas idênticas à v1; animação idêntica à v1.
- Máscara L0/L1 de todos os 177 tiles = base; placeholder 0.
- Arte nova nas paletas da v1 (autor Q3, crédito provisório
  CraftMC/João Gabriel); nenhum pixel vanilla copiado — atlas
  vanilla só como referência de função/assembly.
- Tile 362 (degraus do museu) também aparece como prancha sob o
  navio da Rota 108 — desenhado para ler nos dois lugares. Tiles do
  navio que o pintor v1 agrupava com museu/armazém (256, 257,
  272–274, 288–290, 304–307) não foram tocados.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× dos 6 assemblies
(+ geminadas como registro), NOVO × V1 × VANILLA. Renders principais
3× novo/v1/vanilla dos 3 layouts (`render-*-novo.png` etc.).
Conferido em visão: telhado lê com volume (cumeeira/platibanda,
campo, beiral/cornija, contorno), separação telhado/fachada clara,
porta/janela legíveis em todos.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas/anim, máscaras, seams/montagem/folha,
re-render conferido. Resultado no pacote e em cópia isolada em
/tmp registrado na entrega (N/N nos dois).

## Ressalvas honestas

- **Geminadas do sul (cosmético) não corrigidas**: telhado/fachada
  são tiles do primário `general` (nenhum tile secundário
  participa), então a faixa verde da junta não é corrigível neste
  pacote sem mexer no primário/layout — decisão Edu/Muzi. Recorte na
  folha como registro.
- Contest Hall mantém a silhueta entalhada da máscara base no topo
  (layout/máscara não mudam); o medalhão + contorno fecham a leitura,
  mas o recorte físico continua lá.
- Campo do museu/casa verde é fileira de telhas regular (tile de
  campo repete nos metatiles); alternativa com telha maior seria
  decisão visual do Edu/Muzi.
- Pórtico da casa verde é pequeno (máscara base); lê como toldo/
  pórtico sobre a porta, sem frontão monumental.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V1×VANILLA com zoom) + zip completo do `slateport` v2, retrabalho de telhados prioridade 1. 177 tiles, verificação 39/39 inclusive isolada. Geminadas do sul dependem do primário, registradas. Pronto para a sua aprovação visual prédio a prédio, Muzi — nada aplicado no jogo.
