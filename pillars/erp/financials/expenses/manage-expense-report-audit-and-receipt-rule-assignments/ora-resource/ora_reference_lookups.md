# Assignment reference evidence

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_receipt_business_unit_identity | After the current request supplies a Business Unit, including test preparation | Exact current-request BusinessUnitName and selected environment | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV through core.fusion-api.rest-api-client; REST-Framework-Version=9; onlyData=true; fields=BusinessUnitId,BusinessUnitName,ActiveFlag; q uses safely escaped exact BusinessUnitName; limit/offset pages until hasMore=false | BusinessUnitId, BusinessUnitName, ActiveFlag, hasMore, offset and count | Exactly one case-sensitive name match with a valid positive ID and Boolean ActiveFlag=true; retain authenticated target identity | Basic active BU identity and raw-response provenance only. This does not certify Expenses eligibility, complete history or import readiness | Missing/ambiguous/inactive result blocks the candidate. Uncertain visibility, malformed response, auth, transport or server error is unverified, not an invalid business value; no fuzzy match, fabricated receipt or automatic service-failure retry |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_assignment_reference_context | Before prepared assignment-entry workbook publication or package preview | Current-request task context from the declared FSM UI/export workflow: exact active BU Core response, all four UI histories and selectors, raw UI bytes, capture/request times and validated native snapshots | Run scripts/assignment_workbook.py prepare_workbook_model; require exact target/request/BU, complete unfiltered history, exact selectable parent names and BU keys, raw-byte hashes, current observation window and at most one hour age; reconcile every retained native assignment and inclusive date ranges | Exact BU identity, per-family selectable names, complete normalized history and evidence hashes; no inferred IDs or business defaults | Stop on missing, partial, stale, ambiguous or conflicting evidence; refresh through the declared workflow rather than using a waiver, cached choices or a guessed public endpoint |

The developer explicitly selected verified UI/export evidence as the named local
task-context authority. It is supplied by the governed workflow below, not by
customer assertions or arbitrary workbook metadata. Local checks do not
authenticate their own inputs: the workflow must verify the live selected
origin, signed-in identity, BU heading, full enumeration and Cancel/readback.
Read references/assignment-routes.md before capture. Obtain the active-BU read
through Core, then perform its separate history and uncommitted selector
assessments; never save temporary rows. Preserve raw evidence in the project.
Only then classify those supplied results at ASSIGN_REFERENCES. An absent,
failed or incomplete capture blocks import; no normal-customer readiness
waiver is implied. No public assignment-history API is claimed.

The basic BU read establishes active identity, not Expenses eligibility. The
exact BU must also be accessible in this task's detail and a requested Create
rule must be selectable in its family there. Native exports alone cannot
establish either fact and may omit ended assignments.

The BU endpoint was documented in Oracle 26C Financials BU LOV; the corresponding
26D operation URL was unavailable during authoring. This documentation gap is
retained; actual target response, Boolean ActiveFlag and pagination must pass.
For the earlier catalog-only format, the same governed GET may omit the exact-name filter and
read complete pages. Populate the initial Rule Assignments Business Unit dropdown from
all active records, retaining exact names/IDs and current-request Core identity,
origin, pagination and raw-page provenance. Leave its selection blank. This
catalog-only workbook does not publish prepared Name lists or history clearance;
after the customer's explicit selection, the existing exact-BU and complete
reference/history gates apply before assignment entry. Do not replace an
unmatched requested BU automatically.

For a dynamic customer workbook, complete the existing exact-BU identity,
Expenses access, four-family selector and complete-history workflow separately
for every included BU before generation. Basic discovery is not the preload.
Retain all per-BU evidence and combine only complete current-request models
through `create_row_bu_workbook.py`. Each input row selects its own prepared BU;
several BUs can be entered together. Selecting one switches that row's
workbook snapshot locally; this declares no new public Fusion provider or
live-on-selection call. Empty selectors are usable only when fully enumerated
and explicitly retained by the verified-empty-family preparation option.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASSIGN_REFERENCES | step | 2 | evaluate_result | success->ASSIGN_DESIGN;failure->ASSIGN_ERRORS | ASSIGN_INPUT | stop | Classify the current-request verified UI/export context supplied by preparation |
