"""Layout tests: the XML keyboard must match the Latka table and the XKB port."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from latka_table import BACKSPACE, DUPLICATES, LATKA, NOT_ON_KEYBOARD, POPUPS, ROWS, SHIFT

ROOT = Path(__file__).resolve().parent.parent
ANDROID = "{http://schemas.android.com/apk/res/android}"
FUNCTIONAL = {SHIFT: "-1", BACKSPACE: "-5"}
FUNCTIONAL_NAMES = {code: name for name, code in FUNCTIONAL.items()}
DENSITIES = ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi")


def layout():
    """Return (default key width, rows of key dicts) from app/res/xml/latka.xml."""
    root = ET.parse(ROOT / "app" / "res" / "xml" / "latka.xml").getroot()
    default_width = root.get(ANDROID + "keyWidth")
    rows = []
    for row in root.findall("Row"):
        keys = []
        for key in row.findall("Key"):
            keys.append(
                {
                    "code": key.get(ANDROID + "codes"),
                    "popup": key.get(ANDROID + "popupCharacters") or "",
                    "width": key.get(ANDROID + "keyWidth") or default_width,
                    "modifier": key.get(ANDROID + "isModifier"),
                    "sticky": key.get(ANDROID + "isSticky"),
                    "repeatable": key.get(ANDROID + "isRepeatable"),
                }
            )
        rows.append(keys)
    return default_width, rows


def produced():
    """Lower-case character -> list of (row, key) positions that produce it."""
    _, rows = layout()
    where = {}
    for row_index, row in enumerate(rows):
        for key_index, key in enumerate(row):
            chars = []
            if not key["code"].startswith("-"):
                chars.append(key["code"])
            chars.extend(key["popup"])
            for char in chars:
                where.setdefault(char, []).append((row_index, key_index))
    return where


class LayoutTest(unittest.TestCase):
    def test_rows_and_codes_match_the_table(self):
        _, rows = layout()
        actual = [[FUNCTIONAL_NAMES.get(key["code"], key["code"]) for key in row] for row in rows]
        self.assertEqual(actual, ROWS)

    def test_popups_match_the_table(self):
        _, rows = layout()
        actual = {
            key["code"]: key["popup"] for row in rows for key in row if key["popup"]
        }
        self.assertEqual(actual, POPUPS)

    def test_shift_and_backspace_are_functional_keys(self):
        _, rows = layout()
        shift = rows[2][0]
        self.assertEqual(shift["code"], "-1")
        self.assertEqual(shift["modifier"], "true")
        self.assertEqual(shift["sticky"], "true")

        backspace = rows[2][-1]
        self.assertEqual(backspace["code"], "-5")
        self.assertEqual(backspace["repeatable"], "true")

    def test_rows_fill_the_keyboard_width(self):
        for row in layout()[1]:
            total = sum(float(key["width"].removesuffix("%p")) for key in row)
            self.assertAlmostEqual(total, 100.0, msg=str(row))

    def test_every_table_letter_is_reachable(self):
        # The XML lists lower-case codes only; AnySoftKeyboard derives the
        # capital with Character.toUpperCase (see the next test).
        where = produced()
        for cyrillic, latka in LATKA.items():
            if not latka.isalpha() or cyrillic in NOT_ON_KEYBOARD:
                continue
            self.assertIn(latka, where, f"{cyrillic} -> {latka!r} (U+{ord(latka):04X})")

    def test_every_capital_is_a_single_character(self):
        # AnySoftKeyboard derives capitals with Character.toUpperCase; Python's
        # str.upper() agrees for every letter used here.
        for latka in set(LATKA.values()):
            if latka.isalpha():
                self.assertEqual(len(latka.upper()), 1, latka)

    def test_no_letter_is_produced_by_two_keys(self):
        where = produced()
        for char, positions in where.items():
            if not char.isalpha():
                continue
            expected = 2 if char in DUPLICATES else 1
            self.assertEqual(len(positions), expected, f"{char!r} on {positions}")

    def test_duplicates_are_exactly_the_intended_ones(self):
        where = produced()
        duplicated = {char for char, positions in where.items() if len(positions) > 1}
        self.assertEqual(duplicated, DUPLICATES)
        # Č: X (tap) and V (long-press).
        self.assertEqual({position[0] for position in where["č"]}, {2})

    def test_soft_sign_is_not_on_the_keyboard(self):
        self.assertEqual(NOT_ON_KEYBOARD, {"ь"})
        self.assertNotIn("\u02b9", produced())
        self.assertNotIn("\u02b9", POPUPS)

    def test_no_stray_letters(self):
        where = produced()
        expected = {
            latka
            for cyrillic, latka in LATKA.items()
            if latka.isalpha() and cyrillic not in NOT_ON_KEYBOARD
        }
        expected |= {"q", "w", "e", "j", "x"}  # Latin fallbacks on long-press
        self.assertEqual({char for char in where if char.isalpha()}, expected)
        self.assertNotIn("ł", where)  # the custom Latka uses plain l for л

    def test_s_caron_has_its_own_key(self):
        where = produced()
        self.assertEqual(where["š"], [(1, 9)])
        self.assertEqual(where["ś"], [(1, 1)])

    def test_apostrophe_is_reachable_on_the_s_caron_key(self):
        where = produced()
        self.assertEqual(where["-"], [(1, 9)])
        self.assertEqual(POPUPS["š"], "-")

    def test_all_codes_are_lower_case(self):
        for char in produced():
            self.assertEqual(char, char.lower(), char)

    def test_base_codes_are_unique(self):
        _, rows = layout()
        codes = [
            key["code"] for row in rows for key in row if not key["code"].startswith("-")
        ]
        self.assertEqual(len(codes), len(set(codes)))


if __name__ == "__main__":
    unittest.main()
