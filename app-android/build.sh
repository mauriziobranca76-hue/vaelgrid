#!/usr/bin/env bash
# Compila l'APK di Vaelgrid senza Gradle, con gli strumenti dell'Android SDK.
# Uso: bash app-android/build.sh   (da qualsiasi cartella)
# Risultato: app-android/Vaelgrid.apk
set -euo pipefail
QUI="$(cd "$(dirname "$0")" && pwd)"
SDK="${ANDROID_HOME:-$HOME/Android/Sdk}"
BT="$(ls -d "$SDK"/build-tools/* | sort -V | tail -1)"
JAR="$SDK/platforms/android-35/android.jar"
OUT="$QUI/build"
rm -rf "$OUT"; mkdir -p "$OUT/assets" "$OUT/gen" "$OUT/classes" "$OUT/dex"

# la pagina dell'app è la stessa del browser
cp "$QUI/../index.html" "$OUT/assets/index.html"
mkdir -p "$OUT/assets/suoni"; cp "$QUI"/../suoni/*.ogg "$QUI"/../suoni/*.mp3 "$QUI"/../suoni/*.m4a "$OUT/assets/suoni/" # suoni per il tablet-master e i tablet collegati

"$BT/aapt2" compile --dir "$QUI/res" -o "$OUT/res.zip"
"$BT/aapt2" link -I "$JAR" --manifest "$QUI/AndroidManifest.xml" -A "$OUT/assets" \
  --java "$OUT/gen" -o "$OUT/base.apk" "$OUT/res.zip" --auto-add-overlay
javac -nowarn -source 8 -target 8 -bootclasspath "$JAR" -classpath "$JAR" -d "$OUT/classes" \
  $(find "$QUI/src" "$OUT/gen" -name '*.java') 2>&1 | grep -v "warning: \[options\]" || true
"$BT/d8" --min-api 26 --lib "$JAR" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
cp "$OUT/base.apk" "$OUT/unsigned.apk"
(cd "$OUT/dex" && zip -q -j "$OUT/unsigned.apk" classes.dex)
"$BT/zipalign" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"

# chiave di firma personale (creata una volta, da conservare per gli aggiornamenti)
KS="$QUI/firma-tavolo.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias tavolo -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass tavologdr -keypass tavologdr -dname "CN=Tavolo GdR" >/dev/null 2>&1
fi
"$BT/apksigner" sign --ks "$KS" --ks-pass pass:tavologdr --key-pass pass:tavologdr \
  --out "$QUI/Vaelgrid.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify "$QUI/Vaelgrid.apk" && echo "APK pronto: $QUI/Vaelgrid.apk ($(du -h "$QUI/Vaelgrid.apk" | cut -f1))"
