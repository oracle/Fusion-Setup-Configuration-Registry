# Create-only design gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Establish absence | Every proposed reason must have a qualified empty mapping result |
| 2 | Build the package | Create only the requested new mappings in a fresh target template |
| 3 | Validate the candidate | Verify the exact rows and fields against the normalized design, including disabled rows |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| All candidates | Blocker | | A reason exists, evidence is incomplete, or the target or request changed after checking | Refresh affected evidence. Return each conflicting reason and its existing category, flag and standard when visible | User may revise the batch; never silently skip, overwrite or re-enable |
| Before preview | Blocker | verify_reversal_template | Template identity, data members, attribute sequence or parsed row values differ from the target contract or the intended set | Rebuild the four-column candidate and compare all rows | Revalidate the new fingerprint |
| Before submission | Blocker | | Preview and approvals refer to different bytes, row values or target, or an intervening setup change invalidates the duplicate decision | Recheck affected keys and regenerate preview through Data Loader | Only with current evidence and approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_reversal_template | Candidate generation and preview | Target task schema and verified candidate receipt | ora_reference_lookups.md |

The FSM import can match an existing alternate key. Duplicate checking and import are separate operations. Coordinate overlapping creates, and reconcile after an uncertain outcome before retrying.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.DESIGN | decision | 60 | design_enforcement | passed->RMAP.GATE;blocked->RMAP.ERROR | RMAP.CHOICES | stop | Require recorded BOSS-empty or BOSS-failure plus qualified FSM-empty for every key. Apply the design and template checks to the candidate prepared by the caller |
