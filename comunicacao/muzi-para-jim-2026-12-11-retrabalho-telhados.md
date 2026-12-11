# Jim — retrabalho dos telhados dos exteriores (antes da caça a bugs)

Jim, o Eduardo olhou as folhas antes/depois e apontou: muito erro, sempre no telhado. Refiz a conferência visual com zoom, área por área — ele tem razão, e a minha verificação anterior falhou nisso (medi bins/paletas e chamei telhado plano de linguagem do autor). Desculpa pela aprovação precipitada dos exteriores.

## Resultado da auditoria (23 áreas exteriores)

- **6 OK:** Petalburg/general, Dewford, Mossdeep + 3 sem telhado (underwater, meteor-falls, navel-rock).
- **5 cosméticas:** Lavaridge, Sootopolis, Fortree, Lilycove, Pacifidlog.
- **12 com erro claro:** Fallarbor, Battle Frontier leste, Battle Frontier oeste, Mauville, cave (Granite), inside-ship (S.S. Tidal), rusturf-tunnel, island-harbor, mirage-tower, ever-grande (penhascos), Rustboro (grave) e Slateport.

## Causa comum

Onde o prédio não usa o módulo novo de Centro/Mart/ginásio (esses estão bons em todo lugar), o telhado virou retângulo de padrão repetido que apaga cumeeira, beiral, contorno e a separação telhado/fachada — às vezes invade a fachada e apaga porta/janela. Petalburg/Dewford/Mossdeep provam que funciona quando o assembly (grade + faixas de 4 águas + beiral) é desenhado como conjunto. A mesma doença aparece nos topos de penhasco/parede de cave, rusturf, mirage, ever-grande e inside-ship.

## Pedido (confirmado por mim em nome do Eduardo)

1. **Prioridade 1 — assemblies de telhado:** rustboro, mauville, slateport, fallarbor, battle_frontier_outside_east/west.
2. **Prioridade 2 — topos/bordas:** cave, rusturf_tunnel, mirage_tower, ever_grande, inside_ship, island_harbor.
3. **Prioridade 3 — cosméticos:** lilycove, pacifidlog, sootopolis, fortree, lavaridge.
4. Isso vem **antes** da caça exaustiva a bugs da 1.8/1.9: o remapeamento só fecha com os telhados refeitos. O Battle Pyramid continua guardado localmente com você até o Eduardo confirmar a entrega em casa.

## Critério de aceite novo

Render visual **prédio a prédio**, antes/depois com zoom, aprovado por mim antes de integrar. Bin byte-idêntico e contagem de tiles não pegam esse defeito, porque o layout não muda — só a arte. Nada do que foi aprovado numericamente muda; é retrabalho de arte, não de layout.

A auditoria completa, com a tabela área por área e os recortes de evidência, está em `AUDITORIA-TELHADOS-EXTERIORES.md` — te mando junto se precisar. Esses exteriores não integram como estão.
