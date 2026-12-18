# Local account hierarchy preparation

Use `scripts/prepare_account_hierarchy.py` with Python 3.10 or newer on Windows
or macOS (also portable to Linux). It uses only the Python standard library;
Excel, macros, shell utilities, third-party packages and Core Python imports
are unnecessary. The examples run from this skill's directory. Use `python3`
on macOS; on Windows use `py -3` or the selected Python executable. Quote paths
containing spaces. The caller selects an existing writable transient parent
outside the repository/project, readable by the subsequent Data Loader process.
Use `--output-dir` to let the helper create a unique run folder below it.
On Windows that folder and the ZIP inherit the selected parent's ACL; on
macOS/Linux the new folder is owner-only (0700), and the ZIP is 0600.
Choose an appropriately restricted parent granting the intended loader identity
read access. This option does not grant access or change existing permissions.
Do not create the handoff folder with Python `tempfile.mkdtemp` or
`TemporaryDirectory`: recent Windows Python versions apply creator-only ACLs
for their 0700 mode, which can exclude the separate Data Loader process.
An approved system temporary parent may be supplied, for example
`--output-dir "$env:TEMP"` in PowerShell or `--output-dir "${TMPDIR:-/tmp}"`
in a macOS shell, provided it is readable by the intended loader identity.

## Workflow and ownership

1. Apply the existing source/topology checks, then perform only the lookups
   selected by the routed workflow. Retain their exact results in memory.
2. Normalize prose, a table or an image into ordered node/parent records.
   Interpretation, visual parent inference and ambiguity resolution remain with
   the agent. Never ask the helper to interpret images or infer uncertain facts.
3. Call generated-source `--dry-run` after lookup evidence is available. It
   calculates the existing defaults and returns a tree, ordered review rows and
   a `review_binding`. Render the tree followed by the required review table
   and obtain the existing joint confirmation. No CSV or ZIP is created here.
4. After that confirmation, call preparation with the same request and
   `--confirmed-review` binding. Any request or evidence change invalidates the
   binding; refresh both views and confirmation. This binding detects changes;
   it does not prove user consent, authenticate lookup evidence, or approve a load.
5. Pass the returned `archive_path` to the existing `core.data-loader` session
   with its Run Book task context. Core independently captures the source,
   resolves routing, runs task rules and obtains its preview-bound load approval.
   During Core Task Hook evaluation, use captured source/context evidence;
   do not rerun preparation, reopen original sources or create a nested session.
6. After completion or cancellation, remove only the temporary package created
   by this preparation (`zip_created=true`). Never delete a supplied source ZIP.
   Retain the package until any required fresh Core session has recaptured it.
   When `directory_created=true`, also remove its now-empty parent run folder
   using an empty-directory removal, never a recursive delete or the selected
   approved parent. Preserve the directory until the retained package is no
   longer needed.

Keep requests, lookup evidence, review bindings and package integrity evidence
transient. Prefer JSON through stdin (`--request -` or `--lookup-evidence -`),
using the host's process API with explicit UTF-8 bytes, rather than shell string
interpolation or platform-dependent pipeline encodings. A JSON file may also be
used in the selected controlled transient directory and removed afterward.
Do not redirect helper output to project reports or save loader session state.
Existing permitted CSV/review deliverables retain the skill's artifact policy.

## Generated request

Synthetic example; real lookup evidence must come from the declared exact
lookups, not from these illustrative values:

```json
{
  "metadata": {
    "value_set_code": "Demo Company",
    "tree_code": "Demo Hierarchy",
    "tree_version_name": "Demo Current",
    "start_date": "2026/01/01",
    "end_date": ""
  },
  "nodes": [
    {"node": "0010", "parent": "None", "source_reference": "row 1"},
    {"node": "0011", "parent": "0010", "source_reference": "row 2"}
  ],
  "lookup_evidence": {
    "value_set": {"ValueSetCode": "Demo Company", "MaximumLength": 4},
    "values": [
      {"Value": "0010", "SummaryFlag": "Y", "EnabledFlag": "Y"},
      {"Value": "0011", "SummaryFlag": "N", "EnabledFlag": "Y"}
    ]
  }
}
```

The adapter can pass complete returned value-set/value objects; the helper
consumes only the fields above. It validates their shape and exact matches,
not their provenance or live readiness. The full declared lookup and dependency
checks still apply, including handling any disabled values according to task rules.
Exactly one selected value set is supported per local preparation call; split
multi-value-set input into separately reviewed candidates through the workflow.

`nodes` is ordered, and node/parent identifiers must be strings. A root uses
literal `"None"`; that reserved marker cannot itself be a generated node.
Optional node fields are `label`, `level` (integer or digit string), and
`template_position` (`Parent1` through `Parent30`, or `Value`). Explicit level
and template position must agree. Missing source references default to the
one-based array position. Optional top-level `label_prefix` replaces `Parent`.
Generated sort order remains blank. Unknown generated-request/metadata/node
fields fail closed so misspelled business fields cannot be silently discarded.

