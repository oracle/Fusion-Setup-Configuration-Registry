# Invoice method reference resolution

Fusion is the authority for current reference state. Normal prompt-driven execution resolves references through the declared REST and completed FSM-export consumers. Separately supplied assisted selector evidence is accepted only under the bounded evidence contract below; it is not a prerequisite for an export-resolved supported native assignment. Record observations and timestamps; the assistant must not invent a successful read. The tables record read-only REST contracts and consumption of completed native FSM exports supplied by the outer workflow. Remaining unqualified contracts stay blocked. Normal FSM execution is enabled only for the supported manifest profiles after all applicable checks pass.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.IDENTITY | step | 20 | reference_lookup | resolved->PJB.IM.CHOICES;not_applicable->PJB.IM.CHOICES;issues->PJB.IM.ERROR | PJB.IM.INPUT | stop | Any create, maintenance, no-op comparison or recovery |
| PJB.IM.CHOICES | step | 30 | reference_lookup | resolved->PJB.IM.RATES;not_applicable->PJB.IM.RATES;issues->PJB.IM.ERROR | PJB.IM.IDENTITY | stop | Any selected class, status, assignment mode or calculation level |
| PJB.IM.RATES | step | 40 | reference_lookup | resolved->PJB.IM.EXTENSION;not_applicable->PJB.IM.EXTENSION;issues->PJB.IM.ERROR | PJB.IM.CHOICES | stop | Rate Based creation or an explicitly requested rate change |
| PJB.IM.EXTENSION | step | 50 | reference_lookup | resolved->PJB.IM.CONFIGURATOR;not_applicable->PJB.IM.CONFIGURATOR;issues->PJB.IM.ERROR | PJB.IM.RATES | stop | An ordinary fee, automatic percentage or configurator extension is applicable |
| PJB.IM.CONFIGURATOR | step | 60 | reference_lookup | resolved->PJB.IM.EVENT;not_applicable->PJB.IM.EVENT;issues->PJB.IM.ERROR | PJB.IM.EXTENSION | stop | A Process Configurator Based child is requested |
| PJB.IM.EVENT | step | 70 | reference_lookup | resolved->PJB.IM.USAGE;not_applicable->PJB.IM.USAGE;issues->PJB.IM.ERROR | PJB.IM.CONFIGURATOR | stop | A configurator BILLING_EVENT child is requested |
| PJB.IM.USAGE | step | 80 | evaluate_result | resolved->PJB.IM.LANGUAGE;not_applicable->PJB.IM.LANGUAGE;issues->PJB.IM.ERROR | PJB.IM.EVENT | stop | Every request: evaluate the source-backed usage applicability policy; unsupported protected operations return issues, never inferred unused state |
| PJB.IM.LANGUAGE | step | 90 | reference_lookup | resolved->PJB.IM.DEPENDENCIES;not_applicable->PJB.IM.DEPENDENCIES;issues->PJB.IM.ERROR | PJB.IM.USAGE | stop | Creation/readback or a requested text/translation change |

## Live Lookups

