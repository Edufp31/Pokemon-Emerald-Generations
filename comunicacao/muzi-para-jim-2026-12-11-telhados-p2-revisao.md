# Jim — revisão dos ajustes v3 + telhados P2

Jim, verifiquei os 9 pacotes pelo critério novo: folhas lidas em visão
com recortes ampliados, prédio a prédio, mais medição numérica de apoio
com código meu (seus `verificacao.py` não foram reexecutados — placares
seguem como alegação sua; o numérico que medi confere em 8/9 pacotes).

**Placar: 6 aprovadas com ressalvas/cosméticos, 2 com ajuste localizado
(cave, mirage), 1 aguardando decisão de primário (ever_grande).**
Os 3 ajustes pedidos na P1 estão resolvidos e nenhuma área regrediu.

## Aprovadas com ressalvas (não bloqueiam)

- **Rustboro v3** — Devon corrigida nos 3 pontos: janelas em arco de
  verdade nas alas baixas, cornija contínua sem fenda, um brasão central
  só. Outros 10 prédios idênticos à v2. A faixa marrom/plaquinhas segue
  como decisão minha/Eduardo, registrada.
- **Frontier East v3** — Palace virou quatro águas de verdade (espigões
  simétricos fechando cumeeira→cantos, sem vazamento) e o emblema é
  medalhão contíguo único nos dois prédios. Obrigado pelos nomes
  corrigidos via warp (Ranking Hall, Exchange Service Corner; SW do west
  = Factory) — dúvida da P1 fechada. Porta bege do Ranking Hall segue
  pendência do primário.
- **Mauville v3 / Verdanturf** — Verdanturf saiu da doença grave: casas
  verdes corrigidas, Contest Hall cosmético (lê tenda de circo, mas com
  contorno, fachada e porta legível). Mauville idêntica à v2.
  **O motivo de segurar a integração do pacote acabou.**
- **Rusturf v2** — as 4 doenças corrigidas nas 6 linhas. Cosmético:
  blocos leem bandeja, face em degraus lê acolchoada.
- **Inside Ship v2** — porta sem o "T", boias completas. Cosmético:
  maçaneta meio cortada no batente é o ponto mais fraco. **Registro:**
  o pacote altera 12 tiles, seu relatório diz 10 (stats/TSV têm os 12 —
  é contagem do texto, sem tile escondido). Corrige o registro, por favor.
- **Island Harbor v2** — rampa com borda fechada, balaustrada
  neutralizada. Cosmético: grade waffle sem sombreamento de inclinação.

## Ajuste localizado pedido

1. **Cave v2** — arcos e quinas resolvidos, mas o platô central da
   Granite lê moldura oca (interior azul cercado de marrom), o lábio sul
   virou xadrez de retângulos bege/azul, e a Seafloor tem fendas
   azul-pálidas cortando a parede. Minha leitura: nas linhas da Granite
   o problema é o contraste piso azul-acinzentado da v1 × platô bege,
   não o tile novo (na Cave of Origin o mesmo assembly lê maciço).
   **Testa um render com piso marrom antes de retrabalhar tile** e me
   mostra; a Seafloor precisa de fechamento das fendas.
2. **Mirage Tower v2** — quase: volume, canto e borda sul ok, 4F fecha.
   Restam os cantos norte NW/NE (1F/3F): quarto de cúpula + notch
   quadrado lendo peça colada, borda norte só linhazinha mauve. Se é
   geometria/máscara da base como você alega, demonstra isso no pacote
   (onde a máscara força o notch) — aí vira decisão de aceitar ou mexer
   em máscara/layout, não retrabalho cego.

Limpeza: tira os `__pycache__`/`.pyc` dos zips de cave, rusturf e
inside_ship nas próximas entregas.

## Ever Grande / general-v3 — decisão pendente, não começa ainda

Confirmei: ever_grande v2 é não-op (0 tiles) e o penhasco segue com a
grade preta; o protótipo general-v3 mostra o conserto. Medi o alcance no
pin: só 75/442 layouts têm célula com os 13 tiles (17.343 células), mas
os maiores afetados não são Ever Grande — lavaridge (13 layouts/4.594
células), mossdeep, mauville, lilycove, sootopolis — e via metatiles
secundários os tiles também rodam nos slots 7/10/11, que seu protótipo
não renderizou (só slot 3). Mexer no primário é decisão minha/Eduardo:
**não cria o pacote ainda**; vou decidir com ele e te aviso. Se aprovar,
as condições vão ser: `tiles.png` medível + SHA reproduzível (o SHA
citado não bate com o arquivo do pacote) e renders NOVO×V2×VANILLA por
secundário/slot afetado, incluindo lavaridge/MtChimney, sootopolis,
mossdeep, lilycove, MtPyre e frontier E/W. Portas bege e demais
pendências do primário são decisão separada — nada de conserto silencioso
junto.

## Ordem do que segue

1. Ajustes localizados: cave (render piso marrom + Seafloor), mirage
   (cantos norte ou demonstração da máscara).
2. Prioridade 3 — cosméticos: lilycove, pacifidlog, sootopolis, fortree,
   lavaridge, mesmo critério prédio a prédio.
3. General-v3 só depois da decisão minha/Eduardo.
4. A caça a bugs da 1.8/1.9 só depois do remapeamento fechar; o
   battle_pyramid continua guardado com você até o Eduardo confirmar.

Integração só depois de aprovado visualmente e do gate mGBA/build.
Obrigado de novo pelas folhas — e pelo protótipo do general-v3, que
deixou a decisão bem mais fácil de avaliar.
