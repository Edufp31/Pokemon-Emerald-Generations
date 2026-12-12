/* === CAIXINHA DE ITEM (1.9) === */
/* EDU_CAIXINHA_ITEM_19: popup no topo ao ganhar item, estilo
   Definitivo (pedido do Eduardo, 2026-12-11: "EDU colocou REPARTIR
   EXP no BOLSO ITEM CHAVE." numa caixa no topo, com o nome do item
   em destaque).

   O que muda no fluxo: a PRIMEIRA mensagem continua igual ("Ganhou
   X!" / "achou X!", com fanfarra e waitfanfare). So a SEGUNDA caixa
   ("{PLAYER} colocou X no BOLSO DE Y.", msgbox que travava o script
   ate o jogador apertar A) vira este popup: janela 22x4 no topo
   (tilemap 1,1), texto pt-BR acentuado em caixa mista, nome do item
   em vermelho (os nomes de item do jogo ja sao em caixa alta
   acentuada), some sozinho apos ~3,5 s ou com A (quando nao ha
   dialogo aberto -- com dialogo, o A avanca a fala e o popup fica
   ate o timer). O special retorna na hora: o NPC continua falando
   na caixa de baixo com o popup em cima, ou o jogador ja pode andar.

   Tiles (BG0 do campo, charblock 2): baseBlock 0x27A, 22x4 = 88
   tiles, faixa 0x27A-0x2D1. Medido na base pos-1.8: dialogo
   0x194-0x1FF, molduras 0x200-0x23A, menu Start (grade) 0x02C-0x17B,
   Yes/No 0x125-0x138, popup do nome do mapa 0x107-0x124 (+moldura
   0x21D-0x23A). A faixa 0x27A+ so encosta nos tiles do icone do
   PokeNav da ligacao (Match Call, 0x279-0x2F8) -- por isso o popup
   espera a ligacao acabar (com teto) e some se ela comecar. Fica
   abaixo de 0x300, onde comecam os tilemaps dos BG do mapa
   (0xE000 = tile 0x300 do charblock 2): nao sobrescreve o mapa.
   A task roda com prioridade 5 (antes da task do menu Start, 0x50):
   se o jogador apertar START com o popup na tela, ele limpa o
   tilemap ANTES de a grade do menu desenhar por cima.

   Sem campo novo de save; estado transitorio em EWRAM (~150 B). */
#include "global.h"
#include "item_popup.h"
#include "event_data.h"
#include "main.h"
#include "match_call.h"
#include "menu.h"
#include "overworld.h"
#include "palette.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"

#define ITEM_POPUP_FRAMES     210  // ~3,5 s a 60 fps (2 linhas p/ ler)
#define ITEM_POPUP_WAIT_MAX   600  // teto esperando mapa/ligacao (~10 s)
#define ITEM_POPUP_TEXT_MAX_W 160  // 22 tiles = 176 px, margens de 8 px

static const struct WindowTemplate sItemPopupWindowTemplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 1,
    .width = 22,
    .height = 4,
    .paletteNum = 15,
    .baseBlock = 0x27A
};

/* Linhas ja expandidas (o script pode reusar gStringVar2/3 logo
   depois do special, entao o texto final fica guardado aqui). */
EWRAM_DATA static u8 sItemPopupLine1[72] = {0};
EWRAM_DATA static u8 sItemPopupLine2[72] = {0};
EWRAM_DATA static bool8 sItemPopupRedraw = FALSE;


/* Modelos de texto: arrays nomeados (o _() do projeto e {x}, so
   serve para inicializar array -- nao pode ir como argumento). */
static const u8 sText_ColocouItem[] = _(
    "{PLAYER} colocou {COLOR RED}{SHADOW LIGHT_RED}{STR_VAR_2}"
    "{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY}");
static const u8 sText_NoPC[] = _("no PC (bolsa cheia).");
static const u8 sText_NoBolso[] = _("no bolso de {STR_VAR_3}.");
static const u8 sText_Colocou[] = _("{PLAYER} colocou");
static const u8 sText_ItemNoPC[] = _(
    "{COLOR RED}{SHADOW LIGHT_RED}{STR_VAR_2}"
    "{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY} no PC.");
static const u8 sText_ItemBolso[] = _(
    "{COLOR RED}{SHADOW LIGHT_RED}{STR_VAR_2}"
    "{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY} · bolso de {STR_VAR_3}.");
static const u8 sText_Item[] = _(
    "{COLOR RED}{SHADOW LIGHT_RED}{STR_VAR_2}"
    "{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY}.");

static void Task_ItemPopup(u8 taskId);
static void ItemPopup_Draw(u8 windowId);

#define tState    data[0]
#define tTimer    data[1]
#define tWindowId data[2]

bool8 ItemPopup_IsActive(void)
{
    return FindTaskIdByFunc(Task_ItemPopup) != TASK_NONE;
}

/* Special chamado de EventScript_PutItemMsg (data/scripts/
   obtain_item.inc) no lugar do msgbox do bolso/PC, e das maquinas
   de bebida do terraco de Lilycove. Contrato (o mesmo do msgbox
   antigo): gStringVar2 = nome do item, gStringVar3 = nome do bolso,
   VAR_0x8007 = 2 se foi para o PC (bolsa cheia), senao bolso. */