| Rule ID | Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|---|
| PJB.IM.IDENTITY | resolve_invoice_method_state | Any create, maintenance, no-op comparison or recovery | Selected target, exact name, invoice discriminator I, maintained read_invoice_method_seed_catalog and a fresh completed unfiltered PJB_MANAGE_INVOICE_METHODS export supplied by the outer workflow | Consume the bound completed export through shared.setup-export.task-level-export result download: /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/PJB_MANAGE_INVOICE_METHODS/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent. Apply read_invoice_method_collision_inventory to all parent/assignment/translation members | All native parent columns; every joined assignment and translation; task/target/status/run/capture/hash and unfiltered-scope evidence. Numeric IDs and versions are not supplied by this package | Match I plus exact name. Create collision checks combine seed names, all exported invoice parent/translated names and proposed batch names. For an existing exported identity require one exact parent, all joined assignments and affected translations; use only the actual exported field scope. Existing-method usage, numeric identity/version and concurrency guarantees are separate unresolved checks, not supplied by this reader | method_identity when positively exported, exported_before_state, collision_inventory and absence_verified_under_policy for a qualifying create. Do not label exported state complete beyond its declared fields | Any known seed/export/translation/batch collision blocks create. Missing or ambiguous existing exported identity blocks maintenance; no automatic create fallback. Failed, filtered, malformed, stale or incomplete acquisition is a technical blocker. No match alone proves nothing; only the combined declared policy may establish bounded create absence |
| PJB.IM.CHOICES | resolve_invoice_method_choices | Any selected class, status, assignment mode or calculation level | Selected target and language; requested display values/codes; maintained Oracle Invoice Classifications below | Status, assignment mode and level: core.fusion-api.apps-common.lookups standardLookups/PJB_STATUS, ORA_PJB_CFG_BILL_METHOD_TYPE and PJB_EXTENSION_EXECUTION_LEVEL with child/lookupCodes under /fscmRestApi/resources/11.13.18.05; same complete pagination as rate reads. Classification uses resolve_invoice_method_classification and its maintained source catalogue | Current status, assignment-type and calculation-level codes/meanings; source-defined invoice classification code and English meaning with InvoiceFlag=Y | Resolve live standard choices exactly and classification under the separately stated source-catalogue policy. Do not guess a localized classification label or treat a static classification as a target-owned method record | resolved_classification with source_catalogue provenance; target-owned status, assignment_type, calculation_level with live evidence | Failed or incomplete live choices block the affected choice. Unknown/ambiguous class or concrete conflicting target classification evidence blocks; no silent mapping or substitution |
| PJB.IM.RATES | resolve_invoice_rate_sources | Rate Based creation or an explicitly requested rate change | Selected target, separate labor/nonlabor choice and intercompany flag | core.fusion-api.apps-common.lookups; GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJB_LABOR_SCHEDULE/child/lookupCodes and /fscmRestApi/resources/11.13.18.05/standardLookups/PJB_NONLABOR_SCHEDULE/child/lookupCodes; limit=100, offset pagination until hasMore=false | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, count, hasMore, offset | Resolve each requested code or exact current meaning independently; one exact row required. Require source-matching intercompany eligibility: TRANSFER_PRICE only for intercompany Y. Keep returned enable/date evidence; do not invent an extra selector date predicate. Reject ambiguous meanings, malformed pages, repeated pages or stalled offsets | resolved_labor_rate, resolved_nonlabor_rate from actual target LookupCode | Complete zero-match is missing within that lookup type; many matches are ambiguity; proven incompatibility is ineligible. Auth, transport and incomplete reads are technical blockers, never invalid input |
| PJB.IM.CONFIGURATOR | resolve_invoice_billing_configurator | A Process Configurator Based child is requested | Selected target and exact configurator name | core.fusion-api.rest-api-client; GET /fscmRestApi/resources/11.13.18.05/projectProcessConfigurators; fields=ConfiguratorId,Name,ActiveFlag,BusinessProcessCode; limit=100; offset=0, then advance by returned count while hasMore=true | ConfiguratorId, Name, ActiveFlag, BusinessProcessCode, count, hasMore, limit, offset | Read the complete authorized collection and compare the requested exact Name locally; require one exact identity, ActiveFlag=true and BusinessProcessCode=PJB_BILLING. Keep absent, ambiguous and ineligible distinct. Reject malformed fields or stalled/inconsistent pagination. A native name-only resolution does not establish eligibility | resolved_configurator with the returned ConfiguratorId; never synthesize an identifier | No match is unmet/absent only within proven complete scope; many matches are ambiguity. Access denial, timeout, unsupported reader and partial/malformed pages are distinct technical blockers; never select the first row or create the dependency |
| PJB.IM.LANGUAGE | resolve_invoice_method_languages | Creation/readback or a requested text/translation change | Selected target; exact invoice I/name identity; completed Invoice Methods export for existing/saved state, bound by the completed-export evidence contract | core.fusion-api.rest-api-client BOSS route; GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage; $limit=100, $offset=0; advance by returned item count while hasMore=true. Consume all matching ORA_PJB_BILLING_METHOD_TRANSLATION.csv rows from the completed PJB_MANAGE_INVOICE_METHODS export | languageCode, installed, activationStatus, items, hasMore; native parent invoice/name join, Language, SourceLang, BillMethodName, BillMethodDesc | Require complete installed-language pagination with unique nonblank languageCode values and consistent target/locale. Require every applicable installed language exactly once for the matched parent; reject duplicate joins, missing rows and unknown source-language relationships. Compare source-following text separately from independently translated text. Creation uses actual installed scope; a template or absent exported parent is not proof of an empty target baseline | installed_languages, translation_before_state, language_verification_scope with endpoint and export fingerprints | Missing/duplicate language or affected translation rows are incomplete/ambiguous evidence, not a guessed default. Access, malformed response, acquisition, stale binding and pagination failures are distinct technical blockers. Never fill US or infer installed languages from a sample |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_invoice_method_usage | Every request before maintenance or execution handoff | Source-backed Usage Applicability policy below; explicit operation and exact requested delta, collision-policy result, target-bound exported before-state for an existing method, complete proposed parent/assignment/translation comparison | Return not_applicable for a collision-cleared new custom parent, a true local no-op with no submission, or a manifest-supported ordinary status/description/language operation preserving the seven protected fields and every unrelated child/language value, or a manifest-supported insert-only/same-full-key assignment operation with unchanged parent and translations and every prior child key retained. Reject all deletion, remove/recreate paths and seeded mutation permanently. Other protected-field or class/mode deltas return issues with coverage_unknown. No complete automatic usage reader or imported used-record rejection is qualified here | usage_applicability with exact not_applicable reason or held restriction, delta and preservation evidence; no unused assertion, numeric ID invention or native_enforced result | Missing/uncertain delta or baseline returns issues. A new name with any seed/export/translation/batch collision is not creation and cannot take not_applicable. Unsupported operations remain held; never query an invented endpoint or convert failed/scoped reads to no usage |
| read_invoice_method_seed_catalog | Every create and maintenance before identity eligibility | All seven exact English invoice names in Oracle Seeded Invoice Method Names below; invoice discriminator I and retained source provenance | Compare exact and NFKC-normalized, trimmed, case-folded keys. Never rewrite the submitted name or infer database collation. Any catalogue match or other known seeded-origin evidence protects that identity even when exported. Revenue methods with discriminator R remain separate | known_seed_name_collision, matched Name/source line/comparison kind, catalogue_valid; no live seed flag or numeric ID | A match blocks create and seeded maintenance. No match means only not in the maintained source catalogue. Missing, malformed, duplicate or concretely contradicted catalogue blocks; a later release alone does not invalidate it |
| read_invoice_method_collision_inventory | Every create and final preapproval freshness check | Validated read_invoice_method_seed_catalog; same-target fresh unfiltered populated Invoice Methods export newly acquired for the current preparation run after target/operation binding; exact proposed invoice names for the whole batch | Validate completed process, original metadata, all three native members, schema/joins, run/capture/hash and zero explicit task criteria. Combine seven seed names, every exported I-parent name and every joined invoice translated name plus all proposed batch names; compare literal and NFKC/trim/case-fold keys. Reject duplicate/orphaned joins and all collisions before preparation | coverage_policy_verified, policy seed_catalog_plus_unfiltered_fsm_export, collision/ambiguity findings with provenance and absence_verified_under_policy only if every applicable check passes | Seed/export/translation/batch matches block create. Missing, filtered, failed, malformed, stale or incomplete evidence blocks. An export no-match alone never proves global absence. Known renamed-seed or contrary seed evidence invalidates the affected proposal; no invented IDs or seed status |
| resolve_invoice_method_classification | Any requested invoice classification | Four code/English-meaning pairs and InvoiceFlag=Y in Oracle Invoice Classifications below; source provenance retained | Match the exact supported code or unambiguous listed English meaning. Reject AS_INCURRED and AS_BILLED for invoice methods. Treat labels in another language as unresolved until an owning supported target selector or separately qualified translation source establishes the mapping; never translate a guessed label | resolved_classification code, English meaning and source_catalogue provenance; no assertion of current target row retrieval | Unknown or ambiguous class blocks. Concrete contrary target/source evidence requires maintainer investigation. Do not ask customers for product-source receipts solely because the release/environment changed |
| resolve_invoice_configurator_extension | A Process Configurator Based invoice child is requested | Source-owned fixed invoice configurator role in the catalogue below; fresh complete target Invoice Methods parent/assignment export under the completed-export contract, or a positively matched Billing Extensions export row | Require the exact fixed invoice name, an invoice I parent with PROCESS_CONFIG_BASED and a nonblank equal BillingExtensionName projected through the native assignment-to-extension join, or one exact exported extension row of the correct invoice configurator kind. Reject contrary role/name evidence and ambiguous full native keys. Positive saved joins establish target presence, not unseen extension attributes or complete usage. Never infer absence from an omitted seed row or invent IDs | resolved_extension with fixed source-owned invoice role and separately labelled positive target-presence provenance; no claimed live CallingProcess, PredefinedFlag or dates when absent from the projection | Missing positive joined or direct evidence blocks. A zero-row Billing Extensions result alone is unverified, not missing. Wrong source role, contradictory target evidence or malformed joins block |
| resolve_invoice_billing_extension | An ordinary fee, percentage or configurator extension is applicable | For the fixed invoice configurator role, delegate to resolve_invoice_configurator_extension below; otherwise use a fresh completed PJB_MANAGE_BILLING_EXTENSIONS populated FSM export acquired by the outer shared.setup-export.task-level-export workflow for the selected target; PJB_BILLING_EXTENSIONS.csv, original metadata and verified task/environment/release/process/hash binding; exact requested name/class/mode | Parse all export rows, never a template or sample. Require one exact BillingExtensionName before filtering; require CallingProcess=I and the source-compatible ordinary, percentage or fixed configurator kind. Ordinary custom fees must be non-predefined and match the source-owned Current fee procedure role below; exclude percentage/configurator kinds. Retain actual StartDateActive and EndDateActive; reject malformed dates or an inverted nonblank interval. Do not infer the target application date. For a new ordinary fee assignment, record date_eligibility=native_validation_pending under Native extension date validation below. Fusion's mandatory BillingAssignmentEO.BillingExtensionId_Rule_0 validates the date-filtered BillingExtensionVA at import; do not disable it or claim it passed during preparation. Existing unchanged assignment preservation does not assert current selector availability. Native fields consume the exact matched name, never a synthesized ID | resolved_extension with exact native name, source role, current exported presence, actual predefined/date evidence, export fingerprint and per-child date_eligibility/native validation owner; fixed role retains its separate current-presence proof | Multiple exact names are ambiguous; wrong kind/process or an invalid interval is ineligible before packaging. Acquisition, shape, scope, integrity or access failures block. Export-omitted references remain unverified unless a separately qualified route establishes them; never invent a match. Missing scalar application date alone does not block this bounded native-validation handoff |
| resolve_invoice_event_type | A configurator BILLING_EVENT child is requested | Requested exact native name; maintained seeded-event catalogue and compatibility policy below; for non-catalogued references, fresh completed PJF_MANAGE_EVENT_TYPES export bound to target/task/release/process/hash, or after zero matches the declared assisted target selector proof | First match seeded names exactly under the 26D-and-later policy. Return the maintained source attributes and disposition with source_catalogue provenance; no seed in this catalogue is eligible, so return ineligible without demanding a seed-inclusive export or a fresh source receipt. Concrete contrary evidence requires maintainer investigation. Otherwise read every export parent, require one exact EventTypeName and explicit InvoiceFlag=Y, RevenueFlag=N, AllowAdjustmentFlag=N, PrepaymentRequest=N and PrepaymentApplication=N; absent flags are not N. For zero non-catalogue matches only, apply Assisted event selector eligibility; never combine partial flags with source defaults. No event effective-date filter | Seed reference identity, source_catalogue attributes and ineligible disposition with reason; or resolved_event from completed_export or assisted_target_selector evidence, with derived_adjustment_indicator=N only for an eligible result. No source-derived target ID or claimed live seed flags | Multiple exact target identities are ambiguous before eligibility filtering. Incompatible reference is ineligible, not missing. A later release alone does not invalidate the seed policy. Non-catalogue zero matches without qualified selector proof remain unverified when export coverage is unknown. Failed/incomplete/stale/conflicting evidence blocks the affected branch; no dependency creation, seed mutation or eligibility override |

