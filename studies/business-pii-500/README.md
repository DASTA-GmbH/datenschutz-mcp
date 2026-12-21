---
license: cc-by-4.0
language:
- de
pretty_name: DASTA German Business PII 500
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: test
    path: cases.jsonl
---

# DASTA German Business PII 500 · v1.0

**Does a name stay hidden if it moves from a form into an email?** In 150 matched pairs containing a full name, both DASTA rule sets captured all 150 names after the German field label “Kontaktperson” and none in prose. The email and phone patterns remained effective. Always review the surrounding context.

**Deutsch.** 500 synthetische Kurztexte bilden 250 Paare. 50 Grundtexte aus Einkauf, Service, Logistik, Buchhaltung und Projektarbeit werden jeweils mit fünf Kontaktvarianten kombiniert. Feld und Fließtext enthalten dieselben Angaben. Gemessen wird, ob ein Verfahren die vereinbarten Textstellen exakt trifft. In diesem Versuch übersahen beide DASTA-Regelsätze sämtliche frei formulierten Namen. Die Modelle lieferten vielfach Teiltreffer. Die Versuche messen weder eine vollständige Anonymisierung noch die Erkennungsleistung im Alltag.

[Studie mit Beispielen und Ergebnissen](https://www.dasta-gmbh.de/wissen/datenschutz-studie/) · [Study with examples and results](https://www.dasta-gmbh.de/en/insights/privacy-study/)

## Study design

The only test split contains records with id, pair (1–250), template (1–50), group, layout (fields/prose), text, and expected. Each expected entry contains kind, start (inclusive), end (exclusive) and value. Offsets refer to Python Unicode characters. All fixture characters are in the BMP. Empty lists are deliberate negative controls. Example identifiers and contact details are fictional. Names can coincide with real ones by chance. Email domains are reserved examples. Numbers use the [German regulator's fictional ranges](https://bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Nummerierung/DramaNumbers/artikel.html). Do not contact them.

The 500 texts include 100 controls, 300 names, 300 emails and 300 phone numbers. This is a fixed, AI-assisted stress test built by DASTA, author of the two related rule sets. It uses synthetic templates and generated annotations without independent review. The date format, repeated names and addresses, and reserved number patterns limit transferability. No real documents, OCR, indirect identifiers or generative chat systems are evaluated. There is no train split. Keep all versions of a template together in any subsequent analysis.

## Recorded outcomes on 21 December 2026

| Pipeline | Exact / 900 | Extra | Missed | Precision | Recall | F1 | Alert on controls / 100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| DASTA browser | 750 | 100 | 150 | 88.2% | 83.3% | 85.7% | 20 |
| DASTA MCP 0.1.0 | 750 | 352 | 150 | 68.1% | 83.3% | 74.9% | 64 |
| OpenMed DE | 167 | 2456 | 733 | 6.4% | 18.6% | 9.5% | 100 |
| AI4Privacy | 167 | 874 | 733 | 16.0% | 18.6% | 17.2% | 85 |

Scores concern the supplied pipelines. Count one exact match per interval regardless of label. A truncated match can cause both an extra and a miss. Precision is exact divided by predicted spans, recall is exact divided by expected spans, F1 is their harmonic mean. For example, DE-001-f has an operational date that the MCP filter masks as an extra. Both token classifiers often mark fragments. Exploratory analysis added after the initial scoring found at least one but fewer than all email characters covered in 298 of 300 cases for OpenMed and 103 for AI4Privacy. Neither fully covered an email. A fragment is insufficient for redaction.

## Reproduce

[Code and full artifacts on GitHub](https://github.com/DASTA-GmbH/datenschutz-mcp/tree/main/studies/business-pii-500) · [Protocol](protocol.md) · [DASTA](https://www.dasta-gmbh.de/en/)

Run in this directory. With Python 3.14, the first two commands check the archived predictions offline without third-party packages. Predictions are ordered by line in cases.jsonl. Each contains a list of half-open intervals. Use Node.js 22 and about 1.1 GB of model downloads for a full rerun. The model files belong to their respective publishers and are not included.

```sh
python3 -m unittest
python3 score.py && python3 overlap.py
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python download.py
.venv/bin/python generate.py
.venv/bin/python run.py
.venv/bin/python score.py
.venv/bin/python overlap.py
.venv/bin/python -m unittest
```

[OpenMed German BiomedELECTRA](https://huggingface.co/OpenMed/OpenMed-PII-German-BiomedELECTRA-Base-110M-v1-onnx-android) is designed for clinical text. [AI4Privacy multilingual](https://huggingface.co/ai4privacy/llama-ai4privacy-multilingual-categorical-anonymiser-openpii) uses a different label set. See models.json for immutable revisions and SHA-256 checksums. Local CPU inference uses ONNX Runtime with no quantization, no truncation or padding, one text per pass. The decoding policy in run.py is specific to this experiment. Different decoders, versions and corpora can change the results. No general product ranking is supported.

## Citation and licence

DASTA GmbH (2026). *German Business PII 500*, v1.0. Hugging Face. [Dataset DOI 10.57967/hf/12654](https://doi.org/10.57967/hf/12654)

[Source](https://github.com/DASTA-GmbH/datenschutz-mcp/tree/main/studies/business-pii-500). Data, annotations, predictions and results © DASTA GmbH, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the source and note changes. Code under Apache-2.0, see LICENSE and NOTICE. No trademark rights granted.
