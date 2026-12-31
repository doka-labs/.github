# Validation

On December 31, 2026 the local checks used the published Sourcefield `v0.3.0` CLI and browser
runtime at `c51beca58960549e3f05001dcc6afe998d1780bf`. The release, both archives and the lock were
verified against the upstream repository on macOS arm64.

## Profile and package evidence

A strict live candidate used public GitHub and NuGet requests without credentials. A temporary
checkout tracked the exact proposed organization manifest because strict generation rejects
uncommitted changes to that file. All sources succeeded without warnings.
These values describe that run. Future refreshes resolve versions again.

| Family | Versions and targets | Published IDs |
| --- | --- | ---: |
| MySql | 11.0.3 (.NET 11), 10.7.3 (.NET 10) | 3 |
| SafeMigrations | 11.1.1 (.NET 11), 10.8.1 (.NET 10) | 5 |
| NestedSet | 11.0.0 (.NET 11), 10.4.1 (.NET 10) | 6 |
| Tabular | 1.2.0 (.NET 10 and 11) | 2 |
| Graph | 10.1.0 (.NET 10) | 6 |
| Scim | 10.0.0-rc.2 (.NET 10), prerelease | 9 |

The live candidate has 71 nodes, 184 edges and 31 published packages. The live canvas measured
1800 by 1624. The organization hub counted seven public projects and one private project.
RelationalLab remained unlinked. Compared with the published images, the text of the README artwork
changed only in the Scim version. Both READMEs stayed the same.

`import-history` read the committed states of this repository. The history covers 116 published days
since September 6, 2026 with 94 full snapshots.

## Executed checks

- The lock, reusable workflow, tooling checkout and executing identity matched. Both workflows
  passed actionlint. All 22 consumer tests passed with the released installation, also on the state
  left by a rehearsed refresh.
- The offline and strict candidates passed artifact checks with the complete browser runtime. The
  offline candidate has 62 nodes, 168 edges and 22 published packages. It keeps the nine Scim
  packages planned because only a live query confirms them. Locked replay reproduced it exactly.
- Chromium showed the live candidate without errors and without horizontal overflow at six sizes
  from 1440 to 320 pixels.
- The upstream browser checks for icons, packages, field and header passed on the live candidate. The
  page checks expect an empty history, so they do not complete on this profile.
- An isolated copy of the personal profile accepted the new manifest from its import capture. Without
  further bindings, eleven technologies appear twice on its page. With them, none do. Its README and
  the text of its image stay the same in both cases.
- A publication rehearsal in a disposable clone staged the owned outputs and both READMEs. A second
  run changed nothing. No repository publication or deployment was performed.

Representative commands actually run, with external paths abbreviated:

```sh
SOURCEFIELD_INSTALLATION=/path/to/verified/installation \
  python3 -B -m unittest discover -s tests -p 'test_*.py' -v

python3 -B "$SOURCEFIELD_SOURCE/scripts/check_pin.py" \
  --lock sourcefield.lock.json --workflow .github/workflows/update-profile.yml \
  --own-commit c51beca58960549e3f05001dcc6afe998d1780bf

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

The repository Actions policy includes the pinned generator. The personal profile imports the
organization from `main` and already uses Sourcefield v0.3.0, so it can read the project connections.
Publish this manifest first. Then add the bindings for the shared technologies to the personal
profile together with a capture of the published manifest.

The checked-in output remains owned by Update SOURCEFIELD. After the merge, confirm Validate
SOURCEFIELD, run Update SOURCEFIELD and check the organization page and Pages deployment. The local
tests do not establish hosted token behavior or publication.
