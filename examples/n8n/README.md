# Mask sensitive text locally in n8n

[Deutsch](README.de.md) · [Workflow JSON](DASTA-n8n-Masking.json) · [Expected output](results.json) · [Pilot dataset](https://huggingface.co/datasets/Dasta-GmbH/german-business-text-masking)

Try a local review step before sharing a message with an AI tool. Use self-hosted n8n with JavaScript Code nodes enabled. Tested offline with n8n 3.5.6. No API key, model, MCP process or community nodes are required. The template runs manually and has no outbound step.

1. Import the JSON into an empty test workflow. Run it manually.
2. Open **Prepare manual review** and inspect the six items in JSON view. Compare the first two with the fictional inputs in **Six sample messages**.
3. In **Mask local text**, add `'Kim Testfall'` to the `terms` array. Run again. The fourth item now contains `Freigabe durch [CUSTOM_1] aus dem Lager.` instead of a hold.

| Input | Result before editing |
|---|---|
| 1 · DE-09 | Two occurrences of the same address become `[EMAIL_1]` |
| 2 · DE-13 | A configured name and an email are replaced |
| 3 · DE-18 | The project name is masked and error E48 remains visible |
| 4 · DE-23 | No known pattern, so HOLD returns no text |
| 5 · DE-07 | The labelled customer number becomes `[ID_1]` |
| 6 · DE-29 | An email and IPv4 address are masked |

[Try a custom term and check the fourth message again](https://www.dasta-gmbh.de/en/insights/n8n-data-masking/)

## What the status means

Five REVIEW drafts, eight replacements and one HOLD. Every item has `approved: false`. REVIEW is a draft that someone must inspect. HOLD omits the text when no pattern matches, the input is invalid or scanning fails. There is no approval action. Never forward the results to an AI service automatically. An unlisted name can remain visible next to a masked email. A project term can remove part of a public product name.

The code adapts the benchmark's JavaScript rules. It does not call the Python MCP filter or implement the MCP server's approval protocol. It checks common email, phone, IP and DE/AT/CH IBAN patterns, labelled fields and literal terms. Detection is heuristic. Identical matches of one type share a placeholder inside a message. Numbering restarts for each item. No lookup table is returned.

## Test boundaries

Use only synthetic text. To customise the exercise, edit the sample array or pass items with a string in `json.text` directly to **Mask local text**. The limit is 100 messages per run and 8,000 UTF-16 code units per text. Configure up to 32 literal terms of 1–128 code units. Invalid configuration or excessive batch size stops the run. Extra fields and attachments are excluded from the final output.

Original inputs remain visible in the editor and can exist in execution data, logs, backups or pinned data. Check retention and access controls on the host. A local workflow runs on the n8n host. Importing it into a cloud instance sends inputs to that host.

Run `node check.cjs` with Node.js 22 on a trusted copy. The test executes the embedded JavaScript. In the repository it also checks all 30 pilot cases. See [NOTICE](NOTICE) for example attribution (CC BY 4.0) and [LICENSE](LICENSE) for code (Apache-2.0).
