# Build and test

Target: Android 6.0+ (API 23), AnySoftKeyboard add-on API 10.

    ./run-tests.sh   # layout and pack tests, no Android SDK needed
    ./build.sh       # writes dist/latka-ask_<version>.apk and .sha256

## Requirements

- JDK 17 or newer (`javac`, `keytool`).
- Android SDK with `build-tools` and one `platforms/android-*`.
- Python 3 for the tests.
- POSIX shell, `zip`, `unzip`, `sha256sum`.

`build.sh` looks for the SDK in `ANDROID_HOME`, `ANDROID_SDK_ROOT`,
`~/Android/Sdk`, `/tmp/opencode/sdk` and `/usr/lib/android-sdk`, in that
order. It prefers build-tools `36.0.0` and platform `android-36` (override
with `LATKA_BUILD_TOOLS` and `LATKA_PLATFORM_API`); if those are not
installed, it falls back to the highest installed build-tools and the highest
stable platform.

Install the SDK packages with the command-line tools:

    sdkmanager "platform-tools" "platforms;android-36" "build-tools;36.0.0"

## Signing

Without a keystore, `build.sh` signs the APK with a throwaway debug key: good
for testing on a device, not for publishing. A release needs a stable key,
because Android refuses updates signed with a different key.

Create it once and keep a backup:

    mkdir -p ~/.config/latka-android
    keytool -genkeypair -keystore ~/.config/latka-android/release.jks \
        -alias latka -keyalg RSA -keysize 4096 -validity 10000
    chmod 600 ~/.config/latka-android/release.jks

Put the values in `~/.config/latka-android/keystore.env` (also `chmod 600`):

    LATKA_KEYSTORE=$HOME/.config/latka-android/release.jks
    LATKA_KEY_ALIAS=latka
    LATKA_KEYSTORE_PASSWORD=...
    LATKA_KEY_PASSWORD=...

`build.sh` sources that file when the variables are not already set. The same
values are GitHub Actions secrets for releases:

- `LATKA_KEYSTORE_BASE64` — `base64 -w0 release.jks`;
- `LATKA_KEY_ALIAS`;
- `LATKA_KEYSTORE_PASSWORD`;
- `LATKA_KEY_PASSWORD`.

## Versioning and releases

`VERSION` holds `X.Y.Z`. The APK `versionCode` is derived from it as
`major * 10000 + minor * 100 + patch`, so minor and patch must stay below 100.

To release:

1. Bump `VERSION` and add an entry at the top of `CHANGELOG.md`.
2. Commit and tag `vX.Y.Z` (the tag must match `VERSION`).
3. Push the tag. The `release` workflow builds the signed APK and attaches
   `latka-ask_<version>.apk` and its `.sha256` to a GitHub Release.

The APK, the checksum and the keystore are build artifacts: never commit
them.
