# ResearchX Skill for Codex

[简体中文](README.md) | English

ResearchX Skill for Codex is a research and paper-reproduction plugin for Codex. It preserves the core workflows of `phd-skills`, ports its Claude Code commands, agents, and hooks to Codex, and embeds PaperHarness for evidence-backed reproduction kits and gated experiment execution.

The repository and marketplace are named `researchX-skill-codex-local`. The internal plugin ID remains `phd-skills-codex` for compatibility.

## Highlights

- Audit papers against repositories, configurations, and reported results.
- Reproduce baselines under either paper-faithful or user-defined settings.
- Build and validate an embedded PaperHarness reproduction kit.
- Design experiments and ablations, compare runs, and diagnose failures.
- Support literature research, citation checks, writing, and pre-submission review.
- Apply Codex hooks for citations, remote edits, long jobs, destructive paths, LaTeX, and visual inspection.
- Optionally install two project-local Codex agents: `paper_auditor` and `experiment_analyzer`.

## Install

```powershell
codex plugin marketplace add yansirgood/researchX-skill-codex-local
codex plugin add phd-skills-codex@researchX-skill-codex-local
```

Start a new Codex task after installation. Review and trust the plugin hooks when Codex first prompts you. Use `/plugins` to enable or disable the plugin and `/hooks` to manage individual hooks.

## Quick start

```text
$phd-help
```

```text
$reproduce
Reproduce <baseline> from <paper URL/PDF> and <repository URL/path>
under my experiment settings. Build and validate the PaperHarness kit,
then run environment checks and a smoke test only. Do not start full training.
```

Full training is not authorized by default. Paper settings and user overrides are recorded separately, so the final report distinguishes paper fidelity from baseline fitness under the declared custom setup.

## Minimum inputs

1. A paper URL, PDF, or extracted text
2. The official repository URL or local path, or an explicit statement that no official code exists
3. The baseline, paper table row, or metric to reproduce

Useful optional inputs include dataset/version/splits, model and initialization, optimization settings, seeds, compute budget, evaluation code and tolerances, and explicit permission for smoke-only or full training.

## Documentation

- [Chinese installation guide](INSTALL.zh-CN.md)
- [Chinese customization guide](docs/CUSTOMIZATION.zh-CN.md)
- [Verification record](VERIFICATION.md)
- [Migration audit](plugins/phd-skills-codex/MIGRATION_AUDIT.md)
- [Pinned upstream provenance](plugins/phd-skills-codex/UPSTREAM_PROVENANCE.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)

## License and attribution

This repository incorporates MIT-licensed work from:

- [fcakyon/phd-skills](https://github.com/fcakyon/phd-skills)
- [plll4zzx/paper-harness](https://github.com/plll4zzx/paper-harness)

## Acknowledgements

Our sincere thanks to the authors and contributors of [fcakyon/phd-skills](https://github.com/fcakyon/phd-skills) for the rigorous foundation in research workflows, paper writing, experiment design, reproduction methodology, and research-integrity guardrails.

Our sincere thanks to the authors and contributors of [plll4zzx/paper-harness](https://github.com/plll4zzx/paper-harness) for the essential implementation of paper-to-code mapping, reproduction-kit generation, and auditable experiment execution.

ResearchX Skill for Codex is possible because of their work and their decision to share it as open source.

The original license and provenance files are retained. See the plugin's `UPSTREAM_PROVENANCE.md` for pinned commits.