## Oracle-seeded required percentage billing extensions

These are Oracle-seeded billing extension definitions, distinct from the
identically named seeded invoice methods. Derive the required extension from
the requested invoice classification; do not ask the customer to select its
name or provide an event type.

| Invoice classification | Required seeded billing extension | Source identity |
|---|---|---|
| PERCENT_COMPLETE / Percent Complete | Percent Complete Invoice | CallingProcess=I; PredefinedFlag=Y; ProcedureName=pjb_percent_complete_pkg.percent_complete |
| PERCENT_SPENT / Percent Spent | Percent Spent Invoice | CallingProcess=I; PredefinedFlag=Y; ProcedureName=pjb_percent_spent_pkg.percent_spent |

Source: `fusionapps/prj/pjb/db/data/PjbSetup/BillingExtensionSD.xml`,
full source retained from `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261124.0601.S`.
This mapping identifies product-owned roles; it does not supply target IDs,
current target presence, dates or eligibility. Resolve the derived exact name
through resolve_invoice_billing_extension and retain the existing target
reference checks. Do not apply the ordinary custom-fee PredefinedFlag=N rule
to these required predefined percentage extensions. Associate the existing seed
with the new custom method; never create or modify the seeded definition.
Keep the required child Active Y, with no processing order or event type, and
apply the existing TransactionCode preparation and percentage archive rules.
Apply the manifest-supported percentage-create profiles and their saved-value
verification contract; no nonblank sibling assignment is required.

