# Maintenance

Edit doka-labs facts in `config/organization.toml`. Keep profile placement, radii, curves, rendering,
collection, and presentation settings in `config/profile.toml`. Its local import brings the canonical
manifest into the organization profile. Edit neither generated SVG/JSON nor managed README sections
as the content source.

## Content refresh

Review project summaries, visibility, package identities, and maintainer attribution before generating.
Approved private summaries and connection purposes must not expose repository URLs or implementation
details. Package versions
and counts are observed registry data. New publication families need deliberate manifest changes;
discovery stays inside the configured owner and package-ID prefixes.

A supplied maintainer role must remain nonempty after trimming whitespace. This rule also applies
to retained archives from older generators: a supplied blank role rejects generation. Omitted
optional maintainer attribution is valid; supplied attribution requires a nonblank role. Inspect
history before an upgrade; do not silently rewrite or discard an archive to bypass admission.

Select both `README.md` and `profile/README.md` during generation. Their managed project and package
sections use complete marker pairs; leave authored text outside those markers intact. Omission of a
README never authorizes its deletion. Preview in a separate directory using the pinned shared tools
and matching installation described in [Setup](SETUP.md).

Run consumer checks and inspect generated output and the actual browser. Confirm both themes, static
rendering, accessible links, mobile layout, retained history, pause, and reduced motion. Offline output
must retain its offline status. The wrapper selects
`--fallback-snapshot assets/source-snapshot.json` for retained observations and live fallback.
Offline generation and replay preserve that existing capture byte for byte, including its date,
source statuses, and approved observations. The separate `assets/render-snapshot.json` records
effective privacy-filtered input; offline Preview is undated there. Keep both snapshots and the
matching generation record tracked. A previously approved raw aggregate can remain retained while
current rendering omits it. Locked replay uses the recorded effective input rather than today's
credential selection.

Generation-record envelope schema 2 binds six fixed inputs. Only envelope schema 2 is supported.
Older generator records require regeneration with a matching CLI/runtime pair. Validation
distinguishes record schema, generator identity, authored-input drift, and capture corruption.
Regenerate with the matching pair after an implementation upgrade before validating or replaying.

Missing offline/replay observations or required import captures fail without seed substitution. A
first online refresh may collect without a prior capture or seed; malformed existing captures,
unsupported snapshot schemas, and filesystem errors remain fatal. `config/offline-snapshot.json`
remains an initial direct native offline-authoring seed. Offline, no-history, and replay runs retain
existing archive/index bytes; allowed live generation applies the configured retention. Strict live
failures block scheduled publication; investigate source status instead of deleting warnings or
treating fallback observations as current.

## Release lines

Keep `release_policy = true` in each NuGet family's `family_info` table. The family and its
public project share an ID. Maintain active package majors and branch targets in the project
repository. A multi-target branch still represents one release line. Never copy observed
versions into this manifest. The existing workflow token covers the public policy reads.

Scim starts with planned IDs. After publication, verify the owner, detected package links
and counts in both READMEs and the SVG. Move confirmed entries into `packages` to retain
their links independently of future discovery. Preserve the package IDs used by the badges.
See [release line behavior](SOURCES.md) for the pinned generator contract.

## Technologies and connections

Declare every technology once in the `technologies` list. Each project explains its technologies in
`connections` with a role and a short purpose. Name a `package` when only that package needs the
technology. Its connection appears once the package is part of the inventory.

The personal profile shares technologies through `[shared_technologies]`. Publish a new technology
here first, because the personal profile rejects a binding without its canonical definition. Then
bind it there if the profile already has a technology with the same meaning. Without the binding,
that technology appears twice on the personal page.

## Repository caption

The canonical manifest owns `repository_caption = { source = "selected-projects" }`.
The organization hub shows `7 public / 1 private repos` in SVG text and its accessible label.
This counts the eight curated projects, including the private, unlinked RelationalLab; it is not
an account inventory and needs no token for private repositories. Both profiles import this
same caption setting. Labels and the suffix can be edited in the manifest without another
Sourcefield release once all importers support the field.

