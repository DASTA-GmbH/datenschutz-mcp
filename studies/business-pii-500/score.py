"""Recompute results with only the Python standard library."""

import json
from collections import Counter
from pathlib import Path

from generate import generate


def ranges(spans):
    return {i for a, b in spans for i in range(a, b)}


def score_one(c, p):
    expected = {(x["start"], x["end"]): x["kind"] for x in c["expected"]}
    truth = set(expected)
    actual = set(map(tuple, p))
    assert len(actual) == len(p) and all(
        0 <= a < b <= len(c["text"]) for a, b in actual
    )
    coverage = ranges(actual)
    result = Counter(
        texts=1,
        targets=len(truth),
        tp=len(truth & actual),
        fp=len(actual - truth),
        fn=len(truth - actual),
        exact_texts=int(truth == actual),
        controls=int(not truth),
        control_alerts=int(not truth and bool(actual)),
        positive_texts=int(bool(truth)),
        all_covered=int(bool(truth) and ranges(truth) <= coverage),
        masked_non_target_characters=len(coverage - ranges(truth)),
    )
    for span, kind in expected.items():
        covered = ranges([span]) <= coverage
        result["covered"] += int(covered)
        result[kind + "_covered"] += int(covered)
        result[kind + "_targets"] += 1
        result[kind + "_tp"] += int(span in actual)
    return result


def summary(items):
    n = Counter()
    for x in items:
        n.update(x)
    tp = n["tp"]
    for label, num, den in [
        ("precision", tp, tp + n["fp"]),
        ("recall", tp, tp + n["fn"]),
        ("f1", 2 * tp, 2 * tp + n["fp"] + n["fn"]),
    ]:
        n[label] = round(num / den, 8) if den else None
    return dict(n)


def report(cases, pred):
    rows = [score_one(c, p) for c, p in zip(cases, pred, strict=True)]
    data = {"total": summary(rows)}
    for group in ("layout", "group"):
        data[group] = {
            v: summary(r for r, c in zip(rows, cases) if c[group] == v)
            for v in sorted({c[group] for c in cases})
        }
    data["paired_exact_texts"] = dict(
        Counter(
            ("both", "fields_only", "prose_only", "neither")[
                (1 - b["exact_texts"]) + 2 * (1 - a["exact_texts"])
            ]
            for a, b in zip(rows[::2], rows[1::2])
        )
    )
    return data


def verify(cases):
    assert cases == list(generate())
    assert len({c["id"] for c in cases}) == len({c["text"] for c in cases}) == 500
    assert Counter(c["group"] for c in cases).most_common()[-1][1] == 100
    assert len({c["template"] for c in cases}) == 50
    assert sum(not c["expected"] for c in cases) == 100
    assert Counter(x["kind"] for c in cases for x in c["expected"]) == {
        "PERSON": 300,
        "EMAIL": 300,
        "PHONE": 300,
    }
    for a, b in zip(cases[::2], cases[1::2], strict=True):
        assert a["pair"] == b["pair"] and (a["layout"], b["layout"]) == (
            "fields",
            "prose",
        )
        assert sorted((x["kind"], x["value"]) for x in a["expected"]) == sorted(
            (x["kind"], x["value"]) for x in b["expected"]
        )
    for c in cases:
        assert all(ord(ch) <= 65535 for ch in c["text"])
        end = 0
        for x in c["expected"]:
            assert (
                c["text"][x["start"] : x["end"]] == x["value"]
                and end <= x["start"] < x["end"]
            )
            end = x["end"]


if __name__ == "__main__":
    cases = list(map(json.loads, Path("cases.jsonl").read_text().splitlines()))
    verify(cases)
    predictions = json.loads(Path("predictions.json").read_text())
    assert set(predictions) == {"mcp", "browser", "ai4privacy", "openmed"}
    results = {name: report(cases, pred) for name, pred in predictions.items()}
    for key, r in results.items():
        print(key, r["total"], r["paired_exact_texts"])
        print([(k, v["tp"], v["PERSON_tp"]) for k, v in r["layout"].items()])
    Path("results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    )