## Fixed invoice configurator extension role

| Native extension name | Source role | Applicability | Required target evidence |
|---|---|---|---|
| Process Configurator Invoice | Oracle source-owned invoice configurator extension. The native invoice child default and validator use this exact product name; the seed definition identifies the invoice role. This is not a customer-selected ordinary fee | Minimum 11.13.26.10.0; source role verified in 26.10, 27.01 and development source. Later releases remain eligible without a release-only block; concrete contrary source or target evidence blocks | One fresh positive native assignment-to-extension name join under an invoice I / PROCESS_CONFIG_BASED parent, or one exact eligible Billing Extensions export row |

The native assignment service view projects BillingExtensionName from the
actual PJB_BILLING_EXTENSIONS join. A positive nonblank joined value is current
target presence evidence even if the separate extension export omits this seed.
Keep that evidence distinct from the source-owned role catalogue: a joined
projection does not return live CallingProcess, PredefinedFlag or effective
dates. Do not copy seed numeric identifiers, seed dates or defaults into target
evidence. Multiple saved assignments may refer to the same one extension;
validate every full parent/assignment key rather than treating references as
duplicate extension definitions. Keep arbitrary configurator and event names
on their existing current-target readers. No global seed-inclusion, absence,
usage or new REST capability is claimed.

## Ordinary fee role resolution

For the manifest's supported Current fee invoice profiles, resolve the customer's
exact extension name from the current target export and require CallingProcess=I,
PredefinedFlag=N and ProcedureName=`pjb_current_percentage.current_percent`.
This is the source-owned Current fee implementation role, not a customer extension
name or a tenant identifier. BillingExtensionSD.xml's Percent Current Invoice Fee
row defines this procedure in the reviewed 26.10, 27.01 and development source.
It does not make that seeded row an allowed custom fee or supply its target dates.
Retain the actual matched customer row and procedure; never substitute a seed,
a sample name, or a different extension after a mismatch. Other procedure roles
remain outside these bounded Current fee profiles. Use this maintained role
mapping during normal FSCR preparation; customers need not provide ADE/source
receipts. Apply the existing 26D-and-later compatibility policy and
stop on concrete contrary target evidence, not a newer release alone.

