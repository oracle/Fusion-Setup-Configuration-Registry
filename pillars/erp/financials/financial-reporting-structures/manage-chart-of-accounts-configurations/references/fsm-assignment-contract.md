# FSM policy assignment contract

## Input row

One row means assigning one existing policy to one specific user. Accept the
Rule Assignments business labels or the normalized field names below. Value Set
may be supplied once as worksheet/request context and inherited by its rows.
If row and request context disagree, report the conflict. CoA and Segment are
selection hints, not extra columns in this assignment CSV.

| Business label | Normalized value | Required |
|---|---|---|
| User Name | UserName | Yes |
| Policy Name | PolicyName | Yes |
| Value Set | ValueSetCode | Yes |
| Role Name | RoleName | Yes, unless an explicit RoleCommonName is supplied |
| Role code | RoleCommonName | Alternative to RoleName; optional disambiguator when both are supplied |
| Business Function | BusinessFunction or QualifierCode | Yes |
| Security Context | SecurityContext | Yes |
| Security Context Value | SecContextValue | Yes |
| Access Level | AccessLevel or AccessCode | Yes |
| Start Date | StartDate | Yes; strictly future |
| End Date | EndDate | No |

Resolve the supplied RoleName to one exact active rolesLOV record and populate
RoleCommonName from its RoleCode. An explicit RoleCommonName may be supplied
instead and must resolve by exact RoleCode. If both are supplied, they must
identify the same active REST record. Do not default the role from the policies
CSV, compare it with a policy role, or check user-role membership. This is the
developer-selected assignment validation scope, not a claim that Fusion accepts
every independently valid policy/role combination. Reject conflicting aliases or
unrecognized business input columns rather than silently discarding them. Resolve an
ambiguous textual date before generating an import. Accept genuine Excel dates
and unambiguous date strings, then serialize dates as yyyy/MM/dd.

