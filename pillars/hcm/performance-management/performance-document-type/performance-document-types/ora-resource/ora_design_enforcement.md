# Performance Document Types Design Enforcement

Source: Oracle Fusion Cloud Talent Management, Overview of Performance Document Types.

## Enforcement Order

Apply downstream association rules only in the corresponding consumer context.
They constrain handoff readiness, not standalone document-type creation. The
Performance Templates and Goal Plans owners execute their own associations;
these design rules do not authorize this task to change those objects.

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Define validity | Configure a document type name, optional description, From Date, To Date, and status. |
| 2 | Cover template dates | Ensure the document type date range contains the date range of every performance template that will use it. |
| 3 | Enable availability | Set status to Active before using the document type in performance templates or performance goal plans. |
| 4 | Configure template use | Select the document type on the General tab of every performance template. |
| 5 | Configure interim evaluations | Select at least one document type and applicable review periods on the Document Periods tab when interim evaluations are used. |
| 6 | Configure goal-plan use | Associate the document type with each applicable goal plan and review period. |
| 7 | Preserve in-use availability | Do not set a document type to Inactive after it is used by a performance template or goal plan. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A document type is selected in template/period context | Recommendation | | Optional advice does not block valid Keep or Skip choices; consumer context is not a prerequisite for standalone type creation | Evaluate PMDOC03 below under the linked Product Recommendation contract; reuse the date-coverage rule and leave period changes to the owning task | Apply changes the displayed proposal only |
| A document type is used in a performance template | Blocker | | The document type From Date is after the template From Date, or its To Date is before the template To Date. | Align the document type dates so they contain the template date range. | Yes |
| A document type must be available in a performance template or performance goal plan | Blocker | | Status is not Active. | Set the status to Active. | Yes |
| A performance template is created or updated | Blocker | | No performance document type is selected on the template General tab. | Have the Performance Templates owner select the verified type through its own requested workflow and approval. | Yes |
| A performance template uses interim evaluations | Blocker | | No document type is associated with the document period. | Have the Performance Templates owner associate the verified type and review periods through its requested workflow. | Yes |
| A goal plan must be available in performance documents | Blocker | | The goal plan has no associated document type. | Have the Goal Plans owner associate the verified type and review period through its requested workflow. | Yes |
| A document type already used by a template or goal plan is changed | Blocker | | A request sets its status to Inactive. | Retain Active status. | No |

## Best-practice Recommendations

Use the shared [Product Recommendation contract](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#product-recommendation-contract)
for presentation, Apply/Keep/Skip, persistence and resume. Version 1.0-draft;
source review 2026-10-23; proposed practices await product-owner review.

| Recommendation ID | Applies When | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| PMDOC03 | Selecting document types or configuring periods | Align dates and explain availability and due-date behavior using PMDOC03 below | Apply; Keep as configured with reason; Skip | Recheck type/template/review-period dates, due dates and availability after changes |

### PMDOC03 — Dates, review periods and availability

Use when selecting document types or configuring periods. Product constraints:
reuse this task's document-type date-coverage rule; document dates must fall
within the review period, and participant feedback must be due on or before
manager evaluation. Task due dates guide users; they are not enforced deadlines.
Configurable choice: deselecting Available to Use prevents manager/worker
creation, but HR can still select the period and existing documents are
unaffected. Proposed implementation practice: review these dates and the
intended audience together, disclosing that availability is not a universal
creation/security lock. Consumer period checks and changes remain owned by
Performance Templates; do not fabricate period data for standalone type setup.
For goal-plan matching, reuse [PMDOC07](../../../performance-template-section/performance-template-sections/ora-resource/ora_design_enforcement.md#pmdoc07--content-and-synchronized-goals).
Oracle sources: [Document types](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/overview-of-performance-document-types.html),
[Document periods](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-setting-up-performance-document-periods.html),
[Review periods](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/review-periods-in-talent-management.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PERFORMANCE_DOCUMENT_TYPES.ENFORCE | decision | 50 | design_enforcement | passed->PERFORMANCE_DOCUMENT_TYPES.EXECUTION_CONTRACT;blocked->PERFORMANCE_DOCUMENT_TYPES.STOP_DESIGN | PERFORMANCE_DOCUMENT_TYPES.DEFAULTS | stop | A Performance Document Type requires documented design checks. |
