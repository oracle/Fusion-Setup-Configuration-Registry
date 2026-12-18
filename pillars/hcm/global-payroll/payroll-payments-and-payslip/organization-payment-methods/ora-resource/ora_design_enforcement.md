# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm business combination | Identify the LDG, legislation, payment type, and currency and determine whether an OPM already exists for that combination |
| 2 | Confirm payment-source design | Confirm whether the OPM has a Payment Source. If none is defined, show warning PAY-1636071 from the OPM has no Payment Source row in ora_error_handling.md and require explicit user acknowledgment before continuing. Validate every supplied source for eligibility and retain PaymentSource-level payment-information precedence |
| 3 | Confirm rule design | When creating an OPM or adding a PaymentSource, check whether at least one default PaymentMethodRule exists in the resulting OPM at the requested effective date using Default Payment Method Rule Presence below. If none exists, show PAY-1636073 from ora_error_handling.md and obtain acknowledgment to continue without a default or the user selection to create one using a source of that OPM. Complete this default-rule check before Confirm multiple-payment-source routing |
| 4 | Confirm multiple-payment-source routing | After the default-rule decision, apply Multiple Payment Source Routing below to the resulting OPM; require an explicit default strategy and a valid nondefault routing rule for each nondefault source, including when PAY-1636073 was acknowledged; accept Third-Party Name or TRU for a third-party rule under the existing conditional validation |
| 5 | Confirm localization | Apply the payment types, currency guidance, EFT format, and country-specific restrictions for the selected legislation |
| 6 | Enforce load route | Require current passed OPM.VALIDATE_RULE_CONDITIONS evidence from ora_input_validation.md before DAT generation; build and validate the OrganizationPaymentMethod DAT hierarchy; submit changes to OrganizationPaymentMethod, PaymentSource and PaymentMethodRule through the enclosing task SKILL.md HDL Import Workflow |
| 7 | Enforce immutable OPM identity and source inheritance | Before preview or approval, compare existing OPM values with the authoritative parent details and enforce every mandatory FSCR rule below against the original supplied values; defaults must not conceal conflicts |

Apply FSCR Blank Source-System Values Policy in ora_input_validation.md to all components and operations. Missing or blank source keys never create an input dependency; never ask for or generate them. Validate supported business-key or freshly resolved identifier relationships against live metadata, and preserve existing Fusion source keys unchanged.

## Mandatory Derived-Code Design Gate

