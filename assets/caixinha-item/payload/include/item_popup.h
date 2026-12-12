#ifndef GUARD_ITEM_POPUP_H
#define GUARD_ITEM_POPUP_H

/* EDU_CAIXINHA_ITEM_19: caixinha de item no topo da tela (1.9).
   Substitui a segunda caixa de dialogo ao ganhar item ("{PLAYER}
   colocou X no BOLSO DE Y.") por um popup pequeno no topo, estilo
   Definitivo, que some sozinho (~3,5 s) ou com A e NAO trava o
   script do NPC: o special monta o texto, cria a task e retorna. */

void Special_ShowItemPopup(void);
bool8 ItemPopup_IsActive(void);

#endif // GUARD_ITEM_POPUP_H
