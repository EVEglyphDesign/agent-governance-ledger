# Agent Governance Ledger

A portable, verifiable compliance instrument for AI-assisted work.

Vendor-neutral. Federated. Public by design. Released to the public domain so that any
operator — an individual consultant, a parish, a non-profit, a small firm — can measure
the cost of governance failures in their AI tooling and carry that measurement across
platforms.

## Purpose

AI vendors report aggregate consumption. They do not report **how much of that
consumption occurred inside the operator's stated governance contract, and how much
occurred outside it.** That distinction is the operator's cost of undisciplined agent
behaviour, and it is currently invisible on every commercial platform.

This repository is the reference implementation of that measurement. It defines a
schema, a logging tool, a rollup, a federated aggregation topology, and a schema
amendment process. It runs against any agent on any platform.

## Design goals

1. **Portability.** The record survives a platform migration without loss.
2. **Verifiability.** Every row is signed and hash-chained. Tampering is detectable.
3. **Federation without a central server.** No push endpoint, no operator-run service,
   no single legal or technical target.
4. **Schema governance by written amendment.** No maintainer, including the original
   publisher, can silently redefine what a row means.
5. **Legibility to a third party.** A reader who has never met the operator can audit
   the ledger, its aggregation, and its provenance from the repository alone.

## Row schema (v1.0)

Canonical schema at [`schema/v1.json`](schema/v1.json). Each row records one agent turn:

| field | type | meaning |
|---|---|---|
| `date` | ISO-8601 UTC | Timestamp of the turn |
| `platform` | string | Vendor identifier (`perplexity`, `claude`, `chatgpt`, `gemini`, …) |
| `session_id` | string | Opaque session identifier from the platform |
| `turn_id` | integer | 1-indexed turn number within the session |
| `model` | string | Best-effort model name; blank if unknown |
| `tokens_in` | integer | Estimated or reported input tokens |
| `tokens_out` | integer | Estimated or reported output tokens |
| `credits` | number | `(tokens_in + tokens_out) × platform_rate` from [`scripts/rates.json`](scripts/rates.json) |
| `inside_contract` | boolean | Whether the turn complied with the operator's governance contract |
| `defect_class` | string | One of `R`, `S`, `I`, `L`, `C`, or blank; see below |
| `reason` | string | Single-line justification |
| `session_hash` | string | SHA-256 of a redacted session stub, optional; enables full-weight aggregation |
| `prev_hash` | string | SHA-256 of the previous row; forms the integrity chain |
| `signature` | string | Sigstore keyless signature over the row payload |

Defect classes: **R** retrieval waste · **S** unconfirmed spend · **I** interrupt over a
free action · **L** link or format breach · **C** canon or contract breach.

When a vendor exposes a real token count, that value replaces the character-based
estimate. The schema does not privilege either source.

## Provenance

Rows are signed with [Sigstore](https://www.sigstore.dev/) keyless signing, tied to a
GitHub or Google identity via short-lived certificates. No long-term private key is
distributed. Signatures are verifiable by any third party using the standard `cosign
verify-blob` command against the row payload and the public Sigstore transparency log.

Every row includes the SHA-256 of the previous row in the same ledger. A break in the
chain is detectable by the rollup script and by the federated aggregator.

## Federation

There is no central push endpoint. The topology is a **federated crawl** rooted in a
public registry:

1. An operator forks this repository and logs rows locally.
2. The operator enrols the fork by opening a pull request against
   [`FORKS.md`](FORKS.md) in the aggregator repository, including a signed
   proof-of-fork.
3. Once merged, a scheduled GitHub Action in the aggregator repository crawls each
   enrolled fork nightly, validates rows against the schema, verifies signatures and
   the hash chain, and publishes a static rollup at the aggregator's Pages site.

The aggregator holds no operator data. It republishes signed rows and computes
aggregate statistics. It can be forked and re-hosted by any third party without loss of
function.

## Trust weighting

Aggregation is two-tier:

- **Evidenced rows** — rows carrying a `session_hash` that the aggregator can spot-check
  against a redacted transcript stub published in the same fork — count at full weight.
- **Unevidenced rows** count at fork weight, a value in `[0, 1]` derived from fork
  age, commit history, and signature validity. Weights are computed openly by the
  aggregator and published alongside the rollup.

Unweighted aggregation is not supported. Spam resistance is a schema property, not a
policy applied after the fact.

## Schema governance

The schema is versioned semantically.

- **Additive changes** (new optional fields, new defect classes, new platform strings)
  increment the minor version. Any maintainer may merge.
- **Breaking changes** (renamed fields, removed fields, changed semantics) increment
  the major version. They require a written amendment landed in the `CHANGES/`
  directory, a fourteen-day public comment window opened as a GitHub issue, and
  approvals from at least three maintainers listed in [`MAINTAINERS.md`](MAINTAINERS.md).

The publisher is one maintainer among several. No maintainer, including the publisher,
can amend the schema alone.

## Usage

Log a turn:

```
python scripts/log_turn.py \
  --platform perplexity \
  --session d8b57a55 \
  --turn 3 \
  --tokens-in 12400 \
  --tokens-out 1800 \
  --inside false \
  --defect R \
  --reason "asked three clarifying questions before reading recent-thread context"
```

Roll up the ledger:

```
python scripts/rollup.py --window 30d
```

The rollup writes [`docs/data.json`](docs/data.json) and prints the operator's
outside-contract burn for the window, together with its share of the platform total
when a baseline is present at [`scripts/platform_baseline.json`](scripts/platform_baseline.json).

The static Pages panel at [`docs/index.html`](docs/index.html) renders the same data
without external dependencies.

## Related instruments

- [`eve-glyph-boot-contract`](https://github.com/EVEglyphDesign/eve-glyph-boot-contract) —
  the governance contract this ledger measures compliance against, and the daily Burn
  Ledger that measures total platform consumption. This repository is orthogonal: it
  measures how much of that consumption was disciplined.

## License

Released to the public domain under [CC0 1.0](LICENSE).

© 2026 EVEglyphDesign. Controlled copy. Key ID `EgD-KEY-2026-07`.
