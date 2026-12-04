# Offline package validation and export comparison

The verifier reads local artifacts only. It does not authenticate, submit,
monitor, export, grant approval, or establish that supplied files came from a
successful live import. Use the Implementation Router, active Run Book, core
Data Loader and shared exporter for those workflow stages.

Preflight source paths and new report destinations under the selected project
using the core artifact path validator. Existing report files are never
overwritten. Keep raw exports in the project exports directory; verification
reports and field requirements belong in project artifacts. Do not commit them.

## Candidate validation

```text
python3 <task>/scripts/verify_package.py validate --input <normalized.json> --snapshot <snapshot.json> --template <template.zip> --baseline <current.zip> --candidate <candidate.zip> --environment <selected-environment> --output <new-validation.json>
```

`--dry-run` performs the check and prints its result without writing a report.
Exit 0 means PASS; exit 2 means invalid inputs or a failed comparison. The
candidate must be validated with the same source files used to prepare it.

The verifier reruns exact destination lookup/set/code preflight against fresh
evidence, checks source hashes and environment/release, and reads the candidate
without invoking the builder. It independently derives selected-row expectations
from requested changes and retained source records. Every column is checked,
including preserved DFF values, audit/transient serialization, derived module
context, new-record refresh flags, and selected translations.
Module context is derived for creates only; updates retain its exact baseline
values because changing a merchant code does not request module reassignment.
Extra, duplicate,
missing or unrelated candidate rows fail. Metadata must equal the current-data
baseline byte-for-byte, while the template remains header-only.

The report binds model, snapshot, template, baseline and candidate hashes. Stable
requirement IDs identify member, full record key and field. Validation does not
repair or rewrite a candidate. A failed candidate must return to preparation
and review through the governing workflow.

## Export comparison

```text
python3 <task>/scripts/verify_package.py reconcile --input <original-normalized.json> --snapshot <original-snapshot.json> --template <original-template.zip> --baseline <original-current.zip> --candidate <submitted-candidate.zip> --validation-report <original-validation.json> --export <fresh-post-import-export.zip> --environment <selected-environment> --output <new-comparison.json>
```

Reconciliation revalidates the source-bound receipt at its recorded validation
time. This preserves the original fresh-reference check when monitoring takes
longer than one hour; it does not authorize a new build from expired evidence.
The receipt must exactly equal revalidation, including all hashes and expected
values. Future or timezone-free validation timestamps are rejected.

Require a distinct native completed export with matching environment, task,
schema and release. A baseline or candidate replay fails. The shared exporter
and governing controller must independently establish its fresh acquisition and
causal relationship to the original successful process. The report always
identifies its evidence level as `offline_export_comparison` and leaves
`live_import_verified=false`; a report alone cannot qualify a live outcome.

Requested and preserved business values are compared for selected records and
all pre-existing exported records, including retained translations and DFFs.
The matrix retains separate requested, normalized expected, candidate and
persisted values. Every original requirement ID receives a disposition, even
when its entire persisted row is missing. System-managed fields retain explicit
NOT_APPLICABLE rows with a reason; their candidate serialization was checked
during validation.
System audit values and the source-declared transient UpdateStartDate are not
treated as user-owned persisted values. Only the observed date-only slash and
hyphen representations have field-scoped calendar equivalence; reports retain
both raw values and mark equivalence separately. For a newly created code only,
the exported ModuleId must exactly equal the unique parent type's nonblank
ModuleId in the original source-bound reference snapshot. SRC-VO's explicit
type-to-taxonomy join establishes this export projection; it does not establish
import canonicalization. The matrix keeps the submitted blank, exact expected
parent value and raw exported value separately, with source path/hash and
snapshot provenance. Missing/ambiguous parent evidence or a different exported
value fails. Existing code ModuleId and all other module fields retain their
normal exact comparison. No other blank-to-value equivalence is assumed.

Concurrent unrelated additions are listed separately. New-code translations
require the reviewed generated-translations policy plus a fresh complete
environment/source-bound installed-language profile. Candidate CSVs remain
unchanged: the report adds anticipated persisted rows only. Missing profile is
an unresolved CREATE warning and prevents a clean live handoff. Existing retained
translations keep exact preservation checks except the explicitly requested
text coordinates in the uniquely resolved source-language group. The source and
inherited-row rules in export-backed-text-updates.md are validated independently
of serialization; Language, SourceLang and independent groups remain unchanged.

For each new parent, require exactly one generated row per installed I/B language,
all parent keys, exact parent Meaning/Description and refresh N. Every child
column receives a stable requirement. SourceLang must be nonblank, installed and
uniform across that parent's generated rows; raw values and this predicate's
limited scope remain visible. Equality to the unobserved import-session language
is not asserted. Audit values remain system managed. Missing, extra, duplicate,
uninstalled, misparented or conflicting translations fail. No expectation is
inferred merely because a row appeared in the package. This is neither
translation authoring nor automatic rollback.

These customer runtime commands do not themselves establish compatibility with
a developer E2E campaign protocol or replace its required verified adapter and
catalog.