## Generator upgrades

The root `sourcefield.lock.json`, update workflow's reusable reference, and validation workflow's
shared tooling checkout must select the same full source SHA. Native CLI and browser archives must
come from that release. Obtain an authenticated new lock, then use `scripts/check_pin.py --prepare`
from the reviewed Sourcefield checkout to prepare the paired lock/update-workflow change in a new
external review directory. Inspect both files and the validation tooling checkout and identity-check
argument, then verify consumer candidates before adoption. Update the exact reusable-workflow
allowlist entry in this repository when the reviewed source SHA changes; leave its existing allowed
Actions intact. Ordinary content refreshes do not upgrade the generator.

Upgrade every importer before publishing a newly supported field in the canonical manifest.
The personal profile imports `config/organization.toml` from this repository's `main`.
Its lock and workflows must select at least `v0.3.0`, because earlier generators reject project
connections. Keep the existing personal layout until
its own design change is ready. Test both profiles with the same canonical organization.

A pin upgrade leaves the currently published generated output intact. The next Update SOURCEFIELD
run regenerates output and replay records using the new CLI/runtime pair. Validate a separate
candidate first; do not publish an offline Preview merely to replace the generator identity.

To roll back to `v0.2.0`, remove the project connections and the daily history settings. Then
restore a compatible manifest and layout, both workflow pins, the lock, captures, generated output,
retained history and ownership inventory together. Sourcefield v0.2.0 rejects the connections, the
daily history and its larger limit.

Shared tooling must come from the selected commit. `docs/runtime-manifest.json`, installations,
caches, and `dist/` remain ignored. The Pages artifact includes the complete runtime. Keep
`/docs/pkg/` ignored as well. The ownership inventory of the previous version still lists its
WebAssembly files, and publication would otherwise try to remove files Git never tracked. Generator,
collection, rendering, and runtime implementation changes belong in the upstream repository. The
generator verifies the complete raw installed runtime before projecting profile identity, palette,
favicon, and page metadata into output. The projected manifest updates those output digests while
retaining generator identity. Generated `docs/` is not a replacement for the raw runtime supplied
through `--runtime`.

## Publication failures

The update workflow preserves cron `17 3 * * *` UTC and explicit two-README selection. The reusable
job generates with read-only permissions. The caller serializes publication, uploads the Pages artifact
before repository mutation, and checks the expected source HEAD before applying only owned files.
Pages deploys after successful repository publication. An upload failure or source conflict leaves the
candidate unpublished; inspect and retry from a valid source revision.

If the repository publication succeeded and deployment failed, retry the saved artifact only
when the published commit is still the default branch head. Otherwise run a fresh update.
The deploy job checks that commit before handing the artifact to Pages.
Verify the served page after the deployment completes; local checks do not establish public success.

## History and recovery

The migration preserves the facts and timestamps of the retained legacy archives in schema 3.
Original working files, matching runtime, and Git history have a separate external recovery copy.
The history covers the published days since September 6, 2026. The indexed snapshots and
`docs/history/timeline.json` are the retained history to protect. Live generation applies
`history_daily_days = 90` and `history_limit = 1024`. Older full snapshots become weekly, but the
daily record in the timeline is permanent. It contains the names of all projects. Keep captured
inputs, generation records, and the generated ownership inventory tracked so a previous consumer
revision and its immutable release can be replayed. Restore retained source and effective render
snapshots together with their matching generation record.

For interrupted generation, preserve the transaction journal and recovery material and confirm no
writer remains. Follow the pinned upstream
[recovery procedure](https://github.com/kdominic89/sourcefield/blob/c51beca58960549e3f05001dcc6afe998d1780bf/docs/operations.md#publication-and-interruption),
including exact lock-token verification when a lock exists. Restore the complete matching runtime,
data, and index set. Do not remove a stale lock or mix old executable/new state without diagnosis.
Actions artifacts are temporary operational copies; retain separate recovery material when required.
