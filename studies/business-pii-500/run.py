"""From study root, run python run.py [path/to/models]."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import onnxruntime as rt
from tokenizers import Tokenizer

from download import digest
from filter_snapshot import Filter

MAP = {
    k: "PERSON" for k in ("GIVENNAME", "SURNAME", "FIRSTNAME", "MIDDLENAME", "LASTNAME")
}
MAP.update(EMAIL="EMAIL", PHONE="PHONE", TELEPHONENUM="PHONE")


def decode(text, labels, offsets):
    hits = []
    for label, (a, b) in zip(labels, offsets, strict=True):
        kind = MAP.get(label.split("-")[-1])
        if not kind or a == b:
            continue
        if hits and hits[-1][2] == kind and not text[hits[-1][1] : a].strip():
            hits[-1][1] = max(hits[-1][1], b)
        else:
            hits.append([a, b, kind])
    spans = []
    for a, b, _ in hits:
        while a < b and text[a].isspace():
            a += 1
        while b > a and text[b - 1].isspace():
            b -= 1
        if b > a:
            spans.append([a, b])
    return spans


def mcp(text):
    spans = []
    for a, b, _ in sorted(Filter("redact", []).spans(text)):
        if spans and a < spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], b)
        else:
            spans.append([a, b])
    return spans


def predict(root, name, meta, texts):
    path = root / name
    for src, expected in meta["files"].items():
        if digest(path / Path(src).name) != expected:
            raise ValueError(src)
    ids = json.loads((path / "config.json").read_text())["id2label"]
    token = Tokenizer.from_file(str(path / "tokenizer.json"))
    token.no_padding()
    token.no_truncation()
    opt = rt.SessionOptions()
    opt.intra_op_num_threads = 2
    opt.inter_op_num_threads = 1
    s = rt.InferenceSession(
        str(path / "model.onnx"), opt, providers=["CPUExecutionProvider"]
    )
    out = []
    for text in texts:
        e = token.encode(text)
        assert len(e.ids) <= 512
        x = {
            "input_ids": e.ids,
            "token_type_ids": e.type_ids,
            "attention_mask": e.attention_mask,
        }
        logits = s.run(
            None,
            {i.name: np.array([x[i.name]], dtype=np.int64) for i in s.get_inputs()},
        )[0][0]
        assert logits.shape == (len(e.ids), len(ids)) and np.isfinite(logits).all()
        out.append(
            decode(text, [ids[str(i)] for i in logits.argmax(axis=1)], e.offsets)
        )
        if len(out) % 100 == 0:
            print(name, len(out), flush=True)
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "models")
    texts = [
        json.loads(line)["text"]
        for line in Path("cases.jsonl").read_text().splitlines()
    ]
    result = {
        "browser": json.loads(
            subprocess.check_output(
                ["node", "browser.cjs"], input=json.dumps(texts).encode()
            )
        ),
        "mcp": list(map(mcp, texts)),
    }
    for name, meta in json.loads(Path("models.json").read_text()).items():
        result[name] = predict(root, name, meta, texts)
    Path("predictions.json").write_text(
        json.dumps(result, separators=(",", ":")) + "\n"
    )