OPM.ENFORCE_HDL_DESIGN must verify passed initial normalization under [Mandatory Code Derivation Contract](ora_defaulting_rules.md#mandatory-code-derivation-contract) before preview, approval or submission. Both new-component codes must exactly equal their corresponding names, and same-hierarchy parent/source references must use those derived values. Omitted code input is never a blocker or a reason to prompt. A generation mismatch requires correction from the name and revalidation, not user code entry. Preserve existing persisted identities and immutable-field evidence. This check supplements, and never relaxes, the blank source-system value policy or other design gates.

## Canada Transaction Type Design Gate

OPM.ENFORCE_HDL_DESIGN must consume Canada Transaction Type Default from ora_defaulting_rules.md and passed Canada Transaction Type Validation from ora_input_validation.md before preview or submission. For CA/Canada at any Category, ordinary omission is satisfied by the documented 200 default at the prepared object level and must not become a mandatory-input prompt. Reject explicit removal or blanking independently at OPM and each PaymentSource; never let a default, payment-source precedence, waiver or approval conceal clearing intent. Preserve valid explicit nonblank values and existing-record update omission semantics. Do not add a PaymentSource solely to apply this contract or apply it to deletion identities.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any REST lookup or read is prepared for this OPM task, including a caller-requested post-load read | Error | | Request-contract validation under REST Endpoint Contract Enforcement in ora_reference_lookups.md is missing, unresolved or failed | Require passed endpoint-specific contract evidence before issuing the dependent request; retain existing execution and approval boundaries | Yes; establish and validate the documented REST contract |
| Every new OPM or Payment Source and its same-hierarchy references | Error | | Initial code normalization is missing, a generated code differs from its corresponding name, or hierarchy references do not use the derived values | Apply Mandatory Code Derivation Contract before required-field checks and revalidate the captured hierarchy; never prompt for either code or request a waiver for omitted code input | Yes; correct generation from the names |
| Every generated component and operation | Error | | SourceSystemOwner or SourceSystemId has a nonblank value, either expected column is missing from generated DAT, or parent linkage uses a source-key-qualified reference | Enforce FSCR Blank Source-System Values Policy; retain supported business-key or freshly validated identifier references. Missing or blank source keys do not block generation | Yes |
| Creating or updating OrganizationPaymentMethod, PaymentSource or PaymentMethodRule | Error | | The proposed change bypasses the enclosing task SKILL.md HDL Import Workflow | Generate and validate the DAT hierarchy, then hand the archive to core.data-loader with mode HDL and business object OrganizationPaymentMethod under that workflow; retain its immutable preview and explicit approval gates | Yes |
| A PaymentMethodRule is created or updated | Error | | The final DefaultFlag or ThirdPartyPaymentFlag does not follow Mutually Exclusive Payment Rule Flag Mapping in ora_defaulting_rules.md, including an implicit third-party selection from a default-source request or a stale flag from a superseded create request | Rebuild the proposed flags from current independent intent using that mapping; preserve the unmentioned verified flag for an existing Fusion rule; rerun affected conditional checks before preview | Yes |
| A PaymentMethodRule is requested, created, updated, or copied | Error | | DefaultFlag and ThirdPartyPaymentFlag are both Yes or Y, including an explicit request for both or a retained existing value that makes the proposed result Y/Y | DefaultFlag and ThirdPartyPaymentFlag cannot both be enabled on the same payment rule. Require default-only Y/N or third-party-only N/Y when enabling either flag; N/N remains subject to existing nondefault employee-rule validation. Stop before populated artifact generation, preview, approval, or submission; do not choose or reset a flag silently | Yes; correct the flag selection; explicit requests, approval, and overrides cannot waive this prohibition |
| Creating an OPM | Error | | LDG, payment type, or currency is absent, or an unreviewed duplicate combination is proposed | Create one reviewed OPM for each required LDG, payment type, and currency combination | Yes |
| More than one OPM exists for the same payment type and currency | Error | | Employee availability requires a choice but payment method preferences aren't configured | Configure payment method preferences for the available OPMs | Yes |
| An OPM is created or updated without a Payment Source | Warning | | Warning PAY-1636071 has not been explicitly acknowledged | Follow Confirm payment-source design and the exact warning in ora_error_handling.md; continue only after explicit acknowledgment, or add an eligible Payment Source | Yes; add a source or acknowledge the warning |
| A PaymentSource is supplied for Oracle Fusion Global Payroll or Cloud Payroll | Error | | The supplied source bank account is inactive, not Payroll-enabled, or not PSU-associated | Provide an active, Payroll-enabled, PSU-associated source bank account; acknowledgment of a missing-source warning does not waive supplied-source eligibility | Yes |
| An OPM is created or a PaymentSource is added to a new or existing OPM | Warning | | No default PaymentMethodRule exists in the resulting OPM and PAY-1636073 has not been explicitly acknowledged | Apply Default Payment Method Rule Presence below; use the exact diagnostic in ora_error_handling.md and let the user continue without a default or choose a source of the same OPM for a default rule | Yes; acknowledge the warning or explicitly request a valid default rule |
| More than one PaymentSource exists in the resulting OPM | Error | | The explicit default strategy is unresolved, or any nondefault source lacks a valid nondefault selection rule under the existing employee or third-party conditional validation | Apply Multiple Payment Source Routing after the default-rule decision; PAY-1636073 acknowledgment permits no default but never waives routing coverage for nondefault sources | Yes |
| Payment information is supplied at OPM and PaymentSource levels | Error | | Mapping assumes the OPM-level value overrides the child value | Treat the PaymentSource-level value as authoritative for processing | Yes |
| Country-specific payment setup | Error | | Payment type or payment-file choice isn't supported by the selected legislation | Apply the documented localization rule before generating HDL | Yes |
| Updating an existing component | Error | | The update changes its first effective start date or last effective end date | Preserve both logical date boundaries | Yes |
| Updating an existing OPM | Error | retrieve_opm_details_by_id_and_effective_date | OrgPaymentMethodName, including its HDL alias OrganizationPaymentMethodName, differs from the existing OPM name | OrgPaymentMethodName for an OPM can never be updated; retain the existing name | No |
| Updating an existing OPM | Error | retrieve_opm_details_by_id_and_effective_date | Payment Type differs from the existing OPM payment type, whether supplied as a name, code, or ID | Payment Type for an OPM can never be updated; compare resolved payment-type identities using the existing payment-type resolver | No |
| Updating an existing OPM | Error | retrieve_opm_details_by_id_and_effective_date | Currency differs from the existing OPM currency, whether supplied as a name or CurrencyCode | Currency for an OPM can never be updated; compare resolved currency codes using the existing currency resolver | No |
| Updating an existing OPM | Error | retrieve_opm_details_by_id_and_effective_date | LegislativeDataGroupId differs from the existing OPM LDG, including a different LDG supplied by name | LegislativeDataGroupId for an OPM can never be updated; compare resolved LDG IDs using the existing LDG resolver | No |
| Creating or updating a PaymentSource associated with an existing OPM | Error | retrieve_opm_details_by_id_and_effective_date | The source supplies or attempts to change OrgPaymentMethodName, Payment Type, Currency, or LegislativeDataGroupId to a value different from its parent OPM | Always inherit all four values from the exact parent OPM; users can never change them or provide different values; reject conflicts in the original supplied values even if defaults have run | No |
| Creating a PaymentSource together with a new parent OPM in the same HDL hierarchy | Error | | The source supplies any of the four inherited values differently from the validated parent OrganizationPaymentMethod row | Inherit OrgPaymentMethodName, Payment Type, Currency, and LegislativeDataGroupId from that parent row; preserve the documented HDL name/code references without inventing child attributes | No |
| Immutable OPM or inherited PaymentSource values are evaluated | Error | retrieve_opm_details_by_id_and_effective_date | An existing parent is unresolved, ambiguous, or lacks any authoritative value needed for comparison | Stop before preview and report the missing parent evidence; for a new parent in the same hierarchy require its validated parent row; never use child inputs as parent evidence | No |
| A user asks to ignore, relax, override, or approve an exception to these immutable-field or inheritance rules | Error | | The request would bypass any of the mandatory FSCR immutable-field or inheritance rules | Enforce these rules always; prompts, approval, alternate aliases, and alternate mutation routes never permit the prohibited changes | No |

## Default Payment Method Rule Presence

OPM.ENFORCE_HDL_DESIGN owns this check under Confirm rule design before preview. Check at least one valid default for the OPM as a whole; do not require a default for every PaymentSource. A qualifying default has DefaultFlag Y and ThirdPartyPaymentFlag N; a third-party rule cannot be default. The existing maximum-one-default employee rule and conditional-field rules still apply.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| A new OPM and its child records are proposed together | Evaluate the validated proposed hierarchy for the new OPM; no existing-rule lookup is required for a parent that does not yet exist | Creating an OPM, with or without PaymentSource rows | |
| A PaymentSource is added to an existing OPM | Retrieve the complete existing rule collection for the exact resolved OPM and requested system-effective date, then evaluate the resulting state with the proposed source and rule rows; preserve existing rules not changed by the request | Adding a PaymentSource to an existing OPM | retrieve_payment_rules_by_opm_and_effective_date |
| At least one resulting rule has DefaultFlag Yes or Y and ThirdPartyPaymentFlag No or N, is effective on the requested date, and references a PaymentSource belonging to the same OPM | Pass the presence check without PAY-1636073; an existing valid default satisfies the check and does not require another default for the new source; Y/Y never qualifies and remains an error | Creating an OPM or adding a PaymentSource | |
| No qualifying default exists, including zero sources, zero rules, or only nondefault rules | Show the exact PAY-1636073 warning from ora_error_handling.md; ask whether to continue without a default or create one using a source of this OPM; absence is a warning, not an unwaivable error | Creating an OPM or adding a PaymentSource | |
| The user explicitly acknowledges continuing without a default | Record the acknowledgment for this OPM and resulting source/rule design; continue without inventing a PaymentMethodRule | PAY-1636073 is shown | |
| The user chooses to create a default rule | Require an exact source selection from the same OPM; prepare DefaultFlag Y and ThirdPartyPaymentFlag N through the existing HDL route and re-evaluate all affected rules before preview; a simultaneous third-party selection is blocked | No qualifying default exists and the user requests one | |
| An existing source is selected for the new default rule | Resolve it uniquely under the same parent OPM and requested effective date using the existing source resolver; for a new source in the same hierarchy, use its validated parent linkage | The requested default uses an existing PaymentSource | retrieve_payment_sources_by_parent_opm_and_effective_date |
| No source exists or a source selection is missing, ambiguous, or belongs to another OPM | Do not create or guess a rule; require an eligible source of this OPM or explicit acknowledgment to continue without a default; a cross-OPM or invalid supplied rule remains an error | The user chooses to create a default rule | |
| Existing rule evidence is incomplete or default status, dates, or source ownership cannot be established | Stop before preview; classify unresolved or incomplete reference evidence as catalog mismatch and retain the original failure class if the resolver failed; do not treat unknown evidence as no default or waive it with PAY-1636073 | Existing-rule verification is required | retrieve_payment_rules_by_opm_and_effective_date |
| Acknowledgment is missing or declined, or the OPM/source/rule design changes | Pause for the user choice or corrected inputs; re-evaluate presence and obtain a fresh acknowledgment if the missing-default condition remains after a design change | PAY-1636073 applies | |

Selecting rule creation is not load approval. A newly requested default invalidates any captured source or preview; regenerate through the existing Data Loader workflow, rerun OPM.VALIDATE_RULE_CONDITIONS and all affected dependency, defaulting, prenotification, and design gates, then obtain the normal load approval. Never rely on the UI first-source auto-default observation as evidence that HDL creates a rule.

## Multiple Payment Source Routing

OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES owns this separate check after OPM.ENFORCE_HDL_DESIGN completes Default Payment Method Rule Presence and before OPM.APPROVAL_GATE. Evaluate the resulting OPM at the requested effective date, not just the PaymentSource rows in the incoming file. A default strategy is either a verified valid default rule or the explicit user acknowledgment of PAY-1636073 to retain no default. That acknowledgment satisfies only the default decision. Payment Method Rule Conditional Field Validation in ora_input_validation.md remains the sole owner of rule eligibility: nondefault employee-payment rules still require TRU, while nondefault third-party rules accept Third-Party Name or TRU. Documented payment criteria remain subject to their existing prerequisites and cannot waive those conditional requirements.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| A new OPM and its children are proposed together | Use the validated proposed hierarchy to count distinct PaymentSources and evaluate their PaymentMethodRules under that parent | Creating a new OPM | |
| An existing OPM is affected | Retrieve the complete source collection for the exact resolved parent and requested effective date, then apply the validated proposed changes without discarding unchanged sources | A create or update request affects an existing OPM | retrieve_payment_sources_by_parent_opm_and_effective_date |
| The resulting existing OPM has more than one PaymentSource | Retrieve the complete existing rule collection and combine it with validated proposed rule changes; do not require an existing valid routing rule to be resubmitted | Multiple sources exist after the proposed changes | retrieve_payment_rules_by_opm_and_effective_date |
| Zero or one PaymentSource exists in the resulting OPM | Record this multiple-source check as not applicable and follow passed; retain the separate missing-source, default-rule, and supplied-rule checks | Every create or update request | |
| More than one PaymentSource exists and the default strategy is unresolved | Stop before preview; complete Default Payment Method Rule Presence first | Multiple sources exist after the proposed changes | |
| Each source without a qualifying effective default rule has at least one valid effective nondefault PaymentMethodRule selecting that exact source under Payment Method Rule Conditional Field Validation in ora_input_validation.md, including a third-party rule with Third-Party Name or TRU | Pass routing coverage for that source; a source selected by a valid default rule needs no additional nondefault rule solely for coverage | Multiple sources exist after the proposed changes | |
| A nondefault source has no valid selection rule under the existing employee or third-party conditional validation, including when no rule rows were proposed | Stop before preview and identify each uncovered source; require the missing routing rule or a corrected source design; do not invent a rule or use PAY-1636073 acknowledgment as a bypass | Multiple sources exist after the proposed changes | |
| The user acknowledged retaining no default | Require routing coverage for every source because none is selected by a default; disclose that unmatched payees have no default fallback | Multiple sources exist and no default rule is retained | |
| A third-party nondefault rule passed the existing conditional validation with Third-Party Name, TRU, or both | Count the rule as routing coverage for its exact source; do not additionally require TRU when Third-Party Name is valid, and do not require Payment Criteria to accept this third-party selection | Multiple sources exist and the rule contributes to routing coverage | |
| A nondefault rule fails its existing conditional validation | Reuse the corresponding nondefault-rule message from ora_error_handling.md; do not replace the missing-selection message with a generic uncovered-source diagnostic or invent different eligibility conditions | A rule contributes to routing coverage | |
| A routing rule is proposed | Require its exact source to belong to the same OPM and be effective on the requested date; enforce OPM.VALIDATE_RULE_CONDITIONS, including the existing TRU/third-party conditional requirements, payment-criteria prerequisites, default-count restrictions, and effective-date source-reuse checks | A rule contributes to routing coverage | |
| Existing sources, rules, dates, or source ownership cannot be established completely | Stop with catalog mismatch for unresolved reference evidence; preserve auth/authz, transport/environment, or Fusion API classification when the declared read failed; unknown coverage must not be treated as passed | Existing-OPM verification is required | |
| Source or rule changes are requested to correct routing | Invalidate the captured source and preview, rerun affected input, dependency and design checks, and obtain normal load approval; acknowledgment never supplies missing rule fields or authorizes upload | Multiple-source validation requires correction | |

## Mandatory FSCR Immutable-Field Policy

The developer-supplied immutable-field and inheritance rules in Design Rules are owned by OPM.ENFORCE_HDL_DESIGN and must pass before preview, approval, or HDL submission. They apply to every supported input format and every date-effective update or correction. Reject explicit prohibited-change requests even when a current value is unavailable; lack of comparison evidence must never permit a change. Report each affected field independently.

Resolve the baseline by the original existing OPM identity and requested effective date, not by a proposed replacement name or LDG. Use the exact parent OPM identity for PaymentSource inheritance. A source associated with an existing OPM always inherits that parent's existing values, even when the same archive proposes a prohibited parent update.

Existing PaymentSource-level payment-information precedence and localization rules apply only to other payment-information attributes. They never override the four inherited fields. OrgPaymentMethodName denotes the parent OPM name and is distinct from PaymentSourceName; this policy does not prohibit changing PaymentSourceName. Normalize documented name, code, and ID aliases through existing resolvers before comparison; do not change a protected business value by changing its representation or deriving a new code from a proposed replacement name.

## Country-Specific Functional Rules

| Legislation | Supported or Documented Payment Types | Functional and HDL Design Notes |
|---|---|---|
| United States | Direct Deposit or EFT, Check, International Transfer | Use US Dollar; keep domestic Direct Deposit separate from International Transfer; PPD is for US payments and IAT is for international payments; don't use Company Reference Type; Bank Reference is the immediate destination routing and transit number |
| United Kingdom | EFT with BACS structure, Cheque | PaymentSource-level EFT information overrides OPM-level information; Fast Payment EFT report category supports fast payments for multiple employees or multiple payments for one employee in a file |
| Canada | Cash, Cheque, Direct Deposit | The worked example uses one Direct Deposit OPM in Canadian dollars, three sources, one default, and Ontario and Quebec TRU rules; each source uses an active Cash Management account |
| India | Direct Deposit or EFT scenario with TRU-based sources | The same payment source can be mapped to different payment types; a rule can select a source at TRU level; prenotification can verify routing and account information |
| Oman | EFT, Cheque, International Transfer | No OPMs are predefined; create the enterprise-specific OPM and a payment source |

## Payment-Source and Rule Scenarios

| Scenario | Documented Design |
|---|---|
| One source for workers and third parties | Use the source as default and no special business selection rule is needed; preserve any HDL composite-key attributes required by the active metadata contract |
| Different sources by TRU | Use one default source for unmatched TRUs and nondefault PaymentMethodRule rows that map each named TRU to its source |
| No default source | Invalid or unmatched TRU rules cause payment-process error notifications instead of fallback |
| Different sources inside one TRU | Use PaymentCriteria with the documented Default Payer element, formula, and processing-rule prerequisites, such as department, job, or location criteria |
| International transfer | Confirm the bank, localization, and payment file support international accounts; for the US, use the IAT NACHA format attached to the International EFT report category |

## Oracle Documentation Coverage

| Source | URL | Knowledge Captured |
|---|---|---|
| Legacy 25B OPM overview link | https://docs.oracle.com/en/cloud/saas/human-resources/25b/faisa/organization-payment-methods-overview.html | The supplied legacy link redirects to the Oracle Human Resources landing page; current OPM overview content is captured from the faucf page below |
| Payment source setup examples | https://docs.oracle.com/en/cloud/saas/human-resources/oapnt/payment-sources-in-organization-payment-methods-setup-examples.html | Prerequisites, source precedence, default and TRU rules, third-party and payment-criteria scenarios |
| HDL loading overview | https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/overview-of-loading-organization-payment-methods.html | Reference material for the OrganizationPaymentMethod HDL hierarchy, required OPM combination and effective-date dependency; execution follows the enclosing task SKILL.md HDL Import Workflow |
| HDL loading example | https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/example-of-loading-organization-payment-methods.html | MERGE record shapes, source-system parent references, default and TRU rule examples, immutable logical date boundaries |
| Current OPM overview | https://docs.oracle.com/en/cloud/saas/human-resources/faucf/organization-payment-methods-overview.html | OPM purpose, payment types, currency, prenotification, sources, eligibility, rules, defaults, and international transfer |
| US OPM | https://docs.oracle.com/en/cloud/saas/human-resources/faaus/organization-payment-methods-for-the-us.html | US payroll relationship, payment types, USD, PPD and IAT, EFT fields, sources, and TRU rules |
| Manage OPM REST example | https://docs.oracle.com/en/cloud/saas/human-resources/farws/Manage_Organization_Payment.html | Read-only OrganizationPaymentMethodsLOV retrieval and response mapping |
| OPM LOV endpoints | https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-list-values-organization-payment-methods-list-values.html | Collection and single-item GET paths |
| Get all OPMs | https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-organizationpaymentmethodslov-get.html | Query parameters, queryable attributes, effective date, response fields, and paging |
| UK OPM | https://docs.oracle.com/en/cloud/saas/human-resources/faauk/organization-payment-methods-for-the-uk.html | BACS EFT, cheque, source precedence, active accounts, fast-payment category, and TRU rules |
| Canada OPM | https://docs.oracle.com/en/cloud/saas/human-resources/fapcd/organization-payment-methods-for-canada.html | Canadian payment types, active source accounts, default and TRU rules |
| Canada source example | https://docs.oracle.com/en/cloud/saas/human-resources/fapcd/set-up-payment-sources-in-organization-payment-methods-for.html | Ledger and bank prerequisites, CAD Direct Deposit example, source mappings, and Ontario and Quebec rules |
| India OPM | https://docs.oracle.com/en/cloud/saas/human-resources/famfi/configure-organization-payment-method-for-india.html | Shared sources across payment types, TRU rules, prerequisites, source creation, and prenotification |
| Oman OPM | https://docs.oracle.com/en/cloud/saas/human-resources/gaagw/organization-payment-methods-for-oman.html | No predefined OPMs, required source creation, and supported payment types |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.RESOLVE_PRENOTIFICATION_ENABLEMENT | decision | 5 | design_enforcement | passed->OPM.VALIDATE_PRENOTIFICATION_SELECTION;failed->OPM.FAILED | OPM.CHECK_DUPLICATE | stop | Every create or update request; establish legislation and Category enablement before selection eligibility or defaults | derive_payment_category_by_payment_type |
| OPM.VALIDATE_PRENOTIFICATION_SELECTION | decision | 6 | design_enforcement | passed->OPM.APPLY_DEFAULTS;failed->OPM.FAILED | OPM.RESOLVE_PRENOTIFICATION_ENABLEMENT | stop | Every create or update request; reject selection of an unsupported or disabled flag before defaulting | |
| OPM.ENFORCE_HDL_DESIGN | decision | 10 | design_enforcement | passed->OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES;failed->OPM.FAILED | OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS | stop | Every create or update request; require passed initial code normalization under Mandatory Code Derivation Contract for all new components and consistent hierarchy references without code input prompts; preserve existing identities; require passed Canada Transaction Type default/intent validation for CA/Canada at each applicable object regardless of Category, without missing-input prompts or clearing waivers; require current passed conditional required-field evidence from ora_input_validation.md without a waiver; enforce Confirm payment-source design and require explicit acknowledgment of PAY-1636071 when the OPM has no Payment Source before passing; enforce Confirm rule design and Default Payment Method Rule Presence for OPM creation or PaymentSource addition, requiring a verified default or explicit PAY-1636073 acknowledgment; require current prenotification enablement, selection, and supplied-value validation evidence without a validation waiver; evaluate same-source default-rule conflicts over the proposed effective dates | find_payment_source_rule_date_overlap |
| OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES | decision | 11 | design_enforcement | passed->OPM.APPROVAL_GATE;failed->OPM.FAILED | OPM.ENFORCE_HDL_DESIGN | stop | Every create or update request after the default-rule decision; apply Multiple Payment Source Routing to the resulting OPM; pass as not applicable for zero or one source; require explicit default strategy and valid routing coverage for every nondefault source when more than one exists | |

## FSCR Prenotification Enablement and Selection

The revised developer-supplied instructions supersede earlier prenotification rules wherever they conflict. OPM.RESOLVE_PRENOTIFICATION_ENABLEMENT owns field enablement; OPM.VALIDATE_PRENOTIFICATION_SELECTION owns selection eligibility. Consume LegislationCode from resolve_ldg_by_exact_name and Category from derive_payment_category_by_payment_type in ora_reference_lookups.md. An affirmative flag input is a requested selected value, not evidence that the field is enabled. Preserve the final requested flag and original removal intent independently of enablement.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Core enablement is evaluated | Error | derive_payment_category_by_payment_type | Category or LDG-derived legislation is unresolved or ambiguous | Stop before defaults; complete the existing declared resolvers; never infer Category from a payment-type label | Yes; resolve the missing authoritative evidence |
| Legislation is AE, BH, CA, GB, KW, OM, QA, or SA | Error | | Prenotification processing or affirmative flag selection is requested; this unsupported-legislation check takes precedence over the Category selection error | Flag enablement is disabled regardless of Category; return exactly Prenotification processing is not supported for legislation {legislation}. with the resolved legislation substituted | Yes; remove the unsupported request; no waiver permits selection |
| Legislation is US | Error | | Requested flag selection is not eligible under the core Category condition | Enable the flag only for Category MT; do not infer selection from enablement; pass the enablement result to selection validation | Yes; correct the selected payment type or final flag value |
| Legislation is not US and is not in the explicitly unsupported list | Error | | Requested flag selection is not eligible under the core Category condition | Enable the flag only for Category MT; disable it when Category is not MT; no additional localization support contract is required; do not infer selection from enablement; pass the enablement result to selection validation | Yes; correct the selected payment type or final flag value |
| Prenotification Amount or Prenotification Days enablement is evaluated | Error | | A detail field would be enabled outside its documented conditions | These detail fields are enabled only for US with Category MT and a validly selected flag; keep both disabled for other legislations or unmet core conditions; never assume non-US detail-field enablement | Yes; apply the documented detail-field enablement conditions |
| Affirmative flag selection is requested for a legislation not in the explicitly unsupported list | Error | | Category is not MT | Return exactly Prenotification Required can be selected only when Category is MT. | Yes; correct the selected payment type or final flag value |
| Affirmative flag selection is requested with Category MT | Error | | The legislation is in the explicitly unsupported list | Continue with flag enablement for US and every other legislation outside the explicitly unsupported list when Category is MT; preserve the unsupported-legislation diagnostic for AE, BH, CA, GB, KW, OM, QA, and SA | Yes; correct the unsupported request |
| A user asks to override enablement, selection eligibility, or supplied-value validation | Error | | The final requested state violates these prenotification enablement, selection, or supplied-value rules | No instruction to proceed, approval, readiness override, or alternate route can waive these rules; return the owning selection or supplied-value diagnostic | No |

Evaluate the final requested state in order: legislation and Category enablement, flag selection eligibility, then supplied-value validation owned by ora_input_validation.md. The earlier input normalization step only establishes input identity and intent. Unsupported legislations remain disabled even with Category MT or an affirmative alias such as Enabled. For every legislation outside the explicitly unsupported list, enable Prenotification Required when Category is MT and disable it otherwise; no separate localization support contract is required. The Amount and Days enablement rule remains US-only.

OPM.ENFORCE_HDL_DESIGN must require passed evidence for these prenotification checks before populated HDL artifact generation, preview, approval, or submission. Prior previews carrying a prenotification validation waiver are not reusable. This resource update authors the task-runner contract; it does not change the generic Data Loader implementation.

## Localization-Specific Label Mapping Behaviour

Localization-specific labels can change the business-facing names presented for OPM fields without changing the HDL attribute identities. Use the developer-supplied [localization-specific label mappings](#localization-specific-label-mappings), [HDL attribute map](#localization-label-to-hdl-attribute-map), and [application rules](#localization-label-application-rules) in this file as the authoritative mapping contract for their stated country and component scope. Retain canonical HDL attribute names in DAT generation and don't infer mappings beyond those explicitly supplied.

## Localization-Specific Label Mappings

| Technical Attribute Name | Core Label | GB Localized Label | GB Applies At | Canada Localized Label | Canada Applies At |
|---|---|---|---|---|---|
| CompanyReference | Company Reference | BACS User Number | PaymentSource | Originator Short Name | OrganizationPaymentMethod and PaymentSource |
| PaymentFreeText | Payment Free Text | BACS Contra Narrative | PaymentSource | Return Institution ID | OrganizationPaymentMethod and PaymentSource |
| BankNameEFT | Bank Name | BACS Bureau Name | OrganizationPaymentMethod | Financial Institution | OrganizationPaymentMethod and PaymentSource |
| BankReferenceType | Bank Reference Type | Not provided | Not provided | Destination Data Centre Code | OrganizationPaymentMethod and PaymentSource |
| BankReference | Bank Reference | BACS Bureau Reference | OrganizationPaymentMethod | Originator ID | OrganizationPaymentMethod and PaymentSource |
| CompanyName | Company Name | Not provided | Not provided | Originator Long Name | OrganizationPaymentMethod and PaymentSource |
| CompanyReferenceType | Company Reference Type | Not provided | Not provided | Originator Sundry Information | OrganizationPaymentMethod and PaymentSource |
| PaymentReference | Payment Reference | Not provided | Not provided | Transaction Type | OrganizationPaymentMethod and PaymentSource |
| AdditionalPaymentText | Additional Payment Text | Not provided | Not provided | Return Account Number | OrganizationPaymentMethod and PaymentSource |
| PaymentLimit | Payment Limit | BACS File Limit | OrganizationPaymentMethod | Not provided | Not provided |
| TransactionLimit | Transaction Limit | BACS Transaction Limit | OrganizationPaymentMethod | Not provided | Not provided |

`Not provided` preserves a dash in the developer-supplied source. It does not establish a localized override or change the core label.

## Localization Label to HDL Attribute Map

| Technical Attribute Family | OrganizationPaymentMethod HDL Attribute | PaymentSource HDL Attribute | Scope Rule |
|---|---|---|---|
| CompanyReference | CompanyReference | CompanyReferenceEFT | GB BACS User Number maps only to CompanyReferenceEFT; Canada Originator Short Name can map at both levels |
| PaymentFreeText | PaymentFreeText | PaymentFreeTextEFT | GB BACS Contra Narrative maps only to PaymentFreeTextEFT; Canada Return Institution ID can map at both levels |
| BankNameEFT | BankNameEFT | BankNameEFT | GB BACS Bureau Name maps only at OrganizationPaymentMethod; Canada Financial Institution can map at both levels |
| BankReferenceType | BankReferenceType | BankReferenceTypeEFT | No GB override was provided; Canada Destination Data Centre Code can map at both levels |
| BankReference | BankReference | BankReferenceEFT | GB BACS Bureau Reference maps only at OrganizationPaymentMethod; Canada Originator ID can map at both levels |
| CompanyName | CompanyName | CompanyNameEFT | No GB override was provided; Canada Originator Long Name can map at both levels |
| CompanyReferenceType | CompanyReferenceType | CompanyReferenceTypeEFT | No GB override was provided; Canada Originator Sundry Information can map at both levels |
| PaymentReference | PaymentReference | PaymentReferenceEFT | No GB override was provided; Canada Transaction Type can map at both levels |
| AdditionalPaymentText | AdditionalPaymentText | AdditionalPaymentTextEFT | No GB override was provided; Canada Return Account Number can map at both levels |
| PaymentLimit | PaymentLimit | PaymentLimitEFT | GB BACS File Limit maps only at OrganizationPaymentMethod; no Canada override was provided |
| TransactionLimit | TransactionLimit | TransactionLimitEFT | GB BACS Transaction Limit maps only at OrganizationPaymentMethod; no Canada override was provided |

## Localization Label Application Rules

| Situation | What Happens |
|---|---|
| A GB or Canada localized label is supplied as business input | Normalize it to the technical HDL attribute for the documented country and level before DAT generation |
| A localized label is used in an HDL METADATA header | Replace it with the mapped technical HDL attribute name; localized labels are presentation aliases, not HDL attribute names |
| A label is documented only at OrganizationPaymentMethod level | Don't map it to the PaymentSource EFT-suffixed attribute |
| A label is documented only at PaymentSource level | Don't map it to the OrganizationPaymentMethod attribute |
| A Canada label applies at both levels | Select the parent or child technical attribute from the record component being generated; don't populate both levels automatically |
| A country cell is Not provided | Retain the core label for interpretation and the technical HDL attribute for DAT generation; don't invent a localized alias |
| The same business value is supplied at OrganizationPaymentMethod and PaymentSource levels | Preserve the existing rule that the PaymentSource-level value takes precedence for payment processing |

## Physical Organization Payment Method Hierarchy Deletion Design

OPM.ENFORCE_PHYSICAL_DELETE also enforces FSCR Blank Source-System Values Policy: retain SourceSystemOwner and SourceSystemId columns with empty DELETE-row values; never use source-key-qualified parent references. Retain all existing exact-target, parent-reference, child-impact, and approval checks.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every new OPM or Payment Source and its same-hierarchy references | Error | | Initial code normalization is missing, a generated code differs from its corresponding name, or hierarchy references do not use the derived values | Apply Mandatory Code Derivation Contract before required-field checks and revalidate the captured hierarchy; never prompt for either code or request a waiver for omitted code input | Yes; correct generation from the names |
| Every generated component and operation | Error | | SourceSystemOwner or SourceSystemId has a nonblank value, either expected column is missing from generated DAT, or parent linkage uses a source-key-qualified reference | Enforce FSCR Blank Source-System Values Policy; retain supported business-key or freshly validated identifier references. Missing or blank source keys do not block generation | Yes |
| Any permanent OPM hierarchy deletion is requested | Error | resolve_opm_by_exact_name_for_physical_delete | The target OPM isn't uniquely resolved within its LDG and system-effective date | Resolve the exact OPM before preparing a delete archive | Yes |
| A permanent PaymentMethodRule deletion is requested | Error | retrieve_payment_rules_by_opm_and_effective_date | The selected rule isn't exactly one active returned rule, its Payment Source identifier or logical dates aren't resolved, or the archive includes another object's operation row | Keep only the selected rule DELETE record and require passed Deletion Record Parent Reference Validation from ora_input_validation.md | Yes |
| A permanent PaymentSource deletion is requested | Error | retrieve_payment_sources_by_parent_opm_and_effective_date | The selected source isn't exactly one active returned source, its parent mapping is unresolved, or the archive includes a referencing rule or another object's operation row | Keep only the selected source DELETE record; require passed Deletion Record Parent Reference Validation from ora_input_validation.md; use referencing rules for impact disclosure only | Yes |
| A permanent OrganizationPaymentMethod deletion is requested | Error | retrieve_payment_sources_by_parent_opm_and_effective_date | The archive omits the exact root DELETE record or includes a PaymentSource or PaymentMethodRule DELETE record | Include only OrganizationPaymentMethod METADATA and the exact root OrganizationPaymentMethod DELETE row; retain resolved children only for impact disclosure | Yes |
| The resolved rule has DefaultFlag Y and its source or root OPM will remain | Error | retrieve_payment_rules_by_opm_and_effective_date | The deletion would leave the surviving OPM or source without its current default routing and no replacement is included in the same approved archive | Surface the routing impact and require explicit physical-delete approval; don't invent a replacement rule | No |
| A PaymentSource or root OPM deletion affects a default rule found by hierarchy lookup | Error | retrieve_payment_rules_by_opm_and_effective_date | The preview omits the affected source, referencing default rule, or loss of default routing | Surface the complete hierarchy and routing impact without adding child DELETE records; the presence of referencing rules alone does not require a child-deletion override | No |
| A physical deletion archive is prepared | Error | | The archive isn't validated against live Data Loader metadata, is changed after validation, or isn't separately approved | Revalidate the immutable archive and obtain standalone approval before upload and initiation | Yes |
| Any OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule mutation is proposed | Error | | The operation bypasses the enclosing task SKILL.md HDL Import Workflow | Follow that workflow through core.data-loader with mode HDL and business object OrganizationPaymentMethod; require live component-operation support, immutable archive validation and the applicable approval before execution | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_opm_by_exact_name_for_physical_delete | Any permanent OPM hierarchy deletion is requested | OrgPaymentMethodId, exact-name evidence, LDG, and root effective dates | ora_reference_lookups.md |
| retrieve_payment_sources_by_parent_opm_and_effective_date | Multiple Payment Source Routing evaluates an existing OPM, the user selects an existing source for a new default rule, or any permanent OPM hierarchy deletion is requested after the root is resolved | Complete source collection and same-OPM ownership for Multiple Payment Source Routing; exact source selection for Confirm rule design; retain parent IDs, logical dates and root-deletion impact disclosure when applicable | ora_reference_lookups.md |
| retrieve_payment_rules_by_opm_and_effective_date | Multiple Payment Source Routing evaluates an existing OPM with multiple sources, a PaymentSource is added to an existing OPM, or any permanent OPM hierarchy deletion is requested after sources are retrieved | Complete active rule collection, source ownership, effective dates, default status, TRU and payment criteria for Confirm rule design and Multiple Payment Source Routing; retain exact deletion selection, logical dates and root-deletion impact disclosure when applicable | ora_reference_lookups.md |
| retrieve_opm_details_by_id_and_effective_date | An existing OPM is updated or a PaymentSource inherits from an existing parent OPM | Exact parent OPM identity, OrgPaymentMethodName, Payment Type, Currency, LegislativeDataGroupId, and effective-date evidence; not required for a new parent created in the same validated HDL hierarchy | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.ENFORCE_PHYSICAL_DELETE | decision | 124 | design_enforcement | passed->OPM.PHYSICAL_DELETE_APPROVAL_GATE;failed->OPM.DELETE_FAILED | OPM.DELETE_RESOLVE_RULES | stop | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested; verify one selected-object DELETE, passed parent-reference validation, and complete child impact disclosure without child operation rows | |

## REST Hierarchy Reconstruction Rules

These reconstruction rules only read and associate the returned OPM hierarchy. They do not submit an archive or initiate a change; any later import follows the enclosing task SKILL.md HDL Import Workflow.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An Organization Payment Method hierarchy is reconstructed | Error | retrieve_opms_by_ldg_and_effective_date | An OPM is omitted solely because another OPM has the same name or business values | Keep every distinct returned OPM identifier and its denormalized name | Yes |
| A Payment Source is attached to an OPM | Error | retrieve_payment_sources_by_parent_opm_and_effective_date | ParentOrgPayMethodId is discarded, changed, or mapped to a different OPM | Associate the source only with its returned parent ID and retain the original ID | Yes |
| A Payment Method Rule is attached to a source | Error | retrieve_payment_rules_by_opm_and_effective_date | The applicable Payment Source identifier is discarded or a rule is combined with rules from another source | Group the rule only under the exact matching Payment Source ID | Yes |
| A denormalized parent or source name is absent | Error | retrieve_opm_details_by_id_and_effective_date or retrieve_payment_sources_by_parent_opm_and_effective_date | A name is invented, copied from a different object, or substituted without an exact ID match | Resolve the missing name with the same SysEffectiveDate and preserve both ID and name | Yes |
| A hierarchy relationship can't be resolved | Error | Applicable hierarchy resolver | The record or original identifier would be dropped to make the hierarchy appear complete | Retain the record and identifier, mark the relationship unresolved, and return a clear mapping error | No |

The reconstructed shape is `Organization Payment Method -> Payment Source -> Payment Method Rule`. A Payment Method Rule must never be hoisted directly under an OPM or duplicated under more than one Payment Source to conceal an unresolved relationship.

## Observed OPM Submission and Payment-Rule Design

These developer-supplied observations distinguish Fusion product acceptance behavior from the existing FDOS recommended design and HDL execution gates. For an OPM without a Payment Source, Confirm payment-source design applies warning PAY-1636071 and permits continuation after explicit acknowledgment rather than treating source absence as an error. A product warning that permits continuation does not remove the existing requirement to disclose the design impact in the approval preview.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An OPM is submitted without a default payment-source rule | Warning | | Fusion permits continuation after warning PAY-1636073 | Disclose that unmatched payees may not have a routable payment source before approval | Yes; add a valid default rule or continue only after the warning is acknowledged |
| An OPM is submitted without a Payment Source | Warning | | Fusion permits continuation after warning PAY-1636071 | Disclose that the OPM can't create payments in Oracle Fusion Global Payroll until a source is defined | Yes; add a Payment Source or continue only after the warning is acknowledged |
| A Payment Source has no Payment Method Rule | Allowed | | No blocking product condition was observed; the separate FSCR Multiple Payment Source Routing check still applies when the resulting OPM has multiple sources | Do not invent a rule; explain that the source is not selected by a rule and require routing coverage for each nondefault source in a multiple-source design | Yes |
| Default employee-payment rules are evaluated | Error | | More than one rule has DefaultFlag Yes and ThirdPartyPaymentFlag No | Allow at most one default employee-payment rule per OPM | Yes |
| A third-party-payment rule is evaluated | Error | | DefaultFlag Yes and ThirdPartyPaymentFlag Yes occur on the same rule | Apply the flag-exclusion blocker above; no default third-party-payment rule is permitted, even when only one is proposed | Yes; correct the flags; no override |
| Payment Method Rules reference the same Payment Source under the same OPM | Error | find_payment_source_rule_date_overlap | Another distinct rule overlaps a default rule for that source on any effective date in the proposed range | Permit reuse only in non-overlapping effective periods; otherwise change the source or correct the conflicting dates before preview | Yes |
| Same-source default-rule date ranges cannot be verified | Error | find_payment_source_rule_date_overlap | The overlap result or required date-range completeness evidence is unresolved | Resolve the missing dates and rule identities before preview; never assume a historical or future default is inactive throughout the proposed range | Yes |
| A default Payment Method Rule is prepared | Error | | Tax Reporting Unit, Third-Party Name, or Payment Criteria is populated | Keep only the Payment Source selection on the default rule | Yes |

### Effective-Date Source Reuse Examples

These examples apply only to the same-source default-rule conflict check; all other rule validations and approval gates still apply.

| Proposed Rule Dates | Result |
|---|---|
| Default source PS41 from 2026/01/01 through 2026/01/15; nondefault source PS41 from 2026/01/16 | No overlap; this source-reuse check passes |
| Default source PS41 through 2026/01/15; another rule for PS41 begins 2026/01/15 | Overlap on 2026/01/15; block preview |
| A rule for PS41 begins before a future default for PS41 and remains active when that default begins | Overlap when the future default begins; block preview even if the proposed start date has no active default |
