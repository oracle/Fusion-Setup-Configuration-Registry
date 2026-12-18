# Manage Benefit Providers Design Enforcement

| Gate | Applies when | Blocking condition | Required outcome |
|---|---|---|---|
| Business object | Every HDL source | Root object is not `Organization` | Stop; do not substitute another object or execution route. |
| DAT sections | Every generated DAT source | `OrgInformation` is present as a `METADATA` or `MERGE` section | Exclude the section; this task permits only `Organization` and `OrgUnitClassification`. |
| Classification shape | Create or update classification is required | Required rows are absent or do not use ClassificationName=Benefit Provider | Apply the fixed name in both applicable rows; do not request ClassificationCode. |
| Classification name | Create or update DAT is authored | Any authored ClassificationName differs from Benefit Provider | Reapply the fixed name and disclose replacement of conflicting input; do not request ClassificationCode. |
| Location mapping | Create or update DAT is authored | Location values are a mixed/partial pair, names are emitted instead of codes, or derived values do not come from one exact effective-dated LOV match | Stop and correct the input or mapping. Explicit complete code pairs must be used as-is. |
| Status | OrgUnitClassification is authored | Omitted status was not defaulted to `A`, or supplied status is invalid | Apply the default or stop for correction. |
| Supplied HDL keys | Update or inactivate | Required keys or effective-date intent are missing or invalid | Stop for missing or invalid input; do not check application row existence. |
| Source integrity | Before preview | Source differs from current metadata or contains unsupported sections/attributes | Stop and regenerate or correct the source. |

Only passed mandatory design gates and completed advisory decisions can move to
immutable archive preparation and the Core Data Loader approval workflow.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Mandatory preflight | Complete input, metadata, supplied HDL keys, dependency, defaulting, and source-integrity checks above. |
| 2 | Name recommendation | For Create or an edit explicitly changing Name, check uniqueness only within user input; present the recommendation and record Apply, Keep as configured, or Skip. |
| 3 | Revalidation and warning | Revalidate exact changes selected by Apply, recheck input uniqueness, and obtain acceptance of any unacknowledged final warning. |
| 4 | Loader handoff | Pass final values and decision evidence to core.data-loader for immutable artifact validation, preview, and its separate approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create, or edit explicitly changes Name | Advisory warning | | Only a pending decision or unacknowledged final warning pauses handoff; duplicate names within user input do not block load after an explicit decision and warning acceptance | Suggest a unique name using user-supplied alternatives or an explicitly supplied naming convention; do not invent naming patterns or business values | Apply only exact displayed selected values and recheck them; Keep as configured and Skip retain submitted values |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify Manage Benefit Providers, operation, affected logical organization and submitted row references, and Name. |
| Current state | Show submitted and resulting names and conflicting input rows. For an edit show the current name when supplied; disclose unavailable current state. |
| Why the recommendation is shown | Explain that names should be unique and show the duplicate evidence within user input only. Do not claim application-wide uniqueness. |
| Resolved context | Show selected environment, operation, exact edited-target context when applicable, input comparison scope and result, and safe evidence references; explicitly state that no application name-uniqueness lookup is used. |
| Exact recommended changes | Show each affected row's original Name and exact proposed Name, including every corresponding OrgUnitClassification OrganizationName reference change, with its input uniqueness check. Use only user-supplied alternatives or an explicitly supplied naming convention. If no supported candidate exists, request one and check it before offering an executable Apply; Keep as configured and Skip remain available. |
| No change has been made | State exactly: No change has been made. Show this before the initial decision; after Apply disclose staged input changes and that application changes still require loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Apply stages only exact proposed values shown and selected, then rechecks them. Keep as configured and Skip retain submitted values and permit acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
|---|---|
| Applicability | Create or edit explicitly changes Name. Edit means Update. Skip unchanged-name edits, inactivate without a rename, and sample-only requests. Do not infer a rename from a missing current name. |
| Input-only uniqueness | Compare exact resulting Name values across submitted logical organizations, including unchanged rows that can conflict with an applicable create or rename. Repeated Organization and OrgUnitClassification rows for the same logical organization are one name, not duplicates. Do not trim, case-fold, silently rename, or query application records for uniqueness. A single submitted organization has no input conflict; this proves nothing about application names. |
| Supported proposal | Check a user-supported candidate against all resulting submitted organization names before showing it as input-unique. Never offer an unspecified Apply or synthesize a suffix, pattern, or business value. |
| Persisted decision | Record the displayed recommendation, exact proposed changes, original and resulting values, rule, affected rows, operation, environment, selected decision, safe evidence references, and explicit warning acknowledgement in the invoking project's decision/run record, respecting redaction rules. |
| Apply | Stage only exact displayed selected Name values and synchronize the corresponding Organization Name and OrgUnitClassification OrganizationName references for that same logical organization. Revalidate changed values against current metadata, required fields, lengths, delimiters, supplied HDL keys, and source integrity; recheck input uniqueness. Rebuild and validate any changed immutable artifact through core.data-loader. Do not change other organizations or business fields. A new proposal requires a new decision. |
| Keep as configured or Skip | Retain submitted values and record the decision. Permit explicit acceptance of the displayed warning before loader preview. The decision itself counts as acknowledgement only when the exact warning was displayed and acceptance was explicit. |
| Final evidence and resume | Compare the final warning's rule, affected logical organizations/rows, operation, environment, supplied HDL keys, resulting names across the submitted input, comparison scope, and conflict evidence against the acknowledged evidence. Refresh changed evidence. Reuse matching acknowledgement; show a fresh warning only for final evidence not already acknowledged. |
| Still failing after Apply | Allow an explicit decision and acceptance of the final duplicate warning to continue. Another Apply starts a new persisted decision and validation pass; never auto-adjust again. |
| Loader boundary | Complete recommendations, decisions, revalidation, and final warning acknowledgement before Core Data Loader handoff and preview. Best-practice failure alone does not block the load after an explicit decision. Mandatory schema, supplied HDL keys, dependency, and artifact checks still apply. No recommendation decision authorizes upload/initiation or replaces or duplicates core.data-loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_PROVIDER.ENFORCE_DESIGN | decision | 40 | design_enforcement | compliant->BEN_PROVIDER.REVIEW_NAME;blocked->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.APPLY_DEFAULTS | stop | Enforce mandatory gates above; name uniqueness remains advisory and input-only |
| BEN_PROVIDER.REVIEW_NAME | decision | 42 | design_enforcement | clear->BEN_PROVIDER.RECHECK_DECISION;apply->BEN_PROVIDER.RECHECK_DECISION;keep->BEN_PROVIDER.RECHECK_DECISION;skip->BEN_PROVIDER.RECHECK_DECISION;pending->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.ENFORCE_DESIGN | stop | Evaluate applicable input-only uniqueness; display the Recommendation Presentation Contract and persist exact proposal and decision; clear only when not applicable or no recommendation fails |
| BEN_PROVIDER.FINAL_WARNINGS | decision | 46 | design_enforcement | clear->BEN_PROVIDER.GATE_EXECUTION;acknowledged->BEN_PROVIDER.GATE_EXECUTION;pending->BEN_PROVIDER.HANDLE_ISSUE | BEN_PROVIDER.RECHECK_DECISION | stop | Recheck final input uniqueness after revalidation and require acceptance only of final warning evidence not already acknowledged; duplicate names can proceed after explicit decision and acknowledgement; another Apply starts a new persisted pass |
