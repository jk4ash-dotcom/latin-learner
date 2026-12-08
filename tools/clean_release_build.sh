#!/usr/bin/env bash
# Builds the release APK of one commit from a fresh clone, so no incremental Kotlin output or worktree state leaks in.
# Usage: tools/clean_release_build.sh COMMIT OUT_APK   (env: JAVA_HOME, ANDROID_HOME)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
COMMIT="$(git -C "$ROOT" rev-parse --verify "${1:?commit}^{commit}")"
OUT_APK="${2:?output apk path}"
export ANDROID_HOME="${ANDROID_HOME:-/workspace/android-sdk}"

CLONE="$(mktemp -d "${TMPDIR:-/tmp}/clean_release_build.XXXXXX")"
trap 'rm -rf "${CLONE:?}"' EXIT

git clone -q --no-hardlinks "$ROOT" "$CLONE/src"
git -C "$CLONE/src" checkout -q "$COMMIT"
(cd "$CLONE/src" && ./gradlew --offline --no-daemon clean assembleRelease --console=plain >"$CLONE/build.log" 2>&1) || {
    tail -30 "$CLONE/build.log" >&2
    exit 1
}
cp "$CLONE/src/app/build/outputs/apk/release/app-release.apk" "$OUT_APK"
echo "commit $COMMIT"
echo "md5    $(md5sum "$OUT_APK" | cut -d' ' -f1)"
echo "sha256 $(sha256sum "$OUT_APK" | cut -d' ' -f1)"
