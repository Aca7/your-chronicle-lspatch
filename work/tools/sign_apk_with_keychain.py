#!/usr/bin/env python3
"""Sign an APK without exposing the keychain password in logs or arguments."""

from __future__ import annotations

import argparse
import getpass
import os
import subprocess
from pathlib import Path


APKSIGNER = Path("/opt/homebrew/share/android-commandlinetools/build-tools/35.0.1/apksigner")
WORKSPACE = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--keystore", type=Path, default=WORKSPACE / "work/translation/keys/your-chronicle-release.jks")
    parser.add_argument("--alias", default="your_chronicle_release")
    parser.add_argument("--service", default="yc-your-chronicle-release")
    args = parser.parse_args()
    if not APKSIGNER.exists():
        raise SystemExit(f"missing apksigner: {APKSIGNER}")
    for path in (args.input, args.keystore):
        if not path.exists():
            raise SystemExit(f"missing signing input: {path}")

    password = subprocess.check_output(
        ["/usr/bin/security", "find-generic-password", "-a", getpass.getuser(), "-s", args.service, "-w"],
        text=True,
    ).strip()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["YC_SIGNING_PASSWORD"] = password
    subprocess.run(
        [
            str(APKSIGNER), "sign", "--ks", str(args.keystore),
            "--ks-key-alias", args.alias,
            "--ks-pass", "env:YC_SIGNING_PASSWORD",
            "--key-pass", "env:YC_SIGNING_PASSWORD",
            "--out", str(args.output), str(args.input),
        ],
        check=True,
        env=env,
    )
    subprocess.run([str(APKSIGNER), "verify", "--verbose", str(args.output)], check=True)
    print(f"signed and verified: {args.output}")


if __name__ == "__main__":
    main()
