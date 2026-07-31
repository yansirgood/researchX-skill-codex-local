# Verification record

Date: 2026-07-31

## Static validation

- Codex plugin validator: passed
- Codex Skill quick validator: 19 skills checked, 0 failures
- `hooks/hooks.json`: valid JSON
- custom agent files: valid TOML
- Python syntax: hook adapter, PaperHarness wrapper, and reproduction contract passed
- unmodified phd-skills snapshot: 0 file/hash differences from upstream commit
  `8d642d3e114ee1d1e4d000f918d71e9bf0453dc2`

## Hook behavior

- citation reminder: emitted for a Codex `apply_patch` touching `.tex`/`.bib`
- remote in-place edit guard: blocked SSH `sed -i` on tracked source
- remote temp exemption: allowed `/tmp/*.py`
- long-job guard: detected `torchrun train.py`
- jargon scrub: blocked `wave-2` in README content
- visual reminder: detected a generated PNG
- Stop recursion guard: returned continue when already active
- Stop fallback: requested exactly one parent self-review when `codex exec` was
  unavailable in the Desktop shell
- Windows hook launcher: resolved the plugin path through the `PLUGIN_ROOT`
  environment and executed successfully

## Reproduction contract

- initialization: passed
- ordered evidence recording: passed
- validation with incomplete optional metadata: warnings only
- attempted jump directly to `smoke_passed`: correctly rejected because
  `gaps_resolved`, `environment_ready`, and `data_ready` were unmet

## Bundled PaperHarness end-to-end

Using an isolated Python virtual environment and PaperHarness's
`examples/minimal_pytorch` fixture:

- bundled wrapper import: passed
- kit build: passed
- kit validation: passed
- three experiment mappings generated
- `alpha` and `beta` remained explicit review-required symbols
- generated runner `inspect`: passed
- generated runner `list`: passed
- generated runner `smoke --dry-run`: passed for all three experiments

No full training job was launched.
