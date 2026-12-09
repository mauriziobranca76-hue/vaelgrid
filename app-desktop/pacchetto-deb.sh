#!/usr/bin/env bash
# Crea il pacchetto .deb di Vaelgrid per Linux (Ubuntu/Debian a 64 bit).
# Uso: bash app-desktop/pacchetto-deb.sh   (da qualsiasi cartella)
# Risultato: pacchetti/vaelgrid_<versione>_amd64.deb
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
bash "$QUI/build.sh" >/dev/null
VER="$(sed -n 's/.*"version":"\([^"]*\)".*/\1/p' "$QUI/app/package.json")"
DIST="$QUI/../pacchetti"; mkdir -p "$DIST"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/opt/vaelgrid" "$T/usr/bin" "$T/usr/share/applications" "$T/usr/share/icons/hicolor/512x512/apps" "$T/DEBIAN"
cp -a "$QUI/linux/." "$T/opt/vaelgrid/"
ln -s /opt/vaelgrid/Vaelgrid "$T/usr/bin/vaelgrid"
cp "$QUI/app/icona.png" "$T/usr/share/icons/hicolor/512x512/apps/vaelgrid.png"
cat > "$T/usr/share/applications/vaelgrid.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Vaelgrid
Comment=Tavolo di mappe per giochi di ruolo
Exec=/opt/vaelgrid/Vaelgrid %U
Icon=vaelgrid
Terminal=false
Categories=Game;
StartupWMClass=Vaelgrid
EOF
cat > "$T/DEBIAN/control" <<EOF
Package: vaelgrid
Version: $VER
Section: games
Priority: optional
Architecture: amd64
Depends: libgtk-3-0, libnss3, libasound2 | libasound2t64, libxss1, libgbm1
Installed-Size: $(du -sk "$T" | cut -f1)
Maintainer: Vaelgrid <vaelgrid@localhost>
Description: Tavolo di mappe per giochi di ruolo
 Genera mappe per dungeon, città e terre selvagge, con nebbia di guerra
 e pedine. Il PC fa da Master e i tablet si collegano in rete locale.
EOF
cat > "$T/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
# il sandbox di Chromium richiede questi permessi
chown root:root /opt/vaelgrid/chrome-sandbox 2>/dev/null || true
chmod 4755 /opt/vaelgrid/chrome-sandbox 2>/dev/null || true
command -v update-desktop-database >/dev/null && update-desktop-database -q /usr/share/applications || true
exit 0
EOF
chmod 755 "$T/DEBIAN/postinst"
OUT="$DIST/vaelgrid_${VER}_amd64.deb"
fakeroot dpkg-deb --build -Zxz "$T" "$OUT" >/dev/null
echo "DEB pronto: $OUT ($(du -h "$OUT" | cut -f1))"
