# Source Application Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and code agreement | Only absent customer-defined rows or exact no-ops under the fixed parent |
| 2 | Batch reconciliation | Any conflict blocks the whole batch; preserve all existing rows |
| 3 | Selected phase and owning preview | For FSM preserve native parent/metadata and create new children; for DFF use the declared REST contract and separate approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Scope | Blocker | | Standard-field update, existing-row disable/end-date/delete/rename, audit inputs, parent/security changes, translations, children other than the declared DFF route, another lookup, project/task import or integration provisioning requested | Refuse affected operation; no partial package | No |
| Code spacing guidance | User decision required | | A code contains spaces and the user has not chosen to retain that exact code or supply a replacement | Strongly recommend underscores with the API/DFF risk warning, without testing/environment details. Accept exact spaced codes for supported FSM work after approval in approved_spaced_codes; that approval does not waive the temporary hold on spaced-code DFF writes. Preserve case; no silent normalization | Yes, with agreement |
| Spaced-code DFF availability | Blocker | inspect_source_application_codes | A spaced code would require a DFF/context write, including after base creation | Hold the whole request before any creation. For a new code obtain an underscore-separated replacement; for an existing code stop without renaming or changing base fields. Do not discard DFF intent or fall back to FSM DFF columns. Exact DFF matches may be no-ops | Only by user correction for a new code |
| Display sequence guidance | Input correction required | | Supplied negative or fractional DisplaySequence has not been replaced by the user's chosen whole-number input | Ask for a positive whole number, for example 10 or 20, without claiming Oracle prohibits negative integers; never round or take absolute values | Yes, user supplies replacement |
| Integration use | Blocker | | Originating system and owner lack exact mapping agreement | Obtain agreement; disposable tests have no downstream handoff | Yes |
| Conflicting existing code | Blocker | inspect_source_application_codes | Any requested code differs in supplied/defaulted standard fields, identity is ambiguous, or create conflicts with existing DFF; explicit update_dff may change only DFF | Block entire batch; never reinterpret create as update | No |
| Exact existing state | No change | inspect_source_application_codes | None when all supplied/defaulted standard and DFF fields match | Exclude matching child rows from import; all matching means ALREADY_CONFIGURED and no ZIP/upload/import | No |
| Duplicate label | Blocker | inspect_source_application_codes | Requested exact Meaning belongs to another code, including another batch row | Agree unambiguous labels before preparing | Yes |
| Parent protection | Blocker | resolve_source_application_parent | Fixed parent missing/not extensible or parent business controls differ | Preserve parent and all controls | No |
| Native protection | Blocker | inspect_source_application_package | Parent missing from native baseline, changed template metadata, unsupported members or any changed pre-existing child row | Preserve original parent/metadata and output only absent child rows; never manufacture source data | No |
| Mixed no-op/new | Required | inspect_source_application_codes | Invalid or conflicting row anywhere in batch | On a valid batch include only new rows and report every no-op explicitly | No |
| Availability | Required | inspect_source_application_codes | Saved code disabled, future-effective or expired for intended use | Report unavailable for immediate use; do not claim integration readiness | No |
| Route preservation | Blocker | | Selected route differs from original record-count/DFF-intent decision, DFF intent discarded, or an error triggers REST/FSM fallback | Preserve route and stop the failed phase | No |
| DFF update scope | Blocker | inspect_source_application_dff_metadata | DFF writes outside exact requested values or live schema; standard mutation disguised as DFF update; unsupported clears or context deployment | Use base-only REST create/save/verify first; only then an explicitly approved DFF PATCH contract | No |
| DFF phase order | Blocker | inspect_source_application_codes | DFF in an initial base POST, or REST DFF submission before the REST/FSM base rows are saved and independently verified, or before separate exact REST approval | Preserve pending intent and wait for verified base state and approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_source_application_parent | Every request | Existing parent and protected business controls | ora_reference_lookups.md |
| inspect_source_application_codes | Every request | Complete code index and preservation baseline | ora_reference_lookups.md |
| inspect_source_application_package | Preparation and captured Task Hook validation | Genuine native schema, original-source mapping and unchanged parent | ora_reference_lookups.md |
| inspect_source_application_dff_metadata | DFF intent only, including before FSM in a hybrid request | Actual deployed segment and context contract | ora_reference_lookups.md |

## Native Create Mapping

| Field | Mapping |
|---|---|
| Parent CSV | Unchanged complete existing parent row from authorized baseline; never fabricate parent values |
| Child parent join | Fixed PJF_PM_PRODUCT_CODE |
| LookupCode and Meaning | Exact validated business strings |
| EnabledFlag | Supplied valid Y/N or disclosed Y for new rows |
| Description, dates, DisplaySequence, Tag | Supplied validated values; ISO dates become YYYY/MM/DD, integer remains exact decimal digits; absent fields become empty new-row cells |
| Audit | Empty new-child cells; no user inputs |
| Native metadata | Original exact-task template bytes; no metadata regeneration by this task. Never add DFF columns |

## Preview Gate

| Condition | Required behavior |
|---|---|
| Valid new batch | Return VALIDATED_FOR_PREVIEW from task validation; original create ZIP may be prepared for Loader, never submitted by the helper |
| operation=validate | Do not create a submission ZIP or upload/import |
| All rows match | Return ALREADY_CONFIGURED; no write |
| Runtime approval | For FSM use the owning Data Loader live session and its contextual preview/approval; no duplicate task approval, private core call or saved approval replay; REST requires its own exact approval under the declared DFF branch, never as an error fallback |
| Business completion | Requires all selected base and DFF phases, per-code independent readback and preservation. Acceptance/preparation/Run Book state alone is insufficient |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRCAPP.DESIGN | step | 60 | design_enforcement | allowed->SRCAPP.PREVIEW;already_configured->SRCAPP.NO_CHANGE;issues->SRCAPP.ISSUES | SRCAPP.DEPENDENCIES | stop | Apply policy to the whole batch and classify no-ops before preview |
