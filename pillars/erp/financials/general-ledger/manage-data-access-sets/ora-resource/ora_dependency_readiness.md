# Manage Data Access Sets Dependency Readiness

Authoring source: the derived Manage Data Access Sets FSCR resource analysis workbook, DependencyReadiness!A5:G12 and ExportFiles!A8:E12. The workbook supplies authoring evidence; these canonical tables own runtime rules.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Routed project, identity and task catalog | Confirm selected environment, authenticated identity, setup privileges and exact task flags; no user-role grants are made here |
| 2 | Existing ledgers and dimensions | Resolve exact objects and compatible CoA, calendar and period type; do not create missing dependencies in this skill |
| 3 | Ledger and segment readiness | Obtain current eligibility, ledger-set membership/ADB evidence and secured segment metadata where applicable |
| 4 | Existing DAS and package contract | Compare current explicit data or select requested implicit creation; verify the branch-selected package headers/metadata |
| 5 | Run Book and loader route | An active project Run Book and generated task context are required before Data Loader submission |

## Dependency Rules

DAS.DEPENDENCIES determines applicable required facts and named resolver inputs. A Lookup or Verify state with sufficient resolver inputs proceeds to DAS.LOOKUPS; only resolved evidence can satisfy the subsequent design gate. This dependency inventory does not execute an additional read route or create missing setup.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ledger_identity | Ledger or ledger set | Yes | Every assignment or implicit target | Lookup | Standard Fusion REST | resolve_ledgers | User names must resolve to one exact object | Supply an exact name or ID when ambiguous | Canonical ledger identities and dimensional tuple |
| dimensions | CoA and accounting calendar | Yes | Always | Lookup | Standard Fusion REST | resolve_coa_calendar | Numeric structure instance ID differs from CoA number; display calendar may differ from internal name | Resolve by the ledger tuple and cross-check any supplied header values | StructureInstanceCode, StructureInstanceNumber, PeriodSetName, UserPeriodSetName, AccountedPeriodType |
| ledger_eligibility | Complete ledger or eligible ledger set | Yes | Explicit mode | Verify | Current BOSS ledger result | resolve_boss_ledger | BOSS completeFlag must be true for explicit L; ledger sets require current expanded membership | Complete accounting configuration through its owning skill when required | completeFlag, ledger/set type; applicable membership and ADB evidence |
| implicit_eligibility | Requested ledger implicit definition | Yes | Implicit mode | Verify | Exact standard ledger and dimensional evidence | read_ledger_readiness | Create the missing definition before accounting completion | Use PRIMARY or SECONDARY; do not require completeFlag, linked DAS or global absence proof | Eligible identity, dimensions and implicit_create_requested selection |
| secured_segment | Correct CoA segment/value set | Conditional | B or M | Verify | Current scoped ledger/CoA metadata | resolve_segment_context | Primary balancing and management labels select different value sets | Provide verified metadata or select the correct segment scope | ValueSetCode, segment label, associated TreeCode |
| restricted_values | Valid single values or hierarchy nodes | Conditional | B or M and AllValues N | Lookup | REST values plus current hierarchy evidence | verify_segment_values | Name existence alone does not establish value-set or tree membership | Correct the exact value or tree/version | Value identity, dates, SummaryFlag, tree membership |
| existing_definition | Branch-specific creation/resume selection | Yes | Always | Verify | Explicit current export; implicit request, known positive matches/conflicts and accepted import receipts | compare_existing_das | Preserve explicit comparison and prevent replay while allowing fresh implicit creation | Reconcile any accepted prior operation; automatically prepare requested implicit definitions when no known match/conflict exists | Explicit absent/identical/conflicting/pending/unknown, or implicit_create_requested |
| import_contract | Same-target package metadata | Yes | A create package remains | Verify | One branch-selected DAS export | read_das_template | Preserve hierarchy, fields and current target schema | Implicit-only uses template-only; explicit uses populated; do not obtain both | Metadata, headers, release and checksum |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Current exact evidence supplies every required fact | Read-only lookups and package preparation may continue |
| Lookup | An exact alternate key is available | Only the named read-only resolver |
| Blocked | Missing, ambiguous, inaccessible or inconsistent evidence | Stop the affected DAS; no dependent create |
| Not applicable | Conditional branch is not selected | Record why; do not impose ledger-only implicit rules on explicit DAS |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DAS.DEPENDENCIES | decision | 20 | resolve_dependency | pass->DAS.LOOKUPS;blocked->DAS.RETURN_ISSUES | DAS.INPUT | stop | Inputs validated |
