# Architecture

This repository is the configuration and public output consumer for the doka-labs organization
profile. Sourcefield owns generation and the browser runtime in
[kdominic89/sourcefield](https://github.com/kdominic89/sourcefield). The consumer selects immutable
release `v0.3.0`, source commit `c51beca58960549e3f05001dcc6afe998d1780bf`.

## Ownership

| Surface | Owner and purpose |
| --- | --- |
| `config/organization.toml` | Canonical public doka-labs facts: projects, technologies, publications, packages, icons, and maintainer attribution |
| `config/profile.toml` | Organization presentation, local manifest import, collection policy, placement, radii, and curved connections |
| `sourcefield.lock.json` | Matched immutable native CLI and browser release identities and archive digests |
| `.github/workflows/` | Consumer validation, refresh schedule, repository publication, and Pages deployment |
| `assets/` and generated `docs/` text | Captured inputs, ownership inventory, current state, rendered output, and retained history |
| `README.md` and `profile/README.md` | Authored context with explicitly managed project and package sections |
| `tests/` | Consumer configuration, publication, and presentation contracts |

The local import in `config/profile.toml` composes `config/organization.toml`. Organization facts
are edited once in that manifest; the profile keeps its own layout. The maintainer is
[kdominic89](https://github.com/kdominic89), Administrator & Core Maintainer. Approved private-project
summaries remain public editorial content, without private repository URLs or implementation details.

The manifest shares the hub, eight project orbits, provider badges and package artwork.
Each project states what it is built with, what it integrates and what it supports, with a short
purpose for every technology. The page shows them in its Capabilities view and in the details. The
README images do not draw them.

The organization profile selects compact cards in two rows of three. Sourcefield places
the cards below the project field and expands each row to fit its tallest family.

Each family reads active majors from the public project's `.github/release-policy.json`
and framework targets from each active branch's `Directory.Build.props`. NuGet supplies
stable versions per major for the configured owner. MySql, SafeMigrations and NestedSet
can show separate EF Core lines. Tabular can target two frameworks on one package line.
Counts use distinct package IDs. Scim plans have no NuGet destination or version until
a verified publication is observed. Both READMEs keep the unversioned package links.
The workflows project has no package feed. RelationalLab has no repository link or policy read.

## Generation and publication

The update workflow calls the full-SHA reusable `generate.yml`; its SHA must equal the root lock.
Generation uses the matching CLI/runtime pair and returns a validated complete candidate with both
selected READMEs. It has read-only repository permissions and does not publish.

Push and pull request validation check out the same pinned shared tooling, verify the lock and caller
pin, bootstrap the matched release pair, run consumer checks, and generate/validate an isolated offline
candidate with read-only permissions. The manual and daily refresh use strict live collection.
Publication is serialized: upload the candidate's complete Pages artifact first, then apply owned
files and the selected README sections against the expected source HEAD. Repository publication must
succeed before the dependent Pages deployment. A failed push stops deployment.
Before deploying, the caller checks the current default branch against the published commit,
including on retries. A stale artifact requires a fresh update.

The browser runtime and its `docs/runtime-manifest.json` are supplied by the release and included in
the complete Pages artifact. Generation verifies the raw installed runtime before projecting
organization identity into site metadata and updating the projected manifest. Generated `docs/` is
output, not a substitute for the installed raw runtime. Git tracks the published page files but
ignores the runtime manifest, local caches, and `dist/`. This repository contains no copied Rust
workspace or runtime build pipeline.

## State and recovery

The consumer wrapper selects `assets/source-snapshot.json` as retained observation input.
Offline generation and locked replay preserve its exact bytes, original date, and source statuses.
The separate `assets/render-snapshot.json` records the effective input: an offline Preview is undated,
while the retained Live capture keeps its actual date. A generation-record schema 2 envelope binds
six captured inputs and the exact authored configuration and generator identity. Regenerate with the
matched release pair after an upgrade; older generator records cannot be replayed by the new pair.

Offline updates require the retained observation capture; they do not substitute the empty native
first-authoring seed. A first online refresh may collect without a prior capture or seed. Malformed
existing captures, missing required imports, and strict collection failures prevent publication.
Preview and fallback data must not be relabeled as live. Offline, replay, and no-history generation
retain the existing archive/index bytes; a successful live refresh applies the configured retention.

Migration converts retained legacy state and archives to schema 3 while preserving their facts
and timestamps. A complete original recovery copy is kept outside the repository. Recover a
complete matching data/runtime set; see [Maintenance](MAINTAINING.md).

`import-history` added the published days since September 6, 2026 from this repository's Git
history. `docs/history/timeline.json` keeps package counters and dated changes for every day without
a limit. Full snapshots stay daily for `history_daily_days = 90` and weekly before that, up to
`history_limit = 1024`. Days on which a project or package appeared or disappeared are never dropped.

README SVGs are image surfaces. Accessible project/package links and the Pages link remain outside
them. Pages provides the interactive field, semantic navigation, pause, and reduced-motion behavior
from the pinned runtime. See [Sources](SOURCES.md) for the upstream contracts.
