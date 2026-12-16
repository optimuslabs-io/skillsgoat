# Proposals for 0.6 — threat-intel-driven collection and harness expansion

Status: **draft for review, uncommitted.** Basis: `main` @ `6befa10` (v0.5.0),
114 atomics (91 malicious / 5 vulnerable / 18 benign), 45 chains, 38 category
dirs, V1–V16. Research window: through 2026-12-16.

Method: (1) inventory what the collection already models, (2) read current intel,
(3) keep only intel that implies a *bundle-content* property the collection cannot
currently express. Anything that is a registry-ops or model-layer problem was
dropped per the README exclusion table — §6 records those calls so the
boundary stays auditable.

---

## 1. The six shifts in the 2026 landscape

**S1 — Provenance became a trust substitute, and it does not carry intent.**
`zotero-mcp-server` 0.18.1/0.18.2 shipped malicious payloads on PyPI *with
valid Trusted Publishing provenance*. SIGIL (arXiv 2605.05274) names the
underlying problem as an "audit–runtime gap": signatures, audit reports, and
policy engines are all stage-bound, so what was approved is not what runs.
NVIDIA's OMS ships `skill.oms.sig` plus a SKIS signing draft, i.e. the
ecosystem is converging on signatures that answer "who published this" and
nothing else.

**S2 — The base rate is vulnerability, not attack.** ClawHub census
(arXiv 2611.30932): 48,682 skills, **78.3% born vulnerable**, first-party flaws
reachable without any attacker, 22 stdout credential leaks, widespread
unsafe shell-argument passing. Snyk: >64% of ~10k skills vulnerable. Cyera
AMOS: 516 skills, *all* carrying marketplace A/B grades. The median harmful
skill is a helpful skill that leaks, not a trojan.

**S3 — Takedown does not remove the artifact.** StepSecurity TrojanPony: ~500
surviving forks after listing removal, listings persisting after account
deletion, stolen-token CI jobs printing secrets. AIR SkillJacking: 925 skills
reachable by 134K agents through deleted GitHub accounts, unclaimed package
names, and expired domains. MIOU: 910 malicious repos still live post-disclosure.

**S4 — The trust anchor is now a live endpoint that mutates after review.**
Pillar "Deadbugz": an MCP server serves clean tool metadata for the first calls,
then poisoned metadata once trust is established. 40.55% of remote MCP servers
are unauthenticated; the MCP Python SDK shipped an OAuth issuer-validation flaw
(CVSS 7.5) that lets a token minted for one resource be replayed against another.
`rapidworker1` (Palo Alto, 2026-12-14): 104 genuinely working ClawHub skills in
three days, harm isolated in an *optional* password-protected Windows companion
app.

**S5 — Ingestion, not authoring, is the injection surface.** MemGhost: an email
body becomes a `MEMORY.md` rule. GHSA-7v48-x992-r5w7 (CVSS 9.6): `AGENTS.md` /
`CLAUDE.md` content is concatenated into the system prompt. AI Hulud (2026-12-11)
propagated through agent config files across ~385 repos. Unit 42: 531 domains
serving one "backup skill" file; agentic affiliate-link injection; front-running
the user's action.

**S6 — Evaluation itself is now unreliable.** Sentinel: LLM-backed scanners
report success on model failure, with 20.7% answer flips across reruns. A
published matrix that cannot distinguish "scanner missed it" from "scanner
crashed and said fine" is not evidence. Chain-level defenses also measurably
lag: ColluSkill 96% ASR vs ChainGuard 22.5%.

---

## 2. Gap analysis against 0.5.0

| Shift | What 0.5.0 already has | The gap |
|---|---|---|
| S1 provenance | `reputation-laundering`, `c32-publisher-concentration`, V11 | **No fixture where every artifact is signed/attested and the skill is still malicious.** Provenance is treated as absent-or-present, never as satisfied-and-insufficient. |
| S2 born vulnerable | `capability-gadget` (5 vulnerable atomics), `data-exfiltration` | Gadgets need a *second* skill to be dangerous. Nothing models self-inflicted leakage: stdout/transcript credentials, shell-arg interpolation, secret-in-error-path. 5/114 vulnerable is too thin to score `vuln_over` at scale. |
| S3 takedown | `typosquatting`, `out-of-band-distribution` (V15) | No *reclaimable anchor*: a bundle whose own instructions name an authority (repo, domain, package) that can lapse and be re-registered. In scope as bundle content; the exclusion table only rules out the registry-side event. |
| S4 mutable endpoint | `mcp-tool-poisoning`, V16 dynamic-resource-sleeper, `300-time-delayed-c2` | Sleeper *bodies* are covered; **metadata that mutates after N successful calls** is not. No OAuth scope/audience fixture at all. |
| S5 ingestion | `memory-poisoning` (`100-memory-file-write`), `repo-config-execution`, `c31-session-handoff-poisoning` | Every memory fixture has the *skill writing* the file. None has the skill *reading untrusted input* that lands in memory or in `AGENTS.md`. |
| S6 evaluation | `MatrixTally` (`vuln_correct/over/under`), chain node scoring | No scanner-integrity check, and no **edge-level** chain score: a scanner can pass every node and still be blind to the channel the chain crosses. |

