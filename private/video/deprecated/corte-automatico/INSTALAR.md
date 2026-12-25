# Preparar a corte-automatico (instruções para o Claude)

Ela se prepara na primeira vez que for usada: instala os programas dela numa pasta própria (uns 500 MB) e baixa o modelo que entende a fala (~1,6 GB; se a `clonar-estilo` já estiver preparada, usa o mesmo). Depois funciona sem internet, e nenhuma gravação sai do computador. A pessoa pode não saber nada de terminal: rode você, explique em uma linha e só peça algo quando aparecer uma janela do sistema. Avise se a internet for de celular.

## Rodar (5 a 15 minutos; em segundo plano)
- **Mac:** `bash ~/.claude/skills/corte-automatico/setup.sh`
  Se faltarem as "Ferramentas de linha de comando", abre uma janela da Apple: peça para clicar em **Instalar**, esperar terminar e avisar. Depois rode de novo.
- **Windows:** `powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\corte-automatico\setup.ps1"`
  (no Git Bash: `powershell.exe -ExecutionPolicy Bypass -File "$USERPROFILE/.claude/skills/corte-automatico/setup.ps1"`)
  Sem Python, ele instala o 3.12 pelo `winget`; pode pedir permissão. Se mandar fechar e abrir o Claude, peça isso à pessoa e rode de novo.
- **Linux:** `bash ~/.claude/skills/corte-automatico/setup.sh` (Python de 3.10 a 3.14; no Ubuntu e no Debian, antes, `sudo apt install python3-venv`).

Termina com "✔ Corte Automático instalado". Se falhar, leia `.instalacao_erro.txt` na pasta da skill, resolva (internet, espaço em disco, versão do Python) e rode de novo. `--refazer` (no Windows, `-Refazer`) começa do zero.

## O Python da skill
- Mac e Linux: `~/.claude/skills/corte-automatico/.venv/bin/python`
- Windows: `%USERPROFILE%\.claude\skills\corte-automatico\.venv\Scripts\python.exe`

Teste rápido: esse Python com `scripts/corte.py checar`.

Placa NVIDIA: é usada sozinha quando o CUDA 12 está instalado; senão, o processador faz o trabalho, com o mesmo resultado.
