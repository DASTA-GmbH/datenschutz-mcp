# Mask sensitive text locally before AI review

Try six fictional German business messages in self-hosted n8n. Replace repeated emails, customer identifiers, IP addresses and locally configured phrases with placeholders. Compare five drafts with one held message and see why a missing match is a reason to stop.

## How to use
Import DASTA-n8n-Masking.json into a blank workflow with JavaScript Code nodes enabled. Run the manual trigger and inspect Prepare manual review. Add Kim Testfall to the terms array in Mask local text and rerun. The fourth message should now contain a placeholder.

## Scope
No credentials, external services or AI models required. Use fictional data only. Review each draft manually. Rules may miss names even when they mask other values. Nothing is sent or automatically approved. Original inputs can remain visible in n8n.

## Attribution
The six synthetic examples are adapted from DASTA German Business Text Masking Pilot v1.0, DASTA GmbH, 2026 (CC BY 4.0). See NOTICE for the source and selections.
