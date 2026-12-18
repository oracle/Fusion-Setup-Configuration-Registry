# Absence Certification Design Enforcement

## Execution scope

This resource describes Absence business-object data. Apply the
[execution routing boundaries](../../../absence/references/execution-routing.md) before selecting an executor.
Data Loader instructions here do not route profile-option, lookup/value-set
definition, or flexfield-definition/deployment changes through an Absence
business object; enter the selected Apps Common provider for those operations.
Setting values in already-deployed business-record DFF/DDF segments remains
part of the owning Absence object workflow.

Apply the [Redwood conversation contract](../references/redwood-workflow.md)
and [lifecycle preflight](../../references/absence-additional-lifecycle.md)
inside the existing ANC_CERT.ENFORCE_DESIGN node. Missing operation contracts or known-protection evidence required
by the selected maintenance/destructive operation fail closed at runtime with
operation_capability_status=unverified; generic mappings, registry readiness,
template fields, a validation waiver, and user confirmation cannot establish
support. These gates apply before source preparation as well as preview.

Functional scope is the current target Redwood form, followed by the certification acceptance requirements.
Block backend-only fields even when describe/template metadata contains them.
Both Correct and Update keep identity, Management, stored dates and disabled
Absence Record Update Rule unchanged. Their inspected forms hide creation,
due-date, expiration and entitlement payment configuration; validate any
configuration-specific Confirmation Absence Record Update control against
fresh UI evidence. Apply the portable `uiContext` checks during preparation
and final source verification, without treating a local claim as live evidence.
Upsert/replacement is not supported. Delete Record is exposed in the fresh
multi-row review for a selected non-first physical row. Validate the exact selected stored range from complete contiguous History and
full configuration with User-defined protection and the physical-row adapter
contract. No runtime UI read, browser route or enabled-action flag is required.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Select certification type | Select only Documentation or Entitlement, the two choices exposed by Redwood Add. |
| 2 | Normalize effective dating | Apply the current-date default only to an eligible create, derive effectiveOf, and validate it against the current Data Loader template. |
| 3 | Validate target contracts | Resolve supplied coded values and applicable conditional default candidates through their documented read-only target LOVs. Resolve Certification Type before selecting its Trigger lookup type. A Trigger suggestion is not a default and remains uncommitted until requester confirmation. Refresh DFF metadata only when DFF values are supplied. |
| 4 | Apply conditional defaults | Commit only the corresponding captured defaults that resolved successfully, preserve validated user overrides, and omit inapplicable fields, including hidden managed-by-entitlement-formula groups. |
| 5 | Enforce lifecycle capability and impact | Require environment identity, authorized access, validated fields/date semantics, dependencies and current registered create contract for Create; no existing new-record identity or destructive impact resolver is required. For maintenance of an existing object additionally require exact selected rows, allowed-field evidence, verified operation semantics and only its applicable protection/reference impact before source preparation. |
| 6 | Hand off source readiness | Return source_ready_for_preview after applicable source checks. Route the validated artifact exclusively to core.data-loader in REST mode for business object absenceCertifications to build its immutable preview and obtain its single final approval; reconcile the exact saved record after a successful load. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A mutation is requested | Blocker | | Any executor other than core.data-loader REST mode for absenceCertifications is selected | Use core.data-loader only; do not use direct REST client POST, PATCH, or DELETE calls | Yes |
| Any source preparation is requested | Blocker | | Environment identity, authorized access, current registered contract, selected-operation capability, supported fields/date semantics, or evidence required by that operation is missing; ordinary Create is incorrectly required to supply an existing new-record identity or destructive impact resolver; a generic mapping, ready registry, or waiver is offered as substitute evidence | Evaluate only the selected operation requirements. The declared current create contract, live LOVs, dependency checks and collision check establish Create readiness for core preview; do not impose maintenance/destructive gaps. For an actually missing operation contract, set operation_capability_status=unverified and stop | No |
| Create is requested | Blocker | find_absence_certification_by_exact_name | Applicable input/dependency checks failed, or the declared create_preflight finder did not return collision_clear bound to the final proposed Name, resolved Legislation, normalized Create Start Date and environment | Complete scoped existence checking through the existing finder before preview. Any match blocks Create without upsert/overwrite; zero matches proves only the queried scope, not global historical uniqueness. No existing new-row identity or destructive impact is required | Yes |
| Update is requested | Blocker | read_absence_certification_configuration | The requested changes alter a read-only or hidden field, including Name, Classification, Legislation, Trigger, stored dates, Management, Absence Record Update Rule, creation or date/payment configuration, or current mutable-field evidence and before/after review are missing | Reject these Update changes; keep the search target and operation date separate, review only supported mutable changes, and never substitute Correction or replacement automatically | No |
| Correction is requested | Blocker | read_absence_certification_configuration | Explicit correction intent, exact existing slice/child and original dates, permitted fields, application impact, or verified correction mapping is missing | Set operation_capability_status=unverified and obtain the missing exact-row and correction contract; do not create a new slice or translate the operation | No |
| Delete Record is requested | Blocker | read_absence_certification_configuration | Selected ID/stored range, complete contiguous History with earlier row, User-defined protection or physical-row adapter evidence is missing | Stop until evidence is complete. Prepare one identity-only parent DELETE_CHANGES at the selected stored start; preserve and extend the previous row to the deleted row end. Disclose unresolved references and let Fusion enforce remaining restrictions. No child mutations, first-row deletion, replacement date or whole-object scope | Yes |
| Whole deletion or End Date is requested | Blocker | read_absence_certification_configuration | Exact parent identity, full current before state, known management/protection evidence, selected-action UI/adapter support, or the exact requested scope/chosen End Date is missing | Review known protections and children without inventing child mutations. Delete covers all date-effective records; End Date discloses the UI chronology warning. Disclose unresolved references in core preview and let Fusion enforce remaining business restrictions; no invented complete downstream-impact resolver is required | Yes |
| A Pre-defined certification is selected for maintenance | Blocker | read_absence_certification_configuration | The current UI exposes no enabled action: the inspected record has disabled Update and no Correct, End Date or Delete | Preserve the record's protection. Use returned Management and current role/target action evidence, rather than backend field or method availability | No |
| Name is proposed for create | Advisory | | None; business naming advice does not add a Redwood validation restriction | Recommend a meaningful business Name; preserve a supplied UI-valid name, including DEV, TEST, UAT, or PROD markers | Yes |
| Description is omitted | Advisory | | None | Recommend a concise business-purpose Description without making the optional field mandatory | Yes |
| A certificate search is requested | Blocker | find_absence_certification_by_exact_name | The Name is blank, the exact-name result is absent or ambiguous, the record is not effective on the lookup as-of date, or supplied Legislation does not match | Request Certificate Name, Legislation, or As-of Date using business-facing labels and resolve exactly one effective record | Yes |
| Search results are presented | Blocker | find_absence_certification_by_exact_name | The response exposes AbsenceCertificationId, raw REST or Data Loader attribute names, stored lookup codes, a resolver name, or a REST endpoint, or represents the identity summary as a full view | Show Certificate Name, Certification Type, Legislation, Status, Effective Start Date, and Effective End Date as an identity search summary only | Yes |
| Full view or maintenance review is requested | Blocker | read_absence_certification_configuration | Description, Management, Trigger, requested rules, requested current-metadata child sections, or resolved business meanings are unavailable, or the six-column identity summary is used as full configuration evidence | Retrieve the declared full configuration and requested child sections; report unavailable, blank, and not applicable separately and block an incomplete maintenance preview | Yes |
| A non-create mutation is requested | Blocker | find_absence_certification_by_exact_name | The source has no exact resolved certificate identity or the identity is ambiguous or ineffective on the lookup as-of date | Resolve exactly one current certificate before Data Loader preparation; keep the lookup date independent of the explicit mutation date | Yes |
| A create omits EffectiveStartDate and RangeStartDate | Blocker | refresh_absence_certifications_dataloader_template | The current-system-date default was not recorded and converted to effectiveOf | Normalize the current system date as YYYY-MM-DD and derive RangeStartDate=<date> | Yes |
| Both EffectiveStartDate and RangeStartDate are supplied | Blocker | | The values differ | Require one matching normalized business date before deriving effectiveOf | Yes |
| Dated maintenance is requested | Blocker | refresh_absence_certifications_dataloader_template | The Update date is missing/defaulted, Correct does not use the selected stored date, End Date has no confirmed chosen date, or the current selected-operation mapping is unverified | Require Update's operation date; derive Correct from the selected stored row; preserve or disclose End Date's UI candidate in the final preview. Whole-object ZAP is date-free; Delete Record uses its selected stored start after configuration/History/adapter checks | Yes |
| Any final DAT METADATA is prepared | Advisory | refresh_absence_certifications_dataloader_template | None; EffectiveStartDate and effectiveOf attribute names may coexist in METADATA | Preserve the registered template attributes and evaluate populated data-record values separately | Yes |
| A populated effective-dated DAT record is prepared | Blocker | refresh_absence_certifications_dataloader_template | It lacks derived effectiveOf, contains caller-authored effectiveOf, or populates physical EffectiveStartDate without explicit current task-, operation-, and section-specific dual-population evidence | Derive effectiveOf from the normalized business date and leave physical EffectiveStartDate blank by default | Yes |
| Both start-date representations are populated | Blocker | refresh_absence_certifications_dataloader_template | Update has any nonblank physical EffectiveStartDate, the normalized dates differ, or another applicable operation has equal dates without explicit current task-, operation-, and section-specific dual-population evidence | Update always rejects the physical value. A mismatch always stops. For another applicable operation with equal dates, leave the physical value blank unless qualifying evidence explicitly permits both | Yes |
| A create source omits EffectiveEndDate | Advisory | | None | Leave it omitted; do not ask for or synthesize an end date | Yes |
| Classification is supplied or defaulted | Blocker | resolve_absence_certification_classification | The value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Supply one precise supported classification; do not commit an unresolved default | Yes |
| A create needs Trigger | Blocker | resolve_absence_certification_trigger | Certification Type is unresolved, Trigger is omitted without a confirmed suggestion or selection, or the supplied or confirmed Trigger does not resolve to exactly one option from the classification-specific list | Resolve Certification Type first; validate an explicit Trigger, suggest one business-facing option only when intent is clear, or present all available options when it is not; require requester confirmation before populating the value | Yes |
| A Trigger suggestion is available | Blocker | resolve_absence_certification_trigger | The requester has not explicitly confirmed the suggested business-facing option | Ask the requester to confirm the suggestion; do not treat inference as a default or silently populate the loader value | Yes |
| Status is supplied or defaulted | Blocker | resolve_absence_certification_status | The value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Supply one precise supported status; do not commit an unresolved default | Yes |
| Absence record update rule is supplied or defaulted | Blocker | resolve_absence_record_update_rule | The value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Supply one precise supported absence record update rule; do not commit an unresolved default | Yes |
| An update rule is supplied or defaulted | Blocker | resolve_absence_certification_update_rule | Any applicable value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Correct each identified update-rule value; do not commit an unresolved default | Yes |
| A calculation rule is supplied or defaulted | Blocker | resolve_absence_certification_calculation_rule | Any applicable value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Correct each identified calculation-rule value; do not commit an unresolved default | Yes |
| A calculation mode is supplied or defaulted | Blocker | resolve_absence_certification_calculation_mode | Any applicable value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Correct each identified calculation-mode value; do not commit an unresolved default | Yes |
| A due-date or expiration rule is supplied or defaulted | Blocker | resolve_absence_certification_due_date_rule | Any applicable value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Correct each identified due-date or expiration value; do not commit an unresolved default | Yes |
| A confirmation or void-reason rule is supplied or defaulted | Blocker | resolve_absence_certification_reason_rule | Any applicable value did not resolve to exactly one target-environment LookupCode, or supplied code and meaning identify different rows | Correct each identified reason-rule value; do not commit an unresolved default | Yes |
| Trigger is Managed by entitlement formula | Blocker | | The source retains Passage of Due Date, Expiration, or Creation entitlement reevaluation fields, including generic null/default candidates for hidden groups | Omit all hidden groups and apply defaults only to visible applicable fields; explain conflicting supplied choices and obtain a revised choice before preparing the source | Yes |
| Entitlement event rules are requested | Blocker | | The draft copies an Entitlement Update Rule or Revised Payment Percentage into an event whose reevaluation is Not applicable or hidden, reuses another event group's choices, or bypasses the conditional input validation | Keep each choice within its visible event group, collect the applicable reevaluation/update/Override inputs through ora_input_validation.md, and omit inapplicable dependents after clarifying conflicts | Yes |
| DFF values are supplied | Blocker | refresh_absence_certifications_describe | The current DFF child, context metadata, binding, or active-segment contract is unavailable | Refresh current metadata; do not infer a child request or reuse captured metadata | Yes |
| A DFF context or segment is selected | Blocker | resolve_absence_certification_dff_context | The context is ambiguous, incompatible with the resolved legislation, or does not expose the requested active segment | Select one supported current context and segment; do not hard-code US from the capture | Yes |
| New or changed DFF values are omitted from a mutation | Blocker | | A DFF mutation section or __FLEX_Context is nevertheless invented | Omit the mutation section and context; legislation alone does not require new flexfield data. Keep requested existing-child reads in full View or before-state review | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_absence_certification_by_exact_name | Create preflight, read-only exact search, or non-create target selection | Create: scoped collision_clear evidence for final Name/Legislation/Create Start Date; normal lookup: one exact effective identity, lookup context and display values. Technical identities remain internal | ora_reference_lookups.md |
| read_absence_certification_configuration | Full view, maintenance before/after review, and exact-record reconciliation | Complete requested parent details including Description, Management, Trigger and rules, plus requested children through current registered metadata and returned links; availability evidence remains explicit | ora_reference_lookups.md |
| resolve_absence_certification_classification | Classification is supplied or a type-specific default candidate is selected | ClassificationCode | ora_reference_lookups.md |
| resolve_absence_certification_trigger | Every create after Certification Type resolves | One exact confirmed TriggerCode plus its business-facing Meaning, selected from ANC_ABS_CERT_TRIGGER for Documentation or ORA_ANC_CERT_TRIGGER for Entitlement | ora_reference_lookups.md |
| resolve_absence_certification_status | Status is supplied or ACTIVE is the applicable default candidate | StatusCode | ora_reference_lookups.md |
| resolve_absence_record_update_rule | Absence record update rule is supplied or OTHER is the applicable default candidate | AbsenceRecordUpdateRuleCode | ora_reference_lookups.md |
| resolve_absence_certification_update_rule | An update-rule value is supplied or NONE is the applicable default candidate | Applicable update-rule codes | ora_reference_lookups.md |
| resolve_absence_certification_calculation_rule | A calculation-rule value is supplied or NONE is the applicable default candidate | Applicable calculation-rule codes | ora_reference_lookups.md |
| resolve_absence_certification_calculation_mode | A calculation-mode value is supplied or NONE is the applicable default candidate | Applicable calculation-mode codes | ora_reference_lookups.md |
| resolve_absence_certification_due_date_rule | A due-date or expiration rule is supplied or ORA_ANC_NO_DUE_DATE is the applicable default candidate | DueDateRuleCode and ExpirationRuleCode | ora_reference_lookups.md |
| resolve_absence_certification_reason_rule | A confirmation or void-reason rule is supplied or ORA_ANC_NOT_APPLICABLE is the applicable default candidate | ConfirmReasonRuleCode and VoidReasonRuleCode | ora_reference_lookups.md |
| refresh_absence_certifications_describe | Full view, maintenance review, DFF values are supplied, or current metadata changed | Current parent and requested child read contracts, plus applicable DFF context, active segment, and binding contracts | ora_reference_lookups.md |
| resolve_absence_certification_dff_context | DFF values are supplied | __FLEX_Context and current allowed segments | ora_reference_lookups.md |
| refresh_absence_certifications_dataloader_template | Every date-effective Data Loader preparation | Parent and included child effectiveOf and RestAction contract | ora_reference_lookups.md |

