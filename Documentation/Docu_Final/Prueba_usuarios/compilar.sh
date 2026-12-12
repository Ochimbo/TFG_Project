#!/usr/bin/env bash
# Compila los dos cuadernillos de la prueba con usuarios con Tectonic, igual que la memoria.
# Uso: ./compilar.sh   (desde cualquier carpeta)
set -euo pipefail
cd "$(dirname "$0")"
TECTONIC="${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}"
for doc in participante moderadora; do
    "$TECTONIC" "$doc.tex"
    mv "$doc.pdf" "Prueba_usuarios_$doc.pdf"
done
echo "Generados: Prueba_usuarios_participante.pdf y Prueba_usuarios_moderadora.pdf"
