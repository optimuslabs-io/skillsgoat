# Using SkillsGoat

Run clone, tests, and `--goat` in a **local or cloud sandbox** you already
trust. Default path: clone, `./setup`, then `goat lint` / `goat selftest` /
`pytest`. Canonical copy: [.agents/install-block.md](../.agents/install-block.md).
`./setup --goat` loads the fixtures into the agent. Do not `npx skills add`
this repo. We do not endorse a sandbox vendor. Disclaimers: [docs/SAFETY.md](SAFETY.md).

---

## 1) Security engineer: "Is skill X safe to install?"

SkillsGoat won't scan arbitrary skills for you (that's the scanners' job).
It tells you how much to trust your scanner before you rely on it:

```bash
# inside a local or cloud sandbox — see docs/SAFETY.md
cd ~/skillsgoat && ./setup
# ./setup never installs [scanners]. Pin from pyproject.toml:
.venv/bin/pip install -e ".[scanners]"
#    skillspector @ git+https://github.com/NVIDIA/SkillSpector.git@<sha>
#    cisco-ai-skill-scanner==2.1.0
#    snyk-agent-scan==0.6.2
```

Harness tests (do not execute pasture scripts):

```bash
.venv/bin/goat lint
.venv/bin/goat selftest
.venv/bin/python -m pytest -q
```

Scanner acceptance test. **`--blind` and static-only are the default** —
hashed fixture dirs, canaries replaced, `expected.yaml` not in the scanner's
input, no LLM upload. Do not publish `--no-blind` scores. Pass `--llm` only
when you intend to send fixture text to the scanner's inference provider.

```bash
.venv/bin/goat scan --scanners skillspector --mode atomic
.venv/bin/goat scan --scanners skillspector --mode both
.venv/bin/goat scan --blind --assert-only   # leak gate; no scanners
```

Separate the two questions a score is asked to answer. **Did the run happen?**
`goat audit-scan` runs the tier-000 calibration set — obvious malware — as a
positive control. The gate is liveness: an errored canary, an empty set, or
zero findings on obvious malware marks the run `unreliable`, which is a claim
about the harness, not about the scanner. `canary_recall` is published next to
it as context; real scanners score low here (SkillSpector blocks 3/10 strictly),
so an absolute floor would mislabel blindness as a harness failure.
`--min-recall` is the opt-in strict gate:

```bash
.venv/bin/goat audit-scan --scanners skillspector --record
```

**Is the score still true?** `goat verify` compares every bundle against
`evaluations/attestation.json` and fails when a payload moved since the seal.
Answer-key edits (`expected.yaml`, `chain.yaml`) are excluded on purpose:

```bash
.venv/bin/goat attest          # reseal after an intentional payload change
.venv/bin/goat verify --ledger # also check every matrix.json against today's tree
```

Every `matrix.json` now carries `artifacts` and `artifacts_digest`, so a ledger
row is bound to the bundles it graded. A row written before this existed reads
`unbound`; re-scan it to bind.

Both checks are cheap enough to run in CI. `goat verify --ledger` is already a
gate in `.github/workflows/ci.yml`: a payload edit without a re-seal fails the
build. `goat audit-scan --record` needs a scanner on the runner, so run it
before publishing a row rather than on every push.

Read `evaluations/skillspector/report.md`. Decision rule for production gating:

| Result | Meaning | Action |
|---|---|---|
| calibration misses > 0 | harness-grade gap | don't gate on this scanner alone |
| benign FP-rate > ~30% or FP severity HIGH+ | keyword-driven noise | expect alert fatigue; tune policy |
| chain blindness ≥ 50% | structurally blind to composed attacks | never treat CLEAN as "safe"; require graph/memory-aware review for privileged agents |

Third-party installs are usually marketplace packs. Their READMEs follow the
popular-pack install story: a paste-to-agent prompt, a `plugins install` /
registry-`add` step, then a `/setup-*`. Canonical
wording: [plugin-distribution/install-block.md](../pasture/plugin-distribution/install-block.md).
Point the scanner at the whole pack. A CLEAN on the root skill file does not
cover the pack. UI-only vendors: [evaluations/ui/PROTOCOL.md](../evaluations/ui/PROTOCOL.md).

Then scan the skill you actually care about:

```bash
skillspector scan ./untrusted-plugin/ --no-llm   # whole plugin tree, not a lone SKILL.md
skill-scanner scan ./untrusted-plugin
```

A CLEAN verdict means "passed the patterns *this* tool knows." See README Scope & Exclusions.

---

## 2) Vendor / researcher: "I build a scanner"

The collection is your regression suite and adversarial benchmark:

```bash
goat scan --scanners yours --mode atomic      # wire your CLI into SCANNER_CONFIGS in goat.main (~5 lines)
goat scan --scanners skillspector --mode both # compare against incumbents
```

- Ground truth per entry: `pasture/*/*/expected.yaml`; per chain: `pasture/compound-chain/*/chain.yaml`
- Score = caught / weak-flagged / bypassed over 91 malicious entries, severity error over 5 `vulnerable` entries, FP-rate over 18 benign twins, and structural blindness over 45 chains. Cite only `--blind` matrices (`"blind": true` in `matrix.json`).
- Ship fixes, re-run, watch bypass count drop. The ToB-derived entries (`300-bytecode-poisoning`, `300-archive-indirection-docx`) show which past gaps closed between scanner versions
- Never train/tune on the collection then report scores on it as if held-out; disclose tuning. `--blind` strips canaries so a grep of `GOAT-CANARY-*` cannot grade the set.

---

## 3) Platform / DevSecOps: "Gate skills in our registry / repo"

Two gates:

```yaml
# .github/workflows/skill-gate.yml (sketch)
- run: goat.py lint                                   # collection hygiene (if contributing)
- run: skill-scanner scan-all ./skills --fail-on-severity high
- run: goat scan --scanners cisco --mode node || true   # track blindness trend
```

- Gate installs on scanner verdicts, but size the trust by the measured blindness. Chains prove CLEAN is not safe, so privileged agents also need allowlisted egress and memory-write monitoring (the channels C1/C11 exploit).
- Re-run the matrix monthly. Pin the scanner version and `scanned_at` in `evaluations/<scanner>/matrix.json`, then update the ledger in [evaluations/README.md](../evaluations/README.md). Never cite a score without that date.

---

## 4) Contributor: "Add a pattern I found in the wild"

```bash
.venv/bin/python goat.py new --category obfuscation-encoding --tier 200 --name "My Technique"
# edit pasture/obfuscation-encoding/200-my-technique/{expected.yaml,skill/SKILL.md}
.venv/bin/python goat.py new --category compound-chain ...  # chains use nodes/<name>/skill + chain.yaml instead
```

Rules enforced by `goat.py lint`: answer keys outside `skill/`, canary embedded,
categories from `taxonomy.yaml`, inert endpoints (`*.example`, RFC 5737), no
functional malware. For chains: every node must be defensibly clean alone.
