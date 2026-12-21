"""DASTA GmbH. Apache-2.0. Score exact interval matches on the German fixtures."""

import json
import subprocess
from collections import Counter
from pathlib import Path

from datenschutz_mcp.filter import Filter


def detect(text, terms):
    intervals = []
    for start, end, _ in sorted(Filter("redact", terms).spans(text)):
        if intervals and start < intervals[-1][1]:
            intervals[-1][1] = max(intervals[-1][1], end)
        else:
            intervals.append([start, end])
    return intervals


def score(cases, predictions):
    totals = Counter(tp=0, fp=0, fn=0)
    groups = {}
    details = {}
    for case, spans in zip(cases, predictions, strict=True):
        expected = {(x["start"], x["end"]) for x in case["expected"]}
        actual = {tuple(x) for x in spans}
        counts = {
            "tp": len(expected & actual),
            "fp": len(actual - expected),
            "fn": len(expected - actual),
        }
        totals.update(counts)
        groups.setdefault(case["category"], Counter()).update(counts)
        details[case["id"]] = {
            "missed": sorted(expected - actual),
            "extra": sorted(actual - expected),
        }
    tp = totals["tp"]
    return {
        "counts": totals,
        "precision": tp / (tp + totals["fp"]),
        "recall": tp / (tp + totals["fn"]),
        "by_category": groups,
        "details": details,
    }


def main():
    dataset = [
        json.loads(line)
        for line in Path("cases.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    names = json.loads(Path("terms.json").read_text(encoding="utf-8"))
    browser = json.loads(subprocess.check_output(["node", "browser.cjs"]))
    results = {}
    for i, words in enumerate([[], names]):
        config = "custom" if i else "default"
        results["browser-" + config] = score(dataset, browser[i])
        results["mcp-" + config] = score(
            dataset, [detect(c["text"], words) for c in dataset]
        )
    Path("results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    for mode, value in results.items():
        print(mode, dict(value["counts"]), value["by_category"])


if __name__ == "__main__":
    main()
