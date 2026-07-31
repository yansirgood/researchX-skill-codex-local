# Contributing

Contributions are welcome.

1. Fork the repository and create a focused branch.
2. Keep upstream-derived files and provenance intact.
3. Separate behavior changes from documentation or branding changes.
4. Validate the plugin manifest and every modified skill.
5. Add or update tests for hooks, reproduction gates, or PaperHarness behavior.
6. Explain compatibility impact and evidence in the pull request.

Do not commit datasets, checkpoints, API keys, `.env` files, private paper drafts, experiment logs, or credentials.

Behavior-changing pull requests should preserve the safety contract: unknown settings remain explicit, smoke tests precede full runs, full training requires authorization, and reported claims remain linked to evidence.

