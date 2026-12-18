# Course operation contract and acceptance

Reviewed 2026-10-16 against the Bronze Fusion source tree. Source-to-pod build parity
and fresh live outcomes must be reported separately from source inspection and tests.

## Source expectations

The inspected `LearningCatalogItemsUpdateRulesProcessor` registers the payload,
security, CAP, attribute-sync and reconciliation rules. Its
`DLStatusTransitionValidationAndProcessingRule` registration is commented out.
`LearningCourseReconcileAttributeEnum` lists definition fields, not status,
visibility or CAP. Therefore a status-only PATCH does not require a manually
asserted assignment-count/reconciliation prerequisite in this Course workflow.

`DLELearningPatchAttributeSyncRule` explicitly calls `deactivateAllRelatedAudiences`
when a PATCH supplies PUBLIC visibility. `DigitalLearningCatalogProfileHandler`
resolves an explicitly supplied active CAP and can create/retain its administration
relationship with source type REST_LEARN_ADMIN_CATALOG_SUB_TYPE; CAP defaults
copying is disabled. Administration relationships are distinct from learner audience
configuration. PUBLIC-to-PRIVATE does not assert audience creation/reactivation.

The fresh target CAP read shows seeded default OLC200105 Active/Everyone with
explicit null processingStatus. Course reassociation accepts this verified
active-system-default contract while preserving the null observation; custom
profiles still require successful root processing. Missing metadata and explicit
pending/failure states are never treated as the seeded-default case. Live
custom-to-default acceptance remains necessary.

Source paths beneath the inspected model tree:

- `items/learningitems/rules/processors/LearningCatalogItemsUpdateRulesProcessor.java` (revision 12).
- `items/digitallearning/rules/process/DLELearningPatchAttributeSyncRule.java` (revision 13).
- `items/digitallearning/rules/handlers/DigitalLearningCatalogProfileHandler.java`.
- `items/courses/reconcile/LearningCourseReconcileAttributeEnum.java` (revision 2).
- `items/courses/view/LearnCourseLearningItemVORowImpl.java` (revision 54).

## Controlled acceptance route

1. Use the implementation router and selected test project/Run Book. Retain the
   user's Course solely for its intended activation; create separate synthetic
   Courses through the normal Course creation session for access tests.
2. Before a CAP or visibility test, use the fresh Course collector and current
   metadata. Through authenticated browser navigation, open that exact Course's
   administration/audience UI read-only. This step explicitly selects browser
   inspection for audience evidence that the REST resource does not expose.
   Read all pages and filters; retain complete sanitized learner audience
   configuration separately from CAP administration relationships. If unavailable
   or incomplete, mark audience qualification blocked; do not substitute an empty list.
3. Use the existing Course workbook/session adapter and exact Core approval to
   execute the proposed CAP/visibility PATCH. There is no qualification-registry
   bootstrap or separate write route. Show expected audience effects before the
   Core preview. Only that preview's later approval authorizes its load.
4. Monitor the accepted receipt and independently re-read the exact Course in the
   same date context. Then repeat the read-only audience UI observation. Never
   manipulate audience records or CAP members through the UI to make a test pass.
5. Run `scripts/course_access_acceptance.py` (in the Catalog scripts directory)
   with request, original baseline, submission, independent readback assessment,
   before and after observations. It compares learner configuration independently
   of administration links and requires the destination CAP link when replacing CAP.
   Retain the report and provenance under the project; it is operator-observed UI
   evidence, not an automatic attestation. Missing evidence is UNVERIFIED.
6. Cover Draft and Active, PUBLIC-to-PRIVATE and PRIVATE-to-PUBLIC, and all three
   CAP transitions on both visibility states. Include current-date behavior and
   an explicitly requested date case. Same-CAP must produce no write. Record
   verified, failed and blocked cases individually; never promote unit fixtures
   or source expectations into live acceptance.

UI observations have source `course-ui-read-only`, exact request `binding`,
`effective_date_context`, timezone-aware `observed_at`, `complete: true`, and a
sanitized `evidence_ref`. `learner_audiences` is a complete list of records with
stable `id`, boolean `active` and normalized `configuration`. Use pseudonymous
stable IDs; exclude names/customer data. `administration_relationships` is a
separate list including `cap_number`. The after observation also binds
`submission_fingerprint`. A positively observed empty list is valid; absence is not.

Course readback may verify the sparse change while audience acceptance remains
unverified. Keep these results separate. Failed, partial or uncertain processing
retains receipts and diagnostics and never retries PATCH automatically.
