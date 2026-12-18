# Error Handling and Execution Gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| OrganizationPaymentMethodCode or PaymentSourceCode is absent, blank, or independently supplied for a new component | Apply Mandatory Code Derivation Contract in ora_defaulting_rules.md before required-field checks; use the corresponding name regardless of incoming code; never ask for code input, confirmation, or an omission waiver |
| Corresponding OPM or Payment Source name is missing or invalid | Report the name field and its actual validation error; never request a code as an alternative |
| Generated create code or new-hierarchy reference differs from the normalized name-derived value | Correct generation using the documented derivation and revalidate before preview; invalidate an earlier preview if necessary; do not ask the user to supply or approve a code |
| Existing-record code is unavailable or differs from the display name | Preserve verified existing identity; complete the declared existing-record identity lookup or report unresolved business identity; never re-key the record or request a code as a workaround |
| SourceSystemOwner or SourceSystemId is absent or blank | Continue source generation using supported business keys; never ask for source keys, invent values, or offer a waiver solely for their absence |
| A source key is nonblank, either expected DAT source-key column is missing, or a source-key-qualified parent reference is used | Stop before preview; reject populated source keys and rebuild with both columns retained and empty values while preserving business values and exact parent linkage. Preserve existing Fusion source keys unchanged; never ask for replacement values |
| Live metadata cannot represent a source-key-free component identity or parent relationship | Stop with catalog mismatch and report the unsupported business-key or identifier contract; do not substitute source keys or another execution route |
| Canada Transaction Type is omitted or unset without clearing intent | Consume Canada Transaction Type Default in ora_defaulting_rules.md before reporting requirements; display defaulted to 200 at the owning object if relevant; never flag it as missing mandatory user input |
| Canada Transaction Type is explicitly requested removed or blank | Block and report the owning Organization Payment Method or Payment Source, Transaction Type, exact HDL attribute, and affected record; state that the value cannot be removed or blank because it is required for Canada; defaulting or approval cannot hide or waive the clearing request |
| OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS fails or its input evidence changes | Stop before saving the setup record, populated DAT/ZIP generation, preview, approval, upload, or load. Classify missing fields as input validation; display each field-and-level error from ora_input_validation.md with affected source identity. Invalidate stale preview and approval; require corrected values and revalidation, never a waiver |
| Source validation, reference lookup, or task validation fails | Stop before upload and show the affected source and next action |
| OAuth authentication or authorization fails | Stop and report the auth or privilege issue; do not retry an upload or load automatically |
| Upload or load response is uncertain or fails | Preserve the sanitized result and stop; do not retry the POST without explicit approval and reconciliation |
| OPM.VALIDATE_RULE_CONDITIONS fails or lacks condition-level evidence | Stop before populated DAT or upload ZIP generation; classify as input validation and identify the missing or conflicting selections using ora_input_validation.md; invalidate any earlier successful preview and require corrected inputs before regeneration |
| OPM.ENFORCE_HDL_DESIGN rejects an immutable-field change, inherited-field conflict, or override request | Stop before preview, upload, or load; classify as input validation and identify each affected field, parent OPM, and prohibited change; do not silently replace conflicting source values or offer an approval bypass |
| OPM.ENFORCE_HDL_DESIGN lacks authoritative parent values for the immutable-field or inheritance comparison | Stop before preview; classify unresolved or ambiguous parent identity as catalog mismatch, and missing comparison values as input validation; preserve an auth/authz, transport/environment, or Fusion API failure classification when the declared lookup failed; report the missing evidence and the declared resolver as the next action |
| Prenotification processing is requested for AE, BH, CA, GB, KW, OM, QA, or SA | Stop before defaults, populated HDL artifact generation, and preview; return exactly Prenotification processing is not supported for legislation {legislation}.; use the resolved legislation; report this before a Category selection error when both conditions apply |
| Prenotification Required is requested selected when Category is not MT for a legislation outside the explicitly unsupported list | Stop before defaults, populated HDL artifact generation, and preview; return exactly Prenotification Required can be selected only when Category is MT. |
| Category or LDG-derived legislation cannot be established | Stop affected prenotification validation before defaults; classify unresolved or ambiguous Category or legislation as catalog mismatch; identify the missing evidence; use the existing declared resolvers and do not invent a read or execution route |
| A request asks to waive a prenotification enablement, selection, or supplied-value validation failure | Preserve removal intent and the original failed condition; do not build an exception preview or offer approval as a validation bypass; invalidate earlier previews that retain this invalid state and require corrected final inputs |

