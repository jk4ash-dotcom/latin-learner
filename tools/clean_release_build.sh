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
TMP_OUT=""
trap 'rm -rf "${CLONE:?}"; [ -z "$TMP_OUT" ] || rm -f "$TMP_OUT"' EXIT

git clone -q --no-hardlinks "$ROOT" "$CLONE/src"
git -C "$CLONE/src" checkout -q "$COMMIT"
python3 "$ROOT/tools/check_no_key_material.py" "$CLONE/src" || { echo "tracked key material check failed for $COMMIT" >&2; exit 3; }
(cd "$CLONE/src" && ./gradlew --offline --no-daemon --no-configuration-cache clean assembleRelease --console=plain >"$CLONE/build.log" 2>&1) || {
    tail -30 "$CLONE/build.log" >&2
    exit 1
}
OUT_DIR="$(dirname "$OUT_APK")"
TMP_OUT="$(mktemp "$OUT_DIR/.clean_release_build.XXXXXX")"
cp "$CLONE/src/app/build/outputs/apk/release/app-release.apk" "${TMP_OUT:?}"
APKSIGNER="$(ls -d "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -1)"
CERT="$("$APKSIGNER" verify --print-certs "${TMP_OUT:?}" | grep -E "^Signer #1 certificate SHA-256")"
MD5="$(md5sum "${TMP_OUT:?}" | cut -d' ' -f1)"
SHA256="$(sha256sum "${TMP_OUT:?}" | cut -d' ' -f1)"
if ! ln -T "${TMP_OUT:?}" "$OUT_APK" 2>/dev/null; then
    rm -f "${TMP_OUT:?}"
    echo "refusing to overwrite existing $OUT_APK" >&2
    exit 2
fi
rm -f "${TMP_OUT:?}"
echo "$CERT"
echo "commit $COMMIT"
echo "md5    $MD5"
echo "sha256 $SHA256"