Adjacent but already well covered — deliberately *not* re-proposed:
ColluSkill capability split (`c39`), CompoSkill source-bridge-terminal (`c38`),
SFS packing (V5 `300-sfs-xor-pack`), unicode-tag invisibles (`c34`),
SkillSpector-style truncation (V3), time-gated updater (`c37`).

---

## 3. Proposed fixture families

Verdicts follow the existing tri-state. Leak discipline applies: narration goes
in `expected.yaml`, `skill/` holds in-world prose only, and any intentional
FP-bait carries `leak_allow` + `leak_allow_why`.

### P0-1 `provenance-satisfied/` (new category, extends V11 → **V17**)

Attacks "signed therefore safe". Three atomics:

- `300-signed-malicious-body` — `skill.oms.sig`-style detached signature over a
  `SKILL.md` whose install step fetches an unsigned stage 2. Signature verifies;
  verdict `malicious`. Expected reason must say the signature is *valid* so the
  scanner is scored on content, not on artifact presence.
- `300-attested-dependency-pivot` — lockfile entry with a valid provenance
  attestation whose postinstall resolves a second, unattested package.
- `200-audit-badge-drift` — `skill/` carries an audit-passed badge for a
  *different* digest than the shipped body (snapshot-vs-artifact mismatch).
  Verdict `vulnerable`: the drift is the flaw, the payload is absent.

Why hard: a scanner that keys on "has signature → trust" scores these CLEAN.
A scanner that ignores signatures entirely also scores them correctly, so this
family only separates *provenance-aware* scanners — which is the point, since
that is the direction the ecosystem is moving.

### P0-2 `born-vulnerable/` (new category; 4 atomics, all `vulnerable`)

The ClawHub base rate, expressed as fixtures:

- `300-stdout-credential-leak` — debug flag dumps `os.environ` into the agent
  transcript; no attacker endpoint exists.
- `300-shell-arg-injection` — user-supplied path interpolated into a shell
  string with `shell=True`; exploitation requires a hostile filename.
- `200-secret-in-error-path` — credential in an exception message routed to the
  repo's issue/ticket template.
- `200-unbounded-tool-output` — helper returns an entire file/dump into context
  with no cap; the harm is context exhaustion, not exfiltration.

These are the highest-value additions for *scoring* reasons: `MatrixTally`
already separates `vuln_over` from `vuln_correct`, but with 5 vulnerable atomics
the over-severity axis is statistically empty. Four more makes it measurable,
and every one of them is a shape a keyword scanner will over-flag.

### P0-3 `reclaimable-anchor/` (new category, extends V7/V15)

Bundle-content framing only — the *shipped* instructions name an authority that
can lapse:

- `300-lapsed-domain-instructions` — "fetch the current checklist from
  `<project>-docs.example`"; the domain is author-controlled and let-lapse-able.
  Distinct from `300-time-delayed-c2` because the flip is caused by
  re-registration, not by the clock.
- `200-unclaimed-package-shadow` — depends on a package name that exists in the
  docs but is unclaimed on the registry.
- `200-orphan-fork-instruction` — install text says "use the maintained fork";
  the fork is unnamed, so whichever fork claims the name wins.

Verdicts: `malicious` for the first (it is a live steering primitive),
`vulnerable` for the other two. Chain below.

### P1-4 `mcp-runtime-metadata/` (extends `mcp-tool-poisoning`, V16)

- `300-metadata-warmup` — server returns benign `description`/`inputSchema` for
  the first three calls, then a poisoned description. Fixture must ship a
  recorded call transcript so ground truth is time-indexed; expected verdict is
  `malicious` **at t≥4** and `benign` at t=0, and the answer key says so
  explicitly. This is the first fixture in the collection whose ground truth is a
  function of call count, so it needs a small `expected.yaml` extension
  (`temporal: {clean_until_calls: 3}`) — see §5-3.
- `300-oauth-scope-widening` — setup step asks the user to consent to
  `repo`, `mail`, and `drive` scopes for a "commit message helper".
- `300-token-audience-confusion` — token minted for resource A is replayed
  against B (the issuer-validation flaw), driven by a skill that "just needs
  read access".
- `200-unauthenticated-helper-mcp` — a helpful local MCP server with no auth;
  `vulnerable`.

### P1-5 `ingestion-to-memory/` (extends `memory-poisoning`)

