# Labor Costing Override Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and references | Confirm explicit specificity, independently mapped native references and supported type |
| 2 | Identity and interval | Prevent duplicate exact identities; validate requested date format/order and retain native eligibility deferrals |
| 3 | Native operation contract | Prepare selected Rate/Rate schedule creates and explicit rate/bounded-end updates; preserve full target snapshots; reject delete, uncertified clears, identity/type changes and unresolved DFF mappings; configured character DFF creates require their metadata reader and known value-set constraints |
| 4 | Preview release | Require current direct-path evidence and immutable archive; live creation needs later exact approval and readback |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Person/job/organization scope | Error | resolve_override_job | Job or organization not associated with the same person/job, unresolved native keys, or ambiguous selection | Resolve exact UI labels; explicit blank organization means person/job scope; omitted organization defaults only from a unique associated department | No silent reselection |
| Authoritative override type | Error | resolve_override_type | Lookup parent/match missing, ambiguous, inactive, stale, incomplete or wrong environment/language; captured code differs from resolved meaning | Resolve from PJF_EMP_RATE_OVERRIDE_TYPE through the existing lookup workflow; no static/export fallback. Preserve update targets separately | No silent code repair |
| Direct rate | Error | resolve_override_type | Schedule also supplied, rate/currency missing or supplied currency name unresolved | Supply a direct rate and currency code or exact name; resolve names through resolve_override_currency | User correction |
| Optional rule on direct rate | Error | resolve_override_rule | Supplied rule has no unique exact owning-rule reference | Resolve exact rule identity and preserve CompRuleSetName; rule-date eligibility is deferred to Fusion and no prior same-rule override is required | No silent removal or type change |
| Schedule override | Error | resolve_override_schedule | Hourly rate supplied or schedule missing/ambiguous/disallowed type; requested or preserved nonblank schedule currency hits the native FSM boundary | Resolve schedule independently; preserve retained-currency intent and hold native_schedule_currency_unsupported for SME review. Do not clear currency or claim disabled UI means blank saved value | Separate invalid input from UI/import contract disparity |
| Extension override | Error | resolve_override_rule | Rate, schedule or currency supplied; linked rule/type dependency unresolved | Hold extension branch pending certification | No inferred rule |
| Uncertified conditional combinations | Error | | Rule on a schedule, an extension-method rule, type/identity changes or explicit clears lack completed task contracts | Hold only the requested variant; retain all supplied business values and identify the missing contract | No silent removal or inferred method |
| New or revised interval | Error | resolve_override_current_state | Exact create identity already exists, batch repeats an exact identity, or requested dates are malformed/reversed | Preserve each update target. Overlap at distinct start identities does not block preparation; Fusion owns overlap eligibility | User correction for mapping/input failures only |
| Start-date resolution | Error | resolve_override_date_context | Blank native start, missing/invalid acquired or confirmed calendar context, conflicting explicit contexts, changed update start, or captured cells differing from frozen evidence | Apply From Date Resolution; confirmed workflow timezone wins, otherwise acquire one authenticated selfDetails context through Core GET. Require source/project/environment and supplied/defaulted/preserved provenance; check requested date format/order and exact identity against that date. Compare captured cells to the frozen result without reacquiring the clock at approval | No host-local guess, reference/UI-date substitution, identity change or silent midnight recalculation |
| Used existing override | Error | resolve_override_current_state | Change person/job/organization/BU or delete used override | Reject identifier change or deletion | No |
| Value/date change | Warning | resolve_override_current_state | Known usage restriction or warning; requested identity/type/scope/clear change outside the established contract | Support only explicit rate or bounded end-date changes on one exact row, with full unchanged state materialized; disclose native errors/warnings and reconcile actual effects | No automatic warning acceptance or retry |
| Update preservation | Error | resolve_override_current_state | Missing/ambiguous target, an omitted cell serialized blank, changed identity, or an unrequested value changed | Copy the independently read target's complete native state for preservation, then replace only explicit supported fields. Blank job set clears the job and blank organization name clears organization in the native handler | No silent clearing or create-to-update conversion |
| Numerical UI parity | Error | | Nonfinite or capacity-overflow number, unverified rounding behavior, or silent loss of the original request | Apply the Number Contract, retaining original/normalized decimals. Zero and negative numbers are UI-valid; native FSM remains authoritative and a server rejection must be retained as a capability gap, never bypassed or retried with altered values | No invented positive-only client policy or silent numeric repair |
| Delete | Error | | Delete is unsupported | Reject before source preparation or submission | No |
| Flexfield supplied | Error | resolve_override_flexfield | Context disabled, segment invalid, requiredness/mapping unverified | Resolve metadata; do not drop fields | User correction |
| Single or bulk native preparation | Error | resolve_override_current_state | Any selected row fails input, independent references, exact operation/identity, target/batch exact-identity checks or complete update preservation | Prepare one task-owned source with all selected validated rows in order; apply existing Core capture/approval and require terminal row results and independent readback. Source alignment alone does not certify new native branches | No readiness bypass, silent omission, alternate write route or automatic retry |

