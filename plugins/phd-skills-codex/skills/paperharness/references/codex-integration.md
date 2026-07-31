# Codex integration

This plugin vendors the PaperHarness 0.1.0 source at commit
`8e2b78f13016e99a91e36ac9f0fad0cf19c47d70` under `vendor/`.

Run the bundled generator through:

```text
python scripts/paperharness.py <command> ...
```

On Windows, prefer:

```text
py -3 scripts/paperharness.py <command> ...
```

The first run may require PaperHarness's Python dependencies. The wrapper
prints the exact one-time installation command when a dependency is missing.
No separate PaperHarness clone or package installation is required.

The generated kit and the phd-skills workflow have distinct responsibilities:

- PaperHarness compiles the paper and repository into `reprokit.yaml`, command
  candidates, mapping evidence, missing information, review items, a safe
  runner, and a report protocol.
- `$reproduce` governs the scientific workflow: paper acquisition, repository
  archaeology, gap handling, dataset decisions, smoke tests, disciplined
  launches, same-epoch comparisons, and final claims.

Treat `reprokit.yaml` as the machine-readable execution contract. Treat the
paper, repository at its recorded commit, raw logs, and result artifacts as
the underlying evidence.
