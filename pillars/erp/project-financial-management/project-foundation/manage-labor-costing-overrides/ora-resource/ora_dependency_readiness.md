# Labor Costing Override Dependencies

Customer email is optional. Independently resolve the supplied person name, number or email; derive the selected person’s current primary email when omitted. Known missing/shared native-email holds remain distinct from customer input validation. Terminated/future checkbox parity is outside scope and adds no dependency gate.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Person, business unit and assignment | Resolve the supplied name, person number or email independently; email is optional customer input. Derive current primary email for the selected person when omitted. For ambiguity use the existing name-choice flow. Then verify native person/BU/scope; shared email remains held |
| 2 | Scope and costing references | Resolve selected job/organization labels, omitted organization default, type and schedule/rule identity; preserve a supplied direct-rate code or independently resolve an explicit currency name |
| 3 | Current state | For create verify absence; for explicit update identify exactly one current row, preserve its complete state and validate requested date format/order |
| 4 | Flexfield | Validate only supplied context/segments against target configuration |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| date_context | User-confirmed today calendar | Conditional | Create omits start and user explicitly chooses today | Lookup at LCO.DEFAULTS | Confirmed workflow business context first; otherwise same-environment authenticated selfDetails through Core GET | resolve_override_date_context | Resolve only the user's chosen application date; current lookup eligibility has its separate calendar need | If no start is supplied, ask for From Date and offer today; timezone availability alone is not user consent | Resolved date, user choice, calendar source, captured instant, project and environment |
| person_identity | Person identity and optional email | Yes | Customer create/update proposal | Lookup | Complete current Workers primary-email facts or independently acquired native identity evidence | resolve_override_person_identity | Initial setup must not require an existing override for the person | Supply a person name, number or email; resolve ambiguity through business choices; native keys remain internal | Internal PersonNumber, verified primary email and authority provenance |
| person_scope | Person, BU and assignment | Yes | Every proposal | Verify | Independent worker identity, requested assignment scope and current native state | resolve_override_person_scope | Separate identity/scope from current override state; preserve BU name for native validation | Resolve requested job/organization and preserve exact BU; never require an existing person/BU override | Identity/scope mapping plus explicit deferred native checks |
| job | Exact UI job label | Conditional | Job supplied | Lookup | Public Workers assignment association and jobsLov through Core REST | resolve_override_job | UI label is not a native code; no separately supplied job set is required | Retain the exact job choice and resolve its keys internally | JobCode, Name1, SetCode and association evidence |
| organization | Associated organization or explicit job-only blank | Conditional | Create job supplied, or explicit update identity selector supplies organization | Lookup | Same worker/job assignment association and departmentsLov through Core REST | resolve_override_organization | Create omission may default uniquely; update omission preserves the target instead | Resolve association/set internally; no customer native set required and no update redefault | Name2, SetCode1 and default/preservation provenance |
| type | Override discriminator | Yes | Every proposal | Lookup | Authoritative PJF_EMP_RATE_OVERRIDE_TYPE through core.fusion-api.apps-common.lookups; current-state export only for update preservation | resolve_override_type | Business meaning resolves to one applicable lookup code even with no configured override rows | Supply a business meaning; internal code is resolved through the documented workflow, without history/static fallback | Native code, meaning/type/language/calendar and acquisition provenance |
| schedule | Labor cost schedule | Conditional | Schedule selected | Lookup | Complete rateSchedules headers through Core REST | resolve_override_schedule | The task LOV admits EMPLOYEE, JOB and PROJECT_ROLE; it has no BU/set filter | Resolve one exact name and allowed type; do not import restrictions from a different setup task | RateScheduleName and eligibility evidence |
| rule | Optional labor costing rule | Conditional | Nonblank rule supplied on direct rate; extension stays held | Verify | Fresh owning-rule export | resolve_override_rule | Exact rule identity is independent of prior overrides | Resolve one exact parent; retain rule dates as context and defer eligibility to Fusion | Native CompRuleSetName and identity provenance |
| currency | Direct-rate currency code or name | Conditional | Direct rate selected | Verify | Literal supplied code; independent currenciesLOV for an explicit name; preserved exact target on update | resolve_override_currency | Resolve name-to-code mapping while leaving eligibility to Fusion | No prior use required; both inputs must agree and updates preserve currency | CostRateCurrencyCode and mapping provenance, with eligibility deferred |
| current_state | Existing overrides and supported change intent | Yes | Mutation proposal or repeat | Verify | Fresh complete task export | resolve_override_current_state | Prevent duplicate exact identities, distinguish explicit update and preserve all unrequested cells | Do not turn create duplicates into updates or guess omission semantics | Exact target identity, complete before/after mapping and interval checks |
| flexfield | Override DFF | Conditional | Context or segment supplied | Verify | Current target configuration | resolve_override_flexfield | Enabled metadata controls mapping and validity | Resolve applicable context and segments | Validated segments |

For person_scope, retain the exact evidenced email state but hold blank native email as `native_person_email_required` before live Core handoff for creates and updates. The native importer performs email identity resolution before alternate-key matching; a populated PersonNumber is not a fallback. User-requested diagnostic ZIP preparation may proceed under ora_reference_lookups.md only after all other applicable preparation checks pass, with execution Blocked and capability ownership assigned to FSM import. Missing/conflicting email-state mapping remains a preparation blocker; do not confuse a present blank with missing evidence.

An identity-only helper’s execution_ready=false is not final task readiness. Continue independent native person_scope/current_state checks after unique email resolution. Shared-email collision, actual failed references and native errors remain holds; out-of-scope terminated/future checkbox equivalence is not an additional readiness requirement.

For flexfield readiness in separately requested assisted acceptance, the exact same-environment literal Deployed UI status may confirm deployment under the evidence conditions in ora_reference_lookups.md. This is only deployment confirmation: independent metadata/value-set checks, enabled/writable mapping, captured-row checks and native saved-state verification remain mandatory. It neither certifies an unattended runtime acquisition route nor permits configuration changes.

## Dependency Classification

LCO.DEPENDENCIES checks prerequisite applicability and supported acquisition routes. A supplied email with identity awaiting its declared LCO.REFERENCES lookup is not by itself a missing dependency. Do not mark execution eligibility Verified from identity alone; complete independent person/scope checks, current-state checks and native validation. A matching prior override is never a prerequisite.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verified | Declared read succeeds with exact eligible match | Read only through certified active workflow; no prerequisite creation |
| Missing or ambiguous | No eligible match or multiple matches | Hold; correct identifiers or separate prerequisite workflow |
| Contract incomplete | Resolver has TBD fields | No; re-author and recompile |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Execution Route | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LCO.DEPENDENCIES | decision | 3 | resolve_dependency | local | applicable->LCO.REFERENCES;missing->LCO.ISSUES | LCO.DEFAULTS | stop | Evaluate applicable prerequisites without creating them |
