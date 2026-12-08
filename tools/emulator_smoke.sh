#!/usr/bin/env bash
# Emulator smoke test for the release APK. Hardware acceleration only; never falls back to software emulation.
# Usage: tools/emulator_smoke.sh [APK]   (env: ANDROID_HOME, ANDROID_AVD_HOME, AVD_NAME, EMU_PORT)
# Uses EMU_PORT if set, otherwise the first free even port from 5580, and refuses if that port or serial is already in use. Only the emulator this run started is killed. Committed evidence is replaced only by a run whose checks all pass.
# Env: SMOKE_OUT overrides the evidence directory (default reports/emulator).
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APK="${1:-$ROOT/app/build/outputs/apk/release/app-release.apk}"
OUT="${SMOKE_OUT:-$ROOT/reports/emulator}"
export ANDROID_HOME="${ANDROID_HOME:-/workspace/android-sdk}"
export ANDROID_AVD_HOME="${ANDROID_AVD_HOME:-/workspace/android-avd}"
AVD_NAME="${AVD_NAME:-latin_smoke}"
ADB="$ANDROID_HOME/platform-tools/adb"
PKG=com.latinpoc.learner
BOOT_TIMEOUT=420
EVIDENCE=(smoke_result.txt smoke_verse_1_1.png smoke_gloss_sheet.png install.log launch.log logcat.txt.gz)

mkdir -p "$OUT"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/emulator_smoke.XXXXXX")"
RESULT="$WORK/smoke_result.txt"
: > "$RESULT"
FAILS=0
EMU_PID=""
OWNED=""
COMPLETED=""
PORT_LOCK="${TMPDIR:-/tmp}/emulator_smoke_ports.lock"

port_free() {
    python3 - "$1" <<'PY'
import socket, sys
for port in (int(sys.argv[1]), int(sys.argv[1]) + 1):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            sys.exit(1)
PY
}

serial_listed() { "$ADB" devices 2>/dev/null | awk 'NR > 1 {print $1}' | grep -qx "$1"; }

pick_port() {
    local candidate
    if [ -n "${EMU_PORT:-}" ]; then
        port_free "$EMU_PORT" && ! serial_listed "emulator-$EMU_PORT" && { echo "$EMU_PORT"; return 0; }
        return 1
    fi
    for candidate in $(seq 5580 2 5680); do
        port_free "$candidate" && ! serial_listed "emulator-$candidate" && { echo "$candidate"; return 0; }
    done
    return 1
}

record() {
    echo "$1: $2${3:+ ($3)}" | tee -a "$RESULT"
    [ "$1" = FAIL ] && FAILS=$((FAILS + 1))
    return 0
}

adbd() { timeout 120 "$ADB" -s "$SERIAL" "$@"; }

publish_evidence() {
    local f
    for f in "${EVIDENCE[@]}"; do
        [ -f "$WORK/$f" ] || return 1
    done
    for f in "${EVIDENCE[@]}"; do
        cp "$WORK/$f" "${OUT:?}/$f.new" && mv "${OUT:?}/$f.new" "${OUT:?}/$f"
    done
}

finish() {
    local status=$?
    shutdown_emulator
    if [ -n "$COMPLETED" ]; then
        publish_evidence
    else
        cp "$RESULT" "${OUT:?}/smoke_result.failed.txt" 2>/dev/null || true
        [ -f "$WORK/emulator_stdout.log" ] && cp "$WORK/emulator_stdout.log" "${OUT:?}/emulator_stdout.log"
    fi
    rm -rf "${WORK:?}"
    exit "$status"
}

shutdown_emulator() {
    [ -n "$EMU_PID" ] || return 0
    kill -0 "$EMU_PID" 2>/dev/null || { EMU_PID=""; return 0; }
    [ -n "$OWNED" ] && adbd emu kill >/dev/null 2>&1
    for _ in $(seq 1 30); do
        kill -0 "$EMU_PID" 2>/dev/null || break
        sleep 1
    done
    kill -0 "$EMU_PID" 2>/dev/null && kill "$EMU_PID" 2>/dev/null
    wait "$EMU_PID" 2>/dev/null
    EMU_PID=""
    OWNED=""
}
trap finish EXIT
trap "exit 143" TERM
trap "exit 130" INT

if ! { [ -r /dev/kvm ] && [ -w /dev/kvm ]; }; then
    record FAIL "kvm access" "/dev/kvm not readable and writable by $(id -un); refusing to use software emulation"
    exit 2
