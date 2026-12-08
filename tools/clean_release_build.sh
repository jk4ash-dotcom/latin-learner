#!/usr/bin/env bash
# Builds the release APK of one commit from a fresh clone, so no incremental Kotlin output or worktree state leaks in.
# Usage: tools/clean_release_build.sh COMMIT OUT_APK
# Env: LATIN_KEYSTORE and LATIN_KEYSTORE_PASSWORD_FILE (required), LATIN_KEY_ALIAS (default latin-learner), JAVA_HOME, ANDROID_HOME.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
COMMIT="$(git -C "$ROOT" rev-parse --verify "${1:?commit}^{commit}")"
OUT_APK="${2:?output apk path}"
export ANDROID_HOME="${ANDROID_HOME:-/workspace/android-sdk}"

for var in LATIN_KEYSTORE LATIN_KEYSTORE_PASSWORD_FILE; do
    [ -f "${!var:-}" ] || { echo "$var must name an existing file" >&2; exit 2; }
done
[ ! -e "$OUT_APK" ] || { echo "refusing to overwrite existing $OUT_APK" >&2; exit 2; }
[ -d "$(dirname "$OUT_APK")" ] || { echo "output directory $(dirname "$OUT_APK") does not exist" >&2; exit 2; }

CLONE="$(mktemp -d "${TMPDIR:-/tmp}/clean_release_build.XXXXXX")"
trap 'rm -rf "${CLONE:?}"' EXIT

git clone -q --no-hardlinks "$ROOT" "$CLONE/src"
git -C "$CLONE/src" checkout -q "$COMMIT"
(cd "$CLONE/src" && ./gradlew --offline --no-daemon clean assembleRelease --console=plain >"$CLONE/build.log" 2>&1) || {
    tail -30 "$CLONE/build.log" >&2
    exit 1
}
cp -n "$CLONE/src/app/build/outputs/apk/release/app-release.apk" "$OUT_APK"
APKSIGNER="$(ls -d "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -1)"
"$APKSIGNER" verify --print-certs "$OUT_APK" | grep -E "^Signer #1 certificate SHA-256"
echo "commit $COMMIT"
echo "md5    $(md5sum "$OUT_APK" | cut -d' ' -f1)"
echo "sha256 $(sha256sum "$OUT_APK" | cut -d' ' -f1)"
