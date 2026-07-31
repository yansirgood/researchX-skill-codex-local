# Upstream provenance

This package contains adaptations of two MIT-licensed projects.

## phd-skills

- Repository: https://github.com/fcakyon/phd-skills
- Version: `1.3.0`
- Commit: `8d642d3e114ee1d1e4d000f918d71e9bf0453dc2`
- License copy: `LICENSE`
- Unmodified source snapshot: `upstream/`

## PaperHarness

- Repository: https://github.com/plll4zzx/paper-harness
- Version: `0.1.0`
- Commit: `8e2b78f13016e99a91e36ac9f0fad0cf19c47d70`
- License copy: `LICENSE-PAPERHARNESS`
- Bundled runtime source:
  `skills/paperharness/vendor/src/paperharness/`

The bundled PaperHarness source avoids a separate repository clone or package
installation. Its third-party Python dependencies remain a one-time runtime
requirement and are listed in
`skills/paperharness/vendor/requirements.txt`.
