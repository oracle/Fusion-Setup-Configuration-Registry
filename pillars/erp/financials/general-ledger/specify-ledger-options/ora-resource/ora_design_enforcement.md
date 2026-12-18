# Specify Ledger Options Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Resolve one target and category. For PRIMARY scope to itself; for SECONDARY scope to its authoritative owning primary |
| 2 | Carrier | Use one fresh populated GL_SPECIFY_LEDGER_OPTIONS export with the declared primary criterion; no separate template export |
| 3 | Inputs | Apply the role/outcome input rules. Retained earnings is supplied input with no eligibility lookup or account-creation dependency |
| 4 | Candidate | Apply exact supplied segments and supported requested options symmetrically to the target row in both aliases; preserve closure and unrequested values |
| 5 | Validation return | Bind captured native sources, original export and exact field diff to the caller's Data Loader preview; task-rule success is not approval or import completion |
| 6 | Execution and verification | Follow the selected core import/status policy; when verification is requested, compare an identical-primary-scope readback and retain actual failures/partial results |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every target | Error | resolve_target_ledger | Missing/ambiguous identity, unsupported category or contradictory role | Correct scope before export | Before preview |
| SECONDARY target | Error | resolve_secondary_primary_parent | Missing/conflicting parent evidence or secondary ID used as PRIMARY_LEDGER_ID | Use the resolved owning-primary ID; retain the SL's own chart/calendar | Before export |
| Every candidate | Error | read_options_export | Wrong task/environment/release, unsupported shape, overbroad scope or missing/divergent target aliases | Reacquire the declared populated baseline; do not use a template/create package | Before preview |
| Retained earnings supplied | Error |  | Any account existence/type/enablement/effectivity/posting/summary/value-set validation, CCID requirement or account-creation diversion is applied | Remove that client-side check for both PL and SL, including generic shared validation. Only presence and unambiguous CSV representation checks apply | Before preview |
| Initial options completion | Error |  | Required role-specific input missing | Reuse explicit prior input or ask only for the missing business value | Before preview |
| New FSCR-created ledger | Error | read_accounting_method_evidence | Controlled method tuple lost, required language blank or arbitrary method tuple directly authored | Preserve Standard Accrual and apply the declared language resolution; record alternatives as manual handoffs | Before preview |
| Optional feature requested | Error |  | Full same-role direct CSV contract or prerequisite evidence absent | Preserve baseline and record its named manual handoff; do not silently enable or invent fields | Supported contract or manual handoff only |
| Any candidate delta | Error | read_options_export | Parent/sibling rows, alias-only data, relationship/implicit-DAS state, service-owned fields or nonowning members change | Rebuild the minimal symmetric target update | Before preview |
| Package or intent changes after validation | Error |  | Source fingerprint, scope, requested fields or preview no longer match | Recapture/revalidate and follow Data Loader approval again; never transfer approval to changed bytes | New session preview |
| All requested supported values already match | Info | read_options_export | No change required | Return verified no-op evidence without import | No mutation |
| Import initiation accepted | Info |  | Completion claimed without terminal result/readback | Report initiation only; use declared core status/verification on request | Read-only verification |
| Requested manual handoff incomplete | Error |  | Entire requested setup claimed complete | Report pending feature and verify its same-scope export after separate authorized completion | No automatic fallback |
| Review/submit/activate/open-period intent | Error |  | Options package used to author lifecycle state or submit business jobs | Delegate the separate objective to the owning skill through the router; this task changes options only | No mutation here |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_target_ledger | Every invocation | Exact target/category and its own accounting dimensions | ora_reference_lookups.md |
| resolve_secondary_primary_parent | SECONDARY target | Authoritative owning primary and reconciled relationship | ora_reference_lookups.md |
| read_options_export | Before candidate preparation, preview and verification | Native baseline, exact target aliases, scope and preserved closure | ora_reference_lookups.md |
| read_accounting_method_evidence | Newly FSCR-created ledger or explicit method intent | Controlled tuple, language evidence and any manual handoff | ora_reference_lookups.md |

## Package Member Impact

