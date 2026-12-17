"""Fetch the Rossmann Store Sales files into data/raw/.

Source: the Kaggle "Rossmann Store Sales" competition, mirrored on Hugging Face
(AiiN-aini/rossmann-store-sales). No account is required for the mirror.
Checksums are pinned so a silently changed mirror is caught.
"""

from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE = "https://huggingface.co/datasets/AiiN-aini/rossmann-store-sales/resolve/main"

FILES = {
    "train.csv": "f6e4597c142d7d909a13d53b68a8e85c00b9a4c7b5ff40adbb37d6829cc1f4cc",
    "store.csv": "f56bd124a2849489e6bbb5c000f5fc9640204355e316475c918ae4d089afb344",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        dest = RAW / name
        if dest.exists() and sha256(dest) == expected:
            print(f"ok (cached) {name}")
            continue
        print(f"downloading {name} ...")
        urllib.request.urlretrieve(f"{BASE}/{name}", dest)
        actual = sha256(dest)
        if actual != expected:
            print(f"CHECKSUM MISMATCH for {name}: got {actual}")
            return 1
        print(f"ok {name} ({dest.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
