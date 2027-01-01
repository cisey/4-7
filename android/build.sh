#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
: "${sdk:?Android SDK gerekli}"
tools="$sdk/build-tools/35.0.0"
jar="$sdk/platforms/android-35/android.jar"
out="$(pwd)/android/build"
rm -rf "$out"
mkdir -p "$out"/{assets/icons,compiled,classes,dex,generated,res/drawable-nodpi}
cp index.html app.mjs model.mjs style.css manifest.webmanifest "$out/assets/"
cp icons/*.png "$out/assets/icons/"
cp -r android/res/values android/res/xml android/res/layout android/res/drawable "$out/res/"
cp icons/icon-192.png "$out/res/drawable-nodpi/ic_launcher.png"
cp android/res/drawable-nodpi/widget_preview_image.png "$out/res/drawable-nodpi/"
python3 android/generate_widget_palettes.py "$out/res/drawable" "$out/generated/dev/cisey/fourseven/pilot/WidgetPaletteData.java"
"$tools/aapt2" compile --dir "$out/res" -o "$out/compiled/resources.zip"
"$tools/aapt2" link -I "$jar" --manifest android/AndroidManifest.xml --java "$out/generated" -A "$out/assets" \
  -o "$out/unsigned.apk" "$out/compiled/resources.zip"
javac --release 8 -cp "$jar" -d "$out/classes" $(find android/src "$out/generated" -name '*.java')
"$tools/d8" --min-api 24 --lib "$jar" --output "$out/dex" $(find "$out/classes" -name '*.class')
(cd "$out/dex"; zip -q -j "$out/unsigned.apk" classes.dex)
"$tools/zipalign" -f -p 4 "$out/unsigned.apk" "$out/aligned.apk"
# Test-only key is created in runner scratch; never published or committed.
key="$out/pilot.keystore"
keytool -genkeypair -keystore "$key" -storepass android -keypass android -alias foursevenpilot \
  -dname "CN=4-7 Pilot Test" -keyalg RSA -keysize 2048 -validity 3650 >/dev/null
"$tools/apksigner" sign --ks "$key" --ks-pass pass:android --key-pass pass:android \
  --ks-key-alias foursevenpilot --out "$out/4-7-android-pilot.apk" "$out/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "$out/4-7-android-pilot.apk"
"$tools/aapt" dump badging "$out/4-7-android-pilot.apk"
"$tools/aapt" dump permissions "$out/4-7-android-pilot.apk"
"$tools/zipalign" -c -p 4 "$out/4-7-android-pilot.apk"
(cd "$out"; sha256sum 4-7-android-pilot.apk > SHA256SUMS)
wc -c "$out/4-7-android-pilot.apk"
# Verify exact shared source bytes, no runtime SDKs and zero declared permissions.
python3 android/verify_apk.py "$out/4-7-android-pilot.apk"