Keep the original request immutable and store canonical/defaulted output
separately. Retain the supplied RoleName and RoleCommonName when the role
lookup fills canonical output so inconsistent name/code input is still detected.
Policy resolution fills only policy identity and dates, never role fields.
Blank policy StatusCode or GrantGuid does not block assignment import; record
that processing state separately. An explicit processing ERROR still requires
diagnosis. Import verification establishes the assignment record, not effective
transaction access; see [the controlled import evidence](source-evidence.md#assignment-import-with-pending-grant-processing).

## Output mapping

Write exactly these columns, in this order, to
`ORA_SEG_VAL_SECURITY_ASSIGNMENT.csv`. Keep the package's CSV encoding and
quoting convention. Empty means an empty cell, not the strings null or None.

| Order | FSM column | Population |
|---|---|---|
| 1 | UserName | Canonical Username from the user lookup |
| 2 | PolicyName | Exact PolicyName from the selected policy group |
| 3 | RoleCommonName | rolesLOV.RoleCode from the exact active match for the supplied role name/code |
| 4 | ValueSetCode | Exact ValueSetCode from that policy group |
| 5 | QualifierCode | Static business-function mapping |
| 6 | SecurityContext | Static security-context mapping |
| 7 | SecContextValue | Canonical context name/book code or the explicit All security context values display text |
| 8 | AccessCode | Static access-level mapping |
| 9 | StartDate | Validated requested date in yyyy/MM/dd |
| 10 | AttributeCategory | Empty for this base flow |
| 11 | CreatedBy | Empty in a new row; service-managed audit field |
| 12 | EndDate | Validated requested date, finite-policy end-date default, or empty for an open-ended policy |
| 13 | LastUpdatedBy | Empty in a new row; service-managed audit field |

UserGuid, PolicyCode, AssignmentId, ValueSetId and numeric context IDs are not
columns in this file. The FSM adapter resolves internal identifiers. Do not
add them, compute the policy hash, or copy ADFdi hidden keys into the CSV.

## Package preparation and identity

Use a fresh target export for `ORA_MANAGE_COA_CONFIG`. The required members are
`ORA_SEG_VAL_SECURITY_POLICIES.csv`,
`ORA_SEG_VAL_SECURITY_ASSIGNMENT.csv`, `ORA_GL_CHART_OF_ACCOUNTS_OPTIONS.csv`,
`ORA_GL_SVSBF_USAGES.csv`, and `ASM_SETUP_CSV_METADATA.xml`.
Require a header that matches this contract. An export from a different release
is not permission to apply its schema to the target without checking the target
export. Do not edit metadata to make a different task or environment appear valid.

The runbook builds a delta-only package using the common rules in
[the policy CSV contract](fsm-policy-contract.md#delta-only-package). Include
only validated new assignment rows; policy, CoA options and usage CSVs remain
header-only. Preserve exact target headers and metadata. Keep historical target
rows in the immutable baseline, not in the submitted delta. Omission is not a
delete operation. This package shape was tested with new assignment and policy
imports; replaying unrelated populated files is unnecessary.

Retain baseline fingerprints and proposed row identities. Task Hook validates
captured bytes and requested rows only, verifies header-only companions and
unchanged metadata, and rejects unrequested data or modified historical rows.
If preparation evidence was lost, stop for a fresh session. Never reinterpret
all historical rows as new requests or silently edit captured data.

The natural comparison key is UserName + PolicyName + ValueSetCode +
RoleCommonName + SecurityContext + SecContextValue + AccessCode + StartDate.
It mirrors the service AltKey after natural-key resolution. QualifierCode and
EndDate are not key members. Compare them as state: a key match with different
business function or end date is a conflict, not another new assignment.
Compare request rows with each other as well as with the baseline. Exact
duplicates are no-ops. Do not silently overwrite, merge conflicting rows, or
submit valid rows from an invalid batch without a revised explicit request.

## Verification

Require a terminal successful load result, then a fresh export from the same
target through the task export route. For every proposed row, compare the nine
required fields and the effective EndDate, normalizing dates only. Audit fields
may be stamped by the service. Verify that policy content and unrelated setup
were not changed. A successful process with a missing assignment is not success:
the import adapter can discard rows whose natural keys cannot be resolved.
Report assigned, already-existing, missing and failed rows separately.
A target export has been observed with assignment values shifted under the wrong
headers. Treat that as a readback contract failure; do not automatically permute
columns or claim verified completion. Preserve the import result and reconcile
through a separately selected authoritative verification route.

## Synthetic review cases

Use synthetic fixtures and a fixed test run date. Do not copy tenant data into
tests or reusable skill files.

| Case | Expected behavior |
|---|---|
| Existing VS_EXAMPLE / POLICY_EXAMPLE; supplied ROLE_EXAMPLE resolves to one active role; USER_EXAMPLE exists; GL / Data access set; context resolves; future date | Produce one new row with the REST role code and context name; no membership lookup |
| Same display role name matches one inactive and one active role | Select the exact active REST match |
| Same display role name matches two active roles | Require an explicit RoleCommonName that identifies one active match; never choose the first result or a policy CSV role |
| Supplied role is inactive, unknown, or has a name/code mismatch | Block role validation |
| Supplied role resolves through REST but differs from a policy CSV role | Role validation passes; no policy-role comparison; import success remains subject to actual Fusion execution and verification |
| Two policy condition rows share the same policy and value set with consistent dates and blank or successful processing status | Treat as one policy match; role values are not an ambiguity check for this scoped resolver |
| Same policy name exists under a different value set | No policy match for the requested value set |
| Start date equals the run date or is in the past | Reject before import |
| End date precedes StartDate or exceeds finite policy EndDate | Reject |
| End date omitted and policy is open-ended | Keep EndDate empty |
| End date omitted and policy is finite | Default EndDate to policy EndDate and disclose it |
| All security contexts with a named data access set | Reject; require the explicit all-values display text |
| Exact assignment already exists | No delta, no import for that row |
| Existing AltKey with different QualifierCode | Conflict; do not append or update |
| Lookup returns 403, no visible match, or multiple identities | Report access/no-match/ambiguity separately; do not fabricate a key |
| Mixed valid and invalid request rows | Return row-level issues and block the batch |
