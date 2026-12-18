# Manage Intercompany Balancing Rules: input validation

Native entity mandatory fields are not all mandatory user CSV input. Target-derived keys and native-generated dates/IDs are separate. See ../references/execution-guide.md for exact import semantics.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Explicit create intent on every row | Request missing intent and reject edits, clears, end-dating and deletes | Run validate_balancing_rule_create on every row before lookup, including native package requests. Reject only the affected record for row-local blockers | Always |  |
| Task package | Same-task native target export and task metadata | Block preparation; use shared exporter | Match task code, business object and exact CSV member; preserve native headers and metadata | Every prepared package | resolve_balancing_package |
| Business choices | DrSegments and CrSegments resolved using the FROM chart of accounts; from/to scope identified as COA, ledger, legal entity or balancing segment value. Ledger required for ledger, legal entity and BSV levels. Legal entity level requires both identities and at least one specific entity. BSV level requires both BSVs and not both All Other. Journal source/category mode or intercompany transaction-type mode must be consistent. | Report missing business choice; derive references but never invent choices | Use target lookup evidence and verified native defaults | Create | resolve_balancing_references |
| Existing rule check | Complete same-scope target export | Block incomplete or ambiguous comparisons | Compare every resolved native key against the export and all other proposed keys | Every create | resolve_balancing_baseline |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Package integrity | Use shared ZIP safety validation plus task-specific member identity; reject malformed CSV, duplicate headers, swapped tasks and header-only import; exclude parseable wrong-width records individually | Every package | resolve_balancing_package |
| Segments | Accept native LF or explicitly selected delimiter; direct split without trimming values, preserve zeros and empty pieces. Verify target segment order and physical SEGMENTn slots, serialize all 30 slots with trailing LF using a CSV writer. Reject count mismatch and missing required segment values | Every supplied account | resolve_balancing_references |
| Friendly reference | Exact unique scoped target match; all supplied names, identifiers and codes must agree. No cross-environment numeric ID reuse | Any supplied or derived reference | resolve_balancing_references |
| Existing key | Classify the entire normalized batch first with prepare_create_rows. Skip verified exact repeats and reject only the conflicting input records | Every create | resolve_balancing_baseline |
| Dates | In the same batch check, validate only the returned new rows against all competing baseline intervals and earlier new rows. Reject reversed dates and inclusive overlap. A null end is unbounded | New rows after repeat filtering | resolve_balancing_baseline |
| Code labels | Use exact supported native codes or inspected English meanings in reference guide; target metadata must confirm version compatibility. Unknown/localized label requires exact target mapping; do not fuzzy match | Additional options code supplied | resolve_balancing_references |
| Effective row preflight | Use ../../scripts/business_rules.py for available native account cells and business choices. Defer checks that require unresolved identifiers, defaults or baseline intervals to the design gate | Every create |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBR.VALIDATE_INPUT | step | 1 | validate_input | valid->ICBR.RESOLVE_REFERENCES;blocked->ICBR.ERROR | none | stop | Every submitted row requires explicit create intent |

## Executable input checks

Evaluate validate_accounts on DrSegments and CrSegments, validate_scope with resolved rule level and ledger/entity/BSV endpoints, and validate_source_mode on resolved journal/type identities. Use prepare_create_rows with target-resolved conflict scopes and effective dates before packaging. Keep native-default or unresolved target checks pending until evidence supplies their inputs. [Preparation helper](../../scripts/business_rules.py)
