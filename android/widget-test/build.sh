#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"; tools="$sdk/build-tools/35.0.0"; jar="$sdk/platforms/android-35/android.jar"
out="$(pwd)/android/build/widget-test";mkdir -p "$out"/{classes,dex}
"$tools/aapt2" link -I "$jar" --manifest android/widget-test/AndroidManifest.xml -o "$out/unsigned.apk"
javac --release 8 -cp "$jar" -d "$out/classes" $(find android/widget-test/src -name '*.java')
"$tools/d8" --min-api 24 --lib "$jar" --output "$out/dex" $(find "$out/classes" -name '*.class')
(cd "$out/dex";zip -q -j "$out/unsigned.apk" classes.dex)
"$tools/zipalign" -f -p 4 "$out/unsigned.apk" "$out/aligned.apk"
"$tools/apksigner" sign --ks android/build/pilot.keystore --ks-pass pass:android --key-pass pass:android --ks-key-alias foursevenpilot --out "$out/host.apk" "$out/aligned.apk"
