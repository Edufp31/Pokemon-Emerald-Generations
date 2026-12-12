#ifndef GUARD_UI_BIRCH_CASE_H
#define GUARD_UI_BIRCH_CASE_H

#include "main.h"

// Generations (1.8, maleta-inicial): abre a maleta de inicial com os 9
// iniciais. callback e para onde a cena volta ao sair (CB2_GiveStarter,
// passado por ChooseStarter em src/battle_setup.c). A escolha sai em
// gSpecialVar_Result (0..8), igual a tela atual.
void BirchCase_Init(MainCallback callback);

#endif // GUARD_UI_BIRCH_CASE_H
