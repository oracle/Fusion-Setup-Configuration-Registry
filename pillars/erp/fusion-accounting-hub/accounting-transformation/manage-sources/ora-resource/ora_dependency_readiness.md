# Manage Sources Dependency Readiness

Segment/flex sources use the declared read-only REST references in the configured environment and authenticated session. No FSM export or CSV handoff is required for segment-label validation.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Accounting Flexfield segment labels | At ASRC.SEGMENT_REFERENCES, execute resolve_coa_segment_labels through the shared REST client. Retrieve all pages from keyFlexfields/101,GL%23/child/segmentLabels, retain SegmentLabelCode/Name, and exclude GL_GLOBAL. |
| 2 | Additional XLA qualifiers and unique resolution | At ASRC.LOOKUP, execute resolve_xla_segment_qualifiers through genericLookups and the matched lookupCodes child, then resolve_segment_label. Both complete REST lists are mandatory; the explicit OTHER / Other fallback does not replace either retrieval. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ASRC.DEP.COA_SEGMENT_LABELS | Complete Accounting Flexfield segment-label REST list | Conditional | Segment or flexfield source configuration | Verify | All pages of keyFlexfields/101,GL%23/child/segmentLabels from the configured environment and authenticated context | resolve_coa_segment_labels | The requested segment label must be grounded in current same-environment reference data; preserve returned names and require no separate language check | Failed requests, denied access, missing fields, target mismatch or partial pagination block. Correct the read failure before resuming; do not substitute an export or a partial list. | Complete filtered SegmentLabelCode/Name pairs and target/pagination evidence; matching mechanics are owned by ora_reference_lookups.md |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | No segment/flex label is requested, or complete Accounting Flexfield segment-label retrieval is ready and verified | Continue to ASRC.LOOKUP for mandatory XLA qualifier retrieval and unique resolution; this is not source mutation authorization |
| Blocked | Required REST data, contract, identity fields or target/pagination evidence is missing, failed, partial or unavailable | Stop source preparation; report the exact retrieval failure and next corrective action |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASRC.SEGMENT_REFERENCES | decision | 2 | resolve_dependency | ready->ASRC.LOOKUP;blocked->ASRC.BLOCKED | ASRC.VALIDATE | stop | After input validation; retrieve complete Accounting Flexfield segment labels for segment/flex configuration, otherwise ready without reference retrieval |
