---
license: cc-by-4.0
language:
- de
pretty_name: DASTA German Business Text Masking Pilot
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: test
    path: cases.jsonl
---

# DASTA · German business text masking pilot v1.0

Thirty fictional German messages, ten each from purchasing, service and internal notes. The task is to mask **exact text spans**, keeping product references and transaction dates intact. The 28 expected spans include repeated occurrences. Names, organisations and numbers are fabricated examples. Use for regression testing only. Do not call numbers or contact addresses.

## Reproduce

Use Python 3.12+, Node.js 22 and a clean checkout of [datenschutz-mcp](https://github.com/DASTA-GmbH/datenschutz-mcp) with the 0.1.0 detector. From its root install the project into a virtual environment using `python -m pip install .`. In the folder containing this file run `python score.py`. This replaces results.json. The script runs the browser rules copied from [Text Privacy Check](https://www.dasta-gmbh.de/en/insights/text-privacy-check/) on 21 December 2026 and the Python filter in-process. No server, model or external API is used during scoring.

The expected array identifies [start, end) character offsets, values and illustrative kinds. All fixtures use BMP characters so Python and JavaScript indices agree. Labels do not affect scoring. Exact intervals count once. An overlong match counts as one missed boundary and one extra prediction. Precision = exact / all predictions. Recall = exact / all expected spans. Only the four terms in terms.json are added in the custom runs. These terms were deliberately chosen for this dataset. Category counts and case-level differences are in results.json.

| Configuration | Exact | Extra | Missed | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| Browser | 18 | 3 | 10 | 85.7% | 64.3% |
| Browser with terms | 25 | 4 | 3 | 86.2% | 89.3% |
| MCP filter | 18 | 4 | 10 | 81.8% | 64.3% |
| MCP filter with terms | 25 | 5 | 3 | 83.3% | 89.3% |

[Compare exact, extra and missed spans across all four runs](https://www.dasta-gmbh.de/en/insights/text-masking-benchmark/)

## Interpretation · Deutsch

In 30 synthetischen Geschäftstexten sind 28 Stellen markiert. Gezählt wird nur eine exakte Übereinstimmung der Grenzen. In DE-15 wird zusätzlich die Bitte um Rückruf maskiert, in DE-28 ein Leerzeichen. Der frei genannte Name in DE-23 bleibt lesbar. Die vier vorab bekannten Begriffe erhöhen die Trefferzahl, führen aber in DE-25 zu einem zusätzlichen Teiltreffer im Produktnamen. Beide Filter verwenden ähnliche Regeln. Die Stichprobe ist klein, gezielt konstruiert und nicht unabhängig annotiert. Die Ergebnisse sind kein Nachweis einer vollständigen Anonymisierung. [Browserwerkzeug](https://www.dasta-gmbh.de/wissen/datenschutz-check/)

This is a small, deliberately challenging, AI-assisted fixture set with a single annotation scheme, no independent annotation review and related detection rules. It is not representative of a population, an anonymity guarantee or a general product ranking. Review every document manually.

[Exakte, zusätzliche und verfehlte Treffer der vier Testläufe vergleichen](https://www.dasta-gmbh.de/wissen/datenschutz-benchmark/)

## Attribution

Data (cases.jsonl, terms.json, results.json) © 2026 DASTA GmbH, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite “DASTA German Business Text Masking Pilot v1.0, DASTA GmbH, 2026”, link to the dataset and licence, and identify changes. Code under Apache-2.0 (LICENSE).
