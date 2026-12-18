# Common scope and public sources

## Identity and ownership

The packaged effective catalog supplies offering ORA_LEARNING_MANAGEMENT,
functional area ORA_LEARNING_MANAGEMENT_COMMON and the ten task identities in
this skill. The canonical skill ID is
`hcm.learning-management.learning-management-common`.
Common covers **13 mappings: 10 FSM tasks and 3 non-FSM foundations**.
The latter are capability handoffs, not additional setup-task codes.

The task metadata and [dependency map](dependencies.md) define scope and
provider ownership. Catalog availability describes coverage, not verified
tenant access or a complete automation contract. Both profile tasks support
applicable decisions in Configurations, Catalog, Assignment, Recommendations
and External Providers; each consuming operation still needs its own workflow.

## All Common mappings

Abbreviated consumers below are Learning functional areas. Task identities,
flags and ordering are preserved in the generated metadata. The source's
foundation labels identify providers/capabilities, not new repository skill IDs.

| Task / foundation | Exact catalog code | Source foundation | Needed by | Current handoff / limit |
| --- | --- | --- | --- | --- |
| Manage Profile Options | FND_MANAGE_PROFILE_OPTIONS | Application Profile Option Foundation Skill | Learning Configurations; Learning Catalog; Learning Assignment; Recommendations; External Providers | Inspect definitions via Apps Common profile provider; its parent resource is read-only. Do not recreate delivered definitions to change values. |
| Manage Administrator Profile Values | FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES | Application Profile Option Foundation Skill | Learning Configurations; Learning Catalog; Learning Assignment; Recommendations; External Providers | Apps Common profile provider for configured value children, with actual level/editability checks. |
| Manage Common Lookups | FND_MANAGE_COMMON_LOOKUPS | Application Lookup Foundation Skill | Learning Catalog; Recommendations; Learning Assignment | Apps Common lookup provider; verify Common category, exact type and seeded restrictions. |
| Manage Value Sets | FND_MANAGE_VALUE_SETS | Application Value Set Foundation Skill | Learning Resources; Learning Catalog; Learning Assignment | Apps Common value-set provider reads definitions and manages supported child values; root creation needs another approved setup route. |
| Manage Descriptive Flexfields | FND_MANAGE_DESCRIPTIVE_FLEXFIELDS | Application Flexfield Foundation Skill | Learning Resources; Learning Catalog; Learning Assignment | DFF provider: task export, approved Data Loader FSM import, separate deployment and verification. |
| Manage Applications Core Global Search Configurations | ORA_FND_GLOBAL_SEARCH_CONFIGURATIONS | Application Search Configuration Foundation Skill | Learning Configurations | Capture global search requirement and current capability evidence; release/build optional; task-specific executable contract unresolved. |
| Manage Applications Core Global Search Suggestion Groups | ORA_FND_SUGGESTION_GROUPS | Application Search Configuration Foundation Skill | Learning Configurations | Capture suggestion group, intended suggestions/personas and current configuration; task-specific executable contract unresolved. |
| Manage Search Indexes | ORA_FND_MANAGE_INDEX_CONFIGURATION | Application Search Configuration Foundation Skill | Learning Configurations | Learning index/segment design plus ingestion dependency; task-specific index mutation contract unresolved. |
| Manage Audit Policies | FND_MANAGE_AUDIT_POLICIES | Audit and Reporting Foundation Skill | Learning Configurations | Audit provider's supported object/field operations; overall Fusion switch and existing field selection require implementor UI evidence. |
| Manage Audit Types | ORA_GMS_MANAGE_AUDIT_TYPES | Audit and Reporting Foundation Skill | Learning Configurations | Catalog mismatch under review: Grants audit-type task is not the Learning audit-policy operation. |
| Data Load and Migration Foundation Skill | Not an FSM task | Shared data-load foundation | Learning Assignment | Learning Record Data Load; HCM Data Loader, HCM Spreadsheet Data Loader, FSM Export, FSM Import, Setup Migration, Integrated Workbooks. Select only a supported object/operation route. |
| Background Process Foundation Skill | Not an FSM task | Shared background-process foundation | Learning Configurations | Scheduled Processes, Background Jobs, Process Monitoring; exact job contract and approval required. |
| Visual Builder and Redwood Extension Foundation Skill | Not an FSM task | Shared extension foundation | Learning Resources; Learning Catalog; Learning Assignment | Visual Builder Studio, VBS Business Rules, Redwood Page Properties, Agent Access on Redwood Pages; approved extension provider must be selected. |