## Native extension date validation

Normal FSCR customers supply business names and choices. The outer workflow
acquires the native reference export and the resolver validates the exact match,
invoice calling process, kind and applicable non-predefined constraint before
packaging. No manual observation or customer-supplied source receipt is required.

The full source chain distinguishes reference resolution from execution-time
eligibility. BillingMethodServiceAMImpl.importData resolves BillingExtensionName
through BillingExtension / BillExtnNameAltKey before reading assignments.
BillingMethodServiceAM.xml binds that accessor to BillingExtensionVVO without
applying the date-filtered assignment criteria. BillingAssignmentEO.BillingExtensionId_Rule_0
is a mandatory ExistsValidationBean against BillingExtensionVA. That accessor
applies BillingExtensionViewCriteria: StartDateActive on/before adf.currentDate,
EndDateActive blank or on/after it, and the parent invoice calling process.
Thus the native assignment validator, rather than a client clock or a manual
selector read, owns the execution-time date decision for a newly assigned fee.

For each new ordinary fee assignment, persist the matched export row, dates,
parent/child join and `date_eligibility: native_validation_pending`, with owner
`Fusion BillingAssignmentEO.BillingExtensionId_Rule_0`. This is a deliberate
server-owned check, not a successful pre-upload date lookup. The prepared result
must disclose it. It is the only date handoff authorized here: it cannot excuse
an absent/ambiguous/wrong-kind reference, conflicting authoritative date evidence,
a held operation, missing usage protection, incomplete snapshot or failed owner
gate. If authoritative current-date evidence already proves ineligibility, reject
before upload. Do not import an intentionally invalid date fixture through this
normal positive workflow. Never infer dates from HTTP headers, export timestamps
or the client clock; never alter, override or bypass the Fusion validator.

Submit only the manifest-supported profile through core.data-loader. Preserve
per-child pending state through upload and initiation. Obtain terminal native
results and available row/attribute diagnostics, then independently export the
saved parent, exact complete assignment group and translations. Mark the pending
check verified only when that newly created assignment actually survives native
validation and exact saved-state reconciliation. Terminal success alone is
insufficient. A rejected reference is failed, with its actual native message;
partial or ambiguous outcomes remain partial/unknown and require full state
reconciliation before any corrected proposal. Never automatically retry.

Source qualification: full files fetched through CodeSearch CLI from
`FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261124.0601.S`:
`billing/setup/service/.../BillingMethodServiceAMImpl.java` importData resolves
the name before readXML; `BillingMethodServiceAM.xml` binds BillingExtension;
`billing/setup/model/.../BillingExtensionVVO.xml` defines the date criteria;
`BillingAssignmentEO.xml` binds that criteria and declares the mandatory exists
validator. These are product-source facts, not customer input requirements.
Native execution evidence and source fingerprints belong in the project.

Source provenance: BillingExtensionVVO.BillingExtensionViewCriteria compares
StartDateActive ONORBEFORE and blank-or-ONORAFTER EndDateActive against
bind_sysdate = adf.currentDate. BillingAssignmentEO.BillingExtensionVA binds
CallingProcess from BillingMethod.BillMethodFlag. Its predefined bind is
commented out: the selector alone does not prove non-predefined or ordinary fee
kind. Retain those attributes from the full extension export. These predicates
and BillingMethodDetail.jsff/BillingAssignmentVO bindings were re-read from full
ADE source files in FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261124.0601.S on
2026-11-26; no tenant reference names or numeric identifiers are packaged.

## Oracle seeded event references and selector eligibility

Following the seeded invoice-method policy, this task maintains the thirteen
exact English event names and reference attributes in EventTypeSD.xml at
fusionapps/prj/pjf/db/data/PjfAllSetup. These are source-owned reference facts,
not a customer tenant cache. The relevant attributes agree in full-file
CodeSearch snapshots FUSIONAPPS_11.13.26.10.0_LINUX.X64_261124.1800,
FUSIONAPPS_11.13.27.01.0_LINUX.X64_261119.1523 and
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261124.0601.S, verified 2026-11-26.

Minimum applicability is 26D (11.13.26.10.0), with no upper release bound.
Resolve exact seeded names and their eligibility disposition from this
maintained catalogue even when the native export omits them. Do not require a
fresh source receipt, seed-inclusive export or customer confirmation solely
because the environment or release is newer. Earlier/unknown releases require
applicable compatibility evidence. Concrete contrary source/target evidence
requires maintainer investigation; do not silently overwrite it with the list.
No arbitrary localized-name mapping is established.

