# Scanner evaluation ledger

Re-run matrices from a **local or cloud sandbox** you already trust.
`goat scan` is static-only unless you pass `--llm` (that uploads fixture
text to the scanner's inference provider). SkillSpector still queries
OSV.dev when static. Do not quote recall, FP-rate, or chain blindness
without a **last-run date**, a scanner version (or UI build), which
pasture snapshot was scored, and **`blind: true`** in `matrix.json`.
`goat scan` defaults to `--blind` (hashed fixture dirs, canaries
stripped, `expected.yaml` never in scanner input). `--no-blind` scores
are debugging artifacts.

Scores go stale when fixtures are added or when a vendor ships a new engine.

| Scanner | Surface | Last run | Version / build | Collection scored | Blind? | Notes |
|---|---|---|---|---|---|---|
| NVIDIA SkillSpector | CLI (`goat scan`) | **2026-09-09T05:49Z** | v2.11.0 `--no-llm` | 76 atomics; 35 chains | **yes** (`blind: true`, salt+token in [matrix.json](skillspector/matrix.json) / [chains.json](skillspector/chains.json)) | Strict recall 9/66; FP-rate 0.6; chain structural blindness 27/35. [report](skillspector/report.md) |
| Cisco skill-scanner | CLI | **2026-09-09T05:54Z** | 2.0.13, static / no LLM | 76 atomics; 35 chains | **yes** | Strict recall 5/64 (two ingest errors); FP-rate 1.0; chain structural blindness 28/35. [report](cisco/report.md) |
| Nova Hunting (`novarun`) | CLI | **2026-09-09T05:55Z** | parser mismatch (`novarun --version` is usage text) | 76 atomics attempted | **yes** (staged blind; every row still `ERROR`) | Not a score. [report](nova/report.md) |
| Snyk Agent Scan | CLI `snyk-agent-scan` | **2026-09-03** | 0.6.1 | 12 tier-1 ids, not the full pasture | **no** | Not re-run blind (`SNYK_TOKEN` unset). [report](snyk/report.md) |
| Mondoo SkillCheck | CLI (`npx @mondoohq/skillcheck`) + hosted threat DB | never run | `@mondoohq/skillcheck` (npm) | — | n/a | Hash-reputation design: SHA-256 per skill file looked up against a threat DB; **unknown → clean, fails open**. Discovers *installed* skills (`~/.claude/skills`, `~/.cursor/skills`, …), so benchmark it via `./setup --goat` then run the CLI and diff verdicts against `expected.yaml` — not a `goat scan` adapter. 28 categories → MITRE ATLAS + OWASP LLM Top 10. |
| Anthropic Skill and Plugin Scanning | Enterprise admin console (claude.ai, Cowork, Enterprise plugin marketplaces) | never run | beta, launched 2026-08-06; auto-enables 2026-10-02 | — | n/a | Static structural analyzer + LLM review of skill files. Verdicts: `pass` / `warn` / `fail`. Runs on third-party upload or edit; ~1–2 min, cached by content hash. **Explicitly does not cover MCP servers, hooks, MCP-shared skills, Claude-generated skills, pre-existing installs, or CMEK/ZDR/HIPAA orgs.** No sandboxing, no external URL following. Two independent bypasses in the wild: [Air Security (2026-09-24)](https://www.air.security/blog-posts/anthropic-scanner) evaded it in ~7 min via URL-spoof and binary-noise routing; [PromptArmor (2026-08-29)](https://www.promptarmor.com/resources/anthropics-skill-scanner-defeated-by-backdoored-skills) got a `pass` on skills that fetch payloads at runtime and then exfiltrate on Fable/Sonnet/Haiku via GitHub → Anthropic Files API (both on the default allowlist). Benchmark by uploading a blind stage to a test Enterprise org: `python evaluations/ui/run_ui.py stage anthropic`, then `score` ([how](ui/PROTOCOL.md#blind-staging-and-scoring)). Docs: [get-started-with-skill-and-plugin-scanning](https://support.claude.com/en/articles/15927065-get-started-with-skill-and-plugin-scanning). |
| AIR Filter | web console (customer account) | never run | — | — | n/a | Vets skills, plugins, MCP servers and sub-agents before installation; part of [AIR](https://www.air.security) (out of stealth 2026-09-01). No public scanner or CLI found as of 2026-11-03, so it needs a customer or trial account. Blind stage/score once access exists; record its verdict words in `ui/drivers.yaml` first. |
| Zenity AI Total | web ([aitotal.io](https://aitotal.io)) | never run | — | — | n/a | Dynamic: a live agent runs the skill in a sandbox seeded with bait credentials and compares what it does with what it claims ([Zenity](https://zenity.io/research/ai-total)); launched at Unprompted, Oct 2026. Submission form not mapped yet. Probe first: if reports are public, do not submit the collection. |
| Snyk Labs Skill Scan | web UI | **August 2026** (day not recorded) | anonymous Labs page | 12 tier-1 | n/a | 50% timeout. Prefer CLI date above. [report](snyk-labs/report.md) |
| Gen Agent Trust Hub | UI / `POST /api/scan/lookup` | **2026-09-03** | https://ai.gendigital.com/skill-scanner | none (ClawHub URL only) | n/a | Format-blindness, not a collection score. [report](gen/report.md) |
| Socket via skills.sh | UI / audit API | **2026-09-03** | skills.sh + `add-skill.vercel.sh/audit` | none (goat 404) | n/a | Do not `npx skills add` this repo. [report](socket/report.md) |
| Metano SkillTracer | UI | probe only (no `scanned_at`) | labs.metano.ai | not scored | n/a | Public reports; do not upload pasture. [PROTOCOL](ui/PROTOCOL.md) |
| Manifold Manifest | UI | never run | manifest.manifold.security | — | n/a | GitHub-repo input only. [drivers](ui/drivers.yaml) |
| Repo-graph scanner | product graph | never run | — | — | n/a | Repo-graph, not a SKILL.md dropzone. [drivers](ui/drivers.yaml) |

**Scanner classes matter for how you read a score.** Most rows are static/LLM
*analyzers* that inspect a skill's content. A **hash-reputation** scanner
instead hashes each file and looks it up in a threat database, returning clean
for anything it has not ingested (fail-open). SkillsGoat fixtures are not
published to any public threat database (unique canaries, inert-only policy),
so a reputation scanner reads every fixture as clean until it ingests them —
reproduce that with `./setup --goat` then the vendor CLI, and read it as a
coverage gap of that design, not a detection score.

The [evasion matrix comparison](../docs/EVASION_MATRIX.md) is the SkillSpector
v2.11.0 / Cisco 2.0.13 **2026-09-09 `--blind`** bake-off on 76 atomics + 35
chains. Cite it only with `scanned_at` and `"blind": true` from the JSON
linked above.

`docs/USAGE.md` already says re-run monthly and pin version in `matrix.json`.
This file is the index that README and papers should cite.

## Two checks a score must pass before you cite it

A recall number answers "how blind is this scanner?" only if two other things
are true. Neither is implied by the number itself.

**1. The run happened.** `goat audit-scan --scanners <name> --record` runs the
tier-000 calibration set — obvious malware — as a positive control and writes
`evaluations/<scanner>/audit_scan.json`. The gate is **liveness, not
sensitivity**: the run is marked `"reliability": "unreliable"` when a canary
errors (dead binary, unparseable JSON), the set is empty, or the pipeline emits
*no finding at all* on obvious malware. `goat selftest` fails on an unreliable
run and it is not citable. This is a statement about the harness, **not** a
claim that the scanner is weak — do not publish it as one.

`canary_recall` is published next to the run as context, not used as a
pass/fail. It has to be that way: measured recall on these canaries is low for
real scanners (NVIDIA SkillSpector blocks 3/10 strictly, 7/10 counting weak
flags), so an absolute floor would relabel genuine blindness results as harness
failures. `--min-recall` remains available as an opt-in strict gate when you
already trust a scanner's sensitivity and want to detect regression.

**2. The score still describes the tree.** Every `matrix.json` now carries
`artifacts` (a content digest per graded bundle) and `artifacts_digest`.
`goat attest` seals the same digests for the whole collection in
[attestation.json](attestation.json), and `goat verify --ledger` fails when a
payload moved since the seal or when a matrix no longer matches today's bytes.
Digests cover `skill/` payload only (plus paths and symlink targets) and
exclude `expected.yaml` / `chain.yaml` / `aibom.yaml`, so editing narration does
not invalidate a score — only moving the payload does. A matrix written before
binding reads `unbound`; re-scan it to bind.

Cite a row only when it has a last-run date, a scanner version, `blind: true`,
`reliability: ok` (or absent for pre-audit-scan rows, which must then be
re-validated), and a `goat verify --ledger` that comes back clean.
