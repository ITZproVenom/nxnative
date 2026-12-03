"""Game-independent checks for the NUNS4 packer wrapper."""
import importlib.util
from pathlib import Path
import plistlib
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/build_nuns4.py"
spec = importlib.util.spec_from_file_location("build_nuns4", SCRIPT)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class Nuns4BuilderTests(unittest.TestCase):
    def test_command(self):
        cmd = builder.build_command(Path("/games/storm4"), Path("/tmp/storm4.ipa"))
        for flag, expected in [
            ("--title-id", "01003F800CF5C000"), ("--package", "v65536"),
            ("--platform", "ios"), ("--romfs", "bundle"),
            ("--bundle-id", "org.nxnative.nuns4"),
        ]:
            self.assertEqual(cmd[cmd.index(flag) + 1], expected)
        self.assertNotIn("--keys", cmd)
        self.assertIn("--keys", builder.build_command("game", "out", "keys"))

    def test_ipa_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            ipa = Path(tmp) / "test.ipa"
            for bundle_id, executable, valid in [
                (builder.BUNDLE_ID, b"fake", True),
                ("wrong.id", b"fake", False),
                (builder.BUNDLE_ID, b"", False),
            ]:
                with zipfile.ZipFile(ipa, "w") as z:
                    z.writestr("Payload/Test.app/Info.plist", plistlib.dumps({
                        "CFBundleIdentifier": bundle_id,
                        "CFBundleExecutable": "Test",
                    }))
                    z.writestr("Payload/Test.app/Test", executable)
                if valid:
                    builder.verify_ipa(ipa)
                else:
                    with self.assertRaises(ValueError):
                        builder.verify_ipa(ipa)


if __name__ == "__main__":
    unittest.main()
