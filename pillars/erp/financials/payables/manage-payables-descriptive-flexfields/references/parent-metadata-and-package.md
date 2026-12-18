# Payables DFF parent metadata and native package preparation

This workflow uses the current task export or saved header evidence
from the authorized Fusion setup UI or the user.

## Resolve identity and parent values

Default omitted ApplicationId to `200` within Payables scope. Derive the exact
DFF code from the unambiguous documented business-object/table mapping in
SKILL.md. Do not ask the user to repeat either. Preserve explicit identities
and resolve conflicts; never relabel unrelated application rows in the export.

Find the native parent matching ApplicationId and DescriptiveFlexfieldCode
in a successful current-data task export. Preserve exported values and explicit
blanks in the fields retained in the package. Apply the Description rule below
to the parent CSV. Missing required headers, malformed rows or duplicate matches
are errors.

When the export omits the parent, use the seeded Name for the exact DFF
code in SKILL.md. Obtain its saved Segment Separator through the
[reference lookup rules](../ora-resource/ora_reference_lookups.md) using the
authorized setup UI or the value reported by the user for the same
environment and application/DFF. When reading Segment Separator in the UI,
also capture the full saved Description. Record an observed blank as an
empty string and an unavailable Description as unknown. Show the source
of each value and wait for required saved evidence before packaging.
Resolve task membership and assignments through the
[baseline rules](../ora-resource/ora_reference_lookups.md).

Description is editable and optional. Omit the Description column from the
entire native parent CSV and remove its matching attribute and type from
the parent business object in `ASM_SETUP_CSV_METADATA.xml` when none of the
selected DFFs requests a Description update. Keep context and segment
Description columns and metadata intact.

When a selected DFF requests a Description update, include the column for
all selected parent rows. For each row, use the exact explicitly requested
Description first, including an explicit blank or an explicitly requested
seed restore. For a row without a requested value, read the full saved
Description in the authorized setup UI for that exact environment and DFF.
Use this rule for exported and omitted parents alike. A visibly blank
Description is an empty string. If the saved value is unavailable, stop
before packaging and record the affected DFF. Show each value and whether
it is requested or saved evidence in the preview.

The registered DFF header Name is read-only. Reject header rename requests and
any candidate whose header Name differs from the name resolved by this workflow.

## Native parent rows are required

Include each selected existing DFF's native row in
`FND_APP_DESCRIPTIVE_FLEXFIELD.csv`, even when it was absent from the export.
For an export-omitted parent, populate the resolved identity, Name and Delimiter
in the native headers. Apply the shared Description column rule above.
Leave server audit fields unpopulated. The row represents the existing
registered DFF.

Run `scripts/prepare_native_parents.py` before Data Loader capture. It adds a
missing selected root row without replacing existing rows, then checks every
dotted native foreign-key group, including context, usage and page parents,
against its CSV. Missing, ambiguous, blank or mismatched keys block output.
It does not synthesize contexts or other parents to repair broken links.
Preserve native metadata, headers, and original rows subject to the parent
Description omission rule. Apply requested changes only to their corresponding parent rows. Preserve unrelated CSV member bytes.
For native segment rows of the selected DFF, the helper defaults a blank
`BIEnabledFlag` to `N` for a new row and preserves the exact exported flag for
an existing row. Serialize an explicitly reviewed `Y` or `N` directly. If an
update uses verified assignment evidence outside the export, serialize its
verified current flag when the request leaves it unchanged. Compare each
included flag with the reviewed blueprint before approval.
After Data Loader capture, evaluate the captured native sources only; do not
reread files or rerun the helper while approving a retained session.

```bash
python3 pillars/erp/financials/payables/manage-payables-descriptive-flexfields/scripts/prepare_native_parents.py \
  --project-root project/<project> \
  --baseline project/<project>/exports/<current-task-export>.zip \
  --candidate project/<project>/exports/<candidate>.zip \
  --environment <confirmed-environment> \
  --dff-code <derived-code> \
  --output project/<project>/exports/<candidate-with-parents>.zip
```

