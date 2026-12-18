# Organization Payment Methods Defaulting Rules

OPM.APPLY_DEFAULTS must retain the original supplied values for the mandatory checks owned by OPM.ENFORCE_HDL_DESIGN in ora_design_enforcement.md. Defaults and name-to-code derivation must never erase evidence of a prohibited change or an inherited-field conflict. Apply the existing payment-information precedence defaults only within the scope permitted by those design rules.

## Mandatory Code Derivation Contract

Source: developer instruction that OrganizationPaymentMethodCode and PaymentSourceCode are never expected from the user and always derive from their corresponding names when creating OPM records. This contract owns code derivation and supersedes earlier omitted-only defaults and code-override permissions. OPM.VALIDATE_INPUT applies it during input normalization before any required-field, child-reference, or rule-condition check. OPM.APPLY_DEFAULTS preserves the normalized values; OPM.ENFORCE_HDL_DESIGN verifies them before preview or submission. No separate user confirmation or Fusion lookup is required to derive a new code.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| OrganizationPaymentMethodCode | Copy OrganizationPaymentMethodName exactly, including case, spaces and punctuation | A new OrganizationPaymentMethod is created, including a copied record with a new identity; apply before required-field checks whether the incoming code is absent, blank or populated | Yes; replace any incoming create-code value with the exact name as this explicitly authorized transformation; never ask the user for a code or code confirmation | |
| PaymentSourceCode | Copy PaymentSourceName exactly, including case, spaces and punctuation | A new PaymentSource is created, including under an existing OPM or copied with a new identity; apply before required-field and parent/source-reference checks whether the incoming code is absent, blank or populated | Yes; replace any incoming create-code value with the exact name as this explicitly authorized transformation; never ask the user for a code or code confirmation | |

Apply the contract to every supported input format and every new component in a bulk hierarchy. Keep original input evidence; a supplied differing create code is not a business-value conflict or a reason to prompt. Normalize references to new components from their corresponding names in the same captured hierarchy so PaymentSource and PaymentMethodRule records use the derived parent/source codes consistently. Never generate random codes, abbreviate, trim, truncate, case-convert, or query Fusion for a new code.

If the corresponding name is missing, request the name only. If it exceeds the applicable code length, report the name-length validation error and request a valid name; never request a code as a workaround. Code omission itself must never cause a blocker, dependency, warning, confirmation or waiver.

For references to existing OPMs or Payment Sources, use the existing declared identity resolvers and freshly validated persisted business keys or supported identifiers; never request code input or assume an existing code equals its current display name. Creation derivation does not rename or re-key existing records, bypass immutable-field checks, or change deletion identity. Preserve unrelated input and source-system blank-value policy.

## Canada Transaction Type Default

Source: developer instruction that Transaction Type for Canada or CA legislation defaults to 200, must not be requested as missing user input, and must not be explicitly removed or blanked because it is required. This contract owns the default at both documented object levels and supersedes the earlier MT-only missing-Transaction-Type behavior. It adds no Transaction Type field to PaymentMethodRule and does not require creation of a PaymentSource.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| OrganizationPaymentMethod.PaymentReference | 200 | Resolved LDG legislation is CA or Canada, at any payment category; Transaction Type is unset in a record being prepared and no explicit clearing intent exists | No; preserve a valid explicit nonblank value or verified existing value; reject explicit removal or blanking under ora_input_validation.md rather than silently restoring the default | |
| PaymentSource.PaymentReferenceEFT | 200 | Resolved LDG legislation is CA or Canada, at any payment category; a PaymentSource is being prepared, its Transaction Type is unset, and no explicit clearing intent exists | No; preserve a valid explicit nonblank value or verified existing value; reject explicit removal or blanking under ora_input_validation.md rather than silently restoring the default | |

Use LegislationCode already returned by resolve_ldg_by_exact_name; Category CA means Cash and is not a Canadian legislation signal. OPM.VALIDATE_INPUT preserves whether input is omitted/unset, explicitly populated, or explicitly requested removed/blank. OPM.APPLY_DEFAULTS applies 200 independently at each applicable object before OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS. An empty spreadsheet cell or absent value without a clearing request is unset; a deliberate clear action, removal instruction, or explicitly blank/null update is clearing intent and must be blocked, not repaired by defaulting. Retain intent evidence separately from the final value.

