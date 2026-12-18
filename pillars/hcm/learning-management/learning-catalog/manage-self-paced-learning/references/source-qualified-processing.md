# Source-qualified processing and monitoring

Historical source findings from 13 October 2026. Current business checks are
authoritative in [state and verification](state-and-verification.md); execution
and recovery are authoritative in [fixed execution](fixed-execution.md). Create with an absent, null or blank
title reports missing required input. Update clearing and explicit #NULL remain
blocked. Valid approved text is preserved exactly.

## Processing is conditional

The inspected Bronze source shows distinct work paths:

| Operation/path | Source behavior | Qualification needed |
|---|---|---|
| Web URL content creation | DLContentPostCreateDefaultsRule.setStatusToActive sets ORA_WEBLINK content Active synchronously; DLContentPostCreateRule links the content to its parent. | Current usable URL/content association; full rich-media and indexing trigger applicability. Active content alone is not a processing receipt. |
| Catalog coordinator | SelfPacedDLELearningLearningItemDEOImpl.afterCommit submits the coordinator. Its worker can finish without work. The query selects ORA_NEW/ORA_INIT_REPROCESS rich media and due ORA_NEEDS_PROCESSING change requests. | Applicable eligible work and its attributable outcome, or a qualified no-work finding. A submission attempt alone does not prove work was required. |
| Draft field updates | DLPatchReconcileLearnPropRule evaluates affected attributes; DLReconcileChangeRequestBuilder returns without reconciliation for a previously non-Active item or no current/completed enrollments. | Fresh baseline, complete impact evidence, changed-field scope and target-qualified source/configuration. |
| Draft activation | DigitalLearningStatusChangeEnums allows Draft to Active with status as the required lifecycle field. DLStatusTransitionValidationAndProcessingRule validates the transition; reconciliation still uses prior-state/usage guards. | Separate activation authorization/approval, usable content, zero unresolved impact, and qualification of any other processing/indexing trigger. |
| Active field updates | Reconciliation depends on changed attributes and current/completed enrollments. The builder defaults a request to ORA_DO_NOT_PROCESS; automatic submission additionally checks configuration and UI-request context. | Do not assume Data Loader has UI context. Read actual change requests and configuration through the declared owners. |
| Knowledge indexing | DigitalLearningUtil.fetchKnowledgeIndexingStatus reads the GenAI resource status when the knowledge-indexing flag is Y; otherwise the default is ORA_NOT_AVAILABLE. | This is not the catalog coordinator or ordinary title-query result. Null flags/ORA_NOT_AVAILABLE do not prove general processing success or failure. |

Source paths are beneath hcm/components/hcmLearn/common/model/src/oracle/apps/
hcm/learn/common/model. The coordinator worker is beneath hcm/components/hcmEss/
videoshare/ess/src/oracle/apps/hcm/engagement/videoshare/ess/worker.

For a qualified zero-use Web URL operation, the synchronous setting of both
learning-item and content-entity status, current usable content, complete
empty change requests/messages and the reconciliation guard can establish an
item-level completion witness without an ESS receipt. The auto-reconcile toggle
is not inferred: where source returns before consulting it, document the exact
zero-use/prior-state predicate with current evidence. Otherwise obtain its actual
configuration and applicable processing outcome. Bind the witness to changed
fields, prior/current state, usage, content IDs and post-load observation using
`qualified_item_state`. Each later operation requires a fresh evaluation. Search
visibility and knowledge indexing remain separate diagnostics.

The 261012.0630 controlled Web URL create review confirms that `Status1` maps
to `ContentV2DEO` (`WLF_LI_CONTENT_F`), not rich-media status. Its create processor
runs the synchronous Web URL defaulting and parent-linking rules. A create
completion witness must bind that source path to the approved direct URL,
no requested binary ingestion, current content/source identity, and complete
item observations. Do not infer a rich-media status or the absence of an ESS job
from public content status. This does not qualify uploaded-file creation.

A not_applicable owner finding must pass deployment_contract and
target_configuration as well as the existing source/operation/content checks.
Use the existing check envelope and evidence references. Source/configuration
qualification failures mean unverified applicability; they are not failed Fusion
processing. An attributable process, content or pending-change failure still wins.

Current Oracle guidance says REST-created/updated items may need scheduled
catalog processing depending on configuration:
[Scheduled background processes](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html).

## Title-query qualification

The target and [public contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-get.html)
advertise learningItemTitle as queryable. Retained live controls miss known Draft
and Active titles, while exact-number queries and number-finder/correct-title
combinations match. The public source attribute is calculated and delegates to
an entity-backed title; a database predicate versus fetched-row discrepancy is a
hypothesis, not a proven deployed cause. Keep that public filter unavailable/inconclusive.
A missing-title response cannot prove absence while positive controls fail.
Require positive Draft/Active, negative, ambiguity and pagination controls before
enabling any corrected documented query. The separately qualified specialist
index route is described in search-and-readback-repair.md. For generated-number creation only, the separately target-qualified
`learningItemTitleFromDB` reader in [generated numbering](generated-numbering.md)
provides guarded discovery. It does not repair or qualify the public title filter.
