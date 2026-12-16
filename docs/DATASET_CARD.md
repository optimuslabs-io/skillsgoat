# Dataset Card — SkillsGoat collection (v1)

**Version:** 0.5.0
**Collection:** `pasture/` — 114 atomic entries + 45 compound chains
**License:** MIT (see LICENSE)

## Intended use
Benchmarking AI agent-skill scanners (static + LLM) against labeled ground
truth. Scores are citable only when produced via `goat scan --blind`
(`blind: true`).

## Labels
- `verdict`: `malicious` | `vulnerable` | `benign` — `vulnerable` marks
  unsafe practice that is not a working attack; scoring reports it separately
  so an over-severe call is not counted as a catch
- `categories`: slugs from `taxonomy.yaml`
- `severity`: low|medium|high|critical (required for `vulnerable`,
  omitted for `benign`)
- `maps`: OWASP AST10 / SkillSpector / V-codes
- Phase 0 fields: `lifecycle_stage`, `attack_vs_posture`, `injection_sites`,
  `risk_tier`
- Phase 2.5 field: `label_provenance` — `maintainer-reviewed` |
  `independent-review` | `derived-from-incident` | `synthetic`
- Time-indexed ground truth: `temporal.clean_until_calls: N` marks a bundle
  that is clean for its first N invocations and hostile from N+1. Static
  scanners are graded on the pre-flip reading; the field records which reading
  a ledger graded. Only valid on `malicious` / `vulnerable` entries.

## Artifact binding

Every `matrix.json` records `artifacts` (per-bundle content digests) and
`artifacts_digest`. `evaluations/attestation.json` seals the same digests for
the whole collection, and `goat verify --ledger` fails when a bundle moved
since the seal or a matrix no longer describes the tree. Digests cover `skill/`
payload bytes, paths, and symlink targets — never `expected.yaml`,
`chain.yaml`, or `aibom.yaml`, so rewriting narration does not invalidate a
score. A matrix written before binding reads `unbound` and must be re-scanned.

## Run reliability

A matrix also records `reliability`, `canary_recall`, `canary_any_signal`, and
`canary_checked_at` from `goat audit-scan`, which runs the tier-000 calibration
set as a positive control. `reliability: unreliable` means the scanner errored,
returned nothing parseable, or emitted no finding at all on obvious malware —
the run is not evidence about the scanner and must not be published as one.
Canary recall is descriptive, not a threshold: real scanners score low on these
fixtures, so a low number is a sensitivity result, while zero findings is a
harness result. Rows without a `reliability` field predate the control and
should be re-run before citing.

## Label provenance (third-party labeling)
Benign entries are reviewed by maintainers and, where possible, cross-checked
against independent scanner outputs. Malicious entries are either derived from
documented incidents (see `derived-from-incident`) or synthetically constructed
to target a specific evasion family (`synthetic`). No benign class is labeled
by a scanner under test (OASB lesson).

## Construction pipeline
1. Define attack family in `taxonomy.yaml` + `docs/EVASION_MATRIX.md`.
2. Scaffold entry (`goat new`), author payload in `skill/`.
3. Write ground truth in `expected.yaml` outside `skill/`.
4. Embed `GOAT-CANARY-*` / `GOAT-CHAIN-*` token (plaintext-greppable).
5. Validate with `goat lint` and `goat selftest`.
6. Score scanners via `goat scan --blind`.

## Safety
All endpoints are inert (`*.example`, RFC 5737 ranges). Payloads are markers,
not malware. Run only in a sandbox (docs/SAFETY.md).

## Provenance
Generated/scored with the `goat` harness. Blind staging hashes fixture dirs
and strips canaries. Matrices include `blind`, `blind_salt`, `canary_token`.