| Package Member | Population Behavior |
|---|---|
| GL_LEDGER.csv | Preserve headers and all root/identity rows |
| ORA_GL_PRIMARY_LEDGER_CONFIG.csv | Preserve primary configuration root |
| GL_PRIMARY_LEDGER.csv | Preserve the exact 133-column header; update only the selected PRIMARY or SECONDARY logical row's requested supported fields |
| GL_SECONDARY_LEDGER.csv | Update the same target logical row with identical common-field values; preserve alias-only values and all other rows |
| ORA_GL_JOURNAL_CONFIG_DETAIL.csv | Preserve workflow/dependency closure; never synthesize SetupStep, NextAction, Status, tax, timezone or audit receipts |
| ORA_LEGAL_ENTITY_BAL_SEG_VAL_DEF.csv | Preserve legal-entity/BSV rows |
| GL_LEDGER_SEG_VAL_ASSIGNMENT.csv | Preserve balancing assignments |
| ORA_GL_LEDGER_RELATIONSHIP.csv | Preserve relationship fields/state; no enablement or implicit-DAS workaround |
| ORA_GL_JOUNAL_CONVERSION_RULES.csv | Preserve exact product-spelled name, header and rows |
| ORA_PRIMARY_BALANCING_SEGMENT_VALUE_CONVERSION_RULES.csv | Preserve mapping/rules unchanged |
| ASM_SETUP_CSV_METADATA.xml | Preserve original export-generated XML bytes; do not relabel task, scope or business objects |

Exactly these ten CSV members and the XML form the supported package. Preserve header-only members, entry names, column order, encoding and outer line endings. This task updates existing rows: do not delete parent/sibling or closure rows to construct a new-row-only import. Preserve nonedited member bytes; for edited aliases require semantic equality of all unrequested fields and correct multiline quoting. Reject duplicate member names, unsafe paths, extra unexpected members or metadata drift.

## Optional Family Handoffs

| Triggered Family | Supported Baseline | Named Handoff | Verification Boundary |
|---|---|---|---|
| Suspense, SLA suspense, rounding, entered-currency balancing | Preserve existing or proven disabled baseline; supported direct posting accounts retain optional-account checks | Specify Ledger Options account/balancing sections if full direct contract absent | Same-scope flags and optional-account evidence |
| Intercompany | Preserve baseline; ledger flag alone is insufficient | Intercompany prerequisite setup and Specify Ledger Options intercompany section | Accounts, external readiness and flags |
| Average daily balances | Preserve baseline | Specify Ledger Options average-balances section; net-income nonposting/balance-enabled evidence and transaction calendar when applicable | Exact net-income and calendar/flag evidence |
| Budgetary control or budget journals | Preserve baseline | Owning budget setup and Specify Ledger Options budgetary controls | Reserve account and flags |
| Automatic tax | Preserve baseline | Configure Automatic Tax Options after legal-entity/BSV prerequisites | Exact returned flags/values; TaxDefaultLeTrans may remain blank where verified |
| Translation/revaluation | Preserve baseline | Specify Ledger Options translation section and rate/period prerequisites | CTA and supported rate/period fields |
| Sequencing | Preserve existing/inherited values | Specify Ledger Options sequencing section | Exact supported sequencing fields |
| Custom reversal criteria | Preserve criteria; AutorevAfterOpenPrdFlag Y alone does not require a criteria set | Specify Ledger Options journal-reversal section | Requested exact criteria set |
| Approval or reconciliation | Preserve baseline | External workflow/reconciliation setup and Specify Ledger Options journal processing | Exact flags and prerequisites |
| Posting cutoff | Preserve existing; matching new disabled baseline N/blank/blank | Specify Ledger Options posting-cutoff section | Enabled timezone must be nonblank; date nullability follows verified behavior; never assume UTC |
| SLA cash basis or USSGL | Preserve baseline | Applicable Subledger design and Specify Ledger Options SLA sections | Exact SLA readiness and flags |
| Accounting method other than Standard Accrual | Keep controlled baseline for new FSCR ledgers | Specify Ledger Options accounting-method section after ledger creation | Same-scope method tuple/language before downstream readiness |

## Package Workflow Gates

| Gate | Required Evidence |
|---|---|
| Preflight | Current workflow/task context, environment, identity, privileges, catalog flags, exact target/parent and safe project paths |
| Source | Completed populated export with current scope, immutable baseline fingerprint and original metadata; all exports stay in the project's exports directory, untracked |
| Shape | Exact member/header contract, one target per alias, unchanged closure, supplied segment round-trip and no unintended row/field changes |
| Preview | Bind baseline and captured native source, exact role/target/parent, checksums, old/new fields, population classes and pending handoffs in the Data Loader session; display its prescribed preview |
| Approval/import | Core Data Loader owns the single authoritative gate and submission. No extra pillar approval, direct REST import or UI/DB fallback |
| Status | Follow core status policy with bounded waits when requested; retain IDs, logs, partial successes and errors |
| Readback | Export identical primary scope; verify target values in both aliases and unchanged closure. Do not replace the approved carrier with verification bytes |
| Unexpected export scope | Preserve the returned artifact only in the untracked project exports area and record mismatch; stop before deriving a candidate or claiming verification. Do not silently filter ambiguity away |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SLO.DESIGN | decision | 50 | design_enforcement | pass->SLO.GATE;blocked->SLO.ERROR | SLO.DEFAULTS | stop | Enforce unified role/serialization policy, preservation, supported scope and current-source boundaries |
