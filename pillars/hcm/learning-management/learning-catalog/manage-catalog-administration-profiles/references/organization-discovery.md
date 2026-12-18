# Organization reference discovery

## CAP intake discovery

Use this declared read-only branch when a user asks for organization-derived CAP
boundaries as well as explicit lookup/list requests. The offline `intake` action
accepts `kind` (country/department/business_unit/legal_employer), optional explicit
`groups`, `source` and boolean `offline`. The agent interprets the business request
and records its source; the helper does not guess meaning from arbitrary prose.
Supplied groups route to proposals as business labels without required matching.
An understood kind without groups routes to discovery; unknown boundaries ask a
question. `intake` does not read configuration, authenticate, fetch or authorize.

Before `discover --execute-read`, establish the selected project, configured
confirmed target and authorization for this shared read branch. Retrieve candidates
and ask which groups apply before `propose` with their exact selected IDs. A global
country LOV never certifies where the customer operates. Offline requests plan the
branch or use supplied groups only. Missing target/project, partial results or
ambiguous scope stop with the existing diagnostic and next action; no browser or
direct-REST substitute. Discovery/selection never authorizes CAP creation.

From repository root, pass interpreted input on stdin:
`python3.11 <skill>/scripts/cap_organization_discovery.py intake`.
Example: `{"kind":"department","source":"user-request:1","offline":true}`.

Use scripts/cap_organization_discovery.py for CAP country, department, business-unit
or legal-employer choices. This is reference discovery, not a tenant operating-footprint
certification. Existing cap_organization_intake.py remains the strict adapter for
separately established customer-operating evidence; never relabel a global LOV to
bypass that contract. No dependency on another pillar's implementation.

## Contracts

All resources use shared standard REST GET at /hcmRestApi/resources/11.13.18.05/.
Documentation defines the schema; returned row types/required fields are validated
before use. No guessed describe, synchronization, finder or mutation is performed.

| Kind | Resource | ID / display | Eligibility and context |
|---|---|---|---|
| country | hcmCountriesLov | TerritoryCode / CountryName | ObsoleteFlag boolean false; true excluded |
| department | departmentsLov | OrganizationId / Name | Status A eligible, I excluded; unknown blocks; SetCode, EffectiveStartDate/EndDate retained |
| business_unit | hcmBusinessUnitsLOV | BusinessUnitId / Name | Status A eligible, I excluded; unknown blocks |
| legal_employer | legalEmployersLov | OrganizationId / Name | Available reference from server-default date-effective LOV; dates and LegislationCode retained; no invented active status |

IDs remain lossless strings; positive integer JSON IDs are normalized without floats.
No business eligibility or functional grant is inferred from reference availability.
No explicit date override: display server-default effective date and requested/default
language limitations. Current records are not a transactional snapshot.

Public Oracle GET references:
- [Countries](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-hcmcountrieslov-get.html)
- [Departments](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-departmentslov-get.html)
- [Business units](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-hcmbusinessunitslov-get.html)
- [Legal employers](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-legalemployerslov-get.html)

## Workflow and commands

From repository root, run `python3.11 <skill>/scripts/cap_organization_discovery.py
discover --project-root <existing-project>` with JSON on stdin. Fields: kind,
environment, host, confirmed_host, optional supported read headers and optional
exact name. Readiness checks the compiled organization branch, shared configuration
and any existing project Run Book target; it never requires creating a Run Book.
Add --execute-read only for an authorized read. Shared authentication and transport
are unchanged; no alternate HTTP client or cross-host fallback.

All pages are read within100/page20pages2000rows120seconds. An exact name is matched
locally after enumeration, without SQL-like interpolation. Missing and ambiguous
matches are explicit; a partial scan cannot establish absence/uniqueness. Large LOVs
may need a future qualified server search; do not claim complete results when bounded.
Retain excluded choices for accounting; do not automatically select them. Duplicate
names remain separate IDs; show department set or employer legislation/date context.

For an already specified exact name that uniquely resolves to an eligible choice,
reuse that selection without asking again. Otherwise ask which groups to use.
Never silently create CAPs for every country. The local `propose` action accepts
evidence, selected_ids, environment, host, source. Require complete error-free evidence
and1..100 distinct eligible IDs. Duplicate selected labels require reviewed distinct
content-group names through the normal proposal flow; do not silently merge or invent
ownership. The result's scope is user_selected_reference_values and write_eligible=false.
No stale discovery result is write readiness; existing CAP preparation rechecks its
own target/identity/duplicates and obtains exact immutable approval separately.

Keep raw organization response/proposal data only in approved private storage as
required by repository privacy rules. Project records contain sanitized counts,
status and evidence references, never worker rosters, addresses or authentication.
Errors remain input/catalog/auth/transport/timeout/persistence failures, not zero data.
No role grants, contributor mapping, organization creation or background synchronization.
