# Preparation, advisory evidence, and scope choices

Applies to the HCM Tool `profile-*` and `talent-profile-*` skills and their
child tasks. This pillar policy replaces older requirements for separate local
package-preparation approvals, mandatory auxiliary probes or role-inspection
certificates, and template refresh based only on elapsed time.

## Optional evidence

- A stale, incomplete or unreadable current export used only for duplicate
  detection is advisory. Ignore its rows, preserve a sanitized diagnostic,
  report unknown target state, and continue. Do not refresh it through another
  export. Evidence needed for actual parent/dependency values remains required.
  Contradictory task/target/hash claims and unsafe artifact paths still block.
- Template age alone is advisory. Reuse a validated native template with correct
  task, target provenance, members, metadata, headers and hash. A future capture
  timestamp, invalid time range, wrong schema or altered bytes remains invalid.
  This age rule does not apply to current business-state evidence used to
  preserve existing rows. Never describe old metadata as a fresh live check.
- Separate role inspection is optional. Record unavailable inspection as access
  unverified and continue to the declared executor. Actual authentication or
  authorization failures on required operations remain blocking. Do not infer
  import privileges from login or a successful read.
- Notification FSM workflows skip the auxiliary `talentNotifications` REST
  capability probe by default. If separately requested for diagnostics, its
  failures are advisory for FSM; it supplies no package or identity data.

## Local preparation and final approval

A user request to prepare or implement configuration authorizes reversible
local normalization, preview and package construction for that requested scope.
Do not ask for `PREPARE PACKAGE`, a provider-row approval, or another local
preparation confirmation. Preserve all row, source, dependency and archive
fingerprints as integrity checks; do not manufacture an approval statement.
Show unresolved material business choices before constructing dependent values.

Core Data Loader's normal immutable preview and approval still govern upload
and submission. Preparation receipts are not persistence approvals. Changed
scope or bytes require a new final preview. A known submission or uncertain
result never authorizes automatic retry. Controlled certification remains
limited to its explicitly selected capability and permitted environment; local
preparation does not promote a provider to general use.

## Task ordering

Use [local sequence fallback](local-task-sequence-fallback.md) for the selected
HCM Tool profile/talent-profile tasks when discovery lacks ordering metadata.
Record the failure and derive order from confirmed dependencies, catalog,
workbook or stable task order. Task identity, actual prerequisite data, provider
support and the active Run Book contract remain required. For a project blocked
by initial Run Book creation, use the pillar-owned
[proxy and recovery route](proxy-and-runbook-recovery.md); never treat that gate
as an optional duplicate check.

## Multi-task requests

If one task is unsupported, offer **Continue with independent supported tasks**
or **Wait for the complete set**. This is a material scope choice, not another
local-preparation approval. Never remove rows without that choice.

Use the content-library `subset-plan` and `subset-select` helper commands where
the canonical complete-set contract applies. Bind the proposed selection to the
original request, target, complete dependency review and excluded rows. Known
parent/related-record links add dependencies automatically; tasks depending on
excluded tasks are also excluded. Missing dependency review or a confirmed cycle
blocks subset selection. Preserve the original complete request and all excluded
work. Build a new selected-scope contract and preview, invalidate prior approvals
and hashes, and let Data Loader approve the new immutable artifact. Unsupported
tasks remain deferred; selecting a subset cannot enable their provider routes.
For other pillar routes, apply the same explicit choice and dependency checks
through their existing task/package contracts; do not use the content-library
helper to process a foreign task schema.

### Local helper usage

From the content-library skill directory, capture local preparation with:

```sh
python3 scripts/build_profile_content_library_preview.py prepare preview.json
```

For a mixed supported/unsupported canonical request:

```sh
python3 scripts/build_profile_content_library_preview.py subset-plan complete-set.json \
  --target-environment-alias TEST_TARGET --task-dependencies reviewed-task-dependencies.json
python3 scripts/build_profile_content_library_preview.py subset-select subset-plan.json \
  --choice continue_with_independent_supported_tasks --selection-fingerprint <displayed-fingerprint>
```

Save each JSON result as a project artifact. `reviewed-task-dependencies.json`
maps every source task code to its prerequisite task codes in this request.
An empty array means dependency review established independence; absence of
discovery metadata is insufficient. The selected result contains the unchanged
source plan, selected contract and new preview. Show the proposed selection and
exclusions to the user before running `subset-select`; use `wait_for_complete_set`
for their wait choice. This command records scope selection, never submission
approval. Preserve the deferred work in the project plan and completion report.
