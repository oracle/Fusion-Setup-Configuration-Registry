# Invoice method dependencies

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.DEPENDENCIES | step | 100 | resolve_dependency | satisfied->PJB.IM.DEFAULTS;issues->PJB.IM.ERROR | PJB.IM.LANGUAGE | stop | After applicable reference checks |

## Definition scope and technical safeguards

| Situation | What Happens |
|---|---|
| Plain Amount Based | Extension Based with zero assignment rows is a complete supported definition; no billing extension, process configurator or event reference is required |
| Plain Rate Based | Extension Based with zero assignment rows is a complete supported definition; resolve labor and nonlabor schedule types independently. No billing extension, process configurator or event reference is required |
| Financial planning setup | Financial plan type, budget, forecast, budget/forecast percentage, period profile and spread curve are not prerequisites for defining any invoice method. Do not request or resolve them for this task. Later Percent Spent calculation readiness belongs to the planning owner |
| Actual rate schedules | This task chooses separate labor/nonlabor schedule types. Selecting a named rate schedule or transfer-price schedule on a bill plan is downstream setup, not an extra invoice-method definition field |
| Native schema and operation proof | Technical execution safeguards, not business setup dependencies. Bind the current template and supported operation contract; do not demand a fresh qualification run for an already supported profile |
| Usage and before-state | Existing-state preservation is required for maintenance/no-op/recovery; restriction-specific usage is evaluated for the actual delta. A collision-cleared new identity needs no existing usage read. Never ask all create users for usage or an unused assertion |
| Release compatibility | Minimum maintained catalogue policy is 11.13.26.10.0. A newer release alone does not block; concrete incompatible template/reference evidence stops the affected branch |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected task and target access | Establish exact identity, operation and authorized workflow |
| 2 | Applicable method/reference state | Resolve current evidence before deciding readiness |
| 3 | Requested state and downstream boundaries | Keep dependency maintenance and later billing/planning execution with their owners |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| IM_METHOD_CREATE | New invoice identity collision evidence | Yes | Create preparation | Verify | Current target and maintained seed catalogue under the declared collision policy | resolve_invoice_method_state | Creation requires bounded absence evidence rather than an existing identity | Resolve the complete declared collision scope | collision_inventory, absence_verified_under_policy |
| IM_METHOD_EXISTING | Exact existing invoice identity/before-state | Yes | Existing-method maintenance, no-op comparison or recovery | Verify | Current target | resolve_invoice_method_state | Preservation and repeat-safety depend on actual existing state | Resolve complete current scope | method_identity, exported_before_state |
| IM_CHOICES | Invoice class, mode and level choices | Yes | Any design | Verify | Current target | resolve_invoice_method_choices | A label/code is not current eligibility | Resolve intended target choices | resolved_classification, assignment_type, calculation_level |
| IM_RATES | Labor/nonlabor schedule choices | Conditional | Rate Based | Verify | Current target | resolve_invoice_rate_sources | Both independent schedule types required; Transfer price in either field requires intercompany Y | Resolve each independently | resolved_labor_rate, resolved_nonlabor_rate |
| IM_EXTENSION | Invoice extension | Conditional | Applicable requested or automatic assignment | Verify | Current target | resolve_invoice_billing_extension | Pre-upload exact identity/kind checks must pass; newly assigned ordinary fees retain the explicit native date-validation handoff | Manage Billing Extensions owns missing setup; the workflow resolves matched native references | resolved_extension, date_eligibility |
| IM_CONFIG | Billing process configurator | Conditional | Configurator child | Verify | Current target | resolve_invoice_billing_configurator | An active billing definition is required | Manage Process Configurators owns missing setup | resolved_configurator |
| IM_EVENT | Compatible invoice event type | Conditional | Configurator BILLING_EVENT child | Verify | Current target | resolve_invoice_event_type | Event compatibility is separate from name resolution | Manage Event Types owns missing setup | resolved_event, derived_adjustment_indicator |
| IM_USAGE | Restriction-specific usage applicability | Yes | Any preparation | Verify | Resolved task evidence and source-backed applicability policy | resolve_invoice_method_usage | Distinguish applicable protection from an evidenced not_applicable outcome | Preserve affected setup; held protected changes need the missing usage evidence | usage_applicability |
| IM_LANGUAGE | Installed and affected languages | Yes | Creation, maintenance or readback | Verify | Current target | resolve_invoice_method_languages | Text and source-language effects need complete comparison | Resolve installed language context; preserve independent translations | language_verification_scope |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Actual pre-upload evidence establishes readiness, with only the expressly declared new-fee date check retained as native_validation_pending; never report it passed here | Read only through selected workflow; no dependency creation |
| Unmet dependency | Complete authoritative read proves requested eligible reference absent | Ask the owning setup task; no automatic creation |
| Ambiguous | Multiple exact identities or conflicting identity/scope evidence exist before eligibility filtering | Clarify scope; never first-match selection |
| Technical blocker | Access, transport, completeness or unsupported-reader failure | Stop affected check; implementation/platform owner resolves |
| Downstream planning | Percent Spent calculation later requires applicable cost plan/budget/forecast readiness | Keep with planning owner; no mandatory plan-type field is invented on the method |