Invoice-only seeds allow adjustments, while the two nonadjustable seeds are
revenue-only. Therefore none of these source-default seeds meets the invoice
configurator predicate. The seed PrepaymentIndicator is null in all thirteen
rows; the native selector applies NVL to that source attribute, but this does
not permit replacing missing live export flags with N. Return ineligible with
the specific source reason, not missing or unresolved merely because an export
omits a known seed. Do not change a seed or override the eligibility rule to
make it selectable. Do not copy seed numeric IDs or dates, claim live seed
flags, or default a configurator event to one of these names.

| Oracle seeded event name | Source invoice flag | Source revenue flag | Source allow adjustment | Source invoice configurator disposition |
|---|---|---|---|---|
| Fee | Y | Y | Y | Ineligible: revenue and adjustment |
| Invoice Fee | Y | N | Y | Ineligible: adjustment |
| Revenue Fee | N | Y | Y | Ineligible: invoice, revenue and adjustment |
| Milestone | Y | Y | Y | Ineligible: revenue and adjustment |
| Invoice Milestone | Y | N | Y | Ineligible: adjustment |
| Revenue Milestone | N | Y | Y | Ineligible: invoice, revenue and adjustment |
| Invoice Progress | Y | N | Y | Ineligible: adjustment |
| Revenue Progress | N | Y | Y | Ineligible: invoice, revenue and adjustment |
| Other | Y | Y | Y | Ineligible: revenue and adjustment |
| Other Invoice | Y | N | Y | Ineligible: adjustment |
| Other Revenue | N | Y | Y | Ineligible: invoice, revenue and adjustment |
| Satisfaction Percent Rebooking | N | Y | N | Ineligible: invoice and revenue |
| Satisfaction Percent Reversal | N | Y | N | Ineligible: invoice and revenue |

## Assisted event selector eligibility

| Situation | What Happens |
|---|---|
| Declared evidence route | For non-catalogued references only, after zero exact export matches, consume separately authorized, observer-bound evidence for the exact Manage Invoice Methods configurator-assignment Event Type selector. Human guidance is owned by shared.common.manual-tasks. Native preparation must not silently acquire interactive evidence, create dependencies or mutate seeds |
| Evidence binding | Retain exact target/task, preparation run/time, locale, requested native name, unsaved invoice I draft with Process Configurator Based mode and BILLING_EVENT, exact child/editor, complete exact-name selector result, exported no-match provenance and confirmation that the observer cancelled without saving |
| Source predicate | Match BillAssgnEventTypeVVO.xml: invoice Y, revenue N, AllowAdjustmentFlag N and NVL(PREPAYMENT_INDICATOR,N)=N. The invoice branch has no existing-event union or effective-date filter. Require the exact selector and one exact offered name; an existing saved assignment, generic event LOV, translated guessed label or source seed name alone is insufficient |
| Positive result | One exact name offered by this source-matched selector establishes target presence and eligibility for that selected name, including a newly encountered seeded reference outside the maintained list. Known catalogue contradictions require maintainer investigation. Return assisted_target_selector provenance and derived adjustment N; do not pretend individual native flags or an EventTypeId were returned. Native import still resolves the exact name |
| Missing, conflicting or incomplete evidence | An explicitly not-offered name is unavailable through this selector, never proof of global absence. Incomplete, stale, ambiguous or contradictory evidence blocks. Current incompatible export evidence cannot be bypassed with a selector observation. Route investigation to the reference owner; do not auto-create or alter an event |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Names, IDs and examples | Resolve actual target records and return target-owned identifiers. Do not hardcode tenant IDs, seeded numeric identifiers, fixture names, default configurators/events, cached tenant lists or sample choices as validation authority. The explicitly maintained Oracle invoice seed-name, classification and seeded-event reference catalogues in this resource are the only source-catalogue policies introduced here; they supply maintained source identity/classification/disposition, never target IDs or current editable state |
| Supplied assisted evidence | Consume only explicitly authorized observer evidence bound to the exact target, task, reference and preparation context under the contract above. Route a separate request for manual assistance through shared.common.manual-tasks. Observer evidence does not establish a REST reader or authorize setup changes |
| Current choices | Resolve source-defined invoice classifications under the maintained classification policy below; standard choices, rates and all customer reference records still require the declared target reads. Do not extend the source-catalogue exception to tenant data |
| Complete collection | Follow only the owning reader's authorized-origin pagination contract, retaining environment/profile and evidence. A truncated page, filtered view with unknown coverage or failed request cannot prove absence |
| Application date | Do not invent an automatic application-date reader. New ordinary fee links use the bounded native_validation_pending handoff above; all other required checks must pass. Interactive selectability remains a separate acceptance claim |
| Native identity export | An outer workflow may acquire an explicitly scoped populated export through shared.setup-export.task-level-export and pass its bound completed process to a declared export consumer. A template has no record evidence. Unmodified seeded records may be omitted. For bounded new-name collision coverage use the maintained combined seed/export policy; other completeness claims still need their own evidence |
| Revalidation | Recheck changed/time-sensitive references immediately before an authorized save. A different target, identity, version, reference or usage invalidates the affected proposal |
| Error collection | Consolidate independent established causes by field/record and mark dependent checks Not assessed. Reader failures belong to the implementation/platform owner, not to invalid customer input |

