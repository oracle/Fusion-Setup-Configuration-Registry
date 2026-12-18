# Manage Historical Rates Design Enforcement

No gate authorizes browser/DOM automation, Excel/ADFdi, JDBC, SQL or an
unregistered service. Missing APIs remain explicit capability gaps. Prerequisite
repairs are separate owning-skill actions outside Task Hook; their approvals
never approve the Historical Rates import.

These task-local preparation gates extend the Account Combinations template
with Historical Rates operation and registered-scope requirements. They evaluate
candidate facts and authoritative evidence already obtained by the owning
lookup/dependency workflow; they do not execute new SQL or mutate Fusion.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Route | Use the Manage Historical Rates FBDI registration with both exact discriminators for this import |
| 2 | Account semantics | Confirm the chart's natural-account and primary-balancing slots are populated |
| 3 | Operation intent | Disclose INSERT as create-or-update and require explicit DELETE intent |
| 4 | Scope closure | Account for every row under an exact ledger and period |
| 5 | Validation handoff | Report candidate validity separately from later approval and load outcomes |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| This FBDI import | Blocker |  | FSM archive selected as the FBDI package, wrong registered BO/account/prefix, unsupported or inconsistent live adapter metadata | Correct the selected route and revalidate; preserve catalog FSM support for separately routed setup work | Yes |
| Account readiness | Blocker |  | Missing chart role evidence, missing natural-account/primary-balancing value, or values mapped into the wrong physical positions | Resolve the chart prerequisite through its owning workflow; preserve other blank slots and leading zeros, without requiring a full CCID | Yes |
| INSERT | Blocker |  | User intent is create-only with no acceptance of potential updates to an existing business key | Explain upsert behavior and obtain the intended operation before final preview; do not invent a create-only adapter mode | Yes |
| DELETE | Blocker |  | Deletion was inferred, is outside requested scope or lacks explicit operation intent | Establish deletion intent during preparation and retain affected keys/counts in the session's bound internal evidence; render Data Loader's approval Markdown unchanged | Yes |
| Supplied or known-required DFF | Blocker |  | Supplied DFF values lack applicable target validation evidence, or a known target-required field is missing/invalid | Validate applicable context/value sets and required fields. Blank DFF with no known applicable requirement is not a blocker and needs no mandatory export | Yes |
| Update/delete risk | Blocker |  | Required audit evidence is unavailable for update/delete or an existing/unverified INSERT key when application auditing is enabled | Complete the conditional audit dependency. A current complete exact-key absence baseline makes this prerequisite not_applicable for a new INSERT; no audit changes occur here | Yes |
| Registered execution scopes | Blocker |  | Any candidate row lacks an exact resolved ledger/period, or scope evidence would silently omit rows; ZERO_OR_MORE is treated as permission to skip them | Reconcile all candidate rows to expected scopes; a nonempty batch with no resolved scopes is blocked | Yes |
| Registration compatibility | Blocker |  | Selected target does not support required ledger/period scope arguments or execution parameters | Stop with a catalog/metadata mismatch; do not hardcode ESS arguments or submit an alternate route | Yes |
| Missing access evidence | Blocker | resolve_historical_rate_access | Importing identity, role membership, active set grant or effective write scope is missing/unknown | Resolve through the existing authentication/MDA/DAS owners before upload; no UI or database fallback | Yes |
| Unresolved retry scope | Blocker | reconcile_historical_rate_load | A known earlier load left skipped, unknown, partial or conflicting ledger/period work without qualified recovery evidence | Reconcile the exact earlier requests and report unsupported pending-row inspection; do not re-upload or purge blindly | Yes |
| Unsupported create/readback proof | Blocker |  | A create-only or saved-value verification request depends on a native Historical Rates read that is not available | Report UNSUPPORTED with owner, impact and required attributed evidence or separately qualified executable FSCR read route; ordinary explicitly accepted upserts remain possible with coverage disclosed | No |
| Scope expansion | Blocker |  | A concrete row ledger or period is replaced by All, a ledger set or a wildcard | Preserve each exact ledger/period; Oracle's broader manual options are not selected by this registered route | Yes |
| First-attempt package readiness | Blocker |  | A required technical lookup/default is unresolved, a required business decision is absent, an accepted code lacks source evidence, or the preparation record omits required files/fields | Resolve through the documented owner/source before packaging; no probe import. An FBDI-native file needs no FSM metadata XML. Validation readiness keeps Core approval pending | Yes |
| Later execution preview | Blocker |  | Package/environment/options changed after preview, or immutable artifact, Run Book binding or approval is missing | Data Loader must rebuild its preview and obtain its authoritative approval before submission; this is not a prerequisite for completing task validation itself | Yes |

## Creation and Existing-Definition Gate

| Intent / evidence | Decision before create/import preparation | Next action |
|---|---|---|
| Create-only, no qualified exact-key baseline | Unsupported saved-state/absence check; do not classify as absent or ready to create | Report the read-capability gap and request attributed current evidence or a separately qualified executable owner read route |
| Qualified evidence shows an exact matching saved definition | Already exists; no duplicate create package | Retain complete key and requested-field comparison evidence; unknown fields are not a match |
| Qualified evidence shows a different saved definition | No silent replacement or invented new business key | Show field differences and obtain explicit update/upsert intent; a new key is a separate requested and revalidated candidate |
| Qualified evidence proves absence | Create preparation may continue subject to all other gates | Retain source, time, environment, full physical key and relevant usage dimension; recheck stale evidence |
| Explicit ordinary INSERT/upsert accepted | Do not describe this as create-only, no-op detection or idempotent creation | Preserve unsupported target-read coverage, applicable audit/access evidence and Core's later approval gate |

When evidence exists, compare every requested mapped field, including value
type, exact decimal, roll-forward and supplied DFF values. Unknown data is not
equality. Do not add a full-CCID requirement for intentional partial segment
vectors. Only natural-account/primary-balancing roles established by the owning
chart workflow are mandatory here; the generic template's other reserved roles
and advanced structure behaviors do not apply automatically to Historical Rates.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_historical_rate_access | Import readiness requires effective write access | Bound importing identity, role membership and exact ledger write scope; missing evidence blocks and repairs remain owner actions | ora_reference_lookups.md |
| reconcile_historical_rate_load | Known earlier work in the same ledger/period | Prior request outcomes and qualified recovery evidence; unresolved retries block | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MHR-050-ENFORCE-DESIGN | decision | 50 | design_enforcement | compliant->MHR-060-VALIDATION-GATE;blocked->MHR-070-RETURN-ISSUES | MHR-030-CHECK-DEPENDENCIES | stop | Evaluate pre-preview candidate and reference rules; preserve later execution obligations without waiting for approval |
