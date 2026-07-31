# Enrolled Forks

Each row is one enrolled operator ledger. The nightly aggregator crawls this list,
validates rows against [`schema/v1.json`](schema/v1.json), verifies Sigstore signatures
and the hash chain, and publishes a merged rollup.

To enrol a fork, open a pull request adding a row below. Include:

1. The raw URL to your `registry/BOOT-COMPLIANCE.md`.
2. The raw URL to your public identity (a GitHub profile or a Sigstore-verifiable
   identity claim).
3. A signed proof-of-fork: `cosign sign-blob` output over the string
   `enrol:<your-ledger-url>:<utc-date>`.

| enrolled | ledger_url | identity_url | proof |
|---|---|---|---|
| 2026-07-27 | https://raw.githubusercontent.com/EVEglyphDesign/agent-governance-ledger/main/registry/BOOT-COMPLIANCE.md | https://github.com/EVEglyphDesign | genesis |
