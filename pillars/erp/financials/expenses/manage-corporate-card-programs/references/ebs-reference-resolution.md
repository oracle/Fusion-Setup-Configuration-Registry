# EBS dependency reference resolution

Use this extension at the reference-preflight step of the
[live workflow](live-setup-workflow.md). Core still owns fresh authentication,
selected-origin transport, project capture, Run Book and import. The local CLI
previews requests or inspects approved exports; it cannot log in or import.

## Administrator

The source EBS person ID first needs an approved business-identity crosswalk to
the target person's number and current GLOBAL display name. Do not equate EBS
employee numbers with Fusion person numbers. A known source name is a search
lead, not approval to select the first similarly named person.

CodeSearch review on 2026-11-23 established:

- `PersonNameVO.xml`, lines 18–29, package `oracle.apps.financials.expenses.creditCard.shared.corporateCardProgramService.view`: exact display-name comparison, GLOBAL name type and `trunc(sysdate)` within the name's effective dates; no BU restriction.
- `CorporateCardProgramServiceAMImpl.java`, lines 955–966, package `oracle.apps.financials.expenses.creditCard.shared.corporateCardProgramService.applicationModule`: `CardAdminName` resolves through that view and its first row supplies the administrator person ID. Email resolution is commented out. `PersonNumber` is not a disambiguation key for this importer.

Reviewed source snapshot: `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`. These source
identifiers preserve review provenance; they are not public API contracts or
evidence that a selected target runs the reviewed revision.

The selected service is [HCM Workers GET](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-workers-get.html),
with the [names child](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-workers-workersuniqid-child-names-get.html).
Oracle's current HCM documentation is cumulative/unversioned; the release-specific
26D operation URLs were unavailable during this review. Financials' latest
documentation was verified as 26D. These contracts still require target runtime
qualification; CodeSearch's development snapshot is not the target release.

Preview without external calls:

```text
python3 -B <task>/scripts/ebs_reference_lookup.py --administrator-name "<exact target display name>" --effective-date <Fusion-server-current-date> --dry-run
```

After the workflow verifies identity, HCM read privileges and coverage, invoke
`collect_administrator_core(props, access_token, environment=..., display_name=...,
person_number=..., effective_date=..., scope_evidence=...)` from the active fresh
core session. It uses core `build_url` and `request_bytes`; it neither acquires nor
reads cached tokens. Use the selected configuration; never place tokens in a
file, command argument, capture or diagnostic.

`scope_evidence` references independently reviewed proof that this principal's
worker/name visibility covers the importer's current GLOBAL person-name scope.
API pagination alone does not prove that coverage. Restricted BU/assignment or
worker-type visibility, or an unqualified difference between Workers and
`PER_PERSON_NAMES_F`, blocks administrator qualification. Do not manufacture a
coverage reference to satisfy the helper. No permission changes or direct SQL
fallback are authorized by this lookup.

The lookup queries exact display name, projects only person ID/number and
name/effective-date fields, and completes all parent pages. Do not request
`names.NameType`: the current Workers API does not expose it, and the target
Describe plus a live request on 2026-11-30 confirmed that requesting it causes
HTTP 400 (`27519`). Removing it fixes discovery, not assignment qualification.
The collector must not invent `GLOBAL` for returned names: it remains blocked
without independently qualified GLOBAL-name evidence and the importer-scope
visibility proof above. The current raw Workers response alone cannot satisfy
that gate. Framework-v9 decimal-string PersonId values are normalized to integer
identity evidence; PersonNumber remains literal text with leading zeros preserved.
Incomplete nested
names, duplicate identities, multiple current GLOBAL name rows, wrong approved
person number, missing pages and service errors block. An unavailable response
is never treated as no match. No BU or active-assignment filter is added.
Capture under the active project and record the query, origin, environment,
server evaluation date, coverage evidence and timestamp through the owning
artifact services. Preserve diagnostic failure class without raw response or
token output; no automatic auth retry is added by this helper.

