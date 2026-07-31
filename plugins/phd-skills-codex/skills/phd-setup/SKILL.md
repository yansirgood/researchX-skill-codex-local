---
name: phd-setup
description: >
  Run the optional phd-skills-codex onboarding: inspect auto-detected research
  context, trust hooks, configure notifications and safe command rules, add
  research AGENTS.md guidance, install custom agents, or inspect the LaTeX
  environment.
---

# PHD-Skills Codex Setup

The plugin works when installed; setup is optional. Use it to show what Codex
and the guardrails detect, then let the user opt into extras. Do not make a
configuration change without showing the exact proposed change first.

## Step 0: Auto-detection tour

Inspect and report:

- system timezone
- repository root, branch, and dirty status
- README.md, AGENTS.md, CLAUDE.md, `.codex/`, and `.claude/` files that exist
- Python, CUDA, GPU, uv/conda, LaTeX, BibTeX/Biber availability
- experiment trackers detected in config or dependencies
- recent training-launch patterns visible in shell history, when available
- internal-jargon shapes in recent commit subjects
- whether the bundled PaperHarness wrapper imports successfully
- whether the two optional Codex agent TOMLs are installed project-locally
- whether plugin hooks are awaiting trust

Present a short table and say that hooks stay silent when they have nothing to
flag.

Then ask whether the user wants any of:

1. Notifications
2. Safe command rules
3. Research rules in AGENTS.md
4. LaTeX environment setup
5. Project custom agents

If the user declines, stop.

## Step 1: Notifications

Offer the same three upstream channels:

- ntfy.sh via `NTFY_TOPIC`
- Slack incoming webhook via `SLACK_WEBHOOK_URL`
- email through msmtp/sendmail via `NOTIFICATION_EMAIL`

Store the selected value in the project's `.env` only after confirmation. Do
not print or commit webhook URLs. Test the selected channel only after the user
approves the outbound request.

Claude Code's `Notification` event has no direct Codex equivalent. This port
maps it to `SessionEnd`; scheduled experiment monitoring should use Codex
scheduled tasks instead.

## Step 2: Safe command rules

Codex uses Starlark `.rules` files, not Claude Code's `allowedTools` JSON.
Propose project-local `.codex/rules/phd-skills.rules` entries for the
non-destructive prefixes the upstream setup allowed:

```python
prefix_rule(
    pattern = ["git", ["status", "diff", "log"]],
    decision = "allow",
    justification = "Read-only Git inspection used by phd-skills.",
)

prefix_rule(
    pattern = [["pdflatex", "biber", "bibtex", "nvidia-smi"]],
    decision = "allow",
    justification = "Research inspection or document compilation.",
)

prefix_rule(
    pattern = [["python", "python3", "py", "uv"], ["--version", "-V"]],
    decision = "allow",
    justification = "Runtime version inspection.",
)
```

Rules match token prefixes, so broad entries can authorize more than intended.
Show the file, ask for confirmation, write it project-locally, and validate
representative commands with `codex execpolicy check` when the CLI is
available. Never add blanket `python`, shell, package-install, training, remote,
or destructive prefixes.

## Step 3: Research AGENTS.md

Offer to add this section to the repository-root `AGENTS.md`, avoiding
duplicates:

```markdown
## Research Integrity Rules

- Code is the source of truth. When paper text and code disagree, the code is
  correct unless the user explicitly states otherwise.
- Never state a numerical result without tracing it to a specific file, log,
  or code output. If the source cannot be found, say so explicitly.
- Never assume domain-specific technical behavior. Verify it against code
  before making claims about methods, losses, architectures, or training.
- When editing paper text, change only what was requested. Do not remove
  content or improve surrounding text without being asked.
- Verify citation author names, venue, and year against DBLP before adding or
  modifying BibTeX. Flag details that cannot be verified.
```

## Step 4: LaTeX environment

Invoke `$latex-setup`:

1. Detect the installed TeX distribution.
2. Read the actual `.tex` files and venue template.
3. Determine BibTeX versus Biber from the project.
4. Propose missing packages before installing anything.
5. Compile and inspect the output.

## Step 5: Project custom agents

The plugin includes:

- `agents/paper-auditor.toml`
- `agents/experiment-analyzer.toml`

Codex does not currently auto-register custom agent TOMLs from a plugin.
Offer to copy the selected files into `.codex/agents/` in the user's project.
Do not install them globally unless the user explicitly asks. Start a new
Codex task after installation so agent discovery refreshes.

## Hook trust and escape hatches

- Use `/hooks` in the Codex CLI to review, trust, or disable plugin hooks.
- Changed hooks receive a new hash and require review again.
- Set `[features] hooks = false` in a Codex config layer to disable all
  non-managed hooks at that layer.
- Use `TZ=Region/City` to override the process timezone.
- Keep full-training authority false in `reproduction_contract.json` until the
  user explicitly asks to launch the expensive run.
