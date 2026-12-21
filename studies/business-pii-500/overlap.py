"""Exploratory analysis added after the initial exact-boundary evaluation."""

import json
from collections import Counter
from pathlib import Path

from score import ranges


def overlap(cases, spans):
    result = {
        k: Counter(full=0, partial=0, none=0) for k in ["PERSON", "EMAIL", "PHONE"]
    }
    for case, p in zip(cases, spans, strict=True):
        chars = ranges(p)
        for x in case["expected"]:
            gold = set(range(x["start"], x["end"]))
            result[x["kind"]][
                "full" if gold <= chars else "partial" if gold & chars else "none"
            ] += 1
    assert all(sum(counts.values()) == 300 for counts in result.values())
    return result


if __name__ == "__main__":
    cases = list(map(json.loads, Path("cases.jsonl").read_text().splitlines()))
    d = {
        k: overlap(cases, p)
        for k, p in json.loads(Path("predictions.json").read_text()).items()
    }
    Path("overlap.json").write_text(json.dumps(d, indent=2, sort_keys=True) + "\n")
    print(d)
