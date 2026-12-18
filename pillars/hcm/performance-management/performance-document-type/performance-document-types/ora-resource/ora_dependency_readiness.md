# Performance Document Types Dependency Readiness

Source: Oracle Fusion Cloud Talent Management, Overview of Performance Document Types.

## Required Dependency Order

These relationships describe document-type use, not a requirement to create
downstream objects first. For standalone creation, validate the document type
without requiring a template or goal plan. When a concrete intended template
period is supplied, enforce date coverage; otherwise retain downstream date
compatibility as unverified. Template/period and goal-plan associations belong
to their consuming workflows and require separately requested scope and their
own approvals. This task returns a verified document-type reference; it does
not create or configure those consumers.

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Performance document type | Create a document type before associating it with a performance template or goal plan. |
| 2 | Performance template consumer | The Performance Templates owner selects the verified type on the General tab when template configuration is requested. |
| 3 | Interim evaluation consumer | The Performance Templates owner selects document types and review periods for requested interim-evaluation configuration. |
| 4 | Goal plan consumer | The Goal Plans owner associates the type and review period when goal-plan configuration is requested. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PERFORMANCE_DOCUMENT_TYPES.TEMPLATE_DATE_COVERAGE | Performance template date coverage | Conditional | A concrete intended performance template period is supplied | Verify | Target performance template | | The document type From Date must be the same as or before the template From Date, and its To Date must be the same as or later than the template To Date. | Check supplied verified consumer periods; return mismatches to the requester/consumer without changing the template. Unknown future periods remain unverified, not a reason to create a template. | Document Type From Date, Document Type To Date |
| PERFORMANCE_DOCUMENT_TYPES.TEMPLATE_ASSOCIATION | Performance template association | Conditional | Creating or configuring a performance template in the invoking consumer workflow | Verify | Target performance template | | Every performance template must include a performance document type on its General tab. | Return the verified type to the Performance Templates owner for its separately approved General-tab association; standalone type creation does not perform this step. | Performance Document Type |
| PERFORMANCE_DOCUMENT_TYPES.INTERIM_DOCUMENT_PERIOD | Interim evaluation document period association | Conditional | The performance template uses interim evaluations | Verify | Target performance template document period | | At least one document type must be associated with the document period to determine which interim ratings and comments appear later. | Return verified type/date evidence to the Performance Templates owner for the requested document-period association; do not write the template here. | Performance Document Types, Review Periods |
| PERFORMANCE_DOCUMENT_TYPES.GOAL_PLAN_ASSOCIATION | Goal plan association | Conditional | A goal plan must be available in performance documents | Verify | Target goal plan | | A goal plan requires associated document types; the document type and review period determine which goal plans are added to the performance document. | Return the verified type to the Goal Plans owner for the requested association and review-period checks; do not write the goal plan here. | Performance Document Type, Review Period |

## Dependency Classification

A missing reference is not creation authorization. Explicit new-document-type
intent uses this task's existing approved loader workflow. A successful load
must still produce a verified reference before a consumer resumes. Pending
downstream association does not erase document-type success or justify a
duplicate create; report the two outcomes separately. No profile-option or
external prerequisite-creation dependency is declared for standalone creation.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verify | Template dates, template association, interim document periods, or goal-plan association must be confirmed. | No; the supplied documentation does not define a lookup or creation contract. |
| Blocked | A required documented relationship is absent or a date range is invalid. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PERFORMANCE_DOCUMENT_TYPES.DEPENDENCIES | decision | 30 | resolve_dependency | ready->PERFORMANCE_DOCUMENT_TYPES.DEFAULTS;missing->PERFORMANCE_DOCUMENT_TYPES.STOP_DEPENDENCY | PERFORMANCE_DOCUMENT_TYPES.LOOKUP_CURRENT | stop | Document type inputs are valid and a template, interim evaluation, or goal-plan relationship applies. |
