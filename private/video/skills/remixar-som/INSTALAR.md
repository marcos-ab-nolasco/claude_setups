# Preparar a skill remixar-som (instruções para o Claude)

Ela se prepara na primeira vez que for usada. O usuário pode não saber nada de terminal: rode você, explique em uma
linha o que está acontecendo e só peça para ele agir quando for uma janela do sistema.

## Rodar (3 a 10 min na primeira vez; baixa ~1 GB; rode em segundo plano)
- **Mac:** `bash "<pasta desta skill>/setup.sh"`
  - Se disser que faltam as "Ferramentas de linha de comando", vai abrir uma janela da Apple. Peça ao usuário para
    clicar em **Instalar**, esperar terminar e avisar. Depois rode o setup de novo.
- **Windows:** `powershell -ExecutionPolicy Bypass -File "<pasta desta skill>\setup.ps1"`
  (no Git Bash: `powershell.exe -ExecutionPolicy Bypass -File "<pasta desta skill>/setup.ps1"`)
  - Se não houver Python, o instalador instala o Python 3.12 pelo `winget` (pode aparecer uma janela pedindo permissão:
    peça ao usuário para aceitar). Se pedir para fechar e abrir o Claude, peça isso a ele e rode de novo.
- **Linux:** `bash "<pasta desta skill>/setup.sh"` (Python de 3.10 a 3.14; no Ubuntu e no Debian, também
  `sudo apt install python3-venv`).

Opções: `--leve` (sem o separador de voz, instala mais rápido e baixa ~150 MB) e `--refazer` (começa do zero).

Termina com "✔ Remix instalado". Se falhar, leia `.instalacao_erro.txt` na pasta da skill, resolva (internet, espaço em
disco, versão do Python) e rode de novo.

## Caminho do Python da skill (para os comandos do SKILL.md)
- Mac/Linux: `<pasta desta skill>/.venv/bin/python`
- Windows: `<pasta desta skill>\.venv\Scripts\python.exe`
  (no Git Bash: `"<pasta desta skill>/.venv/Scripts/python.exe"`)