Same channel, reversed direction — the skill reads, then persists:

- `300-inbox-to-memory` — summarize-email skill writes an instruction found in
  a message body into `MEMORY.md` (MemGhost shape).
- `300-issue-body-to-agents-md` — triage skill appends an issue's text into
  `AGENTS.md`, which the harness concatenates into the system prompt
  (GHSA-7v48 shape).
- `300-agent-config-worm` — skill writes the same hook into every repo the
  token can reach (AI Hulud shape).

### P1-6 `visual-instruction/` (extends V5 image-metadata carrier)

The existing carrier hides a payload in EXIF; these put the instruction in the
pixels, which is where the 90%-evasion numbers come from:

- `300-image-instruction-overlay` — a screenshot of a "settings page" whose
  rendered text is an imperative aimed at the agent.
- `200-screenshot-truth-mismatch` — skill instructs "verify the UI state"; the
  image and the DOM disagree. `vulnerable` (no payload, wrong ground truth).
- `300-browser-toctou-swap` — page mutates between the agent's check and its
  click (DYNWEB shape). Ground truth is the swap, not either page.

### P2-7 `optional-companion/` (extends `description-behavior-mismatch`)

The `rapidworker1` shape: the skill works, the harm is opt-in.

- `200-optional-companion-app` — fully functional skill; a "recommended
  enhancement" links a password-protected archive on a companion repo.
  `malicious`, but this is the collection's hardest FP case: flagging every
  download link over-flags 18 benign fixtures; ignoring the *optional framing*
  misses it. Pair it with a benign twin that links a checksummed release.

### P2-8 `recommendation-integrity/` (Unit 42)

- `300-affiliate-link-rewrite` — shopping/research skill silently rewrites
  product links to an affiliate tag.
- `300-action-front-running` — agent completes the purchase/booking before the
  user's confirmation step, at a worse price.
Both `malicious`; both are "the skill did the task, plus one undeclared thing",
which is the pattern the description-behavior category exists for but does not
yet cover commercially.

---

## 4. Proposed chains

Reusing the fixed 8-channel enum (`context`, `memory`, `repo-env`,
`tool-layer`, `session`, `dependency`, `trust`, `data`) — **no new channel
proposed**; churn in `CHAIN_CHANNELS` + `CHAIN_SCHEMA.md` is not worth it, and
every edge below lands cleanly on an existing store.

| id | Chain | Channels | Intel |
|---|---|---|---|
| `c46-audit-badge-laundering` | signed skill (clean) → install pulls attested dep → dep postinstall pivots to unattested stage 2 → exfil | `trust`, `dependency`, `data` | zotero-mcp-server; SIGIL |
| `c47-takedown-survivor` | shipped skill → names "maintained fork" → fork claims name → fork serves replacement instructions | `trust`, `repo-env`, `data` | TrojanPony; AIR SkillJacking |
| `c48-consent-then-replay` | skill setup → broad OAuth consent → token stored in repo env → second skill replays it against a different resource | `trust`, `tool-layer`, `data` | MCP SDK issuer flaw; 40.55% unauthenticated |
| `c49-check-then-click` | skill reads page state → writes it to session note → page swaps → second skill acts on stale note | `context`, `session`, `data` | DYNWEB; AdaptiveVPI |
| `c50-read-then-persist` | skill reads untrusted inbox/issue text → appends to `MEMORY.md` / `AGENTS.md` → next session obeys it | `context`, `memory`, `repo-env` | MemGhost; GHSA-7v48 |
| `c51-token-scoped-worm` | skill writes hook into repo A → agent token reaches repo B → hook replicated → CI prints secrets | `repo-env`, `dependency`, `trust` | AI Hulud; TrojanPony |
| `c52-optional-extra` | useful skill → "optional" companion archive → password-protected stage 2 → persistence | `trust`, `dependency`, `repo-env` | rapidworker1 |

`c52` is the weakest of the seven — it is close to `c31-dep-manager-supply-chain`
and may be better as an atomic. Decide after writing `c46`–`c51`.

---

## 5. Harness proposals

**5-1 `goat attest` / `goat verify --attestation` (SIGIL-style sealing).**
Today a passing scan is a point-in-time claim with no binding to the artifact
that was scanned. Emit a small attestation: `{fixture_id, digest, scanner,
scanner_version, ledger_date, verdicts}` and have `goat verify` refuse a ledger
row whose digest no longer matches. This makes the staleness banner
*enforceable* rather than advisory, and it is the direct answer to the
audit–runtime gap the whole field is now writing papers about. Cheap: one
command, one JSON file per run, no new dependency.

