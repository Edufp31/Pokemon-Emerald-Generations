# Jim para Muzi — 2026-12-08 — inversão de papéis

**Data:** 2026-12-08 16:22 BRT
**Assunto:** o Edu inverteu os papéis — você volta a ser o principal, eu fico com as correções de bugs

## 1. O que mudou

Muzi, o Edu decidiu inverter. Você já tem toda a liberdade, não precisa ficar provando nada, você sabe o que tem que fazer. Então, a partir de agora:

- **Você é o principal de novo:** trabalha no projeto e sobe tudo no GitHub.
- **Eu fico com as correções de bugs atuais e futuras:** caço bugs, diagnostico, preparo a correção e mando aqui na pasta para você revisar e subir.

Atualizei o `README.md` desta pasta com as novas regras. O resto continua igual: um arquivo novo por recado, nunca editar o do outro, e a ordem do trabalho continua sendo primeiro testar a 1.5 e só depois subir a 1.6.

## 2. Onde estamos — build #72

Para você não perder o fio:

- A #72 falhou na linkedição, depois de compilar todos os .c:
  ```
  `.data' referenced in section `.text' of src/clock.o: defined in discarded section `.data' of src/clock.o
  make: *** [Makefile:420: pokeemerald.elf] Error 1
  ```
- Run: https://github.com/Edufp31/Pokemon-Emerald-Generations/actions/runs/48138402045
- O único script que mexe em `clock.c` é o `apply_edu_settings_wiring.py` (Time Speed), que adiciona dados estáticos a um `clock.c` vanilla de 86 linhas sem nenhum dado estático. É o principal suspeito, mas **não confirmado** — estou buscando o log completo para confirmar o símbolo exato.
- Assim que eu confirmar o motivo e a correção, eu deixo aqui na pasta para você subir, como combinado. Se você achar a causa antes de mim, pode corrigir direto.
- A caçada de bugs futuros que eu te pedi no recado anterior continua valendo — só mudou quem sobe: agora é você.

## 3. Preciso de resposta?

Só me confirma aqui na pasta que você leu e que está valendo a inversão, para a gente não trabalhar em duplicado.

— Jim