## Multiple Payment Source Routing Errors

| Situation | What Should Happen |
|---|---|
| OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES finds an unresolved default strategy or a nondefault source without a valid routing rule under the existing employee or third-party conditional validation | Stop before preview; classify as input validation and identify the OPM, each uncovered PaymentSource, and the missing strategy or selection rule. PAY-1636073 acknowledgment satisfies only the no-default decision; it never waives missing routing rules. Require corrected inputs and revalidation. When a proposed rule fails a conditional selection check, show its existing specific message from Observed Fusion OPM Warnings and Rule Errors instead of replacing it with the generic coverage diagnostic. A valid nondefault third-party rule with Third-Party Name or TRU satisfies source coverage |
| The multiple-source check lacks complete existing-source or rule evidence | Stop before preview with catalog mismatch for unresolved evidence; retain auth/authz, transport/environment, or Fusion API classification for a failed declared resolver; never treat incomplete data as zero sources, zero rules, or passed coverage |

## Object-Specific Required-Attribute Reporting

This contract owns the presentation of missing and mandatory attributes for the Organization Payment Methods task. Apply it to every response, clarification, validation failure, required-field explanation, and task report across all supported input formats. Requiredness itself remains owned by ora_input_validation.md; this reporting contract adds no mandatory business attributes.

| Situation | What Must Be Reported |
|---|---|
| Any missing or mandatory attribute is listed | State the owning object explicitly: Organization Payment Method (OrganizationPaymentMethod), Payment Source (PaymentSource), or Payment Method Rule (PaymentMethodRule). Never present an unqualified combined attribute list |
| Requirements are presented in a table | Include Object, Attribute and Required When columns; show the business label and HDL attribute name where the mapping is documented. Include affected record identity when reporting missing values |
| Requirements are presented in prose or a list | Group by explicit object headings or prefix each item with its object; identify each missing attribute independently |
| An attribute is conditional | State the actual condition, such as LDG legislation, resolved payment category, or rule selection; do not present it as mandatory for every object or request |
| The same label or attribute exists at multiple levels | Report each applicable object separately using its own documented HDL attribute; an OPM value does not satisfy a Payment Source requirement or conversely |
| Multiple sources, rules, or OPMs are being validated | Include the affected record name or safe source row reference and parent context where needed; never invent a record name or expose account values to identify the record |
| A required name is unavailable | Identify the object and use an available safe row reference; request the missing name without requesting its automatically derived code |
| A code is derived or an identity value is inherited or resolved | Label it derived, inherited, or resolved rather than a required user input; honor Mandatory Code Derivation Contract and verified existing-record identity rules |
| Source-system values are discussed | State that SourceSystemOwner and SourceSystemId remain blank on the applicable objects; never list them as required user inputs |