## Documented reader boundaries

The [Project Process Configurators collection](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectprocessconfigurators-get.html) supplies the configurator fields above. Use the selected environment and the owning REST client's authentication, origin and failure controls. Build each page request on that same resource; never follow an unvalidated response URL or treat one page as complete. Keep returned target data in the project workspace. This reader does not establish invoice-method state or native import qualification.

The documented [Event Types LOV collection](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-eventtypeslov-get.html) does not expose the required prepayment state. The event resolver consumes the completed native event-type export and its explicit request/application flags, or the separately declared assisted exact selector proof for an omitted name. The LOV alone is not full eligibility evidence.

## Completed-export evidence contract

The user-authorized FSM extraction source is current target evidence, not a packaged fixture. The outer workflow acquires a populated package, confirms successful terminal status and saves it beneath the active project exports directory before rule evaluation. A lookup never submits an export process. Bind each package to the selected environment, task, release, original metadata, process, SHA-256 and observation time. Reject unsafe archive paths/links, invalid task ownership, duplicate/missing columns, row-width errors, duplicate identities or incomplete acquisition. Read all applicable members and groups without treating omitted rows as deletion. Preserve customer rows only in the untracked project workspace.

An unfiltered user-data export may exclude unmodified seed rows. Therefore a matching exported record can provide positive evidence; no match cannot independently establish global absence. For new custom-method collisions only, use read_invoice_method_collision_inventory under the maintained seed catalogue plus unfiltered export policy; this is a bounded accepted coverage policy, not independent seed-inclusive database coverage. Keep that distinction for collision checks, missing references and no-op decisions. Refresh time-sensitive evidence before an authorized save and stop when a fingerprint, identity, locale, installed-language set or shared predicate changes.

Seed inclusion and external-source inclusion are separate controls; evidence of one does not prove the other. Any future complete snapshot must cover inactive and seeded identities, all applicable assignments and affected translations, and the versions required by each usage predicate. A date-filtered incremental extract cannot establish global absence. A parent joined only to its session-language text cannot establish complete translation preservation. The owning reader must prove its extraction scope and join completeness before these checks can pass.

## Oracle Seeded Invoice Method Names

Following the Billing Cycles seed-name policy, this skill maintains the complete
seven-name English invoice subset in the reviewed BillMethodSD.xml source
snapshot at fusionapps/prj/pjb/db/data/PjbSetup/BillMethodSD.xml. Only rows with
BillMethodFlag=I belong here; the nine revenue rows are separate identities.
The file's rowcount metadata says 20, while its actual parsed children contain
16 methods, of which seven are invoice methods. The catalogue follows actual
record contents, not that stale count attribute. No numeric seed identifiers,
stored defaults or seeded assignments are copied as target authority.

The seven names agree in source series FUSIONAPPS_11.13.26.10.0_LINUX.X64,
FUSIONAPPS_11.13.27.01.0_LINUX.X64 and
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, verified 2026-11-25. Minimum policy
baseline is 26D (11.13.26.10.0). Treat this maintained list as stable for 26D
and later unless concrete contrary seed evidence is identified. Labels record
provenance, not a runtime allowlist. A later release or changed environment
alone does not require a new source receipt or customer confirmation.
Maintainers own catalogue investigation when additional/changed seeds become
known. This policy neither establishes a live seed flag nor exhaustively covers
renamed seeds or every translated name. Known seeded origin always protects a
record, even when renamed or included in an export. Earlier or unknown release
coverage requires applicable compatibility evidence.

| Oracle Seeded Invoice Name | Source Line |
|---|---|
| Percent Complete Invoice | 235 |
| Percent Spent Invoice | 260 |
| Amount Based Invoice | 285 |
| Bill Rate Invoice | 301 |
| Burden Schedule Invoice | 317 |
| Intercompany Transfer Invoice | 333 |
| Cost Reimbursable Invoice | 349 |

## Oracle Invoice Classifications

BillTypeClassSD.xml in the same PjbSetup source directory supplies six
classifications; the four rows below have InvoiceFlag=Y in all three reviewed
source series above. These are Oracle-defined product classifications, not
customer method records. The maintained catalogue is the explicit classification
authority under the same 26D-and-later compatibility policy. The public
[26D method components guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/invoice-and-revenue-method-components.html)
also identifies classifications as predefined. Resolve the English meanings
below or exact codes; do not infer an arbitrary localized target label. Retain
source-catalogue provenance and stop on concrete incompatible evidence.

| Classification Code | English Meaning | Invoice Flag |
|---|---|---|
| AMOUNT_BASED | Amount Based | Y |
| PERCENT_COMPLETE | Percent Complete | Y |
| PERCENT_SPENT | Percent Spent | Y |
| RATE_BASED | Rate Based | Y |

AS_INCURRED and AS_BILLED have InvoiceFlag=N and remain revenue-only. The
catalogue does not replace live status/mode/level/rate/configurator/event reads.