Map `ADMIN_EMPLOYEE_ID` only to `CardAdminName` in the reviewed EBS decision.
Package preparation requires `--administrator-evidence`, `--base-url` and
`--effective-date`; it rejects evidence older than one hour, a changed target,
query, identity or evaluation date. The workflow checks that date against the
current Fusion server date immediately before Task Hook/approval. Reacquire after
a date change. Never emit source person IDs or use `PersonNumber` to override
name resolution. Task Hook reruns preparation with the same reviewed captures.

For verification, pass the original approved capture to
`verify_fsm_setup.py --administrator-evidence ...`. It compares both exported
`CardAdminName` and `PersonNumber`; a correct name with a different or absent
number fails. Original submission evidence may be older at read-back. A live
import and fresh reconciliation are required before reporting qualification.

## Automatic itemization

Use the separately approved, complete same-target export for
`EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING`. Do not inspect a program-task
export as if it contained templates. Install the sibling mapping skill when it
is not distributed with this task. Its existing package reader validates the
export structure and metadata; the workflow verifies trusted provenance and
freshness before invoking this discovery helper:

```text
python3 -B <task>/scripts/ebs_reference_lookup.py --mapping-baseline <approved-export.zip> --selections <reviewed-BU-template-list.json> --environment <target> --dry-run
```

Selections are the `dependencyContext.expenseReportTemplates` list from EBS
intake. The result lists exact contextual expense types, existing card mappings,
permitted default choices and whether template card mapping is enabled. Self
defaulting is a permitted choice in the owning task's contract, not an automatic
selection. Duplicate/missing templates or type names block. Disabled mapping
requires the template-owning task; this helper never enables it.

Present these choices and obtain any missing card-code/type/default selections.
Use the existing mapping workbook and `prepare_mapping.py` for candidate creation
and Task Hook validation; they independently verify enabled card codes, allowed
itemization relationships and the current baseline. Do not write these fields
into a program/company-account CSV. The program-level EBS flag does not identify
which card mappings to create or change. A fresh export can supply choices but
cannot choose business intent. Complete the mapping task and reconcile requested
rows before claiming that the full EBS migration preserved automatic itemization.
Intake retains this source field as required until the cross-task result is
resolved; selecting a template or discovering choices does not waive it.
Use `dependency_satisfied` and `mappingSelections` in the reviewed source decision,
then pass the fresh persisted mapping export and owning-task reference capture
to intake's `--itemization-baseline` and `--itemization-references`. Its
`verify_itemization` helper checks current enabled card codes, template mapping
enablement, contextual default choices and exact persisted Y/type/default values.
The reference capture binds `task_code`, `environment`, `baseline_sha256`,
`baseline_complete=true`, `baseline_source_ref`, timezone-aware `captured_at`
(at most one hour old), and complete successful `card_codes` evidence with
`lookup_type=EXM_CARD_EXPENSE_TYPE`, `source_ref` and `rows`. Hand-written success
claims are not substitutes for the workflow's actual core captures.

## Procurement-only exclusion disposition

[EBS documentation](https://docs.oracle.com/cd/E26401_01/doc.122/e48761/T434884T434890.htm)
identifies the six invoice-status exclusions as procurement-card controls.
For a standard Travel source program, a reviewed `not_applicable` decision can
record each original Y/N value without mapping it into an unrelated Fusion flag.
The decision must include the normal source value, reviewer, reason, evidence and
`standardTravelBehaviorConfirmed: true`. Obtain source-owner confirmation or
verified source customization evidence; a TRAVEL code alone does not establish
absence of custom behavior. These fields remain in `notApplicableFields`,
distinct from user-authorized exclusions. Unknown flags, non-Y/N values,
Procurement programs and administrator/itemization fields cannot use this action.
Required customized restrictions remain blocked until an equivalent is verified.
