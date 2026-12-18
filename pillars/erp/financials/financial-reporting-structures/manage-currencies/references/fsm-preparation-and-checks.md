# Manage Currencies FSM Package Preparation

Use this procedure for artifact handling within the enclosing
[task workflow](../SKILL.md#routed-preparation-and-execution).
The [CSV contract and mapping](../SKILL.md#csv-and-type-contract) define package
shape; the six owning ora-resource files define validation, defaults, lookups,
dependencies, design checks and diagnostics. Read them through the
[rule ownership and read order](../SKILL.md#rule-ownership-and-read-order).
This reference adds no executor or alternative rule set.

## Acquire and Retain the Template Baseline

At the declared export step, use the host's available Python executable:

```text
python shared/setup-export/task-level-export/scripts/export_setup_task_csv.py --task-code FND_MANAGE_CURRENCIES --offering-name Financials --functional-area-name "Financial Reporting Structures" --project-id <selected-project> --token-cache auto --wait-seconds 300 --poll-interval 15
```

Omitting `--data` selects template/spec mode. Honor the exporter's identity,
privilege, catalog, destination and process checks. Retain selected environment,
release, task, mode, process/status binding, original metadata, member names,
header/types and fingerprint in the project. Store exports under that project's
`exports/`. Reuse the baseline only while those compatibility checks pass.
A failed, warning, incomplete or incompatible package cannot become the baseline.

Require the task/object and CSV shape specified in the enclosing skill. Keep
the original package immutable and prepare a separate artifact. A populated
`--data` export is conditional on needing existing values, as declared in the
task workflow; it is not the source of create defaults or negative identity
evidence. A template contains no existence evidence, and FSM data exports exclude
seeded data.

## Capture Identity Evidence

Execute the single `check_currency_identity_conflicts` contract in
[reference lookups](../ora-resource/ora_reference_lookups.md#lookup-operations)
and apply [design enforcement](../ora-resource/ora_design_enforcement.md#design-rules).
Retain its current target, language, request/finder, time, page results and
disposition with the preparation evidence. Do not duplicate its request fields,
filters or match policy in another implementation.

For safe client invocation, pass query values through the core REST client's
repeated `--query key=value` arguments. Keep names containing commas, quotes
and non-ASCII characters intact. Escape query string literals as the resolver
specifies and let the client URL-encode values; never concatenate raw user text
into URLs or shell commands. The selected environment comes from core
configuration, never from a tenant host embedded in reusable guidance.

Fields absent from the lookup cannot establish supplied-field equivalence for
an existing record. Obtain explicitly needed FSM data evidence or report the
comparison pending, following the owning rules.

## Construct the Requested-Only FSM ZIP

Validate archive safety and processing limits before reading or writing members.
Reject unsafe paths, symlinks, duplicate/colliding members, corrupt files and
limit violations. Use the compatible template's original metadata bytes, member
names, header/order and types. Preserve every CSV member; leave unrelated CSVs
header-only rather than deleting them.

Remove baseline business rows and include only requested, nonconflicting create
candidates. Never append the requested records to historical baseline rows or
borrow another record's business/audit values. Serialize with a CSV parser/writer
so Unicode, quoting, embedded delimiters/newlines, exact decimals, blanks and
zero round-trip without shifting columns.

Use [field validation](../ora-resource/ora_input_validation.md#field-validation)
and [default rules](../ora-resource/ora_defaulting_rules.md#standard-defaults)
for row values. Keep all 22 columns and the declared blank-audit treatment.
Do not manufacture users/timestamps, request audit identities from the user or
remove system-managed columns. The declaration of optional blanks is input
policy, not proof of target acceptance.

A draft may precede target checks only while marked verification pending.
Before handoff, perform `verify_currency_fsm_contract` from the owning lookup
table against the actual retained immutable prepared ZIP, along with all applicable
input/design checks. Retain the output digest and per-check evidence. This avoids
a circular dependency on a package that has not yet been prepared; final task
validation inspects the loader's final persisted artifact. It is local inspection,
not another metadata-discovery request or a trial import.

## Hand the Native Package to Data Loader

Use the enclosing skill's project/Run Book/task binding and
[loader approval workflow](../SKILL.md#routed-preparation-and-execution).
The loader recognizes `ASM_SETUP_CSV_METADATA.xml`, preserves native FSM bytes,
uses its FSM UCM account and initiates with FSM source type.

Do not route the headered package as standalone CSV, normal DAT, FBDI or a
parallel direct setupTaskCSVImports call. Its prescribed preview and approval
bind the retained package, preflight/Task Hook envelopes and environment. Follow the enclosing
[failure and recovery policy](../SKILL.md#failure-and-recovery) for status,
ProcessLog, uncertain submissions and any newly approved correction.

For post-import value verification, use each declared source only within its
field coverage. A fresh FSM data export supplies requested fields absent from
the LOV; keep job success, observed values and remaining UI/audit/language
evidence limits distinct as required by the task workflow.
