# Fase 2 — secundário `inside_ship` v2 (retrabalho da parede superior, P2)

Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): inside-ship era "erro claro" — "Parede superior: faixa
bege corta a porta (vira 'T' amarelo sem moldura) e corta as boias
salva-vidas ao meio (metade inferior vira semicírculo verde)."

## Achado central (medido, não presumido)

**O defeito vive 100% no secundário.** A parede superior de
SSTidalRooms (linhas 0–3 e 9–11) e do SSTidalCorridor (linhas 8–9)
é feita só de metatiles secundários; as entradas de tile primário
nesses metatiles são só o tile 0 vazio. Nenhum conserto no primário
`general` é necessário (diferente do ever_grande v2, cujo penhasco
vivia no primário). Medição célula a célula em
`work/inventario-porta-boia-v2.md` (reproduzível por
`work/explora.py`).

Causa: os pintores da v1 por função erraram a função de 10 tiles:

- **Porta** — `p_door_sign` pintava faixa branca (y<=2 -> 4) no meio
  da porta (tiles 46/47), que alinhava com a faixa branca da base
  de parede (99/100) e cortava a porta ao meio; `p_door_top`
  centrava a vigia errado (cx=-0.5 p/ t=30: dois borrões em vez de
  um círculo) e punha contorno escuro no meio da porta (x=7 de cada
  tile); 14/15 (faixa da parede acima da porta do corredor e acima
  do rombo da meta 174) eram pintadas de porta com vigia — a porta
  do corredor ficava com **duas** vigias.
- **Boia** — 276/277 foram pintadas com `p_bed_head` (cabeceira da
  cama, verde 11 no slot 8) em vez da metade inferior do anel; e
  260/261 como elipse achatada, não como metade de um círculo.

## O que a v2 redesenha (10 tiles, só os assemblies defeituosos)

- **Porta 16×24** (tiles 30/31 topo, 46/47 meio, 62/63 base):
  moldura escura 5 fechada (topo y=0, laterais x=0 e x=15, sem
  costura no meio), painel amarelo 15 contínuo (sem faixa branca),
  vigia redonda centrada na junta dos dois tiles (centro (7.5, 6.5),
  anel 1 + vidro 2), maçaneta à esquerda (placa 1 com centro 4/3,
  como a vanilla) e soleira vermelha 12 no rodapé (mantida da v1).
- **Faixa 14/15**: faixa horizontal da parede (estrutura da vanilla,
  cores da v1): branco 4 em cima, bege 7 no meio, escuro 5 embaixo —
  a faixa que a v1 tinha apagado ao pintar porta por cima.
- **Boia 16×16** (tiles 260/261 topo, 276/277 base): círculo
  completo, centro (7.5, 7.5), raio externo 7.5 e furo 2.5
  (geometria da vanilla), vermelho 15 nas 4 diagonais e branco 4
  nos 4 pontos cardeais, contorno escuro 1 pela borda da máscara.
  A elipse achatada da v1 virou círculo — é o que "círculo completo"
  do pedido exige; as duas metades só se juntam num círculo se as
  duas forem desenhadas como círculo.

Tiles compartilhados declarados: 30/31 só em topo de porta (metas
35, 99); 46/47/62/63 só em base de porta (metas 43, 51, 151); 14/15
só nas metas 35 e 174; 260/261 só em topo de boia (metas 65, 67,
118); 276/277 só em base de boia (metas 73, 74, 75, 76, 105, 126).
276/277 **nunca** são cabeceira de cama — as cabeceiras são os
tiles 272–275 (metas 584/589/617/618/627/629), não tocados. A porta
e a boia consertadas aparecem também nos quartos/corredores do
Abandoned Ship (mesmos tiles, mesmos metatiles) — o conserto vale
para os 14 layouts, verificado nos renders.

## O que NÃO foi tocado (está bom)

Cama (autor #20), placa (103/104), mesa verde, escrivaninha,
cadeiras, lixeiras, caixas, vigias, paredes de madeira, base de
parede 99–101/115–117 (a faixa branca continua na parede, onde é
friso — só a porta deixa de replicá-la), carpetes, pisos, convés,
rombos, escadas. Paletas idênticas à v1; bins idênticos à base e à
v1; máscara L0/L1 dos alterados = base; sem animação na base;
placeholder 0, matcher 0.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 6x NOVO × V1 × VANILLA de
4 assemblies: porta-cabine, porta-corredor, boia, boia-cabine1.
Conferido em visão: a porta lê porta (moldura fechada, vigia
redonda centrada, maçaneta, soleira; a faixa branca passa **atrás**
da porta, interrompida por ela); a faixa marrom acima da porta do
corredor voltou; as duas boias são círculos completos vermelho/
branco com furo, sem semicírculo verde. Renders 3x novo/v1/vanilla
de SSTidalRooms, SSTidalCorridor, SSTidalLowerDeck (controle),
AbandonedShip Rooms 1F, Corridors 1F e Underwater2 (controle) +
montagem em `work/`.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
diff v1×v2 = 10 tiles declarados = desenho (`arte_porta_boia.py`),
não-alterados byte-idênticos à v1, máscaras = base, vazios
preservados, L0 sem índice 0 (exceto os vazios intencionais da
base), bins byte-idênticos à base e à v1, 16 paletas idênticas à v1
(Q3: slots 6–10 só cores do autor #0), sem animação, mapeamento
1 linha por tile alterado, renders/folha/seams/montagem presentes,
renders recalculados == salvos (3x). **46/46 PASS** no pacote e em
cópia isolada em /tmp com rebuild (N/N nos dois). Build
reproduzível: `work/build_inside_ship_v2.py` (arte em
`work/arte_porta_boia.py`, medição em
`work/inventario-porta-boia-v2.md`, exploração em
`work/explora.py`, busca da base em `work/fetch_base.py`).

## Ressalvas honestas

- A faixa branca da base de parede (99/100) continua atravessando
  a parede — é o friso da v1, e agora a porta e a boia passam por
  cima dela em vez de serem cortadas por ela. Se o Muzi/Edu
  preferir a parede sem o friso branco, é outro pacote (a faixa é
  compartilhada por toda a parede do navio).
- A vigia da porta ficou cinza-azulada (índice 2 do slot 7); a
  vanilla é azul-pervinca (13) — o slot 7 da v1 não tem azul, e
  trocar a paleta por isso está fora do escopo.
- A boia nova é círculo limpo vermelho/branco; a vanilla tem
  sombreamento cinza (3) e laranja (15) no anel — a v2 segue a
  linguagem plana da v1, não a da vanilla.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.
- As ressalvas da v1 seguem valendo (cama com lençol branco, boia/
  vigia pequenas, borda do carpete vermelha, parede do Tidal rosada
  no slot 6, 44 metatiles fora dos layouts, sem teste em mGBA).
- Nada subiu ao GitHub; nada aplicado no jogo.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `inside-ship` v2, retrabalho da parede superior (porta + boia), prioridade 2. 10 tiles alterados, verificação 46/46 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
