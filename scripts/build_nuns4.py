#!/usr/bin/env python3
"""Build the registered Storm 4 Switch update as an unsigned iOS IPA.

Usage: python3 scripts/build_nuns4.py /path/to/game -k /path/to/prod.keys
Use an owned copy of the game (base + 1.1.0 update), or its decrypted dump.
No game data or keys are included in this repository.
"""
import argparse
from pathlib import Path
import plistlib
import subprocess
import sys
import zipfile

TITLE_ID = "01003F800CF5C000"
PACKAGE = "v65536"
BUNDLE_ID = "org.nxnative.nuns4"
APP_NAME = "nxnative NUNS4"
ROOT = Path(__file__).resolve().parents[1]


def build_command(game, output, keys=None, work_dir=None):
    cmd = [
        sys.executable, str(ROOT / "scripts/build_ipa_from_nsp.py"),
        str(game), "--platform", "ios", "--title-id", TITLE_ID,
        "--package", PACKAGE, "--app-name", APP_NAME,
        "--bundle-id", BUNDLE_ID, "--romfs", "bundle",
        "--show-fps", "--progress", "lines", "--out", str(output),
    ]
    if keys is not None:
        cmd.extend(["--keys", str(keys)])
    if work_dir is not None:
        cmd.extend(["--work-dir", str(work_dir)])
    return cmd


def verify_ipa(output):
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        plists = [n for n in names if n.startswith("Payload/")
                  and n.count("/") == 2 and n.endswith(".app/Info.plist")]
        if len(plists) != 1:
            raise ValueError("IPA must contain exactly one main app Info.plist")
        info = plistlib.loads(archive.read(plists[0]))
        if info.get("CFBundleIdentifier") != BUNDLE_ID:
            raise ValueError("Unexpected bundle identifier")
        executable = info.get("CFBundleExecutable")
        if not executable or "/" in executable:
            raise ValueError("Missing or invalid app executable name")
        binary = plists[0].rsplit("/", 1)[0] + "/" + executable
        if binary not in names or archive.getinfo(binary).file_size == 0:
            raise ValueError("IPA has no nonempty main executable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="directory with owned Storm 4 base and 1.1.0 update or decrypted dump")
    parser.add_argument("-k", "--keys", type=Path, help="your own prod.keys, for encrypted Switch packages")
    parser.add_argument("-o", "--out", type=Path, default=Path("nxnative-NUNS4.ipa"))
    parser.add_argument("--work-dir", type=Path, help="optional persistent build directory")
    args = parser.parse_args()
    game = args.game.expanduser().resolve()
    output = args.out.expanduser().resolve()
    keys = args.keys.expanduser().resolve() if args.keys else None
    work_dir = args.work_dir.expanduser().resolve() if args.work_dir else None
    if not game.is_dir():
        parser.error("game must be an existing directory")
    if keys is not None and (not keys.is_file() or keys.stat().st_size == 0):
        parser.error("keys must be an existing nonempty file")
    if output.suffix.lower() != ".ipa" or output.exists():
        parser.error("output must be a new .ipa file")
    profile = ROOT / "dm/games" / TITLE_ID / "game.tsv"
    if not profile.is_file():
        parser.error("the registered Storm 4 profile is missing")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Build to a temporary sibling, so failed builds never leave a final IPA.
    import tempfile
    try:
        with tempfile.TemporaryDirectory(prefix=".nuns4-", dir=output.parent) as directory:
            candidate = Path(directory) / output.name
            subprocess.run(build_command(game, candidate, keys, work_dir),
                           cwd=ROOT, check=True)
            verify_ipa(candidate)
            # Hard-link atomically without overwriting an existing destination.
            import os
            os.link(candidate, output)
    except (OSError, subprocess.CalledProcessError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Storm 4 build failed: {exc}\n")
    print(f"Verified IPA structure: {output}")
    print("Device compatibility and gameplay are not verified by this check.")


if __name__ == "__main__":
    main()
