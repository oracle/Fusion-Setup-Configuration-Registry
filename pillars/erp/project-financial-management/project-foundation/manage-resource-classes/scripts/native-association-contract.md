# Additive seeded-class association helper contract

This separate local helper leaves the existing spread API unchanged. Task v0.1.4
enables only the narrow additive handoff below through its maintained source
rules and normal approval gates; the presence of code is not execution approval. No Core/shared changes,
network calls, master creation, replacement or deletion are implemented.

Request JSON has exactly `resource_class selecting Labor, Equipment, Material Items or Financial Resources`, explicit `project_unit_code`,
optional exact corroborating `project_unit_name`, and explicit `expenditure_type`.
Omitted classifications, internal IDs and child dates are resolved from current
owning data; caller-supplied native identity/date fields are rejected.

`native-association-schema.json` records physical CSV headers and XML descriptors
observed in the target's completed 2026-11-10 owning exports. It contains schemas,
not customer rows or target credentials. Every reference package must match its
exact task/target/release, full member set, ordered headers and XML descriptors.
Project workflows remain responsible for authentic fresh receipts and absence of
user criteria. Row counts alone never prove complete coverage.

Required owning exports:

| Label / CLI argument | Owning task | Selected evidence |
|---|---|---|
| organizations | PJF_MANAGE_PROJECT_UNIT_ORGANIZATIONS | ORA_PROJECT_UNIT_ORGANIZATION, PRJ_PROJECT_UNIT_ORGANIZATION, ORA_PROJECT_UNIT_ORGANIZATION_CLASSIFICATION |
| implemented-units | PJF_MANAGE_PROJECT_UNITS | PJF_PROJECT_UNIT exact Name membership; default SetCode is not transaction-set evidence |
| assignments | PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS | Exact Name and ReferenceGroupName PJF_TRANSACTION_TYPES, canonical SetCode |
| expenditure-types | PJF_MANAGE_EXPENDITURE_TYPES | PJF_PROJECT_EXPENDITURE_TYPE parent, PJF_EXPENDITURE_TYPE_LINKAGE OT/ST, PJF_PROJECT_EXPENDITURE_TYPE_ST exact SetCode membership |

The assignment task's native export has an intrinsic `determinantType=PU` scope
for `PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT`. The task-local reader accepts
only that single fixed BO/attribute/value/value-code scope. Other BOs, determinant
types, duplicate fields, extra unit/name/set/group filters and extra scope rows
block. The generic spread metadata reader remains unchanged. The original
reference metadata bytes are retained; only a validated in-memory metadata copy
is passed to the generic parser after the fixed scope is separately checked.

Resolve unit code through `OrgInformationContext=PRJ_PU_ATTRIBUTES` and exact
OrgInformation1, joining OrganizationCode to one portable name and one active
PRJ_PROJECT_UNIT classification with matching OrganizationId. Require implemented
membership in the owning options export. Native `EffectiveStartDate` is the
organization row start, never classification start or new association-start input.

When a qualified `--evaluation-date` is supplied, validate organization,
information and classification intervals inclusively. Without one, require an
identical Name/ClassificationCode/organization-EffectiveStartDate occurrence in
the fresh complete Resource Classes baseline. Its child VO applies the native
`TRUNC(SYSDATE)` organization-interval predicate. Require every same-name occurrence
to agree; additionally require the information and classification intervals to
cover the entire organization interval. This narrowly corroborates current
organization effectivity without guessing the clock. SysEffectiveDate, ProcessDate
and workstation date are not used as database-clock readers. If that qualification
does not hold, stop for qualified evidence; do not weaken the interval requirement.

Type eligibility is resolved independently. Require one exact expenditure parent,
distinct linkage codes including a class-appropriate code, and an exact membership row in the
unit's PJF_TRANSACTION_TYPES SetCode. No default set, COMMON fallback or additional
expenditure active-date filter is inferred. Source `PjfRbsExpTypeVO.xml` in
`fusionapps/prj/components/projectsFinancials/foundation/resources/protectedUiModel/src/oracle/apps/projects/foundation/resources/protectedUiModel/view/`
requires type-set SET_ID equal assignment SET_ID at line 35 and the transaction
reference group at line 37. `PrjResClassExpTypeVO.xml` line 35 selects that LOV.
Source `ProjectPlanResourceClassExpenditureTypeVO.xml` in
`fusionapps/prj/components/projectsFinancials/foundation/resources/setupService/src/oracle/apps/projects/foundation/resources/setupService/resourceClassService/view/`
line 28 supplies the organization date predicate. These are indexed FPH source
findings, not deployed-branch or live parity proof. Project-specific full source
assessment and actual reference qualification remain in the project evidence.

The package contains the selected parent, its current exported children unchanged,
and one resolved child. An exported parent is preserved exactly. For a class
omitted by a complete, unfiltered data export, pass the same-target `--spread`
export so the helper can carry the exact Name for seeded `PRORATED_EVEN` on the
seed parent. A blank Name would clear the curve in FSM. If no qualified date or
current native unit occurrence is available in this seed-only case, verify that
the organization, information and classification intervals overlap and let Fusion
resolve the current unit. Existing unit/type/set checks still apply. A known
existing class/unit pair blocks. Original
ASM metadata is preserved. During the installed Loader's pre-preview Task Hook,
parse its exact final native artifact with `native_fsm.unpack` and apply
`native_fsm.check_proposal` against the independent expected members. The legacy
`captured_members(event)` adapter remains optional for callers with that shape;
26.10 validation does not require a capture event or a retained process.
The separate helper's `compare_readback` requires the original exported baseline
plus exactly one child and the selected parent, including when that parent was
omitted before load. Terminal import
evidence and qualified independent readback remain mandatory.

Run `python3 -B scripts/native_association.py --help` for its prepare/validate/
readback CLI. `--dry-run` writes nothing. Outputs otherwise require an absent path
under the selected project's exports directory. Every prepared result remains
`locally_prepared_pending_native_validation`, `serverValidation: not_run`, and
`importStatus: not_submitted`. Exact preview/approval, installed Data Loader
rules, once-only initiation, errors and independent readback remain with the
existing owning workflow. Local resolution does not certify a submitted import.

Class eligibility follows PjfRbsExpTypeVO: Labor OT/ST; Equipment USG/WIP with canonical UOM HOURS; Material Items INV/WIP; Financial Resources BTC/ER/VI/USG/PJ. For Equipment, the export exposes UnitOfMeasure1 as a translated meaning. Acquire the enabled/effective HOURS meaning from Standard lookup PJF_UNIT through the existing Apps Common Lookups/Core REST workflow in the selected target language, retain its receipt, and pass it as --hours-meaning. Never infer a code from a translated label or take this value as customer input. The caller binds that receipt to the selected target/language; the offline helper only checks its mapped meaning. No Item Master or Item Category changes are enabled.
