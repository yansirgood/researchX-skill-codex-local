# Claude Code to Codex migration audit

The port changes host bindings, not the research methodology. The unmodified
upstream files remain under `upstream/` for line-by-line review.

| Upstream component | Codex component | Preservation status |
| --- | --- | --- |
| 12 skills and 7 reproduce references | `skills/` | Full bodies retained; Codex tool and skill names translated. |
| 6 slash commands | `skills/phd-*` | Command bodies retained as explicit Codex skills; Claude-only frontmatter removed. |
| `experiment-analyzer` agent | `agents/experiment-analyzer.toml` | Analysis, handoffs, monitoring, report, and ablation logic retained. Cron tools map to Codex scheduled tasks. |
| `paper-auditor` agent | `agents/paper-auditor.toml` | Six audit phases and output contract retained in read-only mode. |
| Agent prompt Stop hook | mandatory final gate inside `paper-auditor.toml` | Checks retained. Codex does not execute prompt-type hooks. |
| Plugin agent Stop hook | command Stop hook launching `codex exec` | Full independent-review prompt, artifact orientation, binary verdict, actionable-block rule, routing, and recursion guard retained. |
| Citation guard | command hook | Same citation checks; Codex `apply_patch` payload parsing added. |
| Remote edit guard | command hook | Same SSH/source-extension/temp-path logic; still blocks with exit 2. |
| Outbound evidence reminder | command hook | Same channels and evidence-before-send rule. |
| Long-job checklist | command hook | Same launcher detection and five checks; routes to `$launch`. |
| Destructive path guard | command hook | Same destructive patterns and verify-first reminder. |
| LaTeX auto-compile | command hook | Same main-document discovery and 30-second compile; Codex-compatible feedback. |
| Jargon scrub | command hook | Same regex and blocking behavior. |
| Timezone scrub | command hook | Same token list and code-block exemption. |
| Visual check | command hook | Same generation detection; reads Codex `tool_response`. |
| PreCompact state save | command hook | Same git/transcript signals; path maps from `~/.claude` to `~/.codex`. |
| Notification hook | `SessionEnd` command hook | ntfy, Slack, and email logic retained. Codex has no `Notification` event. |
| Claude project memory | reproduction contract and parent handoff | No direct custom-agent memory field exists in Codex. Durable reproduction state is stronger and explicit; general agent memories are returned to the parent. |

## Hard compatibility limits

1. Codex currently runs only `command` hook handlers. `prompt` and `agent`
   handlers are parsed but skipped.
2. Independent Stop review requires a shell-callable `codex exec`. If it is
   unavailable, the hook performs exactly one parent self-review continuation.
   The checklist and loop guard remain, but reviewer independence is reduced.
3. Codex plugins do not currently auto-register bundled custom-agent TOMLs.
   Copy them to project `.codex/agents/` through `$phd-setup`.
4. Claude Code `Notification` is mapped to Codex `SessionEnd`; recurring
   training notifications should use scheduled tasks.
5. Hosted web search is not visible to tool hooks. Citation verification still
   runs as a workflow and the edit guard still fires for LaTeX/BibTeX edits.

These limits are surfaced rather than silently represented as equivalent.

## PaperHarness integration

PaperHarness is bundled rather than required as a second installation. The
combined `$reproduce` flow adds:

- `reprokit.yaml` as a machine-readable experiment map
- blocking `missing_info` versus non-blocking `review_required`
- mapping confidence and evidence
- `complete_candidate`, `partial_candidate`, and `missing` implementation state
- dependency-aware, dry-run-first experiment execution
- per-stage status and logs
- reproducibility levels 0 through 4
- a separate `reproduction_contract.json` for paper settings, user overrides,
  invariants, acceptance criteria, full-run authority, gates, and evidence

PaperHarness does not replace the original seven-stage phd-skills method. Its
kit is inserted between stage 2 and stage 3 as an execution-contract gate.
