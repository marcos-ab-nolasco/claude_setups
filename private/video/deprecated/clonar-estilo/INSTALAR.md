# Preparar a clonar-estilo (instruções para o Claude)

Esta é a única skill do pack que baixa modelos grandes (leitura de legenda, transcrição e separação de som: ~6 GB).
Por isso ela se prepara na primeira vez que for usada, e não junto com as outras. O usuário pode não saber nada de
terminal: rode você, explique em uma linha o que está acontecendo e só peça para ele agir quando for uma janela do sistema.

## Rodar (5 a 15 min na primeira vez; rode em segundo plano)
- **Mac:** `bash ~/.claude/skills/clonar-estilo/setup.sh`
  - Se disser que faltam as "Ferramentas de linha de comando", vai abrir uma janela da Apple. Peça ao usuário para
    clicar em **Instalar**, esperar terminar e avisar. Depois rode o setup de novo.
- **Windows:** `powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\clonar-estilo\setup.ps1"`
  (no Git Bash: `powershell.exe -ExecutionPolicy Bypass -File "$USERPROFILE/.claude/skills/clonar-estilo/setup.ps1"`)
  - Se não houver Python, o instalador instala o Python 3.12 pelo `winget` (pode aparecer uma janela pedindo permissão:
    peça ao usuário para aceitar). Se pedir para fechar e abrir o Claude, peça isso a ele e rode de novo.
- **Linux:** `bash ~/.claude/skills/clonar-estilo/setup.sh` (precisa do Python de 3.10 a 3.14; no Ubuntu e no Debian, também
  de `sudo apt install python3-venv`).

Opções: `--leve` (sem o separador de voz e música, instala mais rápido) e `--refazer` (começa do zero).

Termina com "✔ Clonar Estilo instalado". Se falhar, leia `.instalacao_erro.txt` na pasta da skill, resolva (internet,
espaço em disco, versão do Python) e rode de novo: ele continua de onde parou.

## Caminho do Python da skill (para os comandos do SKILL.md)
- Mac/Linux: `~/.claude/skills/clonar-estilo/.venv/bin/python`
- Windows: `%USERPROFILE%\.claude\skills\clonar-estilo\.venv\Scripts\python.exe`
  (no Git Bash: `"$USERPROFILE/.claude/skills/clonar-estilo/.venv/Scripts/python.exe"`)
