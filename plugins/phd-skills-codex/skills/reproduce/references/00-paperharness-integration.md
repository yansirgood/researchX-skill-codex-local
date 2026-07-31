# PaperHarness integration gate

This gate bridges the upstream phd-skills reproduction method and the
PaperHarness compiler bundled in this plugin. It does not replace any of the
seven scientific stages. It makes their inputs, decisions, commands, state,
and evidence durable.

## When the gate runs

Run it after stage 2 has produced a local paper extract and a repository at a
known commit, and before stage 3 fills any gaps.

If the user supplied their own experimental setting, initialize
`reproduction_contract.json` as soon as those settings are known. Unknown
values remain `null`; never fill them from convention.

## 1. Capture the user's reproduction contract

From this skill directory:

```text
python scripts/repro_contract.py init \
  --paper <paper-path-or-url> \
  --repo <local-repo-path-or-url> \
  --out repro/<paper-id>/reproduction_contract.json
```

On Windows use `py -3`.

Then record, without collapsing them together:

- `paper_reference`: the dataset, model, training recipe, compute, seeds,
  checkpoints, and evaluation protocol stated by the paper.
- `user_overrides`: every deliberate change requested by the user, plus its
  reason. Examples include a different dataset split, smaller backbone,
  reduced steps, local batch size, gradient accumulation, custom seed list,
  or a different downstream metric.
- `invariants`: what must remain identical for the result to count as the
  requested baseline.
- `acceptance`: metric, direction, tolerance, comparison epoch/step, and
  required seed aggregation.
- `authority`: setup and smoke may proceed only within the user's requested
  scope. `full_training` remains false until the user explicitly asks to run
  the expensive experiment.

An adapted setting can be a valid baseline reproduction, but it is not an
exact paper reproduction. The report must show two judgments:

1. **Paper fidelity**: which paper conditions were preserved or changed.
2. **Baseline fitness**: whether the implementation correctly realizes the
   baseline under the user's stated setting.

## 2. Generate the PaperHarness kit

Use the bundled `$paperharness` skill. Prefer its two-phase extraction for PDF
inputs, then build into the reproduction workspace:

```text
python <paperharness-skill>/scripts/paperharness.py extract-text \
  <paper-path> --out repro/<paper-id>/paper-extract

python <paperharness-skill>/scripts/paperharness.py build \
  --paper <paper-path> \
  --repo repro/<paper-id>/code \
  --extraction repro/<paper-id>/paper-extract/extraction.json \
  --out repro/<paper-id>/paperharness-output

python <paperharness-skill>/scripts/paperharness.py validate \
  repro/<paper-id>/paperharness-output
```

Read all of these before proceeding:

- `reprokit.yaml`
- `missing_info.md`
- the `review_required` section in `reprokit.yaml`
- `experiment_plan.md`
- `skill/references/experiment_map.md`

## 3. Apply the gate

The following are blocking for a full run:

- PaperHarness validation errors.
- No run command or no evaluation command for the selected baseline.
- `implementation_status: missing`.
- `implementation_status: partial_candidate`, unless the user explicitly
  accepts the limitation and the report labels it.
- Missing dataset, checkpoint, seed, or required hyperparameter that changes
  the experiment definition.
- Unmatched paper symbols that control the selected baseline.
- Smoke tests not passed.
- Full-training authority not granted.

The following require review but do not automatically block setup or smoke:

- Heuristic symbol mappings.
- Low-confidence result extraction.
- Missing optional ablations.
- Unmatched code symbols unrelated to the selected baseline.

Do not convert a `review_required` item into a fact. Resolve it with a source
file, paper span, command output, or explicit user decision.

## 4. Use the generated runner

Operate the generated kit in this order:

```text
python scripts/repro.py inspect
python scripts/repro.py list
python scripts/repro.py validate
python scripts/repro.py setup --dry-run
python scripts/repro.py smoke --dry-run
python scripts/repro.py smoke
python scripts/repro.py prepare-data
python scripts/repro.py run <experiment_id>
python scripts/repro.py evaluate <experiment_id>
python scripts/repro.py collect
python scripts/repro.py report
```

Dry-run first. Do not use `--allow-partial`, `--ignore-deps`, or `--yes` merely
to make progress. Each is an explicit scientific or safety override and needs
a reason in the contract and final report.

## 5. Evidence ledger

Every completed gate needs evidence, not just a status label. Record:

- exact command and working directory
- paper source or verbatim source span
- repository URL and commit
- config file and resolved configuration
- environment lockfile or package snapshot
- dataset version, split, and sample counts
- random seeds
- hardware and effective batch size
- stdout/stderr log path
- checkpoint and metric artifact paths
- evaluation command and raw result file

Use `scripts/repro_contract.py record` to attach an existing evidence file to a
stage. The contract validator rejects a passed stage with no evidence.

## 6. Reproducibility levels

- Level 0: paper and repository parsed.
- Level 1: paper experiments mapped to repository commands.
- Level 2: environment and smoke tests runnable.
- Level 3: at least one full experiment produced a metric within the declared
  tolerance.
- Level 4: result verified across the required seeds or environments.

Report the achieved level. Never infer Level 3 or 4 from a successful smoke
test.
