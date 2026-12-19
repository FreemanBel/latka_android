# Contributing

## Before you send a change

Run the tests and build the APK:

    ./run-tests.sh
    ./build.sh

`run-tests.sh` checks the keyboard XML against the Latka table and the pack
metadata against the AnySoftKeyboard contract. `build.sh` compiles the
resources and the Java code with the Android SDK and verifies the signature.

## Bug reports

Please include:

- Android version and device;
- AnySoftKeyboard version and source (F-Droid, Play, GitHub);
- the pack version (`VERSION` or the APK file name);
- what you typed, what appeared, and what you expected;
- the output of `./run-tests.sh`, if it fails.

## Layout changes

The source of truth is the `latka` column of *Latka · Tablica transliteracyi*
(<https://www.cmok.info/latka>), shared with
[latka_linux](https://github.com/FreemanBel/latka_linux). If you change a
mapping:

1. update `app/res/xml/latka.xml`;
2. update `tests/latka_table.py` (and the tables in `README.md`);
3. add or adjust a test that shows the new behaviour;
4. keep the base layer identical to the XKB level 1 and long-press to level 3,
   except for the documented mobile moves (`š`, `ž`, `ʹ`, apostrophe).

## Artifacts and releases

Do not commit `.apk` files, `.sha256` files, `build/`, `dist/`, keystores or
`keystore.env`. Releases are published as GitHub Releases; see `BUILD.md` for
the build and signing commands.
