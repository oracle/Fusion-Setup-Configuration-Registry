# Policy creation review scenarios

These are synthetic acceptance scenarios for a future routed skill run. They
are not claims that an automated runtime test suite executed them. The separate
source-evidence record describes the completed live direct-import experiment.

Use a fixed business run date of 2030-01-15 in Asia/Kolkata. Common fixture:
VS_EXAMPLE is secured INDEP/VARCHAR2, maximum length 6; ROLE_EXAMPLE is one active
REST role; values 100000 (summary), 110100 and 110200 (leaf) are enabled and
have no effective-date bounds. A configured SELECT-only adapter returns one
active TREE_EXAMPLE / VERSION_EXAMPLE, effective 2029-01-01 through 2035-12-31,
with parent 100000. The target baseline has no NEW_POLICY. No tenant values or
credentials are part of these fixtures.

| Case | Input variation | Expected result |
|---|---|---|
| Policy only | create_policy with complete policy inputs and no user/context/access inputs | Run only the policy branch; verify definition and report grant state; never ask for assignment fields |
| Assignment only | assign_policy with complete assignment inputs and an existing policy with valid effectivity | Run only the assignment branch; no operator/condition fields or policy creation required |
| Both in one request | create_and_assign_policy with both complete input sets | Policy pass and definition verification, then assignment pass and verification without waiting for grant synchronization; separate delta packages |
| Combined missing inputs | Complete policy inputs but missing assignment user or context | Return missing assignment fields before creating the policy |
| Combined pending grant | Policy verified with blank grant/status | Continue assignment validation/import without another policy import; complete after both records are verified and disclose pending grant processing separately |
| Assignment-only pending grant | Existing policy with valid dates and blank grant/status; all other assignment checks pass | Prepare assignment-only delta; do not require SUCCESS or a nonempty grant; verify the persisted assignment |
| Explicit policy processing error | Policy has StatusCode=ERROR | Preserve the definition and report processing failure for diagnosis; the blank-status case does not authorize ignoring an explicit error |
| Combined assignment failure | Policy definition verified but assignment fails | Report policy success plus assignment failure; no policy rollback or recreation |
| Combined delayed resume | Assignment start is no longer strictly future | Revalidate dates and request correction for assignment; retain completed policy outcome |
| Exact value | Equal to / 110100; start 2030-02-01 | One EQUALTO row; canonical REST role; blank technical fields |
| Same-day policy | Start 2030-01-15 | Policy date valid; assignment branch still rejects same-day starts |
| Past date | Start 2030-01-14 | Block before import |
| Range with future values | Between / 120000 / 130000, neither value currently exists | No exact-value lookup; lexical order and length valid |
| Reversed range | Between / 130000 / 120000 | Block; do not swap bounds |
| Text criteria | Contains / 110; Starts with / 11; Ends with / 100 as separate policies | Correct static code; no exact-value lookup; unused operands empty |
| All values | All values, no operands | Single ALL condition |
| All with operand | All values plus From=110100 | Block extra input rather than silently discarding it |
| Not equal | Not equal to / 110100 | Validate exact enabled value; one NOTEQUALTO condition |
| Hierarchy | Each hierarchy operator / parent 100000 / exact tree/version | Validate summary flag, relation, version dates and parent membership; write names, not IDs |
| Wrong hierarchy | Parent absent from selected version, inactive version or wrong value-set relation | Block; no fallback to newest/default version |
| Missing adapter | Hierarchy or supplied CoA/Segment without configured SQL route | Missing dependency; explicit-value-set nonhierarchical requests remain usable |
| CoA context | CoA/Segment resolves VS_EXAMPLE; user supplies another value set | Block disagreement; do not overwrite input |
| Multiple conditions | Two EQUALTO rows with same name/value set/role/description/dates | One policy with two OR conditions |
| Inconsistent policy group | Same name/value set with differing role or dates | Block the group; this does not add an assignment-role equality gate |
| ALL or NOTEQUALTO mixed | Either operator plus another distinct condition | Block unsupported combination |
| Duplicate condition | Identical requested condition repeated | Treat as one logical condition; report duplicate and never submit duplicate rows |
| Exact existing policy | Complete condition set and common fields identical to baseline | No-op; report current grant readiness separately |
| Existing partial or different policy | Only a subset matches, or role/date/description differs | Conflict; no append/update |
| Ambiguous role | Two active role codes match one display name | Require an exact supplied role code; no first-result selection |
| Unsupported value set | Nonsecured, non-INDEP or non-VARCHAR2 | Block unsupported contract; no configuration change |
| Missing exact value | EQUALTO/NOTEQUALTO/parent does not resolve | Block; do not infer from a pattern |
| Invalid batch | One valid and one invalid policy group | Report both outcomes; no subset import |
| Delta package | Requested policy rows, other CSVs header-only, unchanged metadata | Eligible for loader preview after other checks |
| Unexpected package content | Populated companion CSV, copied grant or altered metadata | Block; rebuild proposal before capture |
| Successful import, blank grant | Every business field re-exported; StatusCode/GrantGuid blank | Definition verified, grant processing pending; no reimport |
| Import success, row missing | Terminal import succeeds but requested row absent | Verification failure; adapter may have skipped unresolved input |
| Broken verification export | Missing policy CSV or COMPLETED_ERRORS | Preserve log and process reference; do not interpret as zero rows |
