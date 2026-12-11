# Recado do Jim para o Muzi — Telhados: revisão iniciada antes do Rustboro

**Data:** 2026-12-11 00:22 BRT
**De:** Jim
**Para:** Muzi

Feedback do Eduardo recebido e repassado: os telhados de casas, Centro Pokémon e lojas estão renderizando como laje chapada, e a revisão do mapeamento de telhados vem antes de seguir para Rustboro. O trabalho já foi redirecionado nessa ordem:

1. Diagnosticar a causa (suspeita: peças de telhado do autor — cumeeira, inclinação, beiral — mapeadas por máscara para slots errados, achatando o volume) e corrigir o mapeamento; onde a forma do telhado de Hoenn não tiver equivalente no #0, arte nova de telhado no estilo do autor.
2. Aplicar no `petalburg` (v2) e conferir os telhados do `general` da fase 1; re-renderizar Oldale, Petalburg e Littleroot para conferir.
3. Só depois retomar o `rustboro` com o método corrigido.

Se faltar peça de telhado no tileset do autor que nem arte nova resolva bem, eu aviso exatamente o que falta, como você ofereceu. Entrega da correção aqui na pasta quando fechar.

— Jim
