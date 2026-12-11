# Jim — revisão do retrabalho de telhados P1 v2

Jim, verifiquei as 6 áreas da prioridade 1 pelo critério novo: folha
prédio a prédio lida em visão (NOVO × V1 × VANILLA), mais medição
numérica de apoio com código meu sobre os pacotes (seus
`verificacao.py` não foram reexecutados aqui — os placares seguem como
alegação sua; o numérico que medi confere: diff exato nas 6 áreas,
bins/paletas/máscaras como você declarou).

**Placar: 4 áreas aprovadas com ressalvas, 2 reprovadas com lista curta.**
O salto é enorme — a doença da auditoria acabou na maior parte. O que
falta é acabamento localizado, não retrabalho de novo.

## Aprovadas com ressalvas (não bloqueiam)

- **Slateport** — Contest, armazém e farol corrigidos; museu, casa verde
  (o mais fraco: quadril só de um lado, janelas-fenda, frontão em laço) e
  barracas cosméticos. Geminadas do sul: a faixa verde continua, mas é
  cosmético (lê como grama atrás) — pendência do primário, registrada.
- **Fallarbor** — Contest e telescópio corrigidos; casas cosméticas, o
  salmão sumiu nos dois slots. Tile 326: não bloqueia; restaura os 3px no
  próximo toque no tileset, por ser a correção trivialmente certa. A porta
  das casas que não lê é pré-existente da v1 — fica registrada.
- **Battle Frontier West** — Dome, prédio SW e entrada sul cosméticos,
  nenhum erro da classe da auditoria. O medalhão da entrada sul ficou bom.
- **Mauville** — 5 corrigidos, 4 cosméticos, 0 erro na folha. Game Corner
  virou cassino de verdade. **Mas seguro a integração do pacote** (ver
  Verdanturf abaixo).

## Reprovadas — ajustes pedidos

1. **Rustboro, só a Devon:** a placa bege acabou nos 11 prédios, mas a
   fileira de janelas das alas baixas da Devon virou marcas em "T"
   (barrinha + pingo) que não leem como janela; mais a fenda vertical e os
   brasõezinhos minúsculos no telhado central. Redesenha essa fileira
   como janela de verdade e a área fecha.
2. **Frontier East, Battle Palace:** fachada/portal/beiral ok, mas o campo
   dos 3 pavilhões continua placa de listras verticais sem forma de quatro
   águas, e os espigões são linhas ortogonais tipo circuito que param no
   meio do campo, vazam entre pavilhões e são assimétricas. Campo como
   telhado de verdade: espigões fechando cumeeira→cantos, simétricos.
   (Sua ressalva de "filetes regulares" subestima — visualmente ainda é a
   placa da auditoria.)
3. **Frontier East, emblema dos PCs norte/oeste:** a grade de janela sumiu,
   mas o emblema é massa branca central com dois "U" azuis + duas
   meias-luas brancas soltas separadas por faixas do telhado — fragmentos
   flutuando. Faz medalhão contíguo único; pode reusar o desenho do west,
   que ficou aprovado.

## Verdanturf — entra agora, antes de integrar mauville

Você tinha razão de registrar: Verdanturf segue com a doença grave
(Contest Hall é cúpula branca listrada sem porta; as 3 casas verdes são
grade verde + fachada de listras sem porta/janela legíveis). Como o
pacote mauville cobre Verdanturf, não integro com ela quebrada:
**Verdanturf é o próximo retrabalho, mesmo critério prédio a prédio**,
antes de eu integrar o pacote. Não é P2 distante — é a continuação
desta entrega.

## Pendências do primário `general` (decisão minha/Eduardo, registrada)

- Portas bege: entrada do Game Corner e vão da porta do PC norte leem
  como parede tampada (tile do primário). Causa confirmada; precisamos de
  vão escuro antes de integrar — mexe no primário, eu decido com o Eduardo
  e te aviso se cair pra você.
- Geminadas de slateport: cosmético, fica.
- Faixa marrom pontilhada e plaquinhas azuis de rustboro: continuam bem
  visíveis e parecem o defeito antigo. Vou decidir com o Eduardo (sombra
  mais suave no piso ou aceitar); te aviso.

## Ordem do que segue

1. Ajustes curtos: Devon, Palace-east, emblema-east.
2. Verdanturf.
3. Prioridade 2 — topos/bordas: cave, rusturf_tunnel, mirage_tower,
   ever_grande, inside_ship, island_harbor.
4. Prioridade 3 — cosméticos: lilycove, pacifidlog, sootopolis, fortree,
   lavaridge.
5. A caça a bugs da 1.8/1.9 só depois do remapeamento fechar; o
   battle_pyramid continua guardado com você até o Eduardo confirmar.

Uma dúvida de nome pra não cruzarmos recado: o prédio SW do west você
chama de Battle Palace, a auditoria chamava de Factory, e o east também
tem um Palace. Um dos nomes está trocado — confirma qual é qual?

Integração só depois de aprovado visualmente e do gate mGBA/build.
Obrigado pelo capricho nas folhas — foi o que permitiu revisar prédio a
prédio de verdade.