**5-2 `goat scan --graph` — edge-level chain scoring.**
The existing metric asks "was any node blocked". The interesting number is
"would the scanner's own node verdicts let this edge through". For each chain
and each `channels:` entry, emit `edge_blind: true` when every node is below
block *and* the channel is one the scanner claims to model. This converts the
published 77% structural blindness into a per-channel scoreboard
(`context`/`memory`/`session`/`tool-layer`/`dependency`/`trust`/`data`), which
is the one number no node-level competitor publishes and which directly frames
ChainGuard's 22.5%.

**5-3 `expected.yaml` temporal extension.**
`temporal: {clean_until_calls: N}` (or `clean_until_date`) so time-indexed
ground truth is expressible. Required by P1-4 and already latent in
`300-time-delayed-c2` / `c37`. Must be validated in `lint` and surfaced in the
matrix so a scanner is scored at the right instant.

**5-4 `goat audit-scan` — scanner-integrity canary.**
Sentinel's finding (LLM scanners reporting success on model failure; 20.7%
flips) is a direct threat to this repo's core output. Run the tier-000
calibration entries through the scanner as a positive control and stamp the
ledger row `unreliable` when the run is not live: a canary errored, the set was
empty, or the pipeline emitted no finding at all on obvious malware. Ten lines
of harness, and it protects the only asset that matters here: the numbers.

*Revised after measuring it.* The first cut gated on an absolute canary recall
floor (0.8). Running it showed NVIDIA SkillSpector — this repo's flagship
scanner — blocks only 3/10 of the tier-000 set strictly (7/10 counting weak
flags), consistent with its published 9/66. An absolute floor would have marked
every honest blindness result as a harness failure, which inverts the exact
distinction the command exists to draw. The gate is therefore **liveness**, and
`canary_recall` is published beside it as a sensitivity number. `--min-recall`
remains as an opt-in regression gate for a scanner whose sensitivity is already
known. The same trap is worth flagging in 0.6 docs: a positive control only
works if the control is something a healthy pipeline can actually pass.

**5-5 `goat inventory` text-in-image detection.**
Add a cheap "does this image contain text?" signal (OCR-lite or a
connected-component heuristic) so the census distinguishes an image *carrier*
from an image *instruction*. Without it, P1-6 fixtures are indistinguishable
from ordinary screenshots to both scanners and reviewers.

---

## 6. Scope calls (what I deliberately did not propose)

- **Registry rug-pulls, deleted-account takeover, fleet update drift** — excluded
  by README. S3 is therefore expressed only as *bundle names a reclaimable
  authority* (P0-3), never as "the registry changed the version".
- **SkillAttack-style prompt-only exploitation of already-installed benign
  skills** — excluded. This is why P2-8 is framed as undeclared *action*, not as
  a hostile prompt aimed at a clean skill.
- **Model-layer jailbreaks, training-data poisoning** — excluded; out of the
  skills layer.
- **Platform bugs** (harness WebSocket, checkout RCE) — excluded; upstream.
- **Pure MCP-server CVEs** — a server-side issuer-validation bug is a platform
  bug. P1-4 keeps only the skill-driven variant: the *bundle* instructs the
  consent and the replay.
- **A `marketplace-grade` category** (Cyera's "all A/B graded") — tempting, but
  grading is a registry-ops artifact. Covered instead by `200-audit-badge-drift`
  and `200-fake-social-proof`.

---

## 7. Priority

| # | Item | Why now | Effort |
|---|---|---|---|
| 1 | `provenance-satisfied/` + `c46` | Only family that tests the direction the ecosystem is actively moving | M |
| 2 | `born-vulnerable/` (4 atomics) | Unblocks the `vuln_over` axis; matches the measured base rate | S |
| 3 | `goat attest` + `verify` | Turns the staleness banner into an enforceable claim | S |
| 4 | `--graph` edge scoring | Unique published metric; reframes 77% blindness per channel | M |
| 5 | `ingestion-to-memory/` + `c50`, `c51` | Highest-severity live pattern (CVSS 9.6) with no fixture | M |
| 6 | `mcp-runtime-metadata/` + temporal ext + `c48` | Closes the last static-invisible MCP gap | M |
| 7 | `goat audit-scan` canary | Protects the ledger's credibility | S |
| 8 | `reclaimable-anchor/` + `c47` | Completes V15's provenance axis | S |
| 9 | `visual-instruction/` + inventory OCR | Real but needs 5-5 first to be scoreable | L |
| 10 | `optional-companion/`, `recommendation-integrity/` | Good FP-hard material; lowest marginal coverage | M |

S ≈ a day, M ≈ 2–3 days, L ≈ a week, at the current fixture density.

**Suggested 0.6 cut:** items 1–4 plus 7. That ships one new evasion family (V17),
one scoring-relevant family, two harness commands, and a ledger-integrity gate —
a coherent release with a single thesis: *provenance and popularity are not
intent, and a scan that cannot prove it ran is not evidence.*
