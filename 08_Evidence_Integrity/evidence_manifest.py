"""Create or verify a SHA-256 manifest of every file in 04_Validation_Evidence.

  python 08_Evidence_Integrity/evidence_manifest.py generate
  python 08_Evidence_Integrity/evidence_manifest.py verify [--expect MANIFEST_SHA256]

The manifest uses the sha256sum format, so an auditor can also check it with
`sha256sum -c 08_Evidence_Integrity/evidence_manifest.sha256` from the repo root.
"""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = "04_Validation_Evidence"
MANIFEST = ROOT / "08_Evidence_Integrity" / "evidence_manifest.sha256"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def snapshot(root):
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted((root / EVIDENCE).rglob("*")) if path.is_file()
    }


def generate(root=ROOT, manifest=MANIFEST):
    files = snapshot(root)
    if not files:
        raise ValueError("No evidence files found.")
    manifest.write_text("".join(f"{h}  {p}\n" for p, h in files.items()),
                        encoding="utf-8", newline="\n")
    return files


def read_manifest(manifest):
    entries = {}
    for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        digest, separator, path = line.partition("  ")
        if (not separator or len(digest) != 64 or path in entries
                or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError(f"Malformed or duplicate manifest line {number}")
        entries[path] = digest
    if not entries:
        raise ValueError("Manifest is empty.")
    return entries


def verify(root=ROOT, manifest=MANIFEST):
    expected, actual = read_manifest(manifest), snapshot(root)
    return {
        "changed": sorted(p for p in expected.keys() & actual.keys() if expected[p] != actual[p]),
        "missing": sorted(expected.keys() - actual.keys()),
        "added": sorted(actual.keys() - expected.keys()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["generate", "verify"])
    parser.add_argument("--expect", help="manifest hash recorded outside the repository")
    args = parser.parse_args(argv)
    try:
        if args.action == "generate":
            print(f"Hashed {len(generate())} files")
        else:
            problems = verify()
            for kind, paths in problems.items():
                for path in paths:
                    print(f"{kind.upper()}: {path}")
            if args.expect and args.expect.lower() != sha256(MANIFEST):
                print("MANIFEST HASH DOES NOT MATCH the externally recorded value")
                return 1
            if any(problems.values()):
                print("EVIDENCE VERIFICATION FAILED")
                return 1
            print(f"EVIDENCE VERIFIED: {len(read_manifest(MANIFEST))} files unchanged")
        print(f"Manifest SHA-256: {sha256(MANIFEST)}")
        return 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
