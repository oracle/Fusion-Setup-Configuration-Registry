# Corporate card issuer design gates

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error | | Runtime validation or determinism fails; incomplete required inputs | Correct before preview; no speculative submission | No |
| Create references | Error | | Unresolved site ownership, tenant geography or explicit module constraints | Show failed checks; core Task Hook permits an explicit test waiver without erasing them | No |
| Create scope | Error | | Payment/company-account requests silently omitted or identifiers unconfirmed | Preserve pending scope and obtain user choice | No |
| Submission | Error | | Inactive Run Book, changed candidate, missing Task Hook results or approval | Use core.data-loader exact immutable-artifact approval | No |
| Verification | Error | | Only job initiation or empty FSM export available | Independently read organization/address/usage; report incomplete verification accurately | No |

CCI.DESIGN must run scripts/check_issuer_readiness.py preflight with the exact template, baseline, blueprint, requirements, candidate and current tenant evidence. Attach the report and its artifact hashes to core Task Hook. Re-evaluate expired or changed evidence before submission. A package-only PASS is insufficient. After import use the helper's verify command; see ../references/issuer-evidence-contract.md. Existing core authorization remains authoritative and is not duplicated by the offline checker.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCI.DESIGN | step | 3 | design_enforcement | success->CCI.READY;blocked->CCI.BLOCKED | CCI.REFERENCE | stop | Validate candidate, source rules, remaining references, scope and active Run Book; no import in this node |
