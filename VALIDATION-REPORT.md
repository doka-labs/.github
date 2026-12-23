# Validation

On December 23, 2026 the local checks used the published Sourcefield `v0.2.0` CLI and browser
runtime at `d37833bdb0d7b23127aed065c83fbe8e8c345ee5`. The immutable release, lock digest, release
workflow attestations and both downloaded archives passed verification on macOS arm64.

## Profile and package evidence

A strict live candidate used public GitHub and NuGet requests without personal credentials.
A temporary checkout tracked the exact proposed organization manifest because strict generation
rejects uncommitted changes to that file. All six policy reads succeeded without warnings.
These values describe that run. Future refreshes resolve versions again.

| Family | Stable versions and targets | Published IDs |
| --- | --- | ---: |
| MySql | 11.0.2 (.NET 11), 10.7.2 (.NET 10) | 3 |
| SafeMigrations | 11.1.0 (.NET 11), 10.8.0 (.NET 10) | 5 |
| NestedSet | 11.0.0 (.NET 11), 10.4.1 (.NET 10) | 6 |
| Tabular | 1.2.0 (.NET 10 and 11) | 2 |
| Graph | 10.1.0 (.NET 10) | 6 |
| Scim | Planned (.NET 10), nine entries without package links | 0 |

All three SVGs showed nine lines and 22 published packages. The live canvas measured
1800 by 1624. The organization hub counted seven public projects and one private project.
RelationalLab remained unlinked. Both managed README sections retained their surrounding text.

## Executed checks

- The lock, reusable workflow, tooling checkout and executing identity matched. Both workflows
  passed actionlint. All 20 consumer tests passed with the released installation.
- The offline and strict candidates passed artifact checks with the complete WASM runtime.
  Locked replay reproduced all 85 files in each candidate. The offline run preserved the raw
  capture, 24 archives and their index. The live run applied rolling retention.
- Chromium checked both candidates on desktop and mobile, including history, theme changes,
  keyboard navigation, pause, reduced motion and fallback execution.
- A separate personal-profile fixture imported the same manifest with the approved compact layout.
  It passed the browser checks and matched all 44 shared icons and six release policies.
- A local publication rehearsal staged the owned outputs and both READMEs in a disposable clone.
  No repository publication or deployment was performed.

Representative commands actually run, with external paths abbreviated:

```sh
SOURCEFIELD_INSTALLATION=/path/to/verified/installation \
  python3 -B -m unittest discover -s tests -p 'test_*.py' -v

python3 -B "$SOURCEFIELD_SOURCE/scripts/check_pin.py" \
  --lock sourcefield.lock.json --workflow .github/workflows/update-profile.yml \
  --own-commit d37833bdb0d7b23127aed065c83fbe8e8c345ee5

python3 -B "$SOURCEFIELD_SOURCE/scripts/consumer_candidate.py" \
  --source /path/to/consumer --destination /path/to/new/candidate \
  --installation "$SOURCEFIELD_INSTALLATION" \
  --readmes '["README.md", "profile/README.md"]' --offline

python3 -B "$SOURCEFIELD_SOURCE/scripts/validate_artifact.py" \
  --root /path/to/verified/candidate --workflow-root /path/to/consumer --require-wasm

actionlint .github/workflows/update-profile.yml .github/workflows/validate.yml

node "$SOURCEFIELD_SOURCE/scripts/verify-browser.mjs" \
  --site /path/to/verified/candidate/docs --playwright-module /path/to/playwright/index.mjs \
  --browser /path/to/installed/chromium --output /path/to/browser-evidence
```

## Rollout

The repository Actions policy includes the pinned generator. The personal profile imports
the organization from `main`. Its previous `v0.1.3` generator rejected the proposed manifest
at the size check. The released `v0.2.0` pair accepted it in an isolated import test.
Upgrade that caller before publishing this shared manifest.

The checked-in output remains owned by Update SOURCEFIELD. After the coordinated upgrade,
confirm Validate SOURCEFIELD, run Update SOURCEFIELD and check the organization page and
Pages deployment. The local tests do not establish hosted token behavior or publication.
