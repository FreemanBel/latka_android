"""Pack tests: manifest, AnySoftKeyboard metadata, resources and versioning."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANDROID = "{http://schemas.android.com/apk/res/android}"
PACKAGE = "com.freemanbel.latka.ask"
ASK_PACKAGE = "com.menny.android.anysoftkeyboard"
DENSITIES = ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi")
UUID4 = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)


def manifest():
    return ET.parse(ROOT / "app" / "AndroidManifest.xml").getroot()


def strings():
    root = ET.parse(ROOT / "app" / "res" / "values" / "strings.xml").getroot()
    return {item.get("name"): item.text for item in root.findall("string")}


class ManifestTest(unittest.TestCase):
    def test_package_name(self):
        self.assertEqual(manifest().get("package"), PACKAGE)

    def test_keyboard_receiver(self):
        receivers = manifest().findall("application/receiver")
        self.assertEqual(len(receivers), 1)
        receiver = receivers[0]
        self.assertEqual(receiver.get(ANDROID + "name"), ".LatkaPackReceiver")
        self.assertEqual(receiver.get(ANDROID + "exported"), "true")

        actions = {
            action.get(ANDROID + "name")
            for action in receiver.findall("intent-filter/action")
        }
        self.assertIn(f"{ASK_PACKAGE}.KEYBOARD", actions)

        meta = receiver.find("meta-data")
        self.assertIsNotNone(meta)
        self.assertEqual(meta.get(ANDROID + "name"), f"{ASK_PACKAGE}.keyboards")
        self.assertEqual(meta.get(ANDROID + "resource"), "@xml/latka_keyboards")

    def test_api_version(self):
        root = ET.parse(ROOT / "app" / "res" / "values" / "integers.xml").getroot()
        values = {
            item.get("name"): item.text for item in root.findall("integer")
        }
        self.assertEqual(values.get("anysoftkeyboard_api_version_code"), "10")

    def test_launcher_alias(self):
        aliases = manifest().findall("application/activity-alias")
        self.assertEqual(len(aliases), 1)
        alias = aliases[0]
        self.assertEqual(alias.get(ANDROID + "targetActivity"), ".MainActivity")
        actions = {
            action.get(ANDROID + "name")
            for action in alias.findall("intent-filter/action")
        }
        categories = {
            category.get(ANDROID + "name")
            for category in alias.findall("intent-filter/category")
        }
        self.assertIn("android.intent.action.MAIN", actions)
        self.assertIn("android.intent.category.LAUNCHER", categories)

    def test_package_visibility_for_anysoftkeyboard(self):
        packages = {
            item.get(ANDROID + "name") for item in manifest().findall("queries/package")
        }
        self.assertIn(ASK_PACKAGE, packages)

    def test_no_permissions(self):
        root = manifest()
        self.assertEqual(root.findall("uses-permission"), [])
        self.assertEqual(root.findall("uses-permission-sdk-23"), [])


class KeyboardListTest(unittest.TestCase):
    def setUp(self):
        self.root = ET.parse(
            ROOT / "app" / "res" / "xml" / "latka_keyboards.xml"
        ).getroot()

    def test_single_keyboard_entry(self):
        self.assertEqual(self.root.tag, "Keyboards")
        entries = self.root.findall("Keyboard")
        self.assertEqual(len(entries), 1)
        self.entry = entries[0]

    def test_layout_and_metadata(self):
        self.test_single_keyboard_entry()
        self.assertEqual(self.entry.get("layoutResId"), "@xml/latka")
        self.assertEqual(self.entry.get("index"), "1")
        self.assertEqual(self.entry.get("supportsGestureTyping"), "false")

    def test_stable_uuid(self):
        self.test_single_keyboard_entry()
        self.assertRegex(self.entry.get("id"), UUID4)

    def test_referenced_strings_exist(self):
        self.test_single_keyboard_entry()
        available = strings()
        for attribute in ("nameResId", "description"):
            reference = self.entry.get(attribute)
            self.assertTrue(reference.startswith("@string/"), reference)
            self.assertIn(reference.removeprefix("@string/"), available)
        self.assertIn("app_name", available)


class ResourcesTest(unittest.TestCase):
    def test_layout_resource_exists(self):
        self.assertTrue((ROOT / "app" / "res" / "xml" / "latka.xml").is_file())

    def test_icons_exist_in_every_density(self):
        for density in DENSITIES:
            self.assertTrue(
                (ROOT / "app" / "res" / f"drawable-{density}" / "ic_status_latka.png").is_file(),
                density,
            )
            self.assertTrue(
                (ROOT / "app" / "res" / f"mipmap-{density}" / "ic_launcher.png").is_file(),
                density,
            )


class VersionTest(unittest.TestCase):
    def test_version_is_semver(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^[0-9]+\.[0-9]+\.[0-9]+$")

    def test_changelog_starts_with_the_current_version(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        first = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertTrue(first.endswith(version), first)


if __name__ == "__main__":
    unittest.main()
