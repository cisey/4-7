#!/usr/bin/env bash
set -euo pipefail
# Official Google command-line tools pinned to published SHA-256.
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-${RUNNER_TEMP:-/tmp}/four-seven-sdk}}"
mkdir -p "$sdk/cmdline-tools"
if [[ ! -x "$sdk/cmdline-tools/latest/bin/sdkmanager" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  curl -fsSL --retry 2 'https://dl.google.com/android/repository/commandlinetools-linux-15859902_latest.zip' -o "$tmp/tools.zip"
  echo "4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583  $tmp/tools.zip" | sha256sum -c -
  unzip -q "$tmp/tools.zip" -d "$tmp"
  mv "$tmp/cmdline-tools" "$sdk/cmdline-tools/latest"
fi
export ANDROID_HOME="$sdk" ANDROID_SDK_ROOT="$sdk"
manager="$sdk/cmdline-tools/latest/bin/sdkmanager"
# yes exits SIGPIPE when sdkmanager has read all required answers.
(set +o pipefail; yes | "$manager" --sdk_root="$sdk" --licenses >/dev/null)
"$manager" --sdk_root="$sdk" 'platforms;android-35' 'build-tools;35.0.0'
if [[ -n "${GITHUB_ENV:-}" ]]; then
  printf 'ANDROID_HOME=%s\nANDROID_SDK_ROOT=%s\n' "$sdk" "$sdk" >> "$GITHUB_ENV"
  printf '%s\n%s\n%s\n' "$sdk/cmdline-tools/latest/bin" "$sdk/platform-tools" "$sdk/emulator" >> "$GITHUB_PATH"
fi
