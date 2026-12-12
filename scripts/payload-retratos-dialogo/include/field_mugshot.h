#ifndef GUARD_FIELD_MUGSHOT_H
#define GUARD_FIELD_MUGSHOT_H

struct ScriptContext;

struct FieldMugshotData
{
    const u32 *gfx; // .4bpp.lz (64x64 4bpp)
    const u32 *pal; // .gbapal.lz (16 cores)
};

// Mapeia o gráfico de overworld do NPC que fala -> retrato.
// MUGSHOT_NONE = sem retrato (a fala aparece só com texto).
u8 GetFieldMugshotIdByObjectGraphicsId(u16 graphicsId);

// Cria o retrato (nasce invisível; revelar com ShowFieldMugshot()).
// Modo MANUAL: o AUTO não o substitui enquanto estiver na tela.
// Retorna FALSE se o id for inválido, se o modo for NONE, ou se não
// houver slot de sprite/paleta livre (nunca trava o jogo).
bool8 CreateFieldMugshot(u8 mugshotId, u8 emote);
// Rival: jogador homem -> MAY; jogadora -> BRENDAN (espelho da Soul
// Gold, que faz MALE -> KRIS / FEMALE -> GOLD).
bool8 CreateFieldMugshotRival(void);
void ShowFieldMugshot(void);
// Destroi o retrato e devolve o modo para AUTO. Seguro chamar sem
// retrato na tela (não faz nada).
void RemoveFieldMugshot(void);

// AUTO: tenta criar o retrato do NPC armado por FieldMugshot_ArmSpeaker().
// Chamado por ScrCmd_message; não faz nada sem falante armado, com o
// AUTO suprimido, ou quando o gráfico não está na tabela.
void TryCreateFieldMugshotFromObjectEventSource(void);
// Arma o falante do AUTO (chamado por ScrCmd_faceplayer, que só roda
// quando há um NPC selecionado ativo). Desarma em release/releaseall.
void FieldMugshot_ArmSpeaker(u8 objectEventId);
void FieldMugshot_DisarmSpeaker(void);

// Supressão do AUTO (cutscenes que controlam o retrato à mão).
void BeginSuppressingAutoFieldMugshots(void);
void EndSuppressingAutoFieldMugshots(void);

void SetFieldMugshotMode(u8 mode);
u8 GetFieldMugshotMode(void);

// Wrappers `callfunc` para os scripts (macros em asm/macros/event.inc).
// Todos retornam FALSE (o script continua no próximo comando).
bool8 ScrFunc_CreateFieldMugshot(struct ScriptContext *ctx);
bool8 ScrFunc_CreateFieldMugshotRival(struct ScriptContext *ctx);
bool8 ScrFunc_RemoveFieldMugshot(struct ScriptContext *ctx);
bool8 ScrFunc_BeginSuppressingAutoFieldMugshots(struct ScriptContext *ctx);
bool8 ScrFunc_EndSuppressingAutoFieldMugshots(struct ScriptContext *ctx);
bool8 ScrFunc_SetFieldMugshotMode(struct ScriptContext *ctx);

#endif // GUARD_FIELD_MUGSHOT_H
