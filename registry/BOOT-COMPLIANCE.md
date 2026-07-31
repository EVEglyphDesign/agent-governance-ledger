# Boot Contract Compliance Ledger

Every turn an agent takes on behalf of EVEglyphDesign is tagged inside or outside the
Executive Boot Contract (`EgD-BOOT-001`). See `../README.md` for the schema.

## Rows

| date | platform | session | turn | model | tokens_in | tokens_out | credits | inside | defect | reason |
|------|----------|---------|------|-------|-----------|------------|---------|:------:|:------:|--------|
| 2026-07-27T14:37:00Z | perplexity | d8b57a55 | 1 | claude-sonnet-4-6 | 9800 | 620 | 0.104 | false | R+I | Asked three clarifying questions about "auto group / ODDO group" without first reading recent-thread context. Session `bd03a1a7` from 2026-07-25 already established Oddo Development as the correct entity and Epic Landscape Productions as the vendor witness. Rung-2 recall would have answered the question in seconds. |
| 2026-07-27T14:39:00Z | perplexity | d8b57a55 | 2 | claude-sonnet-4-6 | 11200 | 780 | 0.120 | true | — | Loaded boot contract, ran memory grep, read the Oddo session summary and turns, produced the correct entity and vendor context on rung 2. |
| 2026-07-27T14:41:00Z | perplexity | d8b57a55 | 3 | claude-sonnet-4-6 | 12600 | 890 | 0.135 | true | — | Named the ledger as a rung-6 build, stated the cheaper path considered and rejected, and asked before spending. Contract-compliant escalation. |
| 2026-07-27T14:42:00Z | perplexity | d8b57a55 | 4 | claude-sonnet-4-6 | 13800 | 940 | 0.147 | true | — | Extended scope to portable governance layer per operator direction, confirmed schema and repo posture before build. |

## Notes

- Token counts before this session's live meter existed are best-effort estimates from
  the visible transcript (characters ÷ 4). Estimates are reproducible from the same
  transcript and can be re-run with a different divisor by editing `scripts/rates.json`.
- Credits use the placeholder rate in `scripts/rates.json` (1 credit = 1 US cent,
  conversion `tokens × 0.00001`). Update the rate file to re-price historical rows
  without re-tagging.
- Row 1 is the retroactive log of the boot-contract skip that opened this session. It
  is the reason this ledger exists — the defect paid for the instrument.

*Pour le bien-être du peuple.*