On an existing-record update, omission alone is not a request to change Transaction Type: preserve the verified existing value or leave the attribute out of an unrelated update; do not invent an existing value or overwrite it with 200. When Transaction Type is being prepared and no existing or supplied value applies, use the default unless clearing was requested. Never apply this default to DELETE identities or generate data-changing rows during a read-only request.

Show defaulted Transaction Type as defaulted to 200 on its owning object, never as missing mandatory user input. Keep all existing data type, maximum-length, identity and immutable-preview checks. If inputs or target legislation change, re-evaluate applicability and provenance and invalidate stale preview/approval; a CA-derived default is not explicit user input for another legislation.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Default payment source | The first payment source may become the default payment source | The first payment source is created in the OPM user flow | Yes | |
| Payment-source level payment information | Payment-source-level value takes priority over the OPM-level value | Both levels contain payment information | No | |
| Default payment method rule | Do not create a default rule automatically; apply Confirm rule design in ora_design_enforcement.md | Creating an OPM or adding a PaymentSource with no qualifying default in the resulting OPM | Yes; acknowledge PAY-1636073 or explicitly request a default using a source of this OPM | |
| Category | Derive from the selected Payment Type LOV | Payment Type is selected or changed | No | resolve_payment_type_by_legislation |
| Payment-source CurrencyCode | Copy the parent OPM CurrencyCode | A payment source is included in an explicitly requested REST payload | No | |
| Payment-source PaymentTypeId | Copy the parent OPM PaymentTypeId | A payment source is included in an explicitly requested REST payload | No | |
| Context-free default payment method rule | Set PMR DefaultValue to Y and omit TaxUnitId | The user explicitly directs that no legal organization, payroll, or TRU context is required | No | |

## Mutually Exclusive Payment Rule Flag Mapping

Source: developer instruction to enable DefaultFlag only for a default-source request and ThirdPartyPaymentFlag only for a third-party-payment request, and never enable both on the same rule. This table owns the mapping. OPM.VALIDATE_INPUT normalizes both flags using these documented defaults before OPM.VALIDATE_RULE_CONDITIONS; OPM.APPLY_DEFAULTS preserves that normalized intent, and OPM.ENFORCE_HDL_DESIGN owns the prohibition against enabling both flags. This prohibition supersedes earlier guidance allowing an explicitly requested combined selection.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| DefaultFlag | Y | The current request explicitly asks to make the selected source default or supplies DefaultFlag Y | No; change only the requested flag, and do not enable ThirdPartyPaymentFlag from this instruction | |
| ThirdPartyPaymentFlag | Y | The current request explicitly asks to enable third-party payments or supplies ThirdPartyPaymentFlag Y | No; change only the requested flag, and do not enable DefaultFlag from this instruction | |
| DefaultFlag and ThirdPartyPaymentFlag for a new rule | Initialize each unselected flag to N; map a default-only request to Y/N and a third-party-only request to N/Y | A new or regenerated create request proposes a PaymentMethodRule | No; honor explicit current values, including N; reject a combined selection rather than choosing a flag or asking whether a default-only source is for employees or third parties | |
| Unmentioned flag on an existing Fusion rule | Preserve the authoritative existing value | Updating an existing rule requests a change to only the other flag | No; an omitted flag is not an instruction to change an existing configured value; use the existing rule-evidence contract | |
| Flags from a superseded create request | Do not carry them into the replacement request unless the user explicitly retains them | The user restates or replaces the proposed create setup, including changing a third-party source request to a default-only source request | Yes; rebuild both flag selections from the current request rather than merging stale conversational selections | |
| Both flags requested or resolved as Y | Do not generate or submit the rule; apply the flag-exclusion blocker in ora_design_enforcement.md | Current text, structured input, or a proposed update with a retained existing flag would enable both DefaultFlag and ThirdPartyPaymentFlag on the same rule | No; explicit requests and approval cannot permit Y/Y; require a valid selection instead of silently resetting either flag | |

An instruction to disable a flag maps that flag to N without changing the other flag. A source-only request without a requested PaymentMethodRule continues through the existing no-rule and missing-default checks; these defaults do not invent a rule.

## Payment Rule Flag Mapping Scenarios

