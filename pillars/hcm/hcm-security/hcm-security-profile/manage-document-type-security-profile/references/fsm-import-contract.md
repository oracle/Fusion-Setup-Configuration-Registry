# FSM source and primary-key update contract

The sole mutation provider is `core.data-loader` in FSM mode for
`PER_MANAGE_DOCUMENT_TYPE_SECURITY_PROFILE`, with no registered business object.
The pillar prepares the native FSM package; Core owns captured-source validation,
immutable preview, approval, upload and initiation. Product REST CUD, ADF_VO,
HDL and direct FSM import calls are outside this skill's write route.

The user confirmed the task's model contract: GET an existing selection first,
then copy its `DocTypeSecProfDocTypeId` and parent
`DocTypeSecurityProfileId` into the FSM CSV to update that same selection.
Read-only identity, reference and readback GETs use the Core REST client under
[Primary-key update](primary-key-update.md). This contract replaces the earlier
package-only reassociation assessment; it does not claim a live update passed.
Deletion is currently unsupported until the model-side enhancement request is
implemented. No enhancement-request number has been supplied.

## Source requirements

Routine profile reads and native FSM layout/baseline acquisition use the declared
shared task export. A supplied package may be used after checking environment,
time and provenance. Missing source selects shared acquisition rather than a
mandatory user upload. `scripts/fsm_package.py` inspects the exact downloaded
path and returns the shared handoff when no file exists; it performs no network
request or mutation. Bind data/template mode and freshness from the completed
shared provider, not row counts or a historical filename.

The observed native package contains:

- `PER_DOC_TYPE_SECURITY_PROFILES.csv`: profile settings and identity.
- `ORA_PER_DOC_TYPE_SEC_PROF_DOC_TYPES.csv`: selections, parent linkage and
  legislation/country scope.
- `ASM_SETUP_CSV_METADATA.xml`: task, environment, member mapping and service.

Validate the current native members, headers, metadata, safe paths and complete
profile/selection relationships. Retain required header-only members and original
metadata. A header-only member, omitted row or invented Action/Operation column
is not a deletion instruction. A Core GET response supplies update identity and
reference evidence; it does not replace the native FSM layout.

## Create and update

### Portable identity and blank IDs

FSM exports may leave `DocTypeSecurityProfileId`, `DocTypeSecProfDocTypeId` and
`DocumentTypeId` blank. The inspector reports source blanks as `not_exported`,
absent columns as `column_absent` and populated cells as `present`. These are
source observations, not parsing failures or an update prohibition.

Resolve the package parent by one exact `Name` and a selection by
`(PER_DOC_TYPE_SECURITY_PROFILES.Name, DocumentTypeName, LegislationCode)`.
`DocumentTypeSecurityProfileName` must agree when populated. Blank legislation
means global scope; omitted country must not silently select a global row when
the name occurs in multiple countries. Keep `GroupingKey` opaque: it is not a
substitute for an existing selection primary key.

For a selection update, GET the existing profile and complete child state from
the same target through the verified Core read contract. Match the exact
profile, document type and country, then retain its selection PK
`DocTypeSecProfDocTypeId` and parent PK `DocTypeSecurityProfileId`. Confirm that
the PKs belong to that selected existing row and parent. Populate the native FSM
identity cells from this evidence, including a previously blank exported cell;
never generate, guess or borrow a PK. Reject populated package IDs that conflict
with the GET evidence. Resolve destination reference fields by the same declared
read contract, rather than reusing an incompatible source reference.

An ordinary parent flag update retains the existing name, every unrequested
setting and every selection. Blank exported IDs alone do not invalidate that
operation. Selection reference updates additionally require GET-backed PKs.

### Offline preparation

Use `scripts/fsm_selection_update.py` with the current baseline `--package`,
captured Core GET `--identity-evidence`, exact profile/source selector, requested
new reference and actual `--output-zip`. Bind its `--project-root` and
`--environment` to the routed project. `--dry-run` performs preparation checks
without writing the output ZIP. The builder performs no authentication, network,
approval or submission. See its `--help` and [Primary-key update](primary-key-update.md)
for the evidence shape and complete invocation.