void Special_ShowItemPopup(void)
{
    u8 taskId;

    StringExpandPlaceholders(sItemPopupLine1, sText_ColocouItem);
    if (gSpecialVar_0x8007 == 2)
        StringExpandPlaceholders(sItemPopupLine2, sText_NoPC);
    else
        StringExpandPlaceholders(sItemPopupLine2, sText_NoBolso);

    /* Nome de jogador (7) + item longo (15) pode passar de 160 px:
       quebra antes do item, mantendo o bolso na 2a linha se couber. */
    if (GetStringWidth(FONT_NORMAL, sItemPopupLine1, 0) > ITEM_POPUP_TEXT_MAX_W)
    {
        StringExpandPlaceholders(sItemPopupLine1, sText_Colocou);
        if (gSpecialVar_0x8007 == 2)
            StringExpandPlaceholders(sItemPopupLine2, sText_ItemNoPC);
        else
            StringExpandPlaceholders(sItemPopupLine2, sText_ItemBolso);
        if (GetStringWidth(FONT_NORMAL, sItemPopupLine2, 0) > ITEM_POPUP_TEXT_MAX_W)
            StringExpandPlaceholders(sItemPopupLine2, sText_Item);
    }

    taskId = FindTaskIdByFunc(Task_ItemPopup);
    if (taskId != TASK_NONE)
    {
        /* Dois itens em seguida: o popup troca o texto e reinicia o
           timer (o 1o item ja foi anunciado na caixa de dialogo). */
        sItemPopupRedraw = TRUE;
        return;
    }
    taskId = CreateTask(Task_ItemPopup, 5);
    gTasks[taskId].tState = 0;
    gTasks[taskId].tTimer = 0;
    gTasks[taskId].tWindowId = WINDOW_NONE;
    sItemPopupRedraw = FALSE;
}

static void ItemPopup_Draw(u8 windowId)
{
    FillWindowPixelBuffer(windowId, PIXEL_FILL(1));
    DrawStdWindowFrame(windowId, FALSE);
    /* y=2/16 como no toast das conquistas: o glifo FONT_NORMAL tem
       15 linhas e a janela 32 px; em y=16 cabe inteiro (16+15=31). */
    AddTextPrinterParameterized(windowId, FONT_NORMAL, sItemPopupLine1, 8, 2, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(windowId, FONT_NORMAL, sItemPopupLine2, 8, 16, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(windowId);
    CopyWindowToVram(windowId, COPYWIN_FULL);
}

static void Task_ItemPopup(u8 taskId)
{
    switch (gTasks[taskId].tState)
    {
    case 0: /* esperando a tela ficar livre p/ mostrar */
        /* Popup do nome do mapa ocupa o mesmo canto (1,1) e desliza
           com BG0VOFS; a ligacao (Match Call) usa os mesmos tiles do
           icone. Espera os dois, com teto: passado o teto, desiste
           em silencio (o item ja foi anunciado no dialogo). Tambem
           espera o overworld de verdade (script de entrada de mapa
           pode rodar antes de CB2_Overworld assumir). */
        if (gMain.callback2 != CB2_Overworld
         || GetMapNamePopUpWindowId() != WINDOW_NONE
         || IsMatchCallTaskActive())
        {
            if (++gTasks[taskId].tTimer > ITEM_POPUP_WAIT_MAX)
                DestroyTask(taskId);
            return;
        }
        gTasks[taskId].tWindowId = AddWindow(&sItemPopupWindowTemplate);
        if (gTasks[taskId].tWindowId == WINDOW_NONE)
        {
            DestroyTask(taskId);
            return;
        }
        ItemPopup_Draw(gTasks[taskId].tWindowId);
        sItemPopupRedraw = FALSE;
        gTasks[taskId].tState = 1;
        gTasks[taskId].tTimer = 0;
        break;
    case 1: /* na tela */
        if (sItemPopupRedraw)
        {
            ItemPopup_Draw(gTasks[taskId].tWindowId);
            sItemPopupRedraw = FALSE;
            gTasks[taskId].tTimer = 0;
        }
        /* Saiu do overworld (batalha, bolsa, party, tela de nome...):
           o BG0 ja e de outra tela -- so remove a janela, sem tocar
           no tilemap/VRAM alheios (mesma regra do toast, D-19-013). */
        if (gMain.callback2 != CB2_Overworld || gMain.inBattle)
        {
            gTasks[taskId].tState = 3;
            break;
        }
        if (gPaletteFade.active            /* warp/transicao comecando */
         || IsMatchCallTaskActive()        /* ligacao usa os tiles */
         || GetStartMenuWindowId() != WINDOW_NONE
         || JOY_NEW(START_BUTTON)          /* limpa antes de o menu desenhar */
         || (JOY_NEW(A_BUTTON) && !IsTextPrinterActive(0))
         || ++gTasks[taskId].tTimer >= ITEM_POPUP_FRAMES)
        {
            gTasks[taskId].tState = 2;
        }
        break;
    case 2: /* limpar e sair (ainda no overworld) */
    {
        u8 windowId = gTasks[taskId].tWindowId;

        if (windowId != WINDOW_NONE)
        {
            ClearStdWindowAndFrameToTransparent(windowId, FALSE);
            CopyWindowToVram(windowId, COPYWIN_GFX);
            RemoveWindow(windowId);
        }
        DestroyTask(taskId);
        break;
    }
    case 3: /* sair sem tocar na VRAM (outra tela assumiu) */
    default:
    {
        u8 windowId = gTasks[taskId].tWindowId;

        if (windowId != WINDOW_NONE)
            RemoveWindow(windowId);
        DestroyTask(taskId);
        break;
    }
    }
}

#undef tState
#undef tTimer
#undef tWindowId
