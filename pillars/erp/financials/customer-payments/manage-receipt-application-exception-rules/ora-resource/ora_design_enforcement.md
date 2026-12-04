# Receipt Application Exception Rule Design Gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Explain threshold semantics | Confirm the user's intended amount and percentage, comparator and action |
| 2 | Check condition intersections | Compare all candidate rows of the same payment direction, preserving both threshold dimensions |
| 3 | Check scenario requirements | Apply claim requirements and disclose unusual values and downstream dependencies |
| 4 | Limit write scope | Permit only the reviewed new rule package through Data Loader; never mutate assigned consumer setups implicitly |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Both thresholds supplied | Blocker | | User expects Amount OR Percent behavior | Explain that both comparisons must pass; evaluate percentage against the transaction open balance; request corrected intent | Only user-approved business change |
| Comparing less-than and greater-or-equal rows | Blocker | find_exception_rule_details | Duplicate predicate, conflicting action on an intersecting predicate, or unresolved overlap in automatic processing | Compare two-dimensional predicates, not just amounts; different under/over directions do not intersect; do not invent first-match priority from sequence | No silent row removal or resequencing |
| Transaction claim automation requested | Blocker | find_exception_rule_details | Claim row has review Y or duplicate/overlapping conditions; required processing evidence absent | Require review N for this scenario and route downstream setup validation to its owning tasks; UI save acceptance does not waive Oracle's requirement | Only explicit correction |
| Unusual threshold | Review | | Amount is negative or zero, Percent is negative, zero or greater than 100, or the combination cannot achieve the stated objective | UI probes accepted these values; disclose their effect and obtain an explicit business decision before preview rather than inventing an Oracle numeric-range error | Do not clamp, change sign or replace with 100 |
| Intended refund, adjustment or write-off behavior | Review | | Action chosen solely because a setup save succeeded | Explain that activities, accounting and approval limits govern actual processing and require separate readiness evidence | No automatic dependent setup changes |
| Import candidate | Blocker | verify_exception_package_contract | Candidate includes unrelated source rows, seeded/current configuration copied as defaults, fabricated who columns, physical IDs in code/name columns, or unsupported action mapping | Use only new user-intended rows in the current task package; preserve metadata according to the target template contract | Rebuild and revalidate before approval |
| CREATE audit policy | Blocker | verify_exception_create_audit | Candidate fails the exact five-column WHO omission or uses a different serialization contract | Require the audit resolver receipt for the immutable candidate; changing the candidate invalidates that receipt and downstream approval | Rebuild and revalidate; no blank-cell fallback |
| CREATE identity | Blocker | verify_exception_duplicate_decision | An exact identity exists in either selected source, or required primary/conditional backup evidence is invalid or incomplete | Run REST first; only failure selects the automatic FSM fallback; accept a valid REST zero or qualified fallback zero as empty | No silent merge or guessed absence |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_exception_rule_details | Predicate comparison and claim gate | Every applicable row's direction, comparator, Amount, Percent, Action and review flag | ora_reference_lookups.md |
| verify_exception_package_contract | Candidate scope gate | Current template, audit treatment, accepted action code and package evidence | ora_reference_lookups.md |
| verify_exception_create_audit | CREATE audit gate | Exact projected headers, omission policy and candidate fingerprint | ora_reference_lookups.md |
| verify_exception_duplicate_decision | CREATE identity gate | Final ordered duplicate decision and source receipts | ora_reference_lookups.md |

For a positive open balance B and discrepancy magnitude D, less-than means both
D < Amount and 100*D/B < Percent; greater-or-equal means both corresponding
>= comparisons. For example, Amount 5 and Percent 5 excludes D=4 at B=10 and
includes D=4 at B=100 for a less-than condition. Equality belongs to >=, not <.
Do not divide by zero; a zero/nonpositive balance requires a separately verified
processing contract. Mixed comparator thresholds can overlap or leave gaps;
report both rather than assuming complementary coverage. Monetary currency is
not an input field on this setup page.

Sources: [Oracle 26D condition semantics](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/application-exception-rule-conditions-and-actions.html),
[Oracle 26D automated claims requirements](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/channel-revenue-management-claim-creation-and-settlement-for.html).
The general preview overlap gate and unusual-value review are implementation
safeguards; they are not claimed as UI save-time validation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RAER.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->RAER.EXECUTION_GATE;blocked->RAER.HANDLE_ERROR | RAER.CHECK_DEPENDENCIES | stop | Evaluate applicable business gates using resolved inputs and complete row evidence |