For an omitted parent, pass
`--current-parent-metadata project/<project>/baselines/<current-header>.json`.
The JSON object contains `environment`, `ApplicationId`,
`DescriptiveFlexfieldCode`, and `Delimiter` as strings. Copy the
exact saved Segment Separator from the setup UI or the value reported by
the user. The helper supplies the Name from the seeded catalog. Represent an explicitly observed blank separator
with an empty string. Supply the exact UI-observed Description for any row
that needs a saved value under the shared-column rule.
The helper verifies the evidence identity against the selected environment
and DFF before adding the parent row.

In single-DFF mode, pass `--description` with the exact explicit replacement
or seeded value requested by the user. Use `--description ''` for an explicit
clear or a blank seed restore.
Pass `--delimiter` only for an explicit user request to change the saved
Delimiter. Supply exactly one nonblank character. Reject requests to clear
Delimiter or set it to null. Omit the argument when the user only reports
the current setting.

## Prepare a header-only update

Use a current-data export for the exact task and environment. Confirm the
existing parent and preserve fields that the request leaves unchanged. If
the export omits the parent, pass the saved Segment Separator through
`--current-parent-metadata`. Review the current and requested values
before packaging. Supply `--description`, `--delimiter`, or
both according to the user's explicit request.

```bash
python3 pillars/erp/financials/payables/manage-payables-descriptive-flexfields/scripts/prepare_native_parents.py \
  --project-root project/<project> \
  --baseline project/<project>/exports/<current-task-export>.zip \
  --environment <confirmed-environment> \
  --dff-code <derived-code> \
  --header-only --delimiter '<requested-delimiter>' \
  --output project/<project>/exports/<header-update>.zip
```

For multiple DFFs, pass `--dff-selections` in place of `--dff-code`,
`--current-parent-metadata`, `--description` and `--delimiter`. Store the JSON
under the project. Key the object by exact DFF code and use these properties
for each selected DFF:

| Property | Value |
| --- | --- |
| `description` | Exact explicitly requested Description, including an empty string for a clear. |
| `use_saved_description` | Set to true only if the user requested a Description update without specifying a value. |
| `delimiter` | An explicitly requested one-character, nonblank replacement. |
| `saved_header` | Saved header evidence with the same identity fields as `--current-parent-metadata`. Include `Delimiter` for an omitted parent. Include the exact UI-observed `Description` whenever the package needs it and this DFF has no explicit Description value. |

Use this JSON option also for a single DFF when the user requests a Description
update without providing the value. A row with saved Description evidence alone
does not cause the package to include the column.

The helper can build a header-only candidate directly from the export. It
writes one parent row per selected DFF in the same CSV and keeps all other
CSV members headers-only. For a supplied candidate, it blocks unrelated
parents on a header-only update or when including Description. It checks
preserved fields and resolves Description from the reviewed values and
saved evidence. Verify the same values in the immutable Data Loader capture.

The helper performs local derivation, preparation and parent validation only.
All source and destination ZIPs must resolve under the selected project's
`exports/` directory. The helper uses POSIX directory-relative no-follow I/O
and exclusive file creation, rejects path/link escapes and overwrites, and
removes a partial output if serialization fails. Hosts lacking these file
operations receive an explicit capability error; no weaker fallback is used.
The calling workflow owns environment/currentness checks, design validation,
assignment coverage, the authorized setup UI read, and import approval. The
local helper consumes the saved evidence and performs no UI operations.

After approved import, inspect data-set errors and FSM ProcessLog. A missing-
parent/skipped-target warning is not successful target creation. Verify the
exact target change and check the saved header against the resolved parent row
before deployment. Compare Delimiter with the requested or pre-import saved
value. Compare Description with the requested value, or with the pre-import
value if it was observed. When a fresh export omits the parent, use the same
saved header evidence route for the exact target and report any field that
could not be verified. For a separately approved deployment, report the core
deployment result separately from the saved-header read-back. A header-only
update completes with saved read-back unless deployment was separately requested.
