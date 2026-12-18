# Source Application Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and code agreement | Use the fixed parent for its two text fields, or the selected supported code operation |
| 2 | Batch reconciliation | Any conflict blocks the whole batch; preserve fields and rows outside approved changes |
| 3 | Selected route and owning preview | Create only absent codes. For a REST create with DFF, preview the exact base fields and DFF values for the entire request together. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Scope | Blocker | | Code rename or delete, audit inputs, fields outside the standard code update contract, lookup type changes other than Meaning or Description on PJF_PM_PRODUCT_CODE, translations, children other than the declared DFF route, another lookup, project/task import or integration provisioning requested | Refuse affected operation; no partial package | No |
| New-code whitespace | Blocker | inspect_source_application_codes | The code is absent and contains whitespace | Hold the entire request and ask the user to confirm an underscore-separated replacement | Yes, user supplies replacement |
| Spaced-code DFF availability | Blocker | inspect_source_application_codes | An existing spaced code would require a DFF or context write | Preserve the exact code and stop before any write. Permit exact read-only no-ops | No |
| Display sequence guidance | Input correction required | | Supplied negative or fractional DisplaySequence has not been replaced by the user's chosen whole-number input | Ask for a positive whole number, for example 10 or 20, without claiming Oracle prohibits negative integers; never round or take absolute values | Yes, user supplies replacement |
| Integration use | Blocker | | Originating system and owner lack exact mapping agreement | Obtain agreement; disposable tests have no downstream handoff | Yes |
| Conflicting existing code | Blocker | inspect_source_application_codes | A create differs from saved standard or DFF fields, an update targets a missing code, or identity is ambiguous | Block entire batch. Route explicit standard changes through update_code and explicit DFF changes through update_dff | No |
| Exact existing state | No change | inspect_source_application_codes | None when all applicable values match | Exclude matching rows from writes; all matching means ALREADY_CONFIGURED | No |
| Duplicate label | Blocker | inspect_source_application_codes | Requested exact Meaning belongs to another code, including another batch row | Agree unambiguous labels before preparing | Yes |
| Parent protection | Blocker | resolve_source_application_parent | Fixed parent missing or not extensible, baseline changed before submission, or unrequested parent business values differ after readback | Preserve all parent values except the exact approved text changes on update_lookup_type | No |
| Mixed no-op/new | Required | inspect_source_application_codes | Invalid or conflicting row anywhere in batch | On a valid batch include only new rows and report every no-op explicitly | No |
| Availability | Required | inspect_source_application_codes | Saved code disabled, future-effective or expired for intended use | Report unavailable for immediate use; do not claim integration readiness | No |
| Route preservation | Blocker | | Selected route differs from the resolved DFF intent or attempts another write route after an error | Preserve the selected route and stop the failed phase | No |
| DFF update scope | Blocker | inspect_source_application_dff_metadata | DFF writes outside exact requested values or live schema, standard mutations in a DFF update, unsupported clears or context deployment | For a staged create use the original approval after verified base saves. For an existing code use the exact approved DFF PATCH and verify its readback | No |
| DFF phase order | Blocker | inspect_source_application_codes | DFF in an initial base POST, or REST DFF submission before new base rows are independently verified as saved, or DFF submission outside the exact REST approval scope | For REST creates, require matching item and collection readbacks for all new codes before continuing under the original staged approval. | No |
| Saved DFF context | Blocker | inspect_source_application_codes | A requested context assignment lacks explicit saved context evidence, or the saved context differs and is nonblank | Read the complete DFF item. An explicit null permits setting the context, and an exact context match preserves the context. Hold the proposed context assignment if the field is still missing or differs | No |
| Approved batch continuation | Blocker | inspect_source_application_codes | The full staged create preview differs from its original approval fingerprint, or any approved base code lacks matching item and complete-collection evidence | Compare the full preview with the fingerprint held by the active approval workflow. Verify each approved base before preparing any DFF PATCH | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_source_application_parent | Every request | Existing parent and protected business controls | ora_reference_lookups.md |
| inspect_source_application_codes | Code requests | Complete code index and preservation baseline | ora_reference_lookups.md |
| inspect_source_application_dff_metadata | Any absent code or explicit DFF intent | Actual deployed segment and context contract | ora_reference_lookups.md |

## Preview Gate

| Condition | Required behavior |
|---|---|
| Valid new batch | Return VALIDATED_FOR_PREVIEW from task validation; prepare exact Standard Lookup POST proposals and retain pending DFF intent |
| operation=validate | Return the proposal without submitting it |
| All rows match | Return ALREADY_CONFIGURED; no write |
| Ordinary code create | Present ordinary_create_preview with the exact POSTs for absent codes, and retain its fingerprint with one approval for the full batch. Recheck each code against the current parent and complete collection, use the original approval and verify each save before proceeding |
| Lookup type update | Preview the exact parent and current and proposed values. When all requested text already matches, return ALREADY_CONFIGURED. Otherwise propose only changed Meaning and Description fields and hand approval to Apps Common Lookups |
| Standard code update | Verify the existing identities and effective date pair before preview. Propose only changed standard fields at the returned code item endpoints. Obtain exact approval for the batch and independently verify every saved update. Report Fusion field restrictions if the approved PATCH is rejected |
| Runtime approval | For the Standard Lookup route, hand the exact target, LookupType, proposed codes and body to Apps Common Lookups. It owns lookup-view, privilege, resource identity, body and approval preflight. For staged REST creates with DFF, the Source Applications preview covers all base creates and requested DFF values under one approval. Independently verify every base before sending approved changed values to verified DFF children. Use exact approval for standalone DFF updates. |
| Business completion | Requires independent matching readback and preservation for the selected lookup type or code operation. For code requests include all selected base and DFF phases |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DESIGN | step | 60 | design_enforcement | allowed->SRCAPP.PREVIEW;already_configured->SRCAPP.NO_CHANGE;issues->SRCAPP.ISSUES | SRCAPP.DEPENDENCIES | stop | Apply scope and preservation policy and classify exact lookup type or code no-ops. For ordinary creates retain one approval for the exact batch and recheck each code before submission. Before a DFF continuation use the active approval fingerprint and verify all approved saved base codes |