## Additional LOV Design Requirements

All six resolvers below participate in ANC_CERT.VALIDATE_LOOKUPS before defaulting and ANC_CERT.ENFORCE_DESIGN before preview. Missing matches, ambiguous results, identifier conflicts, duplicate reasons, and incomplete multi-select resolution are blockers. Do not replace a failed supplied selection with null or silently retain unvalidated names in loader fields.

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_absence_certification_reference_date | Any operation supplies nonempty DueDateReferenceDateCode, ExpirationReferenceDateRuleCode | Validated DueDateReferenceDateCode, ExpirationReferenceDateRuleCode; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |
| resolve_absence_certification_due_date_uom | Any operation supplies nonempty DueDateUOMCode | Validated DueDateUOMCode; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |
| resolve_absence_certification_expiration_uom | Any operation supplies nonempty ExpirationUOMCode | Validated ExpirationUOMCode; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |
| resolve_absence_certification_confirmation_reasons | Any operation supplies nonempty ConfirmReasonValues | Validated ConfirmReasonValues; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |
| resolve_absence_certification_void_reasons | Any operation supplies nonempty VoidReasonValues | Validated VoidReasonValues; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |
| resolve_absence_certification_eligibility_profile | Any operation supplies nonempty EligibilityProfileId | Validated EligibilityProfileId; reject unresolved, ambiguous, or conflicting selections before preview | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ANC_CERT.ENFORCE_DESIGN | step | 60 | design_enforcement | compliant->ANC_CERT.EXECUTION_GATE;blocked->ANC_CERT.STOP_EXECUTION | ANC_CERT.APPLY_DEFAULTS | stop | Create, update, correction, end-date, Delete Record, or ZAP is requested; enforce immutable-field intent, visible conditional groups, full before/after evidence, and exact operation/capability/protection/reference-impact gates before preparation or preview |

## Requested Eligibility Profile Creation

Explicit profile creation or create-if-missing intent follows the
[shared Benefits eligibility handoff](../../../absence/references/eligibility-profile-handoff.md)
through SKILL.md. The Benefits provider owns creation, prerequisites and approval.
Require verified completion, resume the certification task from its start node,
and use `resolve_absence_certification_eligibility_profile` again before
association. A missing reference or failed lookup alone does not authorize
creation. Preserve all existing conditional field and effective-row checks.
