---
name: phd-help
description: >
  Show all phd-skills features, commands, skills, agents, and hooks
  at a glance. Use for in-session discoverability.
---

# PHD-Skills Help

Display a formatted overview of all plugin features. Read the plugin structure to generate this dynamically.

## Output the following overview:

```
PHD-SKILLS CODEX — Research Integrity and Reproduction Plugin

EXPLICIT SKILLS (invoke with $name)
  $phd-xray       Audit paper against code and data (5 parallel dimensions)
  $phd-factcheck Verify BibTeX entries and cited claims against DBLP
  $phd-gaps      Literature gap analysis with web confirmation
  $phd-fortify   Select strongest ablations + anticipate reviewer questions
  $phd-setup     Interactive onboarding (notifications, approvals, LaTeX)
  $phd-help      This help message
  $paperharness  Compile a paper + repo into a durable reproduction kit
  $reproduce     Execute the disciplined seven-stage reproduction workflow

SKILLS (auto-trigger — just describe what you need)
  "design an ablation study"             → Experiment Design
  "find related papers on X"             → Literature Research
  "write the methods section"            → Paper Writing
  "check if my numbers match the code"   → Paper Verification
  "analyze dataset bias"                 → Dataset Curation
  "prepare code for open-source release" → Research Publishing
  "what will reviewers ask about this?"  → Reviewer Defense
  "setup latex for CVPR"                 → LaTeX Setup

OPTIONAL CUSTOM AGENTS (install into .codex/agents)
  paper_auditor          Cross-checks paper vs code/data (read-only)
  experiment_analyzer    Analyzes results from any tracker + scheduled tasks

ACTIVE GUARDRAILS (run silently)
  Stop hook              Independent Codex peer review when codex exec is available;
                         one-pass parent self-review fallback otherwise
  Citation guard         Reminds to verify citations when editing .tex/.bib files
  LaTeX auto-compile     Compiles .tex after edits, catches errors early
  Visual inspection      Reminds to inspect generated images/plots
  State preservation     Saves research context before context overflow
  Launch/path guards     Check long jobs, destructive paths, remote edits,
                         outbound evidence, jargon, and timezone consistency

COMPLEMENTARY BUILT-IN FEATURES
  Scheduled tasks        Recurring monitoring (for example GPU training checks)
  Subagents              Parallel paper-audit dimensions and isolated analysis
  Goals/tasks            Long-running reproduction state when the user requests it
```

Read the actual plugin files from the installed plugin root if available to verify the list is current, then display the formatted overview above.
