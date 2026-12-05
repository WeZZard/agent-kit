# Agent Kit

A coarse-grained, self-contained reusable engineering, governance, auditing, discovery, and communication skill suite packaged under the [Agent Skills](https://agentskills.io/specification) specification and installable across Antigravity, Claude Code, Codex, Pi, and OpenCode.

## Design Principle: Two-Tier Granularity

- **Coarse-Grained Distribution Unit (Human Cognitive Granularity)**: Distributed as one cohesive, zero-personal-identity software engineering and methodology suite with a 100% closed internal dependency graph.
- **Fine-Grained Execution & Experimentation Units (Machine Granularity)**: Internally partitioned into 11 modular skills, on-demand language/platform references, and zero-dependency standard-library scripts so agent orchestrators can load minimal task-scoped context and run controlled A/B harness experiments on individual rules without confounding.

## Skills

### Model-Invoked Skills

The agent loads these skills on its own when the task matches the description.

#### be-creative

Create a distinctive design direction using a random string as private inspiration. Use when designing visual or audio artifacts, such as interfaces, websites, graphics, videos, sound effects, and music, or when refining their style and elements.

Guides design through shell-generated randomness, interpretation of inspiring patterns, and polished execution without revealing the string in the result. Loads one reference per design dimension (`visual`, `time`, `sound`, `behavior`, `audiovisual`).

#### code-quality

Enforce internal software maintainability, modularity, and implementation reliability across all agent harnesses and projects. Use before naming target source files in a plan or sub-agent brief, before writing production code, and when reviewing or accepting code quality.

Enforces planning-time anti-bloat file and function bounds, fail-closed error handling, separable test architecture, and a four-gate acceptance protocol, with progressive on-demand references (`references/lang/rust.md`, `references/lang/swift.md`, `references/platform/apple-gui.md`) and a zero-dependency transcript bloat analyzer (`scripts/trace_transcript_bloat.py`).

#### documentation

Write documents. Use when documenting.

Guides document authoring through `communicate` and its communication consistency rules, with established terminology and Mermaid diagrams where they improve comprehension.

#### explore

Explore requirements. Use when starting a design discussion.

Clarifies goals, intents, constraints, boundaries, and limitations from a top-down perspective. Settles each question from model knowledge, the internet, an experiment, or the user, in that order, and labels every inferred requirement with its source.

#### gate-hooks

Install and verify zero-dependency repository Git gates, first-party cross-harness `PreToolUse` anti-bypass hooks, and cross-harness skill symlinks.

Packages a standard-library anti-bypass policy kernel (`scripts/gate_guard.py`), an idempotent repository installer (`scripts/install_repo_gates.py`) targeting Antigravity, Claude Code, Codex, Pi, and OpenCode via their official native repo-local configs, and a non-invasive multi-repository skill symlink synchronizer (`scripts/sync_harness_skills.py`) that never versions or modifies global `AGENTS.md` / `CLAUDE.md`.

#### presentation

Present complex questions or work progress. Use when explaining a decision, plan, or result so the user can act on it.

Focuses on concerns, consequences, and recommended actions, asks questions with the dedicated question tool when one is available, switches to an illustrated HTML document when text alone would be tedious or ambiguous, and communicates through `communicate`.

#### repo-risk-audit

Audit an open-source project for risk. Use when deciding whether a GitHub project is safe to install, run, or give credentials to.

Launches separate subagents for provenance, issue verification, code audit, and supply chain audit on one pinned commit. Treats issue text and project claims as claims to verify, runs security tools such as Semgrep, Gitleaks, OSV-Scanner, and OpenSSF Scorecard, and delivers one verdict written with RFC 2119 keywords.

#### troubleshoot

Troubleshoot a reported issue end to end. Use when a bug or defect is reported and needs reproduction, root cause analysis, an architectural fix, and a documented plan.

Drives troubleshooting with an end-to-end reproducer, lands an architectural fix with updated documents, and records a plan in the `.plans` directory citing the document changes.

### Manually Invoked Skills

These skills set `disable-model-invocation: true` or are invoked explicitly on demand (for example, `/code-review`).

#### code-review

Review a change set unattended. Use when reviewing a change in a CI pipeline before merge.

Reports only demonstrated findings, graded as blocking or advisory, checked against the project's recorded decisions and design docs, and written as a JSON report the pipeline can gate on.

#### communicate

Communicate with the user. Use for any message to the user.

Guides top-down communication in plain language with established terminology, keeping communication consistent across conversations via `references/communication-consistency.md`.

#### experiment

Run a blind experiment. Use when settling a question that only trying can answer.

Produces 2–4 genuinely different candidates against a single criterion, blinds them behind letter labels, judges them in a fixed verdict template, and leaves the ruling to the user.

## Installation

### Multi-Harness Canonical Sync (Recommended)

Converge this repository (and optionally any additional personal skill repositories via repeatable `--source-repo`) into `~/.agents/skills/` and maintain uniform per-skill symlinks across Antigravity, Claude Code, Pi, OpenCode, and Codex—without touching `~/AGENTS.md`, `~/CLAUDE.md`, or global tool settings:

```bash
python3 skills/gate-hooks/scripts/sync_harness_skills.py --source-repo .
python3 skills/gate-hooks/scripts/sync_harness_skills.py --source-repo . --check
```

### Repository Gate-Hooks Installation

Install self-contained `.githooks/{pre-commit,pre-push}` and first-party anti-bypass shims for all five Harnesses into any target repository:

```bash
python3 skills/gate-hooks/scripts/install_repo_gates.py --repo /path/to/target-repo
python3 skills/gate-hooks/scripts/install_repo_gates.py --repo /path/to/target-repo --check
```

### Installing via `npx skills`

```bash
npx skills add WeZZard/agent-kit -g -a pi \
  --skill be-creative --skill code-quality --skill code-review --skill communicate \
  --skill documentation --skill experiment --skill explore --skill gate-hooks \
  --skill presentation --skill repo-risk-audit --skill troubleshoot
```

## Package Structure

```text
skills/
├── be-creative/
│   ├── SKILL.md
│   └── references/
│       ├── audiovisual.md
│       ├── behavior.md
│       ├── sound.md
│       ├── time.md
│       └── visual.md
├── code-quality/
│   ├── SKILL.md
│   ├── references/
│   │   ├── lang/
│   │   │   ├── rust.md
│   │   │   └── swift.md
│   │   └── platform/
│   │       └── apple-gui.md
│   └── scripts/
│       └── trace_transcript_bloat.py
├── code-review/
│   └── SKILL.md
├── communicate/
│   ├── SKILL.md
│   └── references/
│       └── communication-consistency.md
├── documentation/
│   └── SKILL.md
├── experiment/
│   └── SKILL.md
├── explore/
│   └── SKILL.md
├── gate-hooks/
│   ├── SKILL.md
│   └── scripts/
│       ├── gate_guard.py
│       ├── install_repo_gates.py
│       └── sync_harness_skills.py
├── presentation/
│   └── SKILL.md
├── repo-risk-audit/
│   └── SKILL.md
└── troubleshoot/
    └── SKILL.md
```

## License

MIT — see [LICENSE](LICENSE).
