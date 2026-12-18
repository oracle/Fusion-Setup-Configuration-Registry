# Revenue Category Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Reconcile business intent | Exact create/no-op or explicit customer update |
| 2 | Protect native scope | Preserve parent, metadata, omitted fields including omitted Tag, and unrelated rows |
| 3 | Confirm native compatibility | Require the genuine task-native contract and current source compatibility before preview/import |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Blocker | inspect_revenue_category_codes | Existing exact code differs on supplied/defaulted values | Stop; never use native upsert to overwrite it | No |
| No-op | No change | inspect_revenue_category_codes | None only when all supplied/defaulted values match and every other applicable rule passes | Report ALREADY_CONFIGURED; exclude row; all matching means no ZIP/import | No |
| Update | Blocker | inspect_revenue_category_codes | Missing/multiple code, either CreatedBy or LastUpdatedBy equals SEED_DATA_FROM_APPLICATION, or either provenance marker is unknown | Preserve row; only confirmed customer non-key fields may change | No |
| Labels | Blocker | inspect_revenue_category_codes | Proposed exact Meaning belongs to another code in final batch/current state | Agree a unique label; no silent suffix, casefold or label replacement | Yes, user correction |
| Native preservation | Blocker | inspect_revenue_category_package | Parent/metadata changed, unrequested row or any omitted business field (including omitted Tag) differs | Preserve original parent/metadata and merge only explicit supported update fields | No |
| Scope | Blocker | | Delete/recode/seeded mutation, parent/security/module change, translation, extension | Hold whole request; no alternative writer | No |
| Explicit optional clears | Blocker | inspect_revenue_category_package | Clear request lacks explicit per-record clear_fields intent, names a field outside Description/Tag/StartDateActive/EndDateActive/DisplaySequence, conflicts with a replacement, or is not an update | Apply only the native optional-field clear contract; preserve all omissions; verify empty saved values and unrelated state after import | Yes, explicit business intent |
| Code naming | Blocker | | New customer code starts with reserved ORA_ prefix or violates an identified target naming/profile rule | Obtain a compliant exact code; never silently rename | Yes, user correction |
| Spaces in code | User decision required | | Requested code contains spaces and no explicit user decision to retain that exact code is recorded in approved_spaced_codes | Strongly recommend an underscore-separated replacement and ask to confirm the revised code; warn about possible API access/update problems without testing/environment details. Do not offer keeping spaces in the initial nudge. If the user explicitly insists, record the exact decision before populating approved_spaced_codes; accept it for supported work, never silently normalize or rename an existing code. This acknowledgment is not load approval or an Oracle-wide spaces prohibition | Yes, explicit user decision |
| Display sequence guidance | Input correction required | | An explicitly supplied negative DisplaySequence has not been replaced by the user's chosen whole-number input | Ask for a positive whole number such as 10 or 20 and wait before preview; never round, take absolute values or invent a replacement. Zero remains accepted for parity with Source Applications. This is skill policy, not an Oracle prohibition on signed integers; preserve an omitted existing negative sequence | Yes, user supplies replacement |
| Merged dates | Blocker | inspect_revenue_category_codes | Effective start is later than effective end when both are nonnull after merging supplied and stored fields | Correct the supplied dates; equality is allowed; never invent a date | Yes, user correction |
| Native contract compatibility | Blocker | inspect_revenue_category_package | Selected required sources lack genuine successful acquisition (populated baseline normally; separate template only when explicitly selected), or target/task/release, members, headers or native field mapping do not match the verified contract in references/native-fsm-contract.md | Stop on the specific acquisition or compatibility failure. Supported customer create/update batches, including Tag and omitted-field preservation, require no separate qualification record or per-request SME acceptance | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_revenue_category_codes | Every request | Complete exact state, labels and provenance | ora_reference_lookups.md |
| inspect_revenue_category_package | Native preparation/Task Hook | Genuine native shape and original-source preservation | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| REVCAT.DESIGN | step | 60 | design_enforcement | allowed->REVCAT.PREVIEW;already_configured->REVCAT.NO_CHANGE;issues->REVCAT.ISSUES | REVCAT.DEPENDENCIES | stop | Enforce whole-batch policy and verified native-contract compatibility |
