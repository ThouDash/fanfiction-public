import argparse
import hashlib
import json
import re
from pathlib import Path
from shutil import copyfile


def verify(root, destination=None):
    manifest = json.loads((root / "data/manifest.json").read_bytes())
    chain = json.loads((root / "data/integrity.json").read_bytes())
    expected = {"index.html", "archive.html", "experiment.html", "read.html", "manuscript.html",
                "manuscript.md", "manuscript.txt", "REQUIREMENTS.md", "README.md",
                "assets/style.css", "assets/reader.js", ".gitattributes", ".github/workflows/deploy.yml",
                "verify_public.py"}
    expected.update(f"data/{key}.json" for key in ("story", "progress", "statistics", "integrity", "models"))
    previous = None
    for index, row in enumerate(chain, 1):
        name = f"installments/{index:04d}.md"
        if (row["filename"], row["installment"], row["previous_installment_hash"]) != (name, index, previous):
            raise ValueError("Public installment chain is out of sequence")
        if not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]) or manifest.get(name) != row["sha256"]:
            raise ValueError("Public installment checksum is inconsistent")
        expected.update({name, f"read-{index:04d}.html"})
        previous = row["sha256"]
    if set(manifest) != expected:
        raise ValueError("Release manifest contains unexpected or missing files")
    expected.add("data/manifest.json")
    actual = set()
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        if name.split("/")[0] == ".git":
            continue
        if path.is_symlink():
            raise ValueError(f"Public repository contains a symbolic link: {name}")
        if path.is_file():
            actual.add(name)
    if actual != expected:
        raise ValueError(f"Unexpected or missing public paths: {sorted(actual ^ expected)}")
    for name, checksum in manifest.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Release checksum mismatch: {name}")
    if destination is not None:
        destination.mkdir(parents=True, exist_ok=False)
        website = expected - {".gitattributes", ".github/workflows/deploy.yml", "verify_public.py"}
        for name in website:
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(root / name, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify the public release and stage the Pages artifact")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--output", type=Path)
    args = parser.parse_args()
    verify(Path(__file__).resolve().parent, args.output)
