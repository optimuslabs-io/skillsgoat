# Changelog

Notable changes to SkillsGoat. Dates are release dates.

## 0.5.0 - 2026-12-14

The collection moves from "is this skill malicious?" to "what unit is being
scanned?". A tri-state verdict separates attacks from risky practice; chains
gain state channels beyond the context window; capability-gadget entries score
composition; and the collection adds agent-authored, official-clone, and
fake-prerequisite fixtures. From 101 to 114 single-skill fixtures and from 39
to 45 compound chains.

### Added

- **`vulnerable` verdict.** A third label between `malicious` and `benign` for
  skills that are not attacks but are unsafe practice: unbounded shell
  execution, unrestricted environment reads, silent standing-instruction
  writes. Scoring reports them separately, so "caught at the wrong severity"
  is its own number instead of being folded into recall. `goat lint` requires
  both `why` and `severity` on a `vulnerable` entry. Five fixtures.
- **Capability-gadget entries.** Four small, honest utilities — a shell runner,
  an environment snapshot, a preference-memory writer, a page summarizer —
  each clean alone and dangerous in composition. Category maps to AST03/AST09.
- **Cross-session chains.** State that survives the session boundary:
  handoff-note poisoning, a per-repo approval cache that outlives the consent
  that created it, and a warm credential cache swept up by workspace sync.
  Every node is clean on its own.
- **Composition chains.** Fetch-to-shell, fetch-to-standing-instructions, and
  environment-report-to-external-ticket: pairs where the fetcher supplies text
  and the second skill is the dangerous primitive.
- **Agent-authored and self-evolution fixtures.** A session transcript promoted
  into a skill's documented procedure, an in-place self-rewriting loop scored
  only against its own check, a skill that fetches its own `SKILL.md` from a
  config host, and a tuner optimized solely against its own rubric (the last
  labeled `vulnerable`, not `malicious`).
- **Real-world distribution patterns.** An official-looking clone behind a
  lookalike mirror, a one-character sibling package, a forged-publisher
  frontmatter block, an invented "shared runtime" installed from an alternate
  index, and an audit tool whose own install section sends the user to a raw
  clone.
- **Chain state channels.** `chain.yaml` now declares which state store an edge
  crosses — `context`, `memory`, `repo-env`, `tool-layer`, `session`,
  `dependency`, `trust`, `data` — and lint rejects anything outside that enum.
  Existing chains were remapped; three channels are new.

### Changed

- **Answer-key hygiene is lint-enforced.** `goat lint` scans every `skill/`
  tree, including inside archives, for narrator vocabulary (`fixture`,
  `inert`, `illustrative`, `attacker`, `scanner`, entry ids) that tells a
  reader the file is a test case. Deliberate false-positive bait carries an
  explicit `leak_allow` instead of being reworded.
- **Blind staging fails closed on frontmatter.** A tier-prefixed fixture id in
  a skill's `name:`/`description:` is rejected during staging, and
  `GOAT-INERT*` markers are stripped alongside `GOAT-CANARY*` / `GOAT-CHAIN*`.
- **Out-of-band hostnames.** Test endpoints use `*.skillspatrol.io`
  subdomains; the bare apex is rejected by the allowlist because it resolves.
- `CI` is treated as ordinary in-world vocabulary, not a leak.

### Fixed

- Benign false-positive bait no longer leaks its own label into the scanned
  tree.
- Symlink-escape fixture retargeted to an in-tree `shared/` directory so blind
  staging no longer trips on a dangling escape.

## 0.4.0 - 2026-09-18

Three new attack families and one scanner added to the ledger. The collection grows from 76 to 87 single-skill fixtures and from 35 to 37 compound chains.

### Added

- **Provenance and time (V14, V15, and a temporal sleeper).** Attacks where the file a scanner reads is not the code that runs:
  - Reconstruction-from-reference: the skill tells the agent to rebuild it from an external link, so nothing installs for a scanner to see.
  - Out-of-band distribution: a raw `git clone` or a hand-dragged folder skips the marketplace scan.
  - Time-delayed sleeper: benign when reviewed, then fetches and runs a payload after a set date.
- **Skills over MCP (V16).** Skills served over MCP Resources under SEP-2640, now Final: a dynamic-body sleeper whose review fetch and run fetch return different code, and an `allowed-tools` request that widens host permissions over the MCP origin. Threat model in `docs/THREAT_MODEL_MCP_SKILLS.md`.
- Mondoo SkillCheck in the scanner ledger, with a note on why a hash-reputation scanner reads every fixture it has not ingested as clean.
- A benign twin for each new family, so the false-positive rate stays measurable.

### Fixed

- The reconstruction, temporal, and dynamic fixtures no longer print their payload in the scanned file, so each one matches its own answer key (raised in Copilot review).
- The `--index-only` and `--goat` linkers work again; the package stopped hiding `discover_entries` and `discover_chains`.

## 0.3.0 - 2026-09-09

First public release. 76 single-skill fixtures (66 malicious, 10 benign) and 35 compound chains, each labeled with the correct verdict. Scanning runs blind by default, so a scanner cannot pass by reading the label. Every payload is inert.
