# Document Types Design Enforcement

## Purpose

Defines the mandatory Document Type and Delivery Preferences design gates
evaluated before preview or routing. It does not perform lookups, apply
defaults, or create missing setup.

## Contents

- [Enforcement Order](#enforcement-order)
- [Design Rules](#design-rules)
- [Best-practice Recommendations](#best-practice-recommendations)
- [Recommendation Presentation Contract](#recommendation-presentation-contract)
- [Recommendation Decision Contract](#recommendation-decision-contract)
- [Design Lookup Requirements](#design-lookup-requirements)
- [Enforcement Outcomes](#enforcement-outcomes)
- [Task Nodes](#task-nodes)

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm target scope | Resolve the selected Document Type and restrict work to its approved data |
| 2 | Confirm parent and references | Resolve the exact parent and each supplied reference before child work |
| 3 | Enforce country behavior | Keep LegislationCode blank for an explicit All Countries create |
| 4 | Confirm mutation control | Select Data Loader or the qualified PAYROLL anchor create route from fresh hierarchy state, then require an approved immutable preview for that route |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| DELETE_ACTION | Delete | Blocking | find_document_types | The handoff omits `--operation delete`, a selected deletion row uses MERGE or a non-DELETE action, the preview does not identify delete and the exact target, or the source adds unrequested hierarchy/child rows | Regenerate through Core Data Loader with the explicit delete operation, exact fresh keys, and DELETE workbook/DAT actions; stop before approval or upload | Source rebuild |
| SCOPE | Create, edit, or delete | Blocking |  | The request contains data outside the selected Document Type or Delivery Preferences scope | Rebuild the XLSX source with only the approved scope | Source rebuild |
| REFERENCE | A reference is supplied | Blocking | find_document_types | The required target or parent reference is missing, inactive, ambiguous, or incompatible | Resolve one exact current reference before preview | Lookup fix |
| ALL_COUNTRIES | A create is scoped to All Countries | Blocking |  | LegislationCode contains the All Countries display value or another inferred country code | Leave LegislationCode blank or null and rebuild the preview | Source rebuild |
| PARENT | Delivery Preferences are requested | Blocking | find_document_types | The parent is missing, ambiguous, or lacks one resolved DocumentTypeId | Refine the selector and re-read one exact parent | Lookup fix |
| PARENT_HIERARCHY | A Delivery Preferences mutation is requested | Blocking | find_document_types | Data Loader omits the freshly read nonblank parent HierarchyCode on its root DocumentType row, or uses stale, inferred, or hard-coded evidence | Re-read the exact parent and rebuild the Data Loader artifact | Source rebuild |
| CREATE_HIERARCHY_OMISSION | A Document Type create has no explicitly requested Delivery Preferences | Blocking | find_document_types | Intake requires or defaults `HierarchyCode`, the payload invents `GENERAL` or `PAYROLL`, the REST contract marks the field mandatory, or the exact name already exists | Use the declared REST parent-create adapter with the attribute omitted, or stop | Route correction |
| COUNTRY_REPRESENTATION | A Delivery Preferences mutation supplies a country | Blocking | find_country | `Country` contains a territory code, `LegislationCode` contains a display name, or the country does not resolve uniquely and currently | Resolve the country and rebuild using CountryName for `Country` or TerritoryCode for `LegislationCode` | Source rebuild |
| PSU_IDENTITY | A PAYROLL Delivery Preferences mutation supplies a PSU | Blocking | find_payroll_statutory_unit | Data Loader violates name-only anchor or ID-only lower-row mapping, or trims significant canonical whitespace | Resolve the PSU and rebuild the Data Loader identity mapping | Source rebuild |
| HIERARCHY_PAIR | A Department or Location preference is requested | Blocking | reconcile_delivery_preference_hierarchy | The reconciled final state omits the applicable anchor; a Data Loader anchor contains its numeric organization ID; or a Data Loader lower row lacks the resolved organization ID | Build the applicable Data Loader hierarchy, then omit only current exact rows from a reconciliation package | Source rebuild |
| LOWER_ROW_IDENTITY | A Department or Location preference is read, edited, deleted, retried, or reconciled | Blocking | reconcile_delivery_preference_hierarchy | A lower row is classified from a nullable convenience field alone, or its returned level code, organization identity, and LevelId do not match the independently resolved lower-level identity | Reconcile by the current returned LevelCode plus organization ID and LevelId; for Location, do not infer absence solely from null LocationId | Lookup fix |
| MODE_ONLY_EDIT | An existing Delivery Preference changes only Online or Paper | Blocking | reconcile_delivery_preference_hierarchy | The source lacks the one fresh DocumentDeliveryPreferenceId, changes or omits an unrequested mode, includes a different child, or resubmits an unchanged hierarchy anchor | Re-read the exact child and rebuild a one-child edit that preserves unrequested modes | Source rebuild |
| ANCHOR_CREATE_KEY | A missing organization anchor is routed to Data Loader | Blocking | reconcile_delivery_preference_hierarchy | The new child lacks a generated unique SourceSystemOwner/SourceSystemId, reuses a current key, changes the parent key, asks the user for technical key values, or relies only on the child user key after a proven non-settable organization-ID failure | Generate and collision-check the child key internally, or stop with a catalog mismatch | Source rebuild |
| CHILD | Delivery Preferences are requested | Blocking | find_document_types | The wrong child resource or an unresolved preference group is proposed | Use hrDocumentTypes/{id}/child/documentDeliveryPreference and one explicit group | Input fix |
| ATTACHMENT_CREATE_KEY | A new attachment is requested for an existing Document Type | Blocking | find_document_types | The source proposes an HDL child MERGE with generated `AttachedDocumentId`, or the REST child describe contract lacks POST create, attachment-typed `FileContents`, or generated ID behavior | Reject HDL for this add; use only the declared approval-gated REST child-create adapter when its live contract passes | Route correction |
| MUTATION_ROUTE | Create, edit, or delete | Blocking |  | A browser workflow, FSM import, CSV import, undeclared REST call, or another undeclared route is proposed | Use Core Data Loader except for the declared hierarchy-free parent-create and existing-parent attachment adapters | No |
| APPROVAL | Create, edit, or delete | Blocking |  | The immutable preview for the selected declared route is absent, stale, or unapproved | Revalidate the Data Loader ZIP or REST attachment preview and approve the exact environment, business effect, artifact, and fingerprint | Re-preview |
| READ_OUTPUT | A user-facing read is returned | Blocking |  | WHO or transport metadata is included in the functional result | Return only functional configuration values | Input fix |

| DOCUMENT_GOVERNANCE | Create or edit | Warning |  | Name, retention, approvals, security, or delivery method is not aligned with business and confidentiality needs | Use concise business names and configure retention, access, approvals, and delivery deliberately | Input fix |

## Best-practice Recommendations

Evaluate recommendations only after all applicable blocking rules pass. Every
row is advisory and nonblocking. Process applicable rows in table order and
render one business-facing evidence card per Recommendation ID. The Decision
Mode determines the user-facing choices and internal outcome. Never silently
apply a recommendation. Keep Source ID as internal authoring traceability; do
not expose internal Jira or Confluence references in the customer response.
A recommendation decision never authorizes a live mutation.

| Recommendation ID | Source ID | Applies When | Recommendation | Decision Mode | User Decision | Resume Behavior |
|---|---|---|---|---|---|---|
| DOCUMENT_TYPE_NAMING | OFGLOBALHR-3018 | Create, or edit changes the Document Type name | Use recognizable business terminology, a singular concise name of about two to four words, and consistent Title Case. Avoid temporary, project-specific, year-specific, or country-specific names unless legally required. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown and reruns identity checks. |
| DOCUMENT_TYPE_DUPLICATE_NAME | OFGLOBALHR-3018 | Create and find_document_types reports exact name matches without a blocking identity collision | Consider reusing the existing Document Type or choosing a distinct name. The duplicate-name recommendation is nonblocking. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Recheck when the final name or legislation scope changes. |
| DOCUMENT_TYPE_FORMAT_SCOPE | OFGLOBALHR-3018 | Create proposes separate Document Types solely for PDF, JPG, PNG, or another attachment format | Use one business-purpose Document Type and manage attachment formats independently. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the business purpose or requested attachment handling changes. |
| DOCUMENT_TYPE_DESCRIPTION | OFGLOBALHR-3018 | Create or edit leaves the description absent or unclear | Add a meaningful description explaining the Document Type's purpose. | Value replacement | Apply, Keep as configured, or Skip | Apply uses the exact proposed description shown. |
| DOCUMENT_TYPE_ATTACHMENTS_APPROVAL | OFGLOBALHR-3018 | Create or edit changes Minimum Attachments Required or approval settings | Set the minimum attachment count deliberately and enable approvals only when required by business or regulation. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when attachment or approval requirements change. |
| DOCUMENT_TYPE_SECURITY_RETENTION | OFGLOBALHR-3018 | Create or edit changes security, expiration, archive, or purge settings | Align view, update, and delete roles and retention durations with confidentiality, legal, and business requirements. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when access, confidentiality, or retention policy changes. |
| DOCUMENT_TYPE_PERIODIC_REVIEW | OFGLOBALHR-3018 | Reviewing the existing Document Type inventory or its governance lifecycle | Periodically review Document Types and consider retiring obsolete or unused configurations only after confirming current document-record usage and retention requirements. | Review confirmation | Confirm reviewed, Revise request, or Skip | Refresh usage and retention evidence when the reviewed inventory, policy, or review date changes. |
| DELIVERY_PREFERENCE_CONSISTENCY | OFGLOBALHR-3054 | A Delivery Preferences create or edit is requested | Use consistent preferences for similar Document Types and across Business Units unless local regulation requires an exception. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when hierarchy scope, Business Unit, or channel changes. |
| DELIVERY_PREFERENCE_ACCESS | OFGLOBALHR-3054 | Employee access or a delivery channel is created or changed | Enable employee access only when expected, restrict confidential documents to authorized users, avoid email for sensitive documents unless policy requires it, and align the channel with confidentiality. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when confidentiality, audience, or delivery method changes. |
| DELIVERY_PREFERENCE_VERIFY | OFGLOBALHR-3054 | A Delivery Preferences mutation is prepared | Verify that intended users can access the document through the selected channel. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate after any audience, security, hierarchy, or channel change. |


## Recommendation Presentation Contract

For every applicable recommendation, display a business-facing evidence card.
Show only resolved business values; never expose internal identifiers, raw
payloads, paths, endpoints, action metadata, Source ID, or internal evidence
fingerprints.

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Show the selected task object, operation, effective date when relevant, and the business values affected by the recommendation. |
| Submitted or current state | Show the relevant requested values and, for an existing record, freshly resolved current values. |
| Why this is shown | Explain the exact Applies When condition and evidence that made the recommendation applicable. Do not invent a violation or undocumented naming convention. |
| Resolved context | Show verified duplicate, dependency, association, scope, lifecycle, or product context using business-facing names and meanings only. Unavailable evidence is unverified, never evidence that no issue exists. |
| Recommended effect | Show the exact proposed business-value change for Value replacement, the existing record for Existing-record reuse, the impact and revision option for Impact warning, or the review subject for Review confirmation. |
| Safety statement | Show No change has been made. before the choices. |
| Decision choices | Show only the choices declared by the row's Decision Mode. |
| Mutation boundary | State that the recommendation decision does not approve a live mutation; the normal immutable preview and approval remain required. |

## Recommendation Decision Contract

Evaluate all applicable rows in table order and require one decision for each
Recommendation ID. Map user-facing choices to the internal outcomes below.
A decision set is complete only when every applicable ID has one valid decision.

| Decision Mode | User-facing Choice | Internal Outcome |
|---|---|---|
| Value replacement | Apply | change_selected |
| Value replacement | Keep as configured | preserve_selected |
| Existing-record reuse | Reuse existing | change_selected |
| Existing-record reuse | Continue with requested configuration | preserve_selected |
| Impact warning | Revise request | change_selected |
| Impact warning | Continue as configured | preserve_selected |
| Review confirmation | Confirm reviewed | preserve_selected |
| Review confirmation | Revise request | change_selected |
| Any mode | Skip | skip |
| Any mode | Missing decision | decision_missing |
| Any mode | Unsupported or contradictory decision | invalid |

Persist the following record for every applicable recommendation. Do not persist
credentials, payloads, internal identifiers, or protected runtime material.

| Persisted Field | Requirement |
|---|---|
| recommendation_id | Exact Recommendation ID from the applicable row. |
| source_id | Internal source traceability from the row; never display it to the customer. |
| request_fingerprint | Fingerprint of task identity, operation, target business identity, effective context, and submitted values. |
| evidence_fingerprint | Fingerprint of the resolved business evidence used to make the recommendation applicable. |
| displayed_recommendation | Recommendation and exact proposed business-value change, existing-record choice, impact, or review subject shown to the user. |
| decision_mode | Exact Decision Mode from the row. |
| selected_decision | Exact user-facing choice and its mapped internal outcome. |
| optional_rationale | User-provided rationale when supplied; never require one to continue. |
| decision_timestamp | Timestamp of the recorded decision. |

A changed request or changed evidence fingerprint invalidates the prior decision.
When any decision maps to change_selected, return
BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun
the same task from its start node. This full restart is the revalidation path:
all normal validation, dependency, lookup, defaulting, and design nodes must run
again before preview. Preserve_selected and skip continue without changing the
request. Decision_missing pauses safely at BEST_PRACTICE_DECISION_REQUIRED and
resumes at the decision node.


## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_document_types | Target, reference, parent, child, or create-uniqueness evaluation | Exact Document Type identity, DocumentTypeId, current HierarchyCode, current values, and delivery preference values when requested | ora_reference_lookups.md |
| find_country | A Delivery Preferences country is supplied | Exact current CountryName and TerritoryCode | ora_reference_lookups.md |
| find_payroll_statutory_unit | A PAYROLL Delivery Preferences PSU is supplied | Exact current OrganizationId, canonical name, legislation, and effective dates | ora_reference_lookups.md |
| find_legal_employer | A GENERAL Delivery Preferences Legal Employer is supplied | Exact current OrganizationId, canonical name, legislation, and effective dates | ora_reference_lookups.md |
| reconcile_delivery_preference_hierarchy | A PAYROLL or GENERAL Department or Location preference is supplied or retried | Current rows, expected anchor and lower-level row keys, and requested modes | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every applicable blocking rule is satisfied | Evaluate applicable best-practice recommendations, then continue to the declared routing node |
| not_required | No design rule applies to the requested operation | Evaluate applicable best-practice recommendations, then continue without changing the request |
| blocked | An applicable blocker remains or required evidence is unavailable | Stop and require the declared correction |
| decision_required | One or more best-practice recommendations apply | Render the evidence cards and collect one decision for each applicable Recommendation ID. |
| recommendation_preserved | Every applicable decision maps to preserve_selected or skip | Continue to the task's normal routing node without changing the request. |
| recommendation_change_selected | At least one applicable decision maps to change_selected | Return BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun the task from its start node. |
| decision_missing | One or more applicable Recommendation IDs has no decision | Return BEST_PRACTICE_DECISION_REQUIRED and preserve safe resume context. |
| invalid_decision | A decision is unsupported, contradictory, or not bound to the displayed recommendation and evidence | Route to the task error handler without authorizing a mutation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCT.ENFORCE | decision | 5 | design_enforcement | passed->DOCT.BEST_PRACTICE;not_required->DOCT.BEST_PRACTICE;blocked->DOCT.ERROR | DOCT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| DOCT.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->DOCT.BEST_PRACTICE_DECISION;not_applicable->DOCT.ROUTE | DOCT.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| DOCT.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->DOCT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->DOCT.ROUTE;skip->DOCT.ROUTE;decision_missing->DOCT.BEST_PRACTICE_DECISION_REQUIRED;invalid->DOCT.ERROR | DOCT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
