#!/usr/bin/env bash
# Aggiorna le app desktop (Linux e Windows) con l'ultima index.html.
# Uso: bash app-desktop/build.sh   (da qualsiasi cartella)
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
for os in linux windows; do
  R="$QUI/$os/resources"
  rm -f "$R/default_app.asar"; mkdir -p "$R/app"
  cp "$QUI/app/package.json" "$QUI/app/main.js" "$QUI/app/icona.png" "$R/app/"
  cp "$QUI/../index.html" "$R/app/index.html"
  mkdir -p "$R/app/suoni"; cp "$QUI"/../suoni/*.ogg "$QUI"/../suoni/*.mp3 "$QUI"/../suoni/*.m4a "$QUI/../suoni/License.txt" "$R/app/suoni/" # effetti sonori e ambienti
done
[ -f "$QUI/linux/electron" ] && mv "$QUI/linux/electron" "$QUI/linux/Vaelgrid"
[ -f "$QUI/windows/electron.exe" ] && mv "$QUI/windows/electron.exe" "$QUI/windows/Vaelgrid.exe"
# pacchetto da copiare sul PC Windows
rm -f "$QUI/Vaelgrid-windows.zip"
(cd "$QUI/windows" && zip -q -r "$QUI/Vaelgrid-windows.zip" .)
echo "Linux: $QUI/linux/Vaelgrid"
echo "Windows: $QUI/Vaelgrid-windows.zip ($(du -h "$QUI/Vaelgrid-windows.zip" | cut -f1))"