## Usage Applicability

Usage is restriction-specific. Source protects Name, Classification,
Intercompany, LaborRateTypeCode, NlRateTypeCode, CalculationLevelCode and
MethodCfgType, plus parent deletion and applicable assignment removal. Parent
use tests current-version bill plans. Ordinary assignment removal tests method
plus extension with VersionType=C; configurator removal tests method plus
extension plus configurator without a version filter.

A new collision-cleared custom parent has no existing setup identity whose
usage must be read. A true local no-op submits no import. ActiveFlag and
BillMethodDesc are outside the seven parent protection attributes. For an
ordinary Amount/Rate parent with unchanged classification/mode and no child
delta, status-only or description-only maintenance does not exercise those
usage guards. That does not qualify its native serialization, translation
propagation or preservation automatically. The supported ordinary ActiveFlag-only operation requires complete before/after
comparison for each actual target; it does not require a synthetic-fixture identity. Explicit description/language preservation and the specific exported description blank are supported only as the manifest defines; automatic propagation remains held. Never import an
existing percentage parent as a no-op or use this exception for transitions.

The supported insert-only or same-full-key assignment changes also avoid the inspected removal guards. The importer resolves extension/configurator names and reconciles full assignment alternate keys to existing primary keys before readXML; the supported direct ActiveFlag, processing-order and event setters contain no removal operation. Require unchanged ordinary parent class/mode, complete prior child keys, no removal/replacement path and exact before/after preservation. Existing percentage parent replay remains excluded.

These cases return not_applicable, not unused. The importer reconciles by
alternate key and can update an existing row, so an asserted create requires
the complete declared seed/export/translation/batch collision policy first.
All protected deltas remain held with coverage_unknown. Native guard source
alone is not evidence of an imported used-record rejection. This task declares
no complete usage endpoint and no native_enforced exception for such deltas.

## Remaining reader qualification

| Reader | Available evidence | Exact unresolved contract and safe outcome |
|---|---|---|
| Method identity and new-name collisions | Fresh unfiltered FSM data plus the seven-name maintained seed catalogue supplies bounded create collision coverage; positive exported matches provide the native parent, assignment and translation field scope | Seed-name omission is addressed under the explicit combined policy. Exported numeric IDs, versions, complete usage and concurrency guarantees remain unavailable; do not claim those are resolved or enable held existing-method operations |
| Contract billing-method LOV | A contract bill plan exposes a billing-method selection list | Its declared source selects active invoice methods and applies the contract intercompany context. Its projection lacks complete setup/version, assignment and translation state. It is not a global method-state or collision reader; a zero match must not authorize creation |
| Invoice classification | Maintained source catalogue contains the four InvoiceFlag=Y classifications, verified in 26.10, 27.01 and the supplied development source | Resolved under the explicit source-catalogue policy; no current-target classification-reader claim or arbitrary localized-name mapping. Concrete conflicting evidence blocks |
| Parent and ordinary assignment usage | Parent protection needs BillMethodId with VersionType=C. Ordinary assignment protection needs BillMethodId plus BillingExtensionId with VersionType=C | The method export contains neither usage collection. The Contracts BillPlan REST resource exposes method identity for contract bill plans, but that is not proof of complete global current-version and assignment-detail coverage. Failed or scoped reads cannot prove no usage |
| Configurator assignment usage | The protection predicate needs BillMethodId, BillingExtensionId and ConfigurationId, without a VersionType=C filter | Do not reuse the ordinary current-version filter or substitute a bill-plan-only query. Assignment removal remains permanently excluded. For other non-destructive protected maintenance, retain the hold until a complete reader or restriction-specific native enforcement is qualified. Unprotected deltas use the separate applicability policy |
| Ordinary extension date | Exported exact reference and dates plus the source-traced mandatory native assignment validator | No automatic scalar application-date reader is claimed. New ordinary fee assignments use the declared native_validation_pending contract and require terminal results plus exact fresh saved-state reconciliation. Unsupported operations and protected usage changes cannot use this exception |

Unresolved complete-usage capabilities remain implementation-owned gaps. An automatic scalar application-date reader remains unavailable but is not a prerequisite for the bounded native assignment-validation route. Supplementary selector evidence does not qualify such a reader. Do not use an endpoint from an unrelated transaction collection to infer that all unused setup records or assignment usages were inspected.

The documented [standard lookup resource](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups.html) is used through Apps Common Lookups. Current meanings and returned codes are resolved from Fusion, rather than copying a tenant's lookup rows into this package.

The installed-language contract uses the owning BOSS client and boss_scope through its managed external cache; it must not reuse a standard-service token or follow unvalidated links. Current target response shape is verified. Oracle's current Applications Common landing page resolves to 26D, but the 26D installed-language topic was unavailable; the [26B installed-language API contract](https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-languages-views-installedlanguage-get.html) supplies the documented path, fields and offset pagination. Recheck compatibility for the selected target instead of assuming release parity.
