#!/usr/bin/env python3
"""Adicao QoL (garimpo, item 3): EXP ao capturar Pokemon selvagem.

Reusa o Cmd_getexp existente (o mesmo do desmaio), inserindo
`setbyte sGIVEEXP_STATE, 0` + `getexp BS_TARGET` em
BattleScript_SuccessBallThrow, logo apos a mensagem "Peguei!" e
ANTES de dex/apelido/givecaughtmon. Consequencias herdadas de
graca, sem formula nova:

- Mesma formula da 1.9 (vanilla x 0,75), mesmos multiplicadores
  (Lucky Egg, trocado; treinador nao se aplica: bola em treinador
  e bloqueada antes) e mesma divisao: quem lutou (gSentPokesTo-
  Opponent) ganha inteiro, banco com EXP Share/XP-AL ganha metade.
- Level cap por insignia respeitado (branch de cap + clamp +
  aviso ao bater no cap, tudo dentro do Cmd_getexp).
- XP-AL (FLAG_EXP_ALL ou opcao EXP Share) vale igual ao desmaio,
  inclusive a mensagem-resumo do banco quando FLAG_EXP_ALL.
- EVs tambem sao dados (MonGainEVs), como no desmaio e como nos
  jogos oficiais com EXP de captura.
- Level up e aprender golpe acontecem na hora (BattleScript_
  LevelUp), antes do apelido do capturado.
- O capturado NAO ganha o proprio EXP: ele ainda nao entrou na
  party quando o getexp roda (givecaughtmon vem depois).
- Captura falhada (BattleScript_ShakeBallThrow) e fuga nao passam
  por este script: sem EXP duplicado nem EXP sem captura.
- Safari Zone: o script de sucesso e compartilhado, mas o
  Cmd_getexp barra BATTLE_TYPE_SAFARI no estado 0 (sem EXP, como
  hoje). Tutorial do Wally tem script proprio
  (BattleScript_WallyBallThrow) e nao e tocado.

Segundo bloco: a musica. O Cmd_getexp tocava MUS_VICTORY_WILD na
primeira distribuicao em batalha selvagem, o que atropelaria o
MUS_CAUGHT da mensagem "Peguei!". A troca so toca a vitoria se o
alvo desmaiou (HP 0); na captura (HP > 0) o jingle de captura
fica. O BattleStopLowHpSound continua acontecendo nos dois casos.

Padrao da cadeia: ancora exata e unica, 2a execucao = SKIPPED,
estado desconhecido = ERRO sem escrever nada.
"""
import argparse
import pathlib
import sys

# --- Bloco 1: getexp no sucesso da captura -------------------------
BALL_OLD = """BattleScript_PrintCaughtMonInfo::
\tprintstring STRINGID_GOTCHAPKMNCAUGHTPLAYER
\ttrysetcaughtmondexflags BattleScript_TryNicknameCaughtMon"""

BALL_NEW = """BattleScript_PrintCaughtMonInfo::
\tprintstring STRINGID_GOTCHAPKMNCAUGHTPLAYER
\t@ EDU_EXP_CAPTURA_GARIMPO: EXP de captura reusando o Cmd_getexp
\t@ do desmaio (cap de insignia, XP-AL, formula x0,75 e EVs valem
\t@ iguais). Antes de givecaughtmon para o capturado nao ganhar o
\t@ proprio EXP; falha/fuga nao chegam aqui; Safari e barrado
\t@ dentro do Cmd_getexp e o tutorial do Wally tem script proprio.
\tsetbyte sGIVEEXP_STATE, 0
\tgetexp BS_TARGET
\ttrysetcaughtmondexflags BattleScript_TryNicknameCaughtMon"""

# --- Bloco 2: nao atropelar o MUS_CAUGHT ---------------------------
MUSIC_OLD = """                // music change in wild battle after fainting a poke
                if (!(gBattleTypeFlags & BATTLE_TYPE_TRAINER) && gBattleMons[0].hp != 0 && !gBattleStruct->wildVictorySong)
                {
                    BattleStopLowHpSound();
                    PlayBGM(MUS_VICTORY_WILD);
                    gBattleStruct->wildVictorySong++;
                }"""

MUSIC_NEW = """                // music change in wild battle after fainting a poke
                if (!(gBattleTypeFlags & BATTLE_TYPE_TRAINER) && gBattleMons[0].hp != 0 && !gBattleStruct->wildVictorySong)
                {
                    BattleStopLowHpSound();
                    // EDU_EXP_CAPTURA_GARIMPO: na captura o alvo nao
                    // desmaiou (HP > 0) e o MUS_CAUGHT da mensagem
                    // "Peguei!" ja esta tocando; so o desmaio troca
                    // para a musica de vitoria selvagem.
                    if (gBattleMons[gBattlerFainted].hp == 0)
                        PlayBGM(MUS_VICTORY_WILD);
                    gBattleStruct->wildVictorySong++;
                }"""

EDITS = [
    ("data/battle_scripts_2.s", BALL_OLD, BALL_NEW),
    ("src/battle_script_commands.c", MUSIC_OLD, MUSIC_NEW),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending_files = set()
    done = 0
    for rel, old, new in EDITS:
        if rel not in texts:
            path = repo / rel
            if not path.is_file():
                print(f"ERRO: arquivo nao encontrado: {rel}", file=sys.stderr)
                return 1
            texts[rel] = path.read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            if text.count(new) != 1:
                print(f"ERRO: bloco aplicado duplicado em {rel}", file=sys.stderr)
                return 1
            done += 1
        elif old in text:
            if text.count(old) != 1:
                print(f"ERRO: ancora nao unica em {rel}", file=sys.stderr)
                return 1
            texts[rel] = text.replace(old, new)
            pending_files.add(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel} "
                  "(estado desconhecido, nada escrito)", file=sys.stderr)
            return 1

    if not pending_files:
        print(f"SKIP: EXP de captura ja aplicado ({done} blocos)")
        return 0
    if args.check:
        print(f"PENDENTE: {len(EDITS) - done} bloco(s) de EXP de captura")
        return 0
    if not args.dry_run:
        for rel in sorted(pending_files):
            (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS) - done} bloco(s) aplicados, {done} ja estavam "
          "(EXP ao capturar via Cmd_getexp)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
