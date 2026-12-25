#!/usr/bin/env bash
# Instalador da skill Remix para Mac (e Linux). Rode uma vez:  bash setup.sh
# No Windows use o setup.ps1.  Opções: --leve (sem o separador de voz)  --refazer (reinstala do zero)
AQUI="$(cd "$(dirname "$0")" && pwd)"
if [[ "$(uname)" == "Darwin" ]]; then
  xattr -dr com.apple.quarantine "$AQUI" 2>/dev/null || true
  if ! xcode-select -p >/dev/null 2>&1; then
    echo "✘ Faltam as Ferramentas de linha de comando da Apple (trazem o Python)."
    echo "  Vai abrir uma janela: clique em Instalar, espere terminar e rode este setup de novo."
    xcode-select --install 2>/dev/null || true
    exit 1
  fi
  exec /usr/bin/python3 "$AQUI/instalar.py" "$@"
fi
PY=""; RESERVA=""
for c in python3.12 python3.13 python3.11 python3.10 python3.14 python3 python; do
  p=$(command -v "$c") || continue
  "$p" -c 'import sys; sys.exit(not (3, 9) <= sys.version_info[:2] <= (3, 14))' 2>/dev/null || continue
  if "$p" -c 'import venv, ensurepip' 2>/dev/null; then PY="$p"; break; fi
  [[ -z "$RESERVA" ]] && RESERVA="$p"
done
PY="${PY:-$RESERVA}"
if [[ -z "$PY" ]]; then echo "✘ Instale o Python de 3.10 a 3.14 (no Ubuntu e no Debian: sudo apt install python3 python3-venv) e rode de novo."; exit 1; fi
exec "$PY" "$AQUI/instalar.py" "$@"
