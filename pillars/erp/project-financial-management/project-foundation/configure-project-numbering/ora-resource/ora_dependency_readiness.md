# Project Numbering Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current parent | Resolve the existing selected-target configuration |
| 2 | Saved default and overrides | Establish complete current state and preservation evidence |
| 3 | Requested determinant | Resolve one eligible target identity for each requested row's dimension, including inactive dimensions |
| 4 | Candidate number | Establish the applicable financial-project candidate conflict result |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJN_PARENT | Existing configuration parent | Yes | Every change | Verify | Current validated native numbering export | find_numbering_configuration | Preserve the saved active basis unless an explicit confirmed change requests another supported basis | Technical retrieval belongs to the implementation owner | Exact parent key, native row and dimension |
| PJN_BASELINE | Complete default and overrides | Yes | Every change or no-change comparison | Verify | Current validated whole-task native export | find_numbering_details | Match the unique existing default for update_default, match override identities and preserve unrequested state across dimensions | An absent or ambiguous default blocks update_default; do not create a replacement or infer absence from failed retrieval | Exact default key/name, details, automatic pairs and preservation digest |
| PJN_PROJECT_UNIT | Eligible Project Unit | Conditional | Project Unit override | Lookup | Selected target | resolve_numbering_project_unit | Exact determinant and current eligibility | Supply a business discriminator only when several verified identities remain | Target identity, exact name and eligibility |
| PJN_BUSINESS_UNIT | Eligible Business Unit | Conditional | Business Unit override | Lookup | Selected target | resolve_numbering_business_unit | Projects-enabled current-effective target unit | Implementation owner resolves route/scope gaps | Target identity, exact name and eligibility |
| PJN_PROJECT_TYPE | Project Type | Conditional | Project Type override | Lookup | Selected target | resolve_numbering_project_type | Match the correct type without unit predicates | Preserve the supplied type name while retrieval is unresolved | Target identity and exact name |
| PJN_BU_MEMBERSHIP | Project Accounting membership | Conditional | Business Unit override | Verify | Fresh owning Project Accounting task export and unique BU receipt | verify_numbering_bu_membership | A financial BU alone does not establish numbering eligibility | Implementation owner obtains/correlates the owning evidence | Current membership proof for the resolved BU |
| PJN_CANDIDATE | Supplemental financial-project candidate check | Conditional | Resulting Automatic candidate | Verify | Declared financial-project reader | find_numbering_financial_candidate | Reject a known exact collision; unavailable global coverage follows PJN-POL-001 only | Report verified conflict or disclose deferred coverage; never invent an all-project no-conflict result | Visible conflict or explicit deferred_to_fusion disposition |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required authoritative evidence is complete and current | Continue dependent checks |
| Lookup | Supplied business reference needs resolution | Only its declared read-only resolver |
| Blocked | Required lookup, scope, eligibility or persistence evidence is unresolved | No dependent change; independent checks may continue |
| Not assessed | Upstream failure prevents a meaningful dependent assessment | No fabricated pass, no inferred invalid reference |
| Deferred to Fusion | Supplemental candidate coverage only, under PJN-POL-001 | Continue with explicit nonblocking disposition in the immutable preview; determinant, pair, native-baseline and other mandatory failures still block |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PJN.DEFAULTS;issues->PJN.ISSUES | PJN.LOOKUPS | stop | Require all applicable mandatory dependency evidence. Only the supplemental candidate check can have the explicit PJN-POL-001 deferred disposition; preserve distinct reference outcomes |