fi
record PASS "kvm access"

[ -f "$APK" ] || { record FAIL "apk present" "$APK"; exit 2; }
record PASS "apk identity" "sha256 $(sha256sum "$APK" | cut -c1-16), git $(git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo unknown)"

ui_dump() {
    local f="$WORK/.ui.xml"
    for _ in 1 2 3; do
        adbd shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 && adbd pull /sdcard/ui.xml "$f" >/dev/null 2>&1 && [ -s "$f" ] && return 0
        sleep 1
    done
    return 1
}

ui_find() {
    python3 - "$WORK/.ui.xml" "$1" "${2:-exact}" <<'PY'
import re, sys, xml.etree.ElementTree as ET
path, want, mode = sys.argv[1:4]
for n in ET.parse(path).getroot().iter("node"):
    t = n.get("text", "") or n.get("content-desc", "")
    if (t == want) if mode == "exact" else (want in t):
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds", ""))
        if m:
            x1, y1, x2, y2 = map(int, m.groups())
            print((x1 + x2) // 2, (y1 + y2) // 2)
            sys.exit(0)
sys.exit(1)
PY
}

wait_for_text() {
    local want="$1" mode="${2:-exact}" timeout="${3:-40}" end=$((SECONDS + ${3:-40}))
    while [ $SECONDS -lt $end ]; do
        ui_dump && ui_find "$want" "$mode" >/dev/null && return 0
        sleep 1
    done
    return 1
}

tap_text() {
    local xy
    ui_dump && xy="$(ui_find "$1" "${2:-exact}")" || return 1
    adbd shell input tap $xy
}

text_present() { ui_dump && ui_find "$1" "${2:-exact}" >/dev/null; }

"$ADB" start-server >/dev/null 2>&1
exec 9>"$PORT_LOCK"
if ! flock -w 120 9; then
    record FAIL "port lock" "another smoke run held $PORT_LOCK for 120s"
    exit 2
fi
if ! PORT="$(pick_port)"; then
    record FAIL "free emulator port" "${EMU_PORT:+emulator-$EMU_PORT is busy or already listed by adb; }refusing to touch a foreign emulator"
    exit 2
fi
SERIAL="emulator-$PORT"
record PASS "free emulator port" "$SERIAL"

"$ANDROID_HOME/emulator/emulator" -avd "$AVD_NAME" -port "$PORT" -read-only -no-window -no-audio -no-snapshot -no-boot-anim \
    -accel on -gpu swiftshader_indirect -no-metrics >"$WORK/emulator_stdout.log" 2>&1 9>&- &
EMU_PID=$!
for _ in $(seq 1 60); do
    kill -0 "$EMU_PID" 2>/dev/null || break
    port_free "$PORT" || break
    sleep 1
done
flock -u 9

end=$((SECONDS + BOOT_TIMEOUT))
booted=""
while [ $SECONDS -lt $end ]; do
    kill -0 "$EMU_PID" 2>/dev/null || break
    [ "$(adbd shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && { booted=1; break; }
    sleep 3
done
if [ -z "$booted" ]; then
    if kill -0 "$EMU_PID" 2>/dev/null; then
        record FAIL "emulator boot" "no sys.boot_completed within ${BOOT_TIMEOUT}s; see reports/emulator/emulator_stdout.log"
    else
        record FAIL "emulator boot" "emulator exited before boot; see reports/emulator/emulator_stdout.log"
    fi
    exit 1
fi
if kill -0 "$EMU_PID" 2>/dev/null && [ "$(adbd emu avd name 2>/dev/null | head -1 | tr -d '\r')" = "$AVD_NAME" ]; then
    OWNED=1
    record PASS "emulator ownership" "$SERIAL runs $AVD_NAME from pid $EMU_PID"
else
    record FAIL "emulator ownership" "$SERIAL does not answer as $AVD_NAME from our process"
    exit 1
fi
record PASS "emulator boot" "$(adbd shell getprop ro.build.version.sdk | tr -d '\r') sdk, $((SECONDS))s elapsed in script"
adbd shell settings put global window_animation_scale 0 >/dev/null 2>&1
adbd shell settings put global transition_animation_scale 0 >/dev/null 2>&1
adbd shell settings put global animator_duration_scale 0 >/dev/null 2>&1
adbd shell input keyevent KEYCODE_WAKEUP >/dev/null 2>&1
adbd shell wm dismiss-keyguard >/dev/null 2>&1

adbd uninstall "$PKG" >/dev/null 2>&1
if adbd install -r "$APK" 2>&1 | tee "$WORK/install.log" | grep -q '^Success'; then
    record PASS "apk install" "$(adbd shell dumpsys package $PKG | grep -m1 versionName | tr -d ' \r')"
else
    record FAIL "apk install" "$(tail -1 "$WORK/install.log")"
    exit 1
fi

adbd logcat -c
adbd shell am force-stop "$PKG"
if adbd shell am start -W -n "$PKG/.MainActivity" 2>&1 | tee "$WORK/launch.log" | grep -q '^Status: ok'; then
    record PASS "cold launch"
else
    record FAIL "cold launch" "$(tr '\n' ' ' <"$WORK/launch.log")"
fi

if wait_for_text "Genesis" exact 60 && ! text_present "Could not load catalog"; then
    record PASS "catalog loads, no error screen"
else
    record FAIL "catalog loads, no error screen" "Genesis card not shown or error screen visible"
fi

if tap_text "Genesis" && wait_for_text "Genesis 1" exact 30 && tap_text "Genesis 1" && wait_for_text "1:1" exact 30 && tap_text "1:1" \
    && wait_for_text "Genesis 1:1" exact 30 && wait_for_text "principio" exact 30; then
    record PASS "open Genesis 1:1"
else
    record FAIL "open Genesis 1:1" "navigation Home > Genesis > chapter 1 > 1:1 failed"
fi

scroll_to_text() {
    local want="$1"
    for _ in 1 2 3 4 5 6; do
        text_present "$want" && return 0
        local width y
        width="$(adbd shell wm size | grep -o '[0-9]*x[0-9]*' | tail -1 | cut -dx -f1)"
        ui_dump && y="$(ui_find principio | cut -d' ' -f2)"
        adbd shell input swipe $((width * 85 / 100)) "${y:-470}" $((width * 10 / 100)) "${y:-470}" 300
        sleep 1
    done
    text_present "$want"
}
scroll_to_text "chelum"

adbd exec-out screencap -p >"$WORK/smoke_verse_1_1.png"

if text_present "chelum"; then
    record PASS "phonetic renders" "cælum shows chelum"
else
    record FAIL "phonetic renders" "chelum not on screen"
fi

if tap_text "cælum" && wait_for_text "Possible sense(s)" exact 20 && text_present "heaven / sky" exact && ! text_present "[no gloss]" substring; then
    record PASS "gloss renders" "cælum sheet shows heaven / sky"
else
    record FAIL "gloss renders" "gloss sheet for cælum missing or showed [no gloss]"
fi
adbd exec-out screencap -p >"$WORK/smoke_gloss_sheet.png"

sleep 3
adbd logcat -d -v threadtime >"$WORK/logcat.txt"
gzip -9nc "$WORK/logcat.txt" >"$WORK/logcat.txt.gz"
CRASHES="$(grep -c "FATAL EXCEPTION" "$WORK/logcat.txt")"
APP_CRASHES="$(grep -A3 "FATAL EXCEPTION" "$WORK/logcat.txt" | grep -c "Process: $PKG")"
APP_ANRS="$(grep -c "ANR in $PKG" "$WORK/logcat.txt")"
ANY_ANRS="$(grep -c "ANR in " "$WORK/logcat.txt")"
echo "crashes: app=$APP_CRASHES all_processes=$CRASHES; anrs: app=$APP_ANRS all_processes=$ANY_ANRS" | tee -a "$RESULT"
if [ "$CRASHES" -eq 0 ] && [ "$ANY_ANRS" -eq 0 ]; then
    record PASS "no FATAL EXCEPTION or ANR in logcat"
else
    record FAIL "no FATAL EXCEPTION or ANR in logcat" "app crashes=$APP_CRASHES app anrs=$APP_ANRS"
fi

shutdown_emulator
if pgrep -f "emulator.*-port $PORT" >/dev/null; then
    record FAIL "emulator shutdown"
else
    record PASS "emulator shutdown"
fi
rm -f "${WORK:?}/.ui.xml"

echo "failures: $FAILS" | tee -a "$RESULT"
[ "$FAILS" -eq 0 ] && COMPLETED=1
[ "$FAILS" -eq 0 ]