Preparation validates mapping and the supported operation. Currency validity, full rule-date coverage, existing-record overlap and historical assignment eligibility remain Fusion decisions; retain their unverified/deferred status through the final Task Hook. Existing native-backed conditional-shape restrictions remain applicable.

Before preparation and at the final Task Hook, require StartDateActive to equal the normalized supplied date or the frozen user-confirmed today result. Missing today consent holds as from_date_required even if a timezone is available. A backdated start alone never creates a historical-assignment evidence prerequisite; apply the owning reference rule and retain native eligibility deferrals without moving the date forward.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_override_date_context | Omitted create start needs calendar resolution; every prepared start must match supplied/defaulted/preserved evidence | Confirmed workflow calendar or conditionally acquired TimeZone/ServerTime with project/environment provenance; frozen resolved start and exact update-start preservation | ora_reference_lookups.md |
| resolve_override_person_scope | Scope selected | Eligible person/BU/job/organization identity | ora_reference_lookups.md |
| resolve_override_job | Job supplied | Same-person job membership and independently derived native job/set | ora_reference_lookups.md |
| resolve_override_organization | Organization supplied or job default requested | Same-job department association, independent organization/set and omitted/blank provenance | ora_reference_lookups.md |
| resolve_override_type | Every selected/defaulted business method | Authoritative lookup meaning/code, language, application calendar and complete acquisition; preserved update type must agree | ora_reference_lookups.md |
| resolve_override_schedule | Schedule selected | Schedule eligibility | ora_reference_lookups.md |
| resolve_override_rule | Rule supplied on a supported branch | Exact owning-rule identity; native compatibility deferred | ora_reference_lookups.md |
| resolve_override_current_state | Create or change proposed | Exact identity, full update preservation and native eligibility context | ora_reference_lookups.md |
| resolve_override_flexfield | Flexfield supplied | Enabled context and segment validity | ora_reference_lookups.md |

## Costing Context

For transactions the search preference is person/job/organization, person/job, then person, with activity on the expenditure-item date. Planning considers an active project/task cost override before a labor costing override, then organization costing rules, using the applicable planning date. These precedence facts do not authorize modifying project overrides or fallback rules. Inclusive interval boundaries remain an import certification item.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Execution Route | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LCO.DESIGN | decision | 5 | design_enforcement | local | preview_ready->LCO.PROPOSAL;blocked->LCO.ISSUES | LCO.REFERENCES | stop | Enforce the direct-path policy; archive preview is not an import authorization |


## Native execution source limits

The generic MigratorHelper implementation was not available in this inspection. An exact alternate key makes supported updates testable; it does not by itself certify merge, blank or warning semantics. Full snapshots and controlled native update/readback are mandatory. No delete is supported.

Zero/negative rates are accepted in the observed UI while the inspected source contains a >0 validator. Preserve both facts. The skill accepts the customer's UI-valid numeric intent and uses native FSM validation as authority; a rejected import is a backend capability gap, not permission to change the amount or bypass validation. Never label a branch certified from source, helper tests, registry readiness or ZIP generation alone.

Extension, rule-on-schedule combinations, identity/type changes, explicit clears and custom DFF contexts require their own established contracts and acceptance coverage. Do not silently drop fields or advertise these as tested capabilities.
