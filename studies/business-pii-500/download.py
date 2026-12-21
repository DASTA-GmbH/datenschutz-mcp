"""Fetch the two pinned ONNX models. No model repository Python code required."""

import hashlib
import json
import shutil
import urllib.request
from pathlib import Path


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(folder):
    for name, m in json.loads(Path("models.json").read_text()).items():
        for path, sha in m["files"].items():
            f = folder / name / Path(path).name
            f.parent.mkdir(parents=True, exist_ok=True)
            if f.is_file() and digest(f) == sha:
                continue
            url = f"https://huggingface.co/{m['repo']}/resolve/{m['revision']}/{path}"
            print(name, path, flush=True)
            tmp = f.with_suffix(".part")
            with urllib.request.urlopen(url, timeout=100) as r, tmp.open("wb") as out:
                shutil.copyfileobj(r, out, 1024 * 1024)
            if digest(tmp) != sha:
                raise ValueError(f"Checksum failed for {f}")
            tmp.replace(f)


if __name__ == "__main__":
    import sys

    download(Path(sys.argv[1] if len(sys.argv) > 1 else "models"))
