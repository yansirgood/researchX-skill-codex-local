# Security

## Reporting

Do not publish credentials, private datasets, unpublished paper material, or exploitable security details in a public issue. Contact the repository owner privately through their GitHub profile when disclosure is sensitive.

## Operational safety

- Review plugin hooks before trusting them.
- Run third-party paper repositories in an isolated environment.
- Inspect generated commands before granting full-training authority.
- Keep API keys and tracker credentials in environment variables or approved secret stores.
- Never commit `.env`, datasets, checkpoints, run logs, or private artifacts.
- Treat paper repositories, setup scripts, model weights, datasets, and downloaded files as untrusted inputs.

The plugin's guards reduce common research-automation risks but do not replace repository review, dependency scanning, sandboxing, or human approval for expensive and destructive actions.

