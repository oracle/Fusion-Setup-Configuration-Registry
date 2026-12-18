# Project Numbering Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Match intended row | Distinguish default, new override, existing override and parent dimension change |
| 2 | Check effective state | Evaluate method-specific final values and current references |
| 3 | Check conflicts | Evaluate automatic pair uniqueness and the financial-project candidate check separately |
| 4 | Check native operation scope | Apply the existing-default or override create/update contract, including Method transitions and declared empty cells; retain the separate unqualified transport boundaries |
| 5 | Confirm parent impact | For an actual explicit Configure By change, explain the exact target and downstream applicability and obtain current customer confirmation |
| 6 | Produce proposal | Retain exact requested effect and preservation evidence for the owning Loader workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every change | Blocker | find_numbering_configuration | Parent missing, ambiguous or unverified | Resolve and reuse the existing parent; initialization of a default detail is a separate product behavior | No automatic replacement |
| Override create/update | Blocker | find_numbering_details | Duplicate determinant, ambiguous row identity or incorrect create/update classification | An existing determinant is not a new override: compare for ALREADY_MATCHES or obtain explicit update intent. A new override requires proven absence in complete state | No silent operation change |
| Detail-only overrides across dimensions | Blocker | find_numbering_configuration | The proposed override package includes a parent data row or an otherwise held operation | Preserve saved Configure By with a header-only parent. Validate each row by its own dimension and keep mixed active/inactive rows together. Different valid dimensions alone do not block or require a waiver | No parent mutation or dimension switching |
| Automatic final row | Blocker | find_numbering_details | Another detail has the same Prefix and Next Number pair | Obtain a nonconflicting requested pair; Next Number alone is not universally unique across prefixes | No automatic renumbering |
| Automatic final candidate | Blocker | find_numbering_financial_candidate | A verified exact financial-project candidate conflict exists | Report PJN.CANDIDATE_USED with verified scope. Unavailable supplemental global coverage follows PJN-POL-001 and remains Not assessed, never a fabricated no-conflict result | No automatic counter adjustment |
| Configure By change | Blocker | find_numbering_details | A supported explicit target differs from the saved parent but downstream-impact confirmation is missing, declined, on hold or bound to different effects | Return PJN.CONFIGURE_BY_CONFIRMATION_REQUIRED and request explicit customer confirmation of the complete impact proposal. Only after confirmation may the existing parent SourceCode change; normal Loader approval still applies | Only the explicitly confirmed supported target |
| Configure By impact proposal | Blocker | find_numbering_details | The customer proposal omits selected environment, saved/requested basis, default fallback or which existing/requested rows become applicable or inactive | Explain that the basis controls future numbering and existing project numbers are unchanged. Business Unit, Project Unit or Project Type activates that dimension; None uses the existing default only. All stored rows and unrequested default values remain preserved. Keep native keys and binding hashes in the internal evidence; present business names and effects to the customer | No inferred row reset, removal or counter change |
| Confirmation binding | Blocker | find_numbering_configuration | Confirmation is inferred from the initial change request, silence, a prior test waiver or an unrelated environment/basis; or the target, preserved baseline, normalized request or reviewed row effects changed | Retain the actual explicit response and proposal identity, including baseline/request bindings, through the owning project workflow. Reuse only an unchanged target/effect-bound confirmation. Prepare all read-only checks and the reviewable proposal before asking; no repeated business confirmation for identical effects | Renew confirmation only for changed effects; a hold/decline stops the entire combined request |
| Already-matching parent | Blocker | find_numbering_configuration | A parent row or impact confirmation is requested when the fresh saved basis already equals the explicit target | Omit the parent row and assess remaining requested details. Return ALREADY_MATCHES only when the complete requested state matches; otherwise use the ordinary detail-only path | No unnecessary parent write or impact question |
| General default update | Blocker | find_numbering_details | The existing default is missing or ambiguous; the complete effective row violates its input/defaulting contract; a new default/parent is created; or unrequested overrides or Configure By are changed | Apply valid Method, manual Type, Prefix and Next changes to the exact existing default key. Both Method directions use the declared default native contract and need no operation-scope waiver. Preserve all unrequested fields/rows and the parent unless a separate explicit parent operation passes its confirmation gate | Requested fields plus required Method-dependent resets only |
| Default update effects | Blocker | find_numbering_configuration | The proposal hides current/intended default fields, dependent clears, preserved Configure By or the default fallback's future-project effect | Disclose these effects in normal Loader review/approval. Updating the default does not activate another dimension or require a dimension-only waiver. An already-matching whole request returns ALREADY_MATCHES without an import | No extra mutation or silent valid-row subset |
| Unqualified transport encoding | Blocker | find_numbering_details | Any operation requests explicit null/special-null encoding, omitted native columns or a clear outside the declared empty-cell contract | Return PJN.OPERATION_UNQUALIFIED for that exact transport boundary. Qualified Method transitions and explicit empty Automatic Prefix cells in any supported dimension need no operation-scope waiver | No inferred transport encoding |
| Ordinary default or determinant operation | Blocker | find_numbering_details | Required native key/schema, determinant identity/eligibility, complete preservation state or selected-operation final values are missing or inconsistent | Prepare exact native rows only after all mandatory evidence passes; default updates require one existing default and cannot create a new default or parent | Only explicit managed-field changes and declared dependent resets |
| Multi-row change | Blocker | find_numbering_details | Any row lacks required evidence, duplicate requested SourceCode plus DeterminantName keys or resulting automatic pairs conflict, any row requires an otherwise held operation, or an actual parent change lacks current impact confirmation | Validate every item before one immutable package; retain each detail's dimension and original order. Preserve saved Configure By unless its explicit change is confirmed; include that one parent row with all requested details. Native per-row effects and independent readback determine the actual result | No silent valid-row subset, repeated basis switching or atomic rollback promise |
| Concurrent update or uncertain earlier outcome | Blocker | find_numbering_details | Stale baseline, changed counter or unresolved prior submission | Reconcile through the owning workflow and fresh reads; an old preview cannot approve a changed proposal | No blind retry |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_numbering_configuration | Every change | Existing parent and current dimension | ora_reference_lookups.md |
| find_numbering_details | Match, preservation, conflict and operation qualification | Complete default/override state | ora_reference_lookups.md |
| find_numbering_financial_candidate | Automatic candidate | Known exact financial-project conflict or explicit bounded supplemental deferral | ora_reference_lookups.md |

Numbering setup success is separate from subsequent project allocation. The
allocator can skip used candidates and independently commit its counter; later
project failure can leave a numbering gap. Same-prefix range overlap is a
separate downstream conflict. Counter reclamation callers and concurrency
remain unqualified; this task does not promise gap-free allocation or reset a
counter as recovery.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJN.DESIGN | step | 50 | design_enforcement | satisfied->PJN.GATE;issues->PJN.ISSUES | PJN.DEFAULTS | stop | Evaluate the intended final business state and all applicable operation, conflict and preservation gates |