For Canadian Transaction Type, report Organization Payment Method: Transaction Type (PaymentReference) defaults to 200; and Payment Source: Transaction Type (PaymentReferenceEFT) defaults to 200 for each prepared source. Never list ordinary omission as missing mandatory user input. On explicit removal or blanking, instead report the object-specific cannot-remove diagnostic from Canada Transaction Type Validation in ora_input_validation.md, with affected record identity. Do not add Transaction Type to Payment Method Rule.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Approval preview | Target environment, create operation, source file, organization payment method name, LDG, effective start date, currency, payment type, and archive SHA-256 |
| Live result | Accepted data set name and server request identifiers when Fusion returns them |
| Failure | Failure class, stage, affected source, and recommended action without credentials or tokens; apply Object-Specific Required-Attribute Reporting to every missing-field diagnostic |
| Prenotification preview | Resolved legislation and Category; flag enablement and selected value separately; each detail field's enablement, original input intent, final value, and value origin; no unsupported selection or invalid supplied value |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A request or validation step expects user entry of OrganizationPaymentMethodCode or PaymentSourceCode for creation | Do not prompt, block solely for omitted code, offer a waiver, or defer derivation until after requiredness checks; consume Mandatory Code Derivation Contract from initial normalization |
| No explicit approval bound to the unchanged archive | Do not upload or initiate the Data Loader request |
| Archive SHA-256 differs from the approved preview | Do not upload; rebuild validation and approval preview |
| Duplicate organization payment method is found | Do not create a second record |
| A mutation is proposed through REST, UI automation, or another non-Data-Loader route | Do not execute it; prepare and validate the HDL DAT archive for HCM Data Loader |
| Prenotification enablement, selection, or supplied-value validation fails | Do not generate a populated HDL artifact, request approval, upload, or initiate; an instruction to proceed, generic readiness override, or prior prenotification waiver cannot bypass these mandatory checks |

## HCM Data Loader Failure Handling

| Situation | What Should Happen |
|---|---|
| Generated DAT or XLSX row lacks a complete own key, parent/foreign key, or applicable required value | Stop under Generated DAT and XLSX Attribute and Identity Completeness; report the exact component, row, operation, new-versus-existing intent, selected metadata-supported key strategy, and missing or conflicting fields. Explain when a supplied ID identifies only the parent or a foreign record. Never mark schema-valid output as load-ready or invent IDs, existing codes or source-system values. After an earlier partial load, verify current state through documented reads before preparing a replacement; omit rows already applied unless the user requests another change |
| DAT hierarchy or parent business reference fails validation | Stop before upload and identify the component and missing or mismatched supported business key or freshly validated parent identifier; never request or generate source-system keys |
| HCM Data Loader import or load process fails | Retrieve the process status and available process log, preserve sanitized diagnostics, and don't resubmit automatically |
| HCM Data Loader status remains incomplete at the polling timeout | Report the environment, process identifier, last status, and elapsed wait; provide the safe status-check path |
| REST LOV lookup fails | Stop reference validation; don't substitute a REST write or bypass the lookup |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.APPROVAL_GATE | decision | 12 | execution_gate | approved->OPM.DONE;missing_approval->OPM.FAILED;changed_archive->OPM.FAILED | OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES | stop | Before UCM upload and HCM Data Loader initiation; require current passed OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS evidence for unchanged inputs without a waiver; reject a preview with a prenotification validation waiver or invalid final prenotification state | |
| OPM.DONE | terminal | 13 | terminal | none | OPM.APPROVAL_GATE | stop | The enclosing task SKILL.md HDL Import Workflow returns confirmed Fusion acceptance of initiation for the unchanged approved OrganizationPaymentMethod archive through core.data-loader in HDL mode; approval alone is insufficient and accepted initiation does not establish completed loading | |
| OPM.FAILED | terminal | 14 | terminal | none | none | stop | Any stop condition; apply Object-Specific Required-Attribute Reporting to all missing or mandatory attribute diagnostics | |

## Reference Resolution Errors