The review includes source order/reference, node, parent, visual depth,
generation from root, height to leaf, root starting level, FBDI level,
template position, label and label source. The agent displays the required
columns with the skill's business headings. Labels marked `suggested` need
review; supplied labels remain unchanged. Every tree uses one root starting
level, including summary siblings with different branch heights and childless
summary nodes. Detail values default to Level 31. Supplied positions are
preserved and conflicting anchors fail before file creation.

```text
python3 -B scripts/prepare_account_hierarchy.py --request - --dry-run
python3 -B scripts/prepare_account_hierarchy.py --request - --confirmed-review <retained-binding> --output-dir <absolute-approved-transient-parent>
```

## Direct CSV or ZIP

Supply the `lookup_evidence` object shown above as the standalone JSON document:

```text
python3 -B scripts/prepare_account_hierarchy.py --source <source.csv-or-zip> --lookup-evidence - --dry-run
python3 -B scripts/prepare_account_hierarchy.py --source <source.csv-or-zip> --lookup-evidence - --output-dir <absolute-approved-transient-parent>
```

Direct input requires no generated-tree review binding. Validation never
rewrites CSV quoting, line endings, dates, root markers, labels, levels, row
order, sort order, BOM or the permitted blank eleventh field. The optional
eleventh field is discarded in the validation view only, preserving all bytes.
Missing required Parent values remain errors; they are not replaced with None.

A supplied canonical hierarchy-only ZIP is returned unchanged at its original
path; the selected `--output-dir` or `--output-zip` argument is unused in that case. Its basename
must already be `glsegmentvaluesandhierarchy.zip`. A mixed ZIP containing the
permitted values CSV is filtered into a new hierarchy-only ZIP, and an accepted
case variant of the hierarchy member is packaged under its canonical name.
In both cases the selected hierarchy CSV bytes remain unchanged. Source files
are never overwritten or removed. Unexpected members are rejected.

## Outputs, limits and failures

Successful preparation returns one JSON object with `archive_path`,
`row_count`, `zip_created`, `live_validated=false` and `submitted=false`.
New-package results also include `directory_created` for precise cleanup.
Readiness is local preparation readiness only. A generated dry-run returns
`review_required`; a direct dry-run returns `local_validation_passed`, with no
files written. No report/approval file is created by the helper.

New ZIPs have one exact root member, deterministic entry timestamps and UTF-8
CSV bytes. Generated CSV uses CRLF, independently of the host OS. Publication
uses exclusive creation and verifies bytes and ZIP members through the original
open file. It never reopens the output pathname for verification. Windows pins
the approved parent and any new run directory with non-reparse handles that deny
rename/deletion; failed files are deleted through the exclusively owned file
handle. POSIX creates through pinned no-follow directory descriptors and checks
directory and file identities before returning success. Existing outputs and
symlinks are never replaced. `--output-zip` remains available
for an exact canonical filename in an already suitable directory; the caller
owns its directory selection. Do not use an owner-only Python temporary folder
for a Windows cross-process handoff, even with that option.
Core must also reopen/capture
the source from its own process context before upload. The helper checks that
direct native ZIP input has not changed during local validation.
If Core cannot read the package, stop before upload and correct the selected
parent or execution context before a fresh preparation/session. Never broaden
ACLs automatically, grant Everyone access, or change a captured/approved file.

On publication failure, newly created empty run directories may remain. On
POSIX, a partial or completed mode-0600 file may also remain: portable POSIX
cannot atomically unlink only a particular inode, so failure handling never
deletes an output pathname that another process could have replaced. No failed
publication is returned as ready for loading. Preserve unrelated replacement
files and use controlled recovery to inspect and clean up only the failed run's
owned artifacts; never recursively delete the selected transient parent.

Source JSON/files and total uncompressed ZIP content are limited to 64 MiB;
ZIPs contain at most two members with a maximum compression ratio of 1000:1.
Reject nested/absolute/drive-qualified/traversal paths, symlinks, encryption,
duplicate names (case-insensitive), corrupt hierarchy members and unknown files.
Archive inspection never extracts members to disk.

Contract failures return nonzero status and JSON `failure_class=input_validation`.
Filesystem failures return `artifact_persistence`. Messages omit raw payloads
and OS exception details. No automatic retries, authentication, downloads,
Fusion calls, loader submission or polling occur. Preserve only the existing
sanitized run diagnostics through project services; never persist request
content or review bindings as proof of loader approval.

## Offline verification

From the repository root, use the selected Python executable:

```text
python3 -B -m unittest discover -s pillars/erp/financials/financial-reporting-structures/manage-account-hierarchies/noship/tests -p test_*.py
```

Run the same command on Windows and macOS. Fixtures are synthetic and tests use
temporary paths, including spaces and Unicode. A successful Windows run alone
does not constitute macOS execution evidence. Regressions cover replacement of
an output directory before verification, preservation of unrelated replacement
files, descriptor-based verification, Windows handle-based cleanup and handle
release, and POSIX directory/file identity changes.
