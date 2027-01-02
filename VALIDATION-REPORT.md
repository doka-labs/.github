# Validation

On January 2, 2027 the local checks used the published Sourcefield `v0.4.0` CLI and browser runtime
at `741909cbb23147dd360edc6316b79cb0f0a294f5`. The release, both archives and the lock were verified
against the upstream repository on macOS arm64.

## Profile and package evidence

A strict live candidate used public GitHub and NuGet requests without credentials. A temporary
checkout tracked the exact proposed organization manifest because strict generation rejects
uncommitted changes to that file. All sources succeeded.
These values describe that run. Future refreshes resolve versions again.

| Family | Versions and targets | Published IDs |
| --- | --- | ---: |
| MySql | 11.0.3 (.NET 11), 10.7.3 (.NET 10) | 3 |
| SafeMigrations | 11.1.1 (.NET 11), 10.8.1 (.NET 10) | 5 |
| NestedSet | 11.0.0 (.NET 11), 10.4.1 (.NET 10) | 6 |
| Tabular | 1.2.0 (.NET 10 and 11) | 2 |
| Graph | 10.1.0 (.NET 10) | 6 |
| Scim | 10.0.0-rc.2 (.NET 10), prerelease | 9 |

The live candidate has 78 nodes, 208 edges and 31 published packages. Package versions, downloads
and release lines equal the page published with v0.3.0, and no earlier node is missing. The seven
additional nodes are technologies. The organization hub counted seven public projects and one
private project. RelationalLab remained unlinked.

The history covers 118 published days since September 6, 2026 with 94 full states in one file. The
download totals of the last ten days equal the earlier daily record.

## Executed checks

- The lock, reusable workflow, tooling checkout and executing identity matched. Both workflows
  passed actionlint. All 23 consumer tests passed with the released installation, on the offline and
  on the live output.
- The offline and strict candidates passed artifact checks with the complete browser runtime. Both
  have the same nodes, edges and packages.
- The upstream browser checks passed on the offline and the live candidate. Every view opened without
  errors at 1440 pixels. The open organization hub kept the whole field at 1440 and 390 pixels.
- A publication rehearsal in a disposable clone staged only owned outputs and both READMEs. No
  repository publication or deployment was performed.

Representative commands actually run, with external paths abbreviated:

```sh
SOURCEFIELD_INSTALLATION=/path/to/verified/installation \
  python3 -B -m unittest discover -s tests -p 'test_*.py'

python3 -B "$SOURCEFIELD_SOURCE/scripts/check_pin.py" \
  --lock sourcefield.lock.json --workflow .github/workflows/update-profile.yml \
  --own-commit 741909cbb23147dd360edc6316b79cb0f0a294f5

python3 -B "$SOURCEFIELD_SOURCE/scripts/consumer_candidate.py" \
  --source /path/to/consumer --destination /path/to/new/candidate \
  --installation "$SOURCEFIELD_INSTALLATION" \
  --readmes '["README.md", "profile/README.md"]' --offline

python3 -B "$SOURCEFIELD_SOURCE/scripts/validate_artifact.py" \
  --root /path/to/verified/candidate --workflow-root /path/to/consumer --require-runtime

actionlint .github/workflows/update-profile.yml .github/workflows/validate.yml

node "$SOURCEFIELD_SOURCE/scripts/verify-browser.mjs" \
  --site /path/to/verified/candidate/docs --playwright-module /path/to/playwright/index.mjs \
  --browser /path/to/installed/chromium --output /path/to/browser-evidence
```

## Rollout

Add the new reusable workflow commit to the repository Actions policy before the merge. The personal
profile imports the organization from `main`. With v0.3.0 it cannot read the new format, so its
refresh stops and its published page stays unchanged until it selects v0.4.0 as well.

The checked-in output is an offline preview of the retained observations. After the merge, confirm
Validate SOURCEFIELD, run Update SOURCEFIELD and check the organization page and Pages deployment.
The local tests do not establish hosted token behavior or publication.