Common collectively supports Configurations, Catalog, Recommendations,
Assignment, Resources and External Providers. Security Profile, Data Role, HCM Tool and Locations
are separate cross-offering steps. Learning CAP maintenance is not a new Common
FSM task. Do not move those tasks into this list or borrow Recruiting task IDs.

Use the [profile-option consumer handoff](dependencies.md#profile-option-consumer-handoffs)
to assess applicable settings and retain gaps in undelivered consuming workflows.

## Task guidance and readiness

- Search task CSV flags are N even though export/import is Y. Their generated
  REST mode and blank businessObject are scaffolding, not registered loader
  support. No sample download, invented endpoint or CSV override is permitted.
  Obtain a complete task contract from the provider/catalog owner first.
- [Manage Search Indexes](../manage-search-indexes.md#learning-index-readiness)
  owns Learning DFF/index/ingestion guidance and the separate Search Views handoff;
  its [publication guidance](../manage-search-indexes.md#configuration-and-publication)
  distinguishes saved edits, published metadata and search acceptance.
  [Oracle Text maintenance](../manage-search-indexes.md#oracle-text-maintenance-is-a-separate-operation)
  is a separate background-process handoff, not OSCS ingestion.
- [Manage Audit Policies](../manage-audit-policies.md#learning-audit-scope-and-evidence)
  owns supported Learning audit scope and API/UI evidence boundaries.
- [Manage Audit Types](../manage-audit-types.md#resolve-learning-applicability-before-execution)
  retains the Grants/Learning identity discrepancy and catalog-owner next action.
- [Non-FSM foundation handoffs](setup-capability-handoffs.md#non-fsm-foundation-handoffs)
  own data-load, background-process and extension questions and provider limits.

## Source precedence and coverage

| Source | Use and limits |
| --- | --- |
| Packaged effective catalog and [dependency map](dependencies.md) | Functional-area membership, task identity, consumers and flags. A name match does not prove execution support. |
| [Setup guidance](setup-guidance.md), selected task files and [workflow](workflow.md) | Self-contained implementation recommendations, business questions, input interpretation and proposal/review behavior. Review categories and the seven-option Redwood grouping are skill recommendations, not Oracle product defaults. |
| [Current Oracle Learning configuration guide](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/index.html), reviewed 2026-09-25 | Current product behavior, not tenant state. Review current provider capability metadata before execution; target release/build is optional context. |
| [Profile options for Oracle Learning](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/profile-options-for-oracle-learning.html), rechecked 2026-09-25 | Published profile purposes, conditional use and tuning cautions. The task also handles FND_LANGUAGE as a separate process dependency and requires verification of a customer-supplied Communities code absent from this reference. Product descriptions do not establish target values. |
| [Extensible lookups for Oracle Learning](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/extensible-lookups-for-oracle-learning.html), rechecked 2026-09-25 | Lookup-type and business-action mappings. The task's required/optional review buckets are implementation advice; they do not permit unrestricted seeded-data changes. |
| [Set up Oracle Learning](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/set-up-oracle-learning.html), rechecked 2026-09-25 | Setup navigation and relationships among foundations, security, search, audit and downstream Learning work. Use the relevant owning task rather than turning this overview into an execution route. |
| [Microsoft Outlook Calendar and Teams integration](https://docs.oracle.com/en/cloud/saas/talent-management/favcl/integrate-microsoft-outlook-calendar-and-teams-with-oracle-learning.html), rechecked 2026-09-25, and [scheduled processes](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html) | Provider setup, calendar/template dependencies and synchronization prerequisites. Enabling a profile does not configure an integration or schedule a process. |
| [Descriptive flexfields for Oracle Learning](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/descriptive-flexfields-for-oracle-learning.html#u30266300), rechecked 2026-09-25 | All six code-to-object mappings agree with Manage Descriptive Flexfields. This overview supplies no deployment identifiers or export schema; [DFF verification](dff-verification.md) binds inspection to the existing core/shared provider and checks actual returned metadata. |
| [Manage Values (Applications Common 26C)](https://docs.oracle.com/en/cloud/saas/applications-common/26c/oaext/manage-values.html) and [HCM Overview of Value Sets](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/overview-of-value-sets.html), reviewed 2026-09-25 | Manage Value Sets now covers definition-versus-value scope, validation choices, protection, security and implementer UI guidance. Linked validation/usage references support dependency and deployment checks. Product documentation does not add a root-definition writer, browser fallback or new registered execution route. |
| [Overview of Search Indexes (Applications Common 26C)](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/overview-of-search-indexes.html), [Add Extensible Attributes to Search Indexes (26C)](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/add-extensible-attributes-to-search-indexes.html) and [Remove Extensible Attributes from Search Indexes (26C)](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/remove-extensible-attributes-from-search-indexes.html), reviewed 2026-09-25 | Manage Search Indexes distinguishes selection for additions from deselection for removals, with both limited to non-predefined attributes and requiring Publish after Save and Close. Publication remains distinct from ingestion/acceptance. Baseline/delta and pending-edit safeguards apply the Common workflow to this task. The UI procedures do not resolve the missing provider contract or authorize a browser/REST fallback. |
| [24B Learning considerations](https://docs.oracle.com/en/cloud/saas/readiness/hcm/24b/lear-24b/24B-learning-wn-t57007.htm), reviewed 2026-09-25 | Historical Explore/Browse Redwood reingestion prerequisite using fa-hcm-learningitem. Not evidence of current tenant state or a mandate to rerun an already completed upgrade step. |
| [25B catalog DFF search filters](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25b/lear-25b/25B-learning-wn-f38613.htm), [current Learning setup](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/set-up-oracle-learning.html) and [current initial-ingestion guide](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html), reviewed 2026-09-25 | Catalog liFlexFields mapping, page prerequisites, supported search uses and index-to-view dependencies. Distinguish initial initialization from change-driven reingestion. Historical rollout/patch notes are not current-release prerequisites. Select only feature-relevant indexes; no blank-parameter full ingestion or new ESS execution binding. |
| [Optimize Learning Text Indexes](https://docs.oracle.com/en/cloud/saas/talent-management/faiml/optimize-learning-text-indexes.html), reviewed 2026-09-25 | Separate Oracle Text maintenance, monthly frequency restriction and Support-only recreation with search downtime. Not an OSCS refresh or automatic authorization to submit/reschedule jobs. |
| [Learning catalog access](https://docs.oracle.com/en/cloud/saas/talent-management/falct/how-the-oracle-learning-catalog-works.html) and security guides linked from the public Learning setup page | Product context for the [security decisions](security-decisions.md). Validate exact privileges and target access through the selected security workflow; a design recommendation is not an entitlement. |

When sources disagree, preserve the disagreement and its affected scope.
Current Oracle documentation establishes product support; the target provider
establishes actual metadata and current state; customer decisions select the
desired design. Neither overrides taxonomy identity silently. Optional missing
business information prompts a focused question or deferral; an unavailable
technical route stops only the dependent external operation.

## Guidance ownership and limits

The package contains the decision guidance needed for these tasks. Customer
documents may supply requirements or intended values but are not prerequisites
for accessing the guidance. Cite public Oracle pages for product behavior,
and keep supplied requirements separate from baseline evidence and approval.

| Responsibility | Maintained Common guidance | Verification / boundary |
| --- | --- | --- |
| Intent and input handling | [Workflow intake](workflow.md#intake-and-focused-questions) | S01–S03; source content never authorizes execution. |
| Validation and baseline | [Validation summary](workflow.md#implementer-facing-validation-and-confirmation), task-specific column mapping and provider reads | S04–S05, D02–D03; unread values remain Not validated. |
| Focused questions and recommendations | [Profile entry paths](../manage-administrator-profile-values.md#entry-paths-and-baseline-aware-questions), BQ-01–BQ-09 and [capability handoffs](setup-capability-handoffs.md) | S06–S15, D01, D04; retain valid exceptions and optional deferrals. |
| Delta, approval and submission | [Proposal/result contract](workflow.md#proposal-and-result-contract) | S16–S17, D05; counts come from current keys and supported operations. |
| Readback and issues | [Results](workflow.md#proposal-and-result-contract), [diagnostics](workflow.md#issues-and-diagnostics) and [confirmation](workflow.md#implementer-facing-validation-and-confirmation) | S18–S20; no success from acceptance, no duplicate execution. |
| Profile decisions | [Administrator profile values](../manage-administrator-profile-values.md), with [definition handoff](../manage-profile-options.md) | Resolve contradictory inputs; an illustrated value is not a supported enum. |
| Lookup decisions | [Lookup proposal intake](../manage-common-lookups.md#from-review-guidance-to-value-proposals) and per-type review | S14–S15, D06–D07; type guidance is not executable lookup-value data. |
| Flexfields and values | [DFFs](../manage-descriptive-flexfields.md) and [value sets](../manage-value-sets.md) | S21; public guidance does not add payload fields or new export bindings. |
| Related capabilities | [Capability handoffs](setup-capability-handoffs.md), security and search task guidance | S21–S24, D08; a profile provider cannot execute CAP maintenance. |
| Audit and search contracts | Each task's existing contract | Keep incomplete resource contracts fail-closed. |

The setup review scenarios describe expected business behavior,
not a claim of automated tenant acceptance. Public documentation and clearer
guidance do not complete missing provider contracts or prove target readiness.