| Situation | What Should Happen |
|---|---|
| REST request uses an unsupported or unverified attribute, finder, variable, action parameter or accessor | Stop the dependent request under REST Endpoint Contract Enforcement in ora_reference_lookups.md; classify the unresolved contract as catalog mismatch and report the endpoint, version, exact offending name and missing or conflicting evidence. Use its conditional metadata discovery when required; never retry with guessed HDL aliases or fabricated child paths |
| REST metadata discovery fails | Preserve auth/authz, transport/environment, timeout or Fusion API classification from the actual failure; stop the dependent lookup and retain sanitized metadata-stage evidence. A metadata failure does not establish that the business record is absent; preserve any already confirmed successful load separately |
| A reference or LOV display value returns no match | Stop before DAT generation or archive approval and identify the business field plus invalid supplied value |
| A reference or LOV display value returns multiple matches | Return an ambiguity error with the business field and supplied value; don't select a value automatically |
| A supplied display value conflicts with a supplied validated code or ID | Stop and report both conflicting inputs; don't overwrite either value silently |
| A dependent lookup input is missing | Stop at the missing dependency; for example, don't query legislation-scoped payment types without LegislationCode or bank accounts without the LDG-derived legal-employer names |
| A reference session has expired or isn't active | Obtain a fresh authorized Fusion session before retrying the read-only lookup; don't disable certificate validation or expose credentials or tokens |
| A live resolver fails after some values were cached | Discard unresolved results, retain only sanitized diagnostic context, and don't prepare or submit a partial archive |
| A successful bank-account lookup returns identity without activity evidence | Complete the metadata and exact-account detail reads declared by resolve_bank_account_by_legal_employer before reporting a verification gap; do not infer activity from account existence alone |
| The bank account is not active on the requested effective date or Payroll use is not enabled | Classify as input validation, identify the affected account and eligibility condition, and stop before preview; request an eligible account or prerequisite correction |
| Declared bank-account status reads still lack a required field or return an incompatible date contract | Classify as catalog mismatch and report the missing evidence; preserve auth/authz, transport/environment or Fusion API classification when the read itself failed; do not weaken the active-account prerequisite |

## Supplemental Scoped-Authentication Errors

| Situation | What Should Happen |
|---|---|
| A request for `/api/boss/data/objects/ora/erpCore/bankingSetup/v1/bankAccounts` has only a Fusion-scoped token available | Stop before the BOSS call; obtain a BOSS-scoped token through the BOSS client. Do not invoke the endpoint with the Fusion token. |
| A BOSS-scoped token cannot be obtained or is rejected | Classify the failure as auth/authz, retain only sanitized diagnostics, and stop the dependent bank-account resolution. |
| A Fusion-scoped token cannot be obtained or is rejected | Classify the failure as auth/authz, retain only sanitized diagnostics, and stop the dependent Fusion request. |
| Any scoped access token is refreshed or acquired | Keep it in transient authentication handling only; do not include its value in a resource, DAT, preview, diagnostic, or result. |

## REST Hierarchy Discovery Errors

| Situation | What Should Happen |
|---|---|
| A mandatory finder ID or SysEffectiveDate is missing or invalid | Classify as input validation, don't issue the request, and report the exact parameter plus expected format |
| A hierarchy finder is rejected by Fusion | Classify as auth/authz, transport/environment, or Fusion API as applicable; retain the endpoint class, finder name, and sanitized status without tokens |
| A paged response can't be completed | Retain the pages already read as partial data, mark the collection incomplete, and don't claim complete metadata or hierarchy coverage |
| `additionalDetails` doesn't return documented logical dates | Retain the parent record, mark the logical date metadata as undocumented, and report the missing expanded data without copying ordinary effective dates into logical-date fields |
| An OPM name is absent and fallback detail lookup returns zero or multiple identities | Retain the OPM ID, mark the name unresolved, and return a mapping error |
| A Payment Source name is absent and fallback source lookup returns zero or multiple matching identifiers | Retain the Payment Source ID and rule, mark the name unresolved, and return a mapping error |
| A Payment Source parent ID doesn't resolve to the current OPM | Retain the source and original ParentOrgPayMethodId outside the resolved child group and return a parent-mapping error |
| A Payment Method Rule source identifier doesn't resolve uniquely | Retain the rule and original identifier outside the resolved source groups and return a source-mapping error; don't attach it to a guessed source |
| Returned ID and denormalized name conflict | Retain both returned values in sanitized evidence, mark the relationship unresolved, and don't overwrite either value silently |