| Operation | Preparation and preservation |
|---|---|
| Create profile/selection | Use requested business values and the supported native creation layout/key handling; include no unrequested profile |
| `update-settings` | Assess through `scripts/fsm_package.py`; change only requested Enabled/Include/Exclude flags, preserving Name, View All and every selection |
| `update-selection` | GET existing selection/parent PKs, validate evidence against the baseline, and copy those PKs into the FSM CSV; change the requested reference on that same existing row |
| `replace-selection` | Compatibility alias with the identical in-place meaning; no add/delete sequence, row collapse or profile recreation |
| Delete selection/profile | Unsupported until the model-side enhancement is implemented; produce no deletion package and submit no write |

For an in-place selection update:

- Retain the existing selection PK and parent PK. Keep the selection count,
  every sibling's business values and identity, and all profile settings.
- Change only the requested document-type reference. This updater retains the
  source country; an explicit different destination country is rejected.
- Equal source/destination is `no_change` after current-state binding and needs
  no mutation package. Reject a destination already held by another selection;
  do not merge or collapse the rows.
- Do not add a destination row, remove/recreate the source, or recreate the
  profile. Row-count equality alone does not prove the original row survived.
- Keep the native members, headers, metadata and parent-child relationships.
  Compare the proposed package with both the complete FSM baseline and GET
  evidence before Core receives it.

Missing, stale, ambiguous, mismatched or invalid PK evidence is an input/identity
validation failure. It is not the former generic missing-reassociation-contract
blocker for a PK-backed update. Correct the evidence through the declared Core
GET workflow; never fabricate a passing assessment or an ID.

## Readback and deletion limit

FSM import applies changes; it cannot retrieve current settings. Routine GET
continues to use shared FSM data export and complete-profile parsing. Label
retained snapshots with their observation time unless current shared acquisition
establishes freshness.

Core initiation acceptance and later status/ProcessLog establish job outcomes.
When business verification is requested, use the declared Core GET readback to
confirm that the same `DocTypeSecProfDocTypeId` remains under the same
`DocTypeSecurityProfileId`, holds the requested reference and retains all
siblings/settings. Shared current FSM data may supplement full reconciliation.
Report verification as incomplete if either identity or preservation evidence is
missing; do not infer same-row success from job status or row count alone.

The user clarified that deletion requires model-side enhancement. Neither Core's
FSM transport nor this task can enable it by changing the submitted operation.
Do not send DELETE, omit/blank rows, copy another task's removal field, or recreate
a profile as compensation. Report the model limitation directly until the
enhancement is implemented and the task contract is updated.

## Comparable HCM identity patterns

- [Performance Templates' questionnaire assignment](../../../../performance-management/performance-template/performance-templates/ora-resource/ora_input_validation.md#fsm-grouping-key-composition)
  retains existing `TmplPeriodQstnrId`; its period/role grouping key excludes
  questionnaire name/code. Its
  [period preflight](../../../../performance-management/performance-template/performance-templates/scripts/validate_periods.py)
  applies proposed values to the existing child by identity, while its
  [CSV validator](../../../../performance-management/performance-template/performance-templates/scripts/validate_performance_templates_csv.py)
  checks that task's grouping composition.
- [Time Attestation Sets](../../../../workforce-time-management/time-and-labor-additional/time-attestation-sets/ora-resource/ora_input_validation.md#field-validation)
  separates existing `ItrSetLnId`/parent `ItrSetId` from the changed
  `QuestionnaireId`/`TimeCategoryId` references and preserves unmodified children.

These illustrate the same stable-identity principle. This task uses its own
user-confirmed selection/parent PK contract above; do not copy their fields or
use another task's success as live verification here. Likewise,
[Manage Email Profiles' `ObjectStatus=ORA_DELETED`](../../../../hcm-communicate/employee-communications/manage-email-profiles/ora-resource/ora_input_validation.md)
is not a deletion contract for Document Type Security Profiles.
