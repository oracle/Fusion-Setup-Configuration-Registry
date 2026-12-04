# AutoCash Rule Set Design Gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm business behavior | Explain ordered matching, discounts, residual disposition and the limited effect of partial receipts |
| 2 | Enforce option dependencies | Resolve tolerance/discount conflicts and explicit header-only intent |
| 3 | Protect setup identity | Require current name-availability evidence and valid parent/child links |
| 4 | Separate consumer readiness | Identify assignments, lockbox tolerance and claims setup outside this task |
| 5 | Restrict import scope | Validate only new intended rows, exact schema and session-maintained audit serialization |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Tolerance requested | Blocker | | IncludeToleranceFlag Y with Discount other than NONE | Ask for a business decision; the UI disables tolerance with discounts and entity code forces N; never claim a silently reset flag fulfills the request | User-approved change only |
| Automatic underpayment adjustment requested | Blocker | | Tolerance Y without Match payment with invoice, or request assumes this task alone configures exception limits and accounting | Include MTCHPAY and route exception rule, system options, profile/currency tolerance and activity/reason to their owning tasks | No dependent setup writes here |
| Rules supplied | Review | | User order differs from intended matching priority or user expects all rules to run after a successful match | Keep the exact approved order; later rules are attempted when earlier rules cannot apply | No silent reorder |
| Partial receipts selected | Review | | User assumes partial receipts changes the five exact-match rules | Explain that this option governs Apply to the oldest invoice first; other rules ignore it | Change only with user instruction |
| Header-only intent | Review | | No rules and no explicit header-only intent, or user expects a functional receipt-selection sequence from an empty rule set | Ask for the ordered list or explicit header-only scope; disclose that setup save is not receipt-processing readiness | No invented default rule |
| Name reuse | Blocker | verify_autocash_duplicate_decision | Any existing name across sets, ambiguity, stale evidence or unknown authoritative coverage | Choose a new name or start a separately scoped update workflow; name plus SetCode is not a safe CREATE identity | Never silently merge |
| Candidate import | Blocker | verify_autocash_package_shape | Source rows copied wholesale, seeded identities, invented internal codes/IDs, unrelated task members or incompatible columns | Rebuild from explicit user inputs and reviewed target format | Rebuild and revalidate |
| Candidate identity | Blocker | verify_autocash_candidate_links | Orphan or cross-set child, repeated rule or repeated sequence | Correct explicit inputs before preview; do not drop rows to make validation pass | User-approved correction only |
| CREATE audit treatment | Blocker | verify_autocash_create_audit | WHO fields copied, blanked instead of omitted, or any unrelated column/metadata projection | Apply only the source-backed five-column omission and re-fingerprint | Rebuild and revalidate |
| Claim Investigation | Review | | Save acceptance is presented as proof of Channel Revenue Management integration readiness | Disclose and separately verify activities, accounting, integration and assignment requirements | No automatic consumer changes |
| Existing export or documentation examples | Blocker | | Existing values or illustrative amounts are selected as business defaults without instruction | Use explicit user choices and omission-only UI defaults | No copying baseline records |

## Rule Behavior

| Rule | Effect to Explain |
|---|---|
| Match payment with invoice | Match one debit item; ties use due date, then payment schedule identity; tolerance behavior needs separate setup |
| Clear the account | Match the account's computed open balance |
| Clear past due invoices | Match the computed past-due balance using receipt-date eligibility |
| Clear past due invoices grouped by payment terms | Match eligible balances grouped by payment terms |
| Apply to the oldest invoice first | Apply by oldest eligible due date; partial receipts matters here |
| Combo Rule | Match a combination of two debit items |

Source: [26D AutoCash rule behavior](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/examples-of-using-each-autocash-rule.html).
These are setup explanations, not a transaction simulator. Never calculate a
definitive application outcome without actual eligible transactions, profiles,
dates, balances and processing prerequisites. Unique-sequence and unique-rule
validation belong to input validation; lookup mechanics belong to the named
reference resolvers.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_autocash_duplicate_decision | CREATE identity gate | Current authoritative decision and coverage | ora_reference_lookups.md |
| verify_autocash_package_shape | Import scope gate | Current target format and candidate fingerprint | ora_reference_lookups.md |
| verify_autocash_candidate_links | Candidate identity gate | Parent, set, rule and sequence findings | ora_reference_lookups.md |
| verify_autocash_create_audit | Audit gate | Exact omission and immutable-candidate receipt | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACASH.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->ACASH.EXECUTION_GATE;blocked->ACASH.HANDLE_ERROR | ACASH.CHECK_DEPENDENCIES | stop | Enforce applicable business gates using resolved values and current identity evidence |