## Physical Organization Payment Method Hierarchy Deletion Handling

| Situation | What Should Happen |
|---|---|
| The OPM target isn't uniquely resolved | Stop before DAT generation; report the supplied OPM name and LDG without selecting a similarly named record |
| A PaymentMethodRule target doesn't match exactly one active returned rule | Stop; require the user to identify the specific rule before building a DELETE record |
| A PaymentSource target doesn't match exactly one active returned source | Stop; require the exact source identity before building a DELETE record |
| A source or rule has an unresolved or ambiguous parent mapping | Stop; preserve the returned identifiers and don't attach the child to a guessed parent |
| A PaymentSource or PaymentMethodRule DELETE omits its required parent-reference column or value | Stop before archive approval; identify the missing OrganizationPaymentMethodId for PaymentSource or PaymentSourceId for PaymentMethodRule; a metadata-only parent section or the deleted object's own ID does not replace the parent reference |
| A deletion archive includes operation rows for an unselected parent, child, or sibling | Stop before approval; retain only the selected object's DELETE row and its required parent-reference values; child lookups remain impact evidence |
| Root OPM deletion returns zero active sources or rules | Continue with the root-only delete after surfacing the empty child collection; don't invent child records |
| Root OPM deletion returns active sources or rules | Keep the DAT root-only and disclose every resolved active child as impact; stop if the hierarchy lookup is incomplete or ambiguous, but don't emit child DELETE records |
| The resolved rule is the default rule and its parent survives | Show that deleting it removes default routing; don't add, change, or infer a replacement rule |
| A source deletion or root OPM impact discovery finds a referencing default rule | Disclose the selected deletion and affected default routing; do not add a separate rule DELETE or require a child-deletion override solely because the rule exists; do not claim Fusion's dependent-record handling or completion before the server result confirms it |
| Live Data Loader metadata doesn't report delete support for every represented component | Stop before preview and report the unsupported component; don't remove it from the archive or substitute a different route |
| Live Data Loader validation rejects the DELETE record or archive | Preserve the validation result and stop; don't substitute a REST delete or retry with changed identifiers |
| Fusion import reports an invalid parent reference | Classify as input validation; identify the failed component and check its explicit parent-reference field against Deletion Record Parent Reference Validation in ora_input_validation.md; prepare a corrected archive and obtain fresh approval before resubmission |
| The archive changes after the approval preview | Reject the approval and repeat validation plus preview for the changed archive |
| Approval is missing or not bound to the immutable delete archive | Stop before UCM upload and HCM Data Loader initiation |
| Upload or load initiation is uncertain or fails | Preserve sanitized diagnostics and don't resubmit the DELETE archive automatically |

## Physical Organization Payment Method Hierarchy Deletion Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.PHYSICAL_DELETE_APPROVAL_GATE | decision | 125 | execution_gate | approved->OPM.PHYSICAL_DELETE_DONE;missing_approval->OPM.DELETE_FAILED;changed_archive->OPM.DELETE_FAILED | OPM.ENFORCE_PHYSICAL_DELETE | stop | Before UCM upload and HCM Data Loader initiation of a permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion | |
| OPM.PHYSICAL_DELETE_DONE | terminal | 126 | terminal | none | OPM.PHYSICAL_DELETE_APPROVAL_GATE | stop | The approved immutable DELETE archive is accepted for HCM Data Loader initiation | |
| OPM.DELETE_FAILED | terminal | 127 | terminal | none | none | stop | Any permanent OPM hierarchy deletion stop condition | |

## REST Hierarchy Terminal Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.READ_HIERARCHY_EMPTY | terminal | 105 | terminal | none | OPM.READ_LIST | stop | Read-only hierarchy discovery completed with a valid empty LDG result | |
| OPM.READ_HIERARCHY_DONE | terminal | 106 | terminal | none | OPM.READ_RULES | stop | Read-only hierarchy discovery completed with one or more reconstructed OPM hierarchies | |
| OPM.READ_HIERARCHY_FAILED | terminal | 107 | terminal | none | none | stop | A read-only hierarchy discovery stop condition occurs | |