| Situation | What Happens |
|---|---|
| New rule: make this a default source; no third-party selection supplied | DefaultFlag Y; ThirdPartyPaymentFlag N; do not ask an employee-versus-third-party question solely because default was requested |
| New rule: enable third-party payments; no default selection supplied | DefaultFlag N; ThirdPartyPaymentFlag Y; apply existing nondefault third-party conditional validation |
| New rule: make this a default source and enable third-party payments | Block the conflicting request; DefaultFlag Y and ThirdPartyPaymentFlag Y cannot be enabled together; require default-only Y/N or third-party-only N/Y |
| Earlier proposed create selected third-party payments; the replacement create request only asks for a default source | DefaultFlag Y; ThirdPartyPaymentFlag N; do not retain the superseded third-party selection |
| Existing Fusion rule: change only DefaultFlag | Preserve verified ThirdPartyPaymentFlag; block if the proposed result is Y/Y and require an explicit valid flag change; do not silently disable the retained flag |
| Existing Fusion rule: change only ThirdPartyPaymentFlag | Preserve verified DefaultFlag; block if the proposed result is Y/Y and require an explicit valid flag change; do not silently disable the retained flag |
| Existing or proposed rule already has both flags Y | Block further preparation or submission of that invalid state; require an explicit correction to a valid combination |

## FSCR Project DAT Defaults

These project-supplied defaults apply during DAT preparation. The blank source-system values policy below supersedes historical source-key examples and pair requirements; all unrelated defaults remain in force.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| OrganizationPaymentMethodCode | Apply Mandatory Code Derivation Contract before input requiredness checks | Every new OrganizationPaymentMethod, regardless of whether an incoming code exists | Yes; always derive from the name; never accept an independently chosen create code | |
| PaymentSourceCode | Apply Mandatory Code Derivation Contract before input and child-reference checks | Every new PaymentSource, regardless of whether an incoming code exists | Yes; always derive from the name; never accept an independently chosen create code | |
| SourceSystemOwner | Retain the DAT METADATA column and pass an empty operation-row value; leave editable cells blank | Every component and operation, including create, update, copy, and delete | No; never populate, derive, generate, copy, or request a value | |
| SourceSystemId | Retain the DAT METADATA column and pass an empty operation-row value; leave editable cells blank | Every component and operation, including create, update, copy, and delete | No; never populate, derive, generate, copy, or request a value | |

## Mandatory Name-to-Code Derivation

These supplemental rules reference the Mandatory Code Derivation Contract above. They apply during initial normalization, not only at the later defaulting node.

| Field | Required Derivation | Interaction Rule | Stop or Confirmation Rule |
|---|---|---|---|
| OrganizationPaymentMethodCode | Apply Mandatory Code Derivation Contract for each new OPM. | Treat the derived value as available before all required-field checks and new-parent references. | Never request code input, confirmation or a waiver; missing code is never a blocker. |
| PaymentSourceCode | Apply Mandatory Code Derivation Contract for each new Payment Source. | Treat the derived value as available before all required-field and new-source reference checks. | Never request code input, confirmation or a waiver; missing code is never a blocker. |

## Observed Payment-Source Rule Defaulting

These developer-supplied observations describe the Fusion OPM user flow. They supplement the existing defaults and do not replace the HDL preparation or approval rules.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Default payment method rule for the first payment source | Fusion creates a default rule for the first payment source | The first payment source is created in the OPM user flow | Yes; the user can delete the generated rule and submit the OPM without a rule | |
| Default payment method rule for an additional payment source | Do not create another default rule automatically | A second or later payment source is created | Yes; the user can explicitly define a valid rule subject to the payment-rule constraints | |
| Rule requirement for a payment source | No rule is created or required automatically after the generated first-source default rule is deleted | A payment source remains in the OPM without a payment method rule | Yes | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| OPM.APPLY_DEFAULTS | step | 7 | apply_default | applied->OPM.VALIDATE_PRENOTIFICATION | OPM.VALIDATE_PRENOTIFICATION_SELECTION | stop | The supplied operation needs documented defaults; apply Canada Transaction Type Default independently at each applicable level before conditional required-field validation and preserve explicit clearing intent; preserve initial code normalization under Mandatory Code Derivation Contract and never defer code derivation until this node |
