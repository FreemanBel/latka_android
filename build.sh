#!/bin/sh
# Build the Latka language pack APK for AnySoftKeyboard.
#
#   ./build.sh [output-dir]     # default: dist/
#
# Requirements: Android SDK (build-tools + one platform), JDK 17+ and a POSIX
# shell. Set ANDROID_HOME (or ANDROID_SDK_ROOT), or install the SDK in
# ~/Android/Sdk. The highest installed build-tools and platform are used.
#
# Signing: a release build needs LATKA_KEYSTORE, LATKA_KEY_ALIAS,
# LATKA_KEYSTORE_PASSWORD and LATKA_KEY_PASSWORD. They are also read from
# ~/.config/latka-android/keystore.env when present. Without them the APK is
# signed with a throwaway debug key so it is still installable for testing.
#
# The APK and its .sha256 are build artifacts: publish them in GitHub
# Releases, never commit them.
set -eu
cd "$(dirname "$0")"

OUT=${1:-dist}
VERSION=$(cat VERSION)
if ! echo "$VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    echo "build.sh: VERSION must be X.Y.Z, got '$VERSION'" >&2
    exit 1
fi
# 0.1.0 -> 100, 1.2.3 -> 10203. Minor and patch must stay below 100.
VERSION_CODE=$(awk -F. '{printf "%d", $1 * 10000 + $2 * 100 + $3}' VERSION)

# --- Android SDK ----------------------------------------------------------
SDK=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
if [ -z "$SDK" ]; then
    for candidate in "$HOME/Android/Sdk" /tmp/opencode/sdk /usr/lib/android-sdk; do
        if [ -d "$candidate" ]; then
            SDK=$candidate
            break
        fi
    done
fi
if [ -z "$SDK" ] || [ ! -d "$SDK" ]; then
    echo "build.sh: Android SDK not found; set ANDROID_HOME" >&2
    exit 1
fi

# Pin the stable versions so a runner that happens to ship a preview SDK does
# not build the release against it. Override with LATKA_BUILD_TOOLS and
# LATKA_PLATFORM_API if needed.
BUILD_TOOLS_VERSION=${LATKA_BUILD_TOOLS:-36.0.0}
if [ ! -d "$SDK/build-tools/$BUILD_TOOLS_VERSION" ]; then
    BUILD_TOOLS_VERSION=$(ls -1 "$SDK/build-tools" 2>/dev/null | sort -V | tail -1)
fi
PLATFORM_API=${LATKA_PLATFORM_API:-36}
if [ ! -d "$SDK/platforms/android-$PLATFORM_API" ]; then
    PLATFORM_API=$(ls -1 "$SDK/platforms" 2>/dev/null \
        | sed -n 's/^android-\([0-9][0-9]*\)$/\1/p' | sort -n | tail -1)
fi
if [ -z "$BUILD_TOOLS_VERSION" ] || [ -z "$PLATFORM_API" ]; then
    echo "build.sh: install build-tools and a platform in $SDK" >&2
    exit 1
fi
BT="$SDK/build-tools/$BUILD_TOOLS_VERSION"
PLATFORM="$SDK/platforms/android-$PLATFORM_API"
ANDROID_JAR="$PLATFORM/android.jar"

for tool in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner"; do
    if [ ! -x "$tool" ]; then
        echo "build.sh: missing $tool" >&2
        exit 1
    fi
done
for tool in javac keytool; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "build.sh: missing $tool (install a JDK)" >&2
        exit 1
    fi
done

# --- Build ----------------------------------------------------------------
BUILD=build
rm -rf "$BUILD"
mkdir -p "$BUILD/gen" "$BUILD/classes" "$BUILD/dex" "$OUT"

echo "build.sh: $VERSION ($VERSION_CODE), build-tools $BUILD_TOOLS_VERSION, android-$PLATFORM_API"

"$BT/aapt2" compile --dir app/res -o "$BUILD/res.zip"

"$BT/aapt2" link \
    -o "$BUILD/app-unsigned.apk" \
    -I "$ANDROID_JAR" \
    --manifest app/AndroidManifest.xml \
    "$BUILD/res.zip" \
    --java "$BUILD/gen" \
    --min-sdk-version 23 \
    --target-sdk-version "$PLATFORM_API" \
    --version-code "$VERSION_CODE" \
    --version-name "$VERSION"

javac -source 8 -target 8 -bootclasspath "$ANDROID_JAR" -classpath "$ANDROID_JAR" \
    -d "$BUILD/classes" \
    $(find app/java "$BUILD/gen" -name '*.java')

"$BT/d8" --lib "$ANDROID_JAR" --min-api 23 --output "$BUILD/dex" \
    $(find "$BUILD/classes" -name '*.class')

APK_UNSIGNED="$PWD/$BUILD/app-unsigned.apk"
(cd "$BUILD/dex" && zip -q -X "$APK_UNSIGNED" classes.dex)

"$BT/zipalign" -f -p 4 "$APK_UNSIGNED" "$BUILD/app-aligned.apk"

# --- Sign -----------------------------------------------------------------
if [ -z "${LATKA_KEYSTORE:-}" ] && [ -f "$HOME/.config/latka-android/keystore.env" ]; then
    set -a
    . "$HOME/.config/latka-android/keystore.env"
    set +a
fi

KEYSTORE=${LATKA_KEYSTORE:-}
KEY_ALIAS=${LATKA_KEY_ALIAS:-latka}
STORE_PASS=${LATKA_KEYSTORE_PASSWORD:-}
KEY_PASS=${LATKA_KEY_PASSWORD:-$STORE_PASS}

if [ -z "$KEYSTORE" ]; then
    KEYSTORE="$BUILD/debug.jks"
    KEY_ALIAS=androiddebugkey
    STORE_PASS=android
    KEY_PASS=android
    keytool -genkeypair -keystore "$KEYSTORE" -storepass "$STORE_PASS" \
        -keypass "$KEY_PASS" -alias "$KEY_ALIAS" -keyalg RSA -keysize 2048 \
        -validity 10000 -dname "CN=Android Debug,O=Android,C=US" >/dev/null 2>&1
    echo "build.sh: no release keystore, signed with a throwaway debug key"
fi

APK="$OUT/latka-ask_${VERSION}.apk"
export LATKA_STORE_PASS="$STORE_PASS"
export LATKA_KEY_PASS="$KEY_PASS"
"$BT/apksigner" sign \
    --ks "$KEYSTORE" \
    --ks-key-alias "$KEY_ALIAS" \
    --ks-pass env:LATKA_STORE_PASS \
    --key-pass env:LATKA_KEY_PASS \
    --out "$APK" \
    "$BUILD/app-aligned.apk"

# --- Verify ---------------------------------------------------------------
"$BT/apksigner" verify --print-certs "$APK" >/dev/null
"$BT/aapt2" dump badging "$APK" | sed -n '1,3p'

if ! unzip -l "$APK" | grep -q 'res/xml/latka.xml'; then
    echo "build.sh: latka.xml missing from the APK" >&2
    exit 1
fi
if ! unzip -l "$APK" | grep -q 'classes.dex'; then
    echo "build.sh: classes.dex missing from the APK" >&2
    exit 1
fi

( cd "$OUT" && sha256sum "$(basename "$APK")" > "$(basename "$APK").sha256" )

echo "$APK"