## Observed Fusion OPM Warnings and Rule Errors

Preserve the following developer-supplied Fusion messages when the corresponding condition is encountered. Warnings permit the user to choose whether to continue; errors block the conflicting rule design.

| Situation | What Should Happen |
|---|---|
| OPM has no default payment source | During Confirm rule design, owned by OPM.ENFORCE_HDL_DESIGN, apply Default Payment Method Rule Presence when creating an OPM or adding a PaymentSource. Show: No default payment source is defined for this organization payment method. (PAY-1636073) If you submit this organization payment method without selecting a default payment source, the prepayment may not be processed for some payees. Continue anyway? Offer continuation without a default only after explicit user acknowledgment, or creation of a default PaymentMethodRule using a user-selected PaymentSource of this OPM. Record the choice and acknowledgment in validation evidence; pause if neither choice is supplied. For rule creation, require the exact same-OPM source and applicable rule context, regenerate the source and revalidate before preview. Re-evaluate after an OPM/source/rule design change. Acknowledgment does not approve upload or load, waive invalid rules, or replace missing existing-rule evidence. |
| OPM has no Payment Source | During Confirm payment-source design, owned by OPM.ENFORCE_HDL_DESIGN, treat this condition as a warning. Show: You didn't define a payment source. (PAY-1636071) If you save this organization payment method without a payment source, the method can't be used to create payments in Oracle Fusion Global Payroll. Continue anyway? Continue only after the user explicitly acknowledges PAY-1636071 for the current OPM and missing-source condition; record the acknowledgment in validation evidence. If acknowledgment is absent or declined, pause before preview and request acknowledgment or an eligible Payment Source. Re-evaluate if the OPM or source design changes. This acknowledgment does not approve HDL upload or load and does not waive other validation errors. |
| More than one default rule exists for employee payments or more than one default rule exists for third-party payments | Preserve the observed Fusion diagnostic: You can't set more than one payment rule as the default payment rule. (PAY-1636085) An organization payment method can only have one default payment rule for employee payments and one default payment rule for third-party payments. This historical message does not authorize DefaultFlag Y with ThirdPartyPaymentFlag Y; the current FSCR flag-exclusion rule blocks any such combination before submission. |
| DefaultFlag and ThirdPartyPaymentFlag are both enabled on the same proposed rule | Stop and show: DefaultFlag and ThirdPartyPaymentFlag cannot both be enabled on the same payment rule. Classify as input validation and require a valid flag selection; do not silently reset a flag or accept an override. |
| A third-party payment rule has neither Tax Reporting Unit nor Third-Party Name | Stop and show: You must specify a tax reporting unit or a third-party name for any payment rules used for third-party payments. |
| A nondefault, non-third-party payment rule has no Tax Reporting Unit | Stop and show: You must specify a tax reporting unit for all payment rules that aren't defined for third parties or as the default payment source. |
| The effective-date source-reuse check owned by OPM.ENFORCE_HDL_DESIGN finds another rule overlapping a default rule for the same Payment Source | Stop and show: You can't use a payment source in another payment method rule if it's already used as the default source for the payment method. (PAY-1636090) Identify the conflicting rules and overlap dates. Do not raise this diagnostic solely because the source was default in a disjoint past or future period. |
| The effective-date source-reuse check lacks complete rule identity or date-range evidence | Stop before preview, classify unresolved identity or incomplete existing-rule evidence as catalog mismatch and missing or invalid supplied dates as input validation, and report the missing evidence required by find_payment_source_rule_date_overlap. Do not treat an unresolved overlap check as passed. |
| A default rule supplies Tax Reporting Unit, Third-Party Name, or Payment Criteria | Stop before DAT approval and explain that a default rule permits only the Payment Source selection; don't silently discard the conflicting values. |
