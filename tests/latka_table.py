"""Canonical Latka table and the expected Android layout.

The Linux repository is the source of truth for the transliteration table
(https://github.com/FreemanBel/latka_linux). Keep this file in sync with
``tests/test_layout.py`` and the README there.
"""

# Cyrillic (lower case) -> Latka (lower case). Multi-character keys are
# "consonant + soft sign".
LATKA = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'ґ': 'ğ', 'д': 'd', 'е': 'ē', 'ё': 'ō',
    'ж': 'ž', 'з': 'z', 'зь': 'ź', 'і': 'i', 'й': 'ĭ', 'к': 'k', 'л': 'l', 'ль': 'ĺ',
    'м': 'm', 'н': 'n', 'нь': 'ń', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'сь': 'ś',
    'т': 't', 'у': 'u', 'ў': 'ŭ', 'ф': 'f', 'х': 'h', 'ц': 'c', 'ць': 'ć', 'ч': 'č',
    'ш': 'š', 'ы': 'y', 'ь': '\u02b9', 'э': 'e', 'ю': 'ū', 'я': 'ā', "'": '-',
}

# The mobile layout leaves out ʹ (U+02B9, Cyrillic ь).
NOT_ON_KEYBOARD = {'ь'}

SHIFT = 'SHIFT'
BACKSPACE = 'BACKSPACE'

# Tap codes, row by row. SHIFT and BACKSPACE are functional keys, not letters.
ROWS = [
    ['ĭ', 'ŭ', 'ē', 'r', 't', 'y', 'u', 'i', 'o', 'p'],
    ['a', 's', 'd', 'f', 'g', 'h', 'ā', 'k', 'l', 'š'],
    [SHIFT, 'z', 'č', 'c', 'v', 'b', 'n', 'm', BACKSPACE],
]

# Long-press characters by tap code. This is the XKB AltGr level, with the
# mobile-only moves: š on its own key (no longer a popup on S), ž on Z, and
# the apostrophe - on long-press š.
POPUPS = {
    'ĭ': 'q',
    'ŭ': 'w',
    'ē': 'e',
    'u': 'ū',
    'o': 'ō',
    's': 'ś',
    'g': 'ğ',
    'ā': 'j',
    'l': 'ĺ',
    'š': '-',
    'z': 'źž',
    'č': 'x',
    'c': 'ć',
    'v': 'č',
    'n': 'ń',
}

# Č is duplicated on purpose: X (tap) and V (long-press), as AltGr+V in XKB.
DUPLICATES = {'č'}
