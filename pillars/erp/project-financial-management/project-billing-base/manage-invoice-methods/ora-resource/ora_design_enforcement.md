# Invoice method design gates

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.DESIGN | step | 120 | design_enforcement | valid->PJB.IM.GATE;issues->PJB.IM.ERROR | PJB.IM.DEFAULTS | stop | Before any proposed change |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Select documented scope | Select the manifest-supported FSM profile or explicitly requested manual workflow; hold uncovered operations |
| 2 | Resolve applicable references and usage | Obtain actual complete evidence before applying policy |
| 3 | Review exact delta and preservation | Keep destructive, seeded, unqualified and unrelated changes held |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New custom-method name | Error | resolve_invoice_method_state | Seed/export/translation/batch collision or incomplete combined coverage policy | Keep exact name and resolve the conflict; do not convert create into update | No automatic rename or suffix |
| Known seeded method | Error | read_invoice_method_seed_catalog | Catalogue match or other known seeded origin, including renamed or exported seed | Keep seeded setup protected | No mutation |
| Invoice design | Error | resolve_invoice_method_choices | Revenue classification or unsupported/ineligible invoice choice | Resolve the intended invoice branch | No automatic substitution |
| Rate Based | Error | resolve_invoice_rate_sources | Either rate source missing/ineligible; Transfer price without intercompany Yes | Obtain both compatible sources and intended intercompany choice | No silent default |
| Extension Based ordinary class | Error | resolve_invoice_billing_extension | Duplicate extension, incompatible percentage kind, or two or more active predefined extensions | Zero assignments are supported for plain Amount/Rate Extension Based. An ordinary Current/ITD fee is optional; select deliberately. This is not a universal one-child limit | No automatic removal/deactivation |
| Extension Based child | Error | | Non-null configurator, transaction type or processing order; transaction other than null/BILLING_EVENT | Keep only compatible fields; hidden stale values require comparison | Only reviewed explicit correction |
| Percentage class | Error | resolve_invoice_billing_extension | PROCESS_CONFIG_BASED or missing/wrong corresponding invoice percentage assignment | Preserve corresponding Active generated invoice assignment; do not add an active predefined fee alongside it | No protected-child deletion/deactivation |
| Configurator mode | Error | resolve_invoice_billing_configurator | Missing required level/child values, duplicate configurator, duplicate order, inactive assignment, or more than ten assignments | Source cap is ten per method, confirmed by BillingAssignmentEOImpl.validateMaxProConfigAssignments and its PROCESS_CONFIG_BASED EO binding. The ordinary create profile supports one through ten assignments under the same generic importer; do not impose a one/two-row ceiling. Require distinct current eligible assignments and positive unique orders. Zero children has no proven universal parent rejection but does not prove calculation readiness | No fabricated configurator/order |
| Configurator invoice event | Error | resolve_invoice_event_type | Wrong invoice eligibility or adjustment/prepayment flags; inconsistent derived indicator | Resolve an eligible event and derive its values | No flag override |
| Usage applicability | Error | resolve_invoice_method_usage | Protected delta has coverage_unknown, or a claimed not_applicable case lacks exact collision/delta/preservation evidence | Apply only the source-backed bounded applicability policy. Protected fields, deletion and assignment removal remain held; not_applicable never means unused | No bypass |
| Classification/mode transition | Error | resolve_invoice_method_state | Any assignment removal/recreation, unreviewed hidden-field reset or percentage replay | Reject removal/recreation permanently; other custom-only paths require exact evidence and remain unqualified | No silent mode/class change |
| Deletion or seeded mutation | Error | resolve_invoice_method_state | Any parent, child or translation deletion, child remove/recreate, implicit setter deletion, delete-by-omission or mutation of known seeded origin | Permanently outside skill scope, including cleanup and qualification. Reject regardless of requested test, override or apparent final-state equivalence | No |
| Non-destructive custom maintenance | Error | resolve_invoice_method_state | Rename, scalar clear or other custom maintenance lacks exact native matching, preservation and applicable usage evidence, or may cause any deletion | Keep the affected operation held; qualification may examine only paths preserving every existing parent, child and translation | No automatic change |
| Text or language change | Error | resolve_invoice_method_languages | Partial baseline, unsupported clear/propagation or unrequested language effects | Compare every affected language and preserve independent text | No invented language default |
| Scope side effects | Error | | Proposed bill-plan assignment, event creation, dependency maintenance, invoice generation or ESS business run | Route a separately requested operation to its owner | No |
| Supported create profile | Error | resolve_invoice_method_state | Unrequested family, existing identity, unresolved reference identity/kind or a date check lacking the declared bounded native-validation handoff, wrong or absent percentage child, unsupported configuration/child shape, incomplete expected groups or missing complete post-import reconciliation plan | Keep the affected case held. Supported positive create profiles execute through the manifest contract and normal owning gates; uncovered combinations require separate qualification; all unrelated existing-method and deletion restrictions remain | No override or silent substitution |
| Native operation scope | Error | resolve_invoice_method_state | Requested operation, parent profile, status transition, assignment count or batch composition is outside the supported manifest matrix | Normal execution uses only a supported profile. Existing ordinary maintenance requires unchanged non-null class/mode, complete protected parent fields and all unrelated child/language state. Only supported insert-only/same-key active/order/event operations may change child state; no prior child row/key may disappear and no percentage parent may be replayed | No override or synthetic-fixture prerequisite |
| Bulk proposal | Error | resolve_invoice_method_state | Any invalid row, duplicate identity, unresolved applicable reference, missing per-parent presence or preservation check, or incomplete language/join coverage | Reject the whole proposal before upload with IM_BATCH_REJECTED, per-row causes and dependent checks Not assessed. Match the manifest batch shape, compare every protected parent field, assignment and affected translation group for every maintenance target, and evaluate every applicable rule per parent; no silent valid-subset import or inherited values | No bypass or row skipping |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| read_invoice_method_seed_catalog | Every create and maintenance | catalogue_valid, known_seed_name_collision and known seeded-origin findings | ora_reference_lookups.md |
| read_invoice_method_collision_inventory | Every create | coverage_policy_verified, collision findings and absence_verified_under_policy | ora_reference_lookups.md |
| resolve_invoice_method_classification | Any requested classification | source-backed invoice classification code/meaning and catalogue provenance | ora_reference_lookups.md |
| resolve_invoice_method_state | Any create, maintenance, no-op comparison or recovery | method_identity when exported, exported_before_state and bounded collision evidence; complete usage/version remains separate | ora_reference_lookups.md |
| resolve_invoice_method_choices | Any selected class, status, assignment mode or calculation level | resolved_classification, status, assignment_type, calculation_level | ora_reference_lookups.md |
| resolve_invoice_rate_sources | Rate Based creation or an explicitly requested rate change | resolved_labor_rate, resolved_nonlabor_rate | ora_reference_lookups.md |
| resolve_invoice_billing_extension | An ordinary fee, automatic percentage or configurator extension is applicable | resolved_extension, applicable predefined/date evidence and declared native_validation_pending owner, or fixed-role/current-presence evidence | ora_reference_lookups.md |
| resolve_invoice_billing_configurator | A Process Configurator Based child is requested | resolved_configurator | ora_reference_lookups.md |
| resolve_invoice_event_type | A configurator BILLING_EVENT child is requested | resolved_event, derived_adjustment_indicator | ora_reference_lookups.md |
| resolve_invoice_method_usage | Every request before maintenance or execution | usage_applicability with exact not_applicable reason or held restriction, requested delta and preservation evidence; never inferred unused state | ora_reference_lookups.md |
| resolve_invoice_method_languages | Creation/readback or a requested text/translation change | installed_languages, translation_before_state, language_verification_scope | ora_reference_lookups.md |

The lookup resource owns every source, match predicate and returned-value mapping. This file owns the policy applied to those results.
