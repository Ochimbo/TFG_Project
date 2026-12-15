#!/usr/bin/env bash
# Compila el informe de seguimiento a PDF con Tectonic.
# Usa la bibliografía, las imágenes y los apartados comunes de la memoria (../Memoria/Latex_Memoria), así que el texto
# compartido con la memoria se edita solo en ../Memoria/Latex_Memoria/apartados_comunes/.
# Uso: ./compilar.sh   (desde cualquier carpeta)
set -euo pipefail

cd "$(dirname "$0")"
NOMBRE="Informe_Seguimiento_TFG_Kiara_Rodriguez_Uribe"
TECTONIC="${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}"

"$TECTONIC" main.tex
mv main.pdf "$NOMBRE.pdf"
echo "Generado: $NOMBRE.pdf"
