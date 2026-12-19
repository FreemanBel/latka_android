# Latka for AnySoftKeyboard

A **Belarusian (Latka)** keyboard layout for
[AnySoftKeyboard](https://anysoftkeyboard.github.io/) on Android.

It is the mobile port of [Latka XKB](https://github.com/FreemanBel/latka_linux):
the same transliteration table and the same Latin letters. Tap a key for the
Latka letter, long-press it for the Latin or diacritic variant. The soft sign
`ʹ` is left out of the mobile layout.

This is a **language pack**, not a standalone keyboard: install
AnySoftKeyboard first.

## Install

1. Install AnySoftKeyboard — from
   [F-Droid](https://f-droid.org/packages/com.menny.android.anysoftkeyboard/)
   (recommended), Google Play, or
   [GitHub](https://github.com/AnySoftKeyboard/AnySoftKeyboard/releases).
2. Download `latka-ask_<version>.apk` from
   [Releases](https://github.com/FreemanBel/latka_android/releases) and install
   it.
3. In AnySoftKeyboard settings open **Languages** and enable
   **Belarusian (Latka)**.
4. Select the keyboard with the globe key or the system keyboard switcher.

The pack has its own small launcher screen with a button that opens
AnySoftKeyboard; the launcher icon can be hidden from there.

## Transliteration

The Latka column of
[Latka · Tablica transliteracyi](https://www.cmok.info/latka), the same table
as in the Linux layout.

| Cyrillic | Łacinka ofic. | Latka | Cyrillic | Łacinka ofic. | Latka |
|---|---|---|---|---|---|
| а | A | A | п | P | P |
| б | B | B | р | R | R |
| в | V | V | с, сь | S, Ś | S, Ś |
| г | H | G | т | T | T |
| ґ | G | Ğ | у | U | U |
| д | D | D | ў | Ŭ | Ŭ |
| е | JE, IE | Ē | ф | F | F |
| ё | JO, IO | Ō | х | CH | H |
| ж | Ž | Ž | ц, ць | C, Ć | C, Ć |
| з, зь | Z, Ź | Z, Ź | ч | Č | Č |
| і | I | I | ш | Š | Š |
| й | J | Ĭ | ы | Y | Y |
| к | K | K | ь | ʹ | ʹ |
| л, ль | L, Ĺ | L, Ĺ | э | E | E |
| м | M | M | ю | JU, IU | Ū |
| н, нь | N, Ń | N, Ń | я | JA, IA | Ā |
| о | O | O | ’ | - | - |

- `г → G`, `ґ → Ğ`, `х → H`, `й → Ĭ` differ from official Łacinka.
- `е`, `ё`, `ю`, `я` are always the single letters `Ē`, `Ō`, `Ū`, `Ā`.
- `ь` is U+02B9 MODIFIER LETTER PRIME (`ʹ`), not an apostrophe. This mobile
  layout leaves `ʹ` out (it is only on the Linux layout).
- The Cyrillic apostrophe (`’`) is written as `-`.

## Keyboard layout

The base layer is the XKB level 1; long-press gives the XKB level 3 (AltGr).
Shift gives the capital letter, including on long-press popups.

| Key | Tap | Long-press |
|---|---|---|
| ĭ | ĭ (й) | q |
| ŭ | ŭ (ў) | w |
| ē | ē (е) | e (э) |
| r t y i p a d f h k b m | the same letter | — |
| u | u (у) | ū (ю) |
| o | o (о) | ō (ё) |
| s | s (с) | ś (сь) |
| g | g (г) | ğ (ґ) |
| ā | ā (я) | j |
| l | l (л) | ĺ (ль) |
| š | š (ш) | - (’) |
| z | z (з) | ź (зь), ž (ж) |
| č | č (ч) | x |
| c | c (ц) | ć (ць) |
| v | v (в) | č (ч, duplicate of X) |
| n | n (н) | ń (нь) |

Rows:

    ĭ ŭ ē r t y u i o p
    a s d f g h j k l š
    Shift z č c v b n m Backspace

### Differences from the XKB layout

A phone has no AltGr and no `[`, `;`, `'` keys in the letter area, so:

- `š` has its own key at the right edge of row 2 (XKB: `AltGr+[`); **S**
  long-press gives only `ś`;
- `ž` is long-press **Z** (XKB: `AltGr+;`);
- the apostrophe `-` is long-press **Š**;
- `ʹ` (Cyrillic `ь`) is not on this mobile layout.

`č` is still duplicated: tap **X** and long-press **V** (XKB also has
`AltGr+]`). `ł` is not used: this Latka variant writes `л` as plain `l`.

Plain Latin `q w e j x` are only on long-press, as in XKB on AltGr. For
English text, enable the English pack in AnySoftKeyboard and switch with the
globe key.

## Privacy

No permissions, no network access, no telemetry, no logging of what you type.

## Build and test

See [BUILD.md](BUILD.md). The short version:

    ./run-tests.sh
    ./build.sh

## License

MIT — see [LICENSE](LICENSE). The transliteration table follows
*Latka · Tablica transliteracyi*: <https://www.cmok.info/latka>.
