# Document Type Security Profile Design Enforcement

## Enforcement

| Check | Required evidence | On failure |
|---|---|---|
| FSM-only writes | Core classified the captured native source as FSM for the exact task; manifest has no registered business object. Update identity/reference/readback GETs use the declared Core read client | Stop the write; no product REST CUD, native/ADF_VO/HDL fallback or direct import call |
| Supported operation | Create/update follows the task contract; deletion remains unsupported until model-side enhancement | Report unsupported deletion before package preparation; do not invent removal semantics |
| Existing primary keys | GET-backed DocTypeSecProfDocTypeId and parent DocTypeSecurityProfileId belong to the exact source selection/profile and are copied into the FSM identity cells; populated baseline IDs agree | Correct missing/mismatched evidence; never synthesize IDs or reuse another row's keys |
| Complete scope | Proposed package preserves every unrequested profile setting, sibling business value and persistent identity | Correct source and start a new Core session |
| In-place selection update | Existing selection/parent PKs remain fixed while only requested reference fields change; selection count and all siblings/settings remain unchanged | Reject additions, add/delete, collapse, profile recreation and GroupingKey-only targeting; row-count equality alone is insufficient |
| No-op/collision/country | Equal source/destination produces no import; an existing destination is rejected; omitted new country preserves the source country | Resolve ambiguity/conflict without modifying other selections |
| Native packaging | Validated current members, headers, metadata and parent-child relationships are retained; GET evidence enriches the existing PK cells | Stop malformed or contradictory preparation; no invented action columns |
| Access impact | Requested Include/Exclude, enabled and reference changes reflect the user's intended access | Resolve intent before preview |
| Core ownership | Captured package and rule results return to the same Core process for immutable preview, approval and submission | Cancel stale session; no task-local approval or submission |

The PK update contract comes from the user's model clarification; catalog flags
and local readiness do not prove live success. Task Hook validates captured
source locally and does not perform the outer GET or submit an import. Requested
readback must confirm the same selection and parent PKs, changed reference and
complete preservation through the declared Core read contract.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DTSP.FSM_CHECK | decision | 2 | design_enforcement | compliant->DTSP.GATE;blocked->DTSP.ERROR | DTSP.VALIDATE | stop | Confirm FSM operation semantics, exact identity, preservation and Core-owned preview without external execution |
