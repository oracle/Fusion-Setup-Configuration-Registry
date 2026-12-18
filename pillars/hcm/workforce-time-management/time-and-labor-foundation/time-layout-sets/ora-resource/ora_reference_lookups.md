# Time Layout Sets Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_environment_release_support | A Time Layout Sets request starts | Exact target environment | Use shared.baseline-assessment.topology-manager.environment-info to retrieve environment_version_details | releaseVersion, releaseName, lastShippedReleaseVersion, and lastShippedReleaseName when available | Compare the returned current release to 27A. A release before 27A is unsupported; 27A or later permits REST-capability evaluation; absent or uncomparable release details require REST-capability evaluation. | Release support result and release evidence | When the release is before 27A, stop and display the exact Unsupported release message from ora_error_handling.md Disclosure Rules. When release details are absent or uncomparable, do not infer support; continue only to the REST-capability evaluation. |
| verify_time_layout_sets_feature_enabled | Every request after the release gate permits continuation and before capability metadata, layout search, reuse comparison, validation, preview, approval, or provider handoff | Exact ProfileOptionName ORA_HWM_ADMIN_LAYOUTSET_UI_ENABLED, target environment, and authenticated current user | Delegate to /workforce-time-management/time-and-labor-common/manage-profile-options using skill hcm.workforce-time-management.time-and-labor-common.manage-profile-options; its core.fusion-api.apps-common.profile-options foundation reads effective profileValues first and, only when that effective value is unavailable, the exact siteProfileOptionValues child for the same ProfileOptionName | Exact profile definition and enabled configuration, effective authenticated current-user value, provider-verified business meaning, and exact site-level ProfileOptionValue only when needed | Require the exact ProfileOptionName ORA_HWM_ADMIN_LAYOUTSET_UI_ENABLED and effective current-user value of Enabled. When the effective value is unavailable, accept only an exact site-level ProfileOptionValue of Y for the same option. An explicitly disabled effective value blocks even if the site value is Y. Do not accept a product-level value, another option, another user, or an unverified value; use the provider-verified display label without inventing one. | Verified availability, evidence source (effective current user or exact site-level fallback), environment, and current-user binding | Return not_enabled for a verified disabled effective value or disabled site fallback; unavailable for missing/ambiguous option or unresolved allowed evidence; failed for provider/auth/transport errors. Stop before task activity and show: “Time Layout Sets can’t continue because its administrator layout-set feature isn’t enabled or could not be verified. Ask your Time and Labor administrator to enable it for your user or verify its site-level value, then start a new session. This task doesn’t change profile options.” Never change the option or substitute another provider. |
| resolve_time_layout_sets_rest_capability | The release is 27A or later, or environment release details are unavailable | Exact target environment and business object timeLayoutSetsV2 | Use core.data-loader to resolve the exact target's registered Data Loader business object and generate or validate its current metadata workbook | Registration identity, supported operation metadata, and current workbook availability | Require exactly one current usable registration for timeLayoutSetsV2 | Confirmed REST route and current metadata evidence | Treat absent, inaccessible, ambiguous, malformed, or unusable capability as blocked. Do not select an FSM or direct REST alternative. |
| search_time_layout_sets_by_criteria | Search, update, or delete; also the read contract reused by compare_create_time_layout_sets | Every user-provided business attribute for search, update, or delete | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeLayoutSetsV2/ with the fields needed for supplied parent attributes and TimeLayoutSetId,Name, following every response page until the collection is exhausted; follow each returned canonical link and supported child link for detail evaluation | Requested parent attributes, TimeLayoutSetId, Name, and supported child attributes | For search, update, and delete, require every supplied attribute to match. Match supplied Name case-insensitively by contains and other supplied attributes by normalized exact business-value comparison. Create comparison uses the separate Create Reuse Comparison rules. | Sanitized business values; complete selected current aggregate snapshot and persisted numeric IDs for update or delete | No candidate: state no match. Multiple candidates: show matches and request selection. Incomplete pages, required details, or links block search, update, and delete; do not infer item keys or use create-only correlations. Only create reuse comparison has the declared nonblocking exception. |
| compare_create_time_layout_sets | Every create request after required lookup resolution and defaulting | Explicitly user-supplied criteria captured before defaulting, target environment, and prior choice for the unchanged criteria when present | Use the collection and returned canonical/child GET contract of search_time_layout_sets_by_criteria; evaluate supplied business reuse criteria across all pages independently of the requested new Name; check exact-name conflicts separately; read children only for explicitly supplied child criteria | Only business values needed to evaluate the explicitly supplied criteria | Apply Create Reuse Comparison; require all supplied criteria to match without claiming full configuration equivalence. | Verified candidates, differences, name conflicts, coverage limitations, complete/partial/no-match/inconclusive outcome, and pending choice | Offer verified complete matches for explicit choice; partial or no match continues creation. Incomplete reuse reads are inconclusive and nonblocking; disclose possible duplicates. Required new-layout validations remain blocking. |
| resolve_default_time_card_fields | A new Time Entry Layout has one or more selected Time Consumer Sets | timeConsumerSetCode composed from the selected codes with trailing semicolons; enableProjectTeamMembershipFlag Y only when Project Team Membership is selected | POST {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeLayoutSetsV2/action/getDefaultTimeCardFields with application/vnd.oracle.adf.action+json | result.timeCardFields | Require a nonempty returned collection and retain each TimeCardFieldTemplateId, Name, Label, and Description in response order | Generated timeCardFields rows linked to the new Time Entry Layout, with DisplaySequence beginning at 1 in response order | Stop; do not infer field rows or reuse fields generated for a different consumer selection |
| resolve_time_card_field | Time-card or dependent field is selected | Exact field name; TypeFilter S,M | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeCardFieldsLOV?finder=findByWord;TypeFilter="S,M" | TimeCardFieldId, Name, Label, Description | Require one exact Name match | TimeCardFieldTemplateId, Name, Label, Description | Block; no partial match |
| resolve_time_category | Custom total is selected | Exact category name | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeCategoriesLOV | TcatId, TcatName | Require one exact TcatName match | TimeCategoryId and Name | Block; do not invent ID |
| resolve_default_time_card_layout_totals | A new layout is prepared, including when custom totals or edits to default-total properties are supplied | Empty JSON object {} | POST {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeLayoutSetsV2/action/getDefaultTimeTotalsHoursCategories with Content-Type application/vnd.oracle.adf.action+json | Returned default timeTotalsHoursCategories rows | Require a nonempty returned totals-row collection | Generated timeTotalsHoursCategories rows for the prepared source | Stop; do not treat an empty or unusable response as default totals |
| resolve_button_set | Button Set is selected | Exact Button Set name; TypeFilter W | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeCardFieldsLOV?finder=findByWord;TypeFilter="W" | TimeCardFieldId, TimeCardFieldAlternateNameId, Name | Require one exact Name match | ButtonSetId = TimeCardFieldId; ButtonSetAlternateId = TimeCardFieldAlternateNameId for the dependent Button LOV only | Block; no partial match |
| resolve_web_clock_button | Button is selected | ButtonSetAlternateId and exact Button name | GET {FA_HOST}/hcmRestApi/resources/11.13.18.05/webClockButtonsLOV?q=ButtonSetId={ButtonSetAlternateId} | ButtonId, ButtonName, EventCode, EventMeaning | Require one exact ButtonName in the selected set | ButtonId, ButtonName, EventCode, EventMeaning | Block; do not cross Button Sets |
| resolve_button_sequence | Button Sequence is selected or defaulted | lookupType ORA_HXT_LAYOUT_SET_BUTTON_SEQ | hcm.workforce-time-management.time-and-labor-common.manage-common-lookups routes core.fusion-api.apps-common.lookups through manage-lookups | Current state, product-recommended comparison evidence, validation result, provider gap | Pass lookupType ORA_HXT_LAYOUT_SET_BUTTON_SEQ unchanged to the provider | ButtonLogicCode and provider validation evidence | Stop when provider returns a gap; do not construct a Common Lookup request or substitute another lookup type |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| REST capability evaluation | Run only after the environment release gate permits capability evaluation and verify_time_layout_sets_feature_enabled has passed. Use core.data-loader to confirm one exact usable current timeLayoutSetsV2 registration and metadata workbook. Never infer capability from the static task manifest, a prior workbook, or a release label. |
| Read-only lookup | Use approved REST access and retain sanitized evidence and match count. |
| Default totals action | Send {} with Content-Type application/vnd.oracle.adf.action+json as a standalone read-semantic POST; do not include it in an ADF batch or retry an unusable response. |
| Default fields action | Send exactly the selected consumer-set code and Project Team Membership flag as a standalone read-semantic POST. Link every returned field row to the new Time Entry Layout, preserve the returned template ID, name, label, and description, and set DisplaySequence from 1 in response-row order; do not retry an unusable response. |
| Button Set and Button resolution | Persist `webClockButtons.ButtonSetId` from `timeCardFieldsLOV.TimeCardFieldId`. Use only `TimeCardFieldAlternateNameId` in the dependent `webClockButtonsLOV?q=ButtonSetId=<alternate ID>` request. Persist the exact resolved `ButtonId`, `ButtonName`, `EventCode`, and `EventMeaning` in the Web Clock button row. |
| Opaque identity needed | Follow returned canonical link; do not construct it. |
| Time Layout Set criteria search | Retrieve every collection page before comparing. Evaluate every supplied business attribute, including supported child attributes obtained through returned canonical or child links. A supplied Name uses case-insensitive contains matching; every other supplied attribute uses normalized exact business-value comparison. |
| Create duplicate decision | Use only the original user-supplied criteria in compare_create_time_layout_sets; do not expand them with defaults. Follow Create Reuse Comparison for complete, partial, absent, and inconclusive results and the explicit Use existing, Create separately, or Cancel choice. |
| Zero or multiple matching candidates | Search, update, and delete retain the strict selection gate. For create, complete matches require an explicit choice; partial, no-match, and inconclusive comparison continue preparation as defined in Create Reuse Comparison. |
| Common Lookup needed | Route through Time and Labor Common Manage Common Lookups and pass lookupType ORA_HXT_LAYOUT_SET_BUTTON_SEQ unchanged to manage-lookups. |

## Create Reuse Comparison

Capture the explicitly user-supplied business comparison criteria before
applying defaults. Separate the requested new Name from those reuse criteria: it
is the identity of the proposed new layout and must not hide candidates under
other names. Every supplied reuse criterion must match the same candidate. Resolve supplied business values as needed, but
do not add generated fields, generated totals, inferred values, preparation
defaults, or omitted settings to the comparison criteria. Defaults remain
required for preparing and validating a new layout, not for reuse matching.

Search all collection pages for the supplied reuse criteria using normalized
exact business-value comparison. Check the requested new Name independently for
exact-name conflicts; absence of that name does not mean there are no reusable
layouts. Only an explicitly requested existing-name search filter restricts
reuse candidates by name, using case-insensitive contains matching. Search,
update, and delete retain their existing identity-selection rules. Read child details only when needed to evaluate
an explicitly supplied child criterion, following returned canonical and child
links and exhausting only those required child collections. Parent-only inputs
must not trigger entry-layout, field, total, or Web Clock child reads.

For example, creating new Name `Example Layout` for Consumer `Payroll` searches
for existing Payroll layouts under any name and checks `Example Layout`
separately for a name conflict. Project Team Membership, entry format, precision, blank
rows, default fields, totals, display switches, and Web Clock settings are not
comparison criteria unless the user supplies them.

Reuse comparison is read-only and uses the declared collection and required
child GET contract of `search_time_layout_sets_by_criteria`.

| Comparison Area | Match Requirement When Explicitly Supplied |
|---|---|
| Name | Requested new Name is used only for exact-name conflict detection. Restrict reuse names only when the user explicitly supplies an existing-name search filter. |
| Consumers | Same explicitly selected consumer membership without depending on order. Compare Project Team Membership only when supplied. |
| Entry layout | Compare only supplied entry-layout properties. |
| Time card fields | Compare only supplied field selections and supplied properties. Extra fields are ignored unless the user explicitly requests an exact field set. |
| Totals | Compare only supplied total selections and supplied properties. Extra totals are ignored unless the user explicitly requests an exact total set. |
| Web Clock | Read and compare only explicitly supplied Web Clock criteria. Omission does not mean absence. |
| Other business selections | Compare only explicitly supplied supported business values. Exclude persisted IDs, local correlations, audit fields, and other metadata-only values. |

Normalize only verified representations of the same business value. Do not treat
an unknown, blank, or null display switch as false without a documented semantic
mapping. A candidate with an unresolved supplied criterion is inconclusive.
Unknown or different omitted properties do not affect a match. A complete match
means all supplied reuse criteria match, not that the entire configurations are
equivalent. Present the criteria used and say "matches your supplied inputs";
do not claim full configuration equivalence. Do not call a partial match equivalent.

| Outcome | Required Behavior |
|---|---|
| One complete supplied-input match | Recommend the verified existing layout, identify the matched inputs, and present Use existing, Create separately, or Cancel. Wait for the explicit choice; do not select reuse automatically. |
| Multiple complete supplied-input matches | Present all verified complete matches and their names with the matched inputs; request selection of one existing layout, Create separately, or Cancel. Never choose among them automatically. |
| Exact name already exists | Disclose the name conflict separately from reuse matches. Use existing may select a verified candidate; Create separately requires a different user-approved new name before preview. Never overwrite, silently rename, or modify an existing layout. |
| Partial supplied-input match | Show the verified supplied-criterion differences and continue preparing the requested new layout without asking for a reuse decision. |
| No match | Continue preparing the requested new layout. Claim no match only after all comparison reads complete. |
| Incomplete reuse lookup | Mark the comparison inconclusive, explain which supplied criteria could not be checked, and state that a matching layout may already exist. Continue preparing the new layout without a reuse-confirmation pause. An incomplete collection or candidate must not be reported as no match. Verified complete matches may still be offered, with the unverified coverage disclosed. |

### Candidate Presentation

Show matching candidates before asking for a reuse choice. Include each verified
layout name and the business values that matched the supplied reuse criteria.
Label the result as a match on those criteria, not full configuration equivalence.
For a large result, show the first 25 candidates, the verified total count when
collection coverage is complete, and an option to see more. Retain selection and
pagination context without changing the comparison criteria. A new-name conflict
must not suppress candidates under other names. Do not hide a successful lookup
behind a count-only message or proceed directly to load approval.

If only a new Name was provided and no business reuse criterion or explicit
existing-name filter is available, ask for a reuse criterion or an explicit
Create separately choice instead of searching every configuration.

After Use existing, return the selected existing layout with its verified name
and business configuration; do not rename, modify, upload, or import anything.
After Create separately, retain the resolved requested configuration, resolve
any known name conflict, generate Complete Summary and Defaults Applied, and
enter the existing Data Loader validation and approval workflow. The choice is
permission to prepare, not approval to submit. Cancel ends without side effects.

Retain the choice only for the same target environment and resolved request.
When the environment, supplied comparison criteria, selected candidate, or its
values for those criteria change, repeat comparison and obtain a fresh choice if a complete
match remains. Resume an unchanged pending choice at TLS.CHOOSE_CREATE_OR_REUSE.

The nonblocking exception covers existing-layout reuse comparison only,
including failed pages, unavailable links, missing details, and read errors.
Required release, profile-option availability, capability, authentication, privilege, field, category, button,
default-generation, and payload validations for the new layout still block when
they fail. A comparison read's authorization failure does not waive new-layout
authorization checks. Disclose comparison limitations outside Complete Summary.

## Value Set Resolution Delegation

Source: developer routing directive, 5 November 2026.

| Situation | What Happens |
|---|---|
| A selected task step requires Value Set definition or allowed-value resolution | Delegate resolution to hcm.workforce-time-management.time-and-labor-common.manage-value-sets at pillars/hcm/workforce-time-management/time-and-labor-common/manage-value-sets/SKILL.md. The consuming task must not invoke the underlying core Value Set provider directly |
| The delegated resolution is prepared | Supply the exact source-backed ValueSetCode, requested read-only resolution scope and active target environment. Follow the common task's identifier resolution, supported operations, prerequisites and error handling; retain returned identity and evidence without deriving resource IDs from codes |
| Resolution is absent, ambiguous, unsupported or unavailable | Stop the dependent step and report the unresolved Value Set and safe next action. Do not invent a code, call a core provider or REST endpoint as a fallback, or create or change a Value Set to satisfy the dependency |
| No Value Set resolution is required, or a task has a distinct documented time-attribute data-source or ValuesList lookup | Do not add a generic Value Set prerequisite. Preserve the task-specific lookup and value mapping; do not redirect a time-attribute LOV merely because its metadata includes ValueSetId or ValueSetCode. Existing release, capability, execution-route and approval gates remain binding; this delegation does not enable a missing route or authorize a write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TLS.CHECK_RELEASE_SUPPORT | step | 1 | reference_lookup | supported->TLS.FEATURE_AVAILABILITY;unsupported->TLS.RETURN_UNSUPPORTED_RELEASE;release_unavailable->TLS.FEATURE_AVAILABILITY;blocked->TLS.HANDLE_ERROR;lookup_failure->TLS.HANDLE_ERROR | none | stop | A Time Layout Sets request begins; retrieve environment_version_details through shared.baseline-assessment.topology-manager.environment-info before all task processing |
| TLS.CHECK_REST_CAPABILITY | step | 5 | reference_lookup | usable->TLS.VALIDATE_INPUT;blocked->TLS.HANDLE_ERROR;lookup_failure->TLS.HANDLE_ERROR | TLS.FEATURE_AVAILABILITY | stop | The release gate permits capability evaluation and the profile-option availability gate has passed |
| TLS.SEARCH_LAYOUT_SETS | step | 15 | reference_lookup | resolved->TLS.CHECK_DEPENDENCIES;create_deferred->TLS.CHECK_DEPENDENCIES;single_match->TLS.SEARCH_SINGLE_RESULT;multiple_matches->TLS.SEARCH_MULTIPLE_RESULTS;no_matches->TLS.SEARCH_NO_RESULTS;blocked->TLS.HANDLE_ERROR;lookup_failure->TLS.HANDLE_ERROR | TLS.VALIDATE_INPUT | stop | Search, update, or delete resolves current identity; for create return create_deferred without comparison until required resolution and defaulting complete |
| TLS.RESOLVE_LOOKUPS | step | 30 | reference_lookup | resolved->TLS.APPLY_DEFAULTS;not_applicable->TLS.APPLY_DEFAULTS;blocked->TLS.HANDLE_ERROR;lookup_failure->TLS.HANDLE_ERROR | TLS.CHECK_DEPENDENCIES | stop | A selected value needs a Fusion identity |
| TLS.COMPARE_CREATE_REUSE | step | 45 | reference_lookup | complete_match->TLS.CHOOSE_CREATE_OR_REUSE;multiple_complete_matches->TLS.CHOOSE_CREATE_OR_REUSE;partial_match->TLS.ENFORCE_DESIGN;no_match->TLS.ENFORCE_DESIGN;inconclusive->TLS.ENFORCE_DESIGN;not_applicable->TLS.ENFORCE_DESIGN;blocked->TLS.HANDLE_ERROR | TLS.APPLY_DEFAULTS | continue | Every create compares explicitly supplied business reuse criteria independently of new-name conflict checks; no defaulted or omitted property expands the criteria; incomplete reuse lookup is inconclusive and nonblocking; other operations return not_applicable; only required new-layout validation failures return blocked |
| TLS.FEATURE_AVAILABILITY | decision | 2 | reference_lookup | enabled->TLS.CHECK_REST_CAPABILITY;not_enabled->TLS.HANDLE_ERROR;unavailable->TLS.HANDLE_ERROR;failed->TLS.HANDLE_ERROR | TLS.CHECK_RELEASE_SUPPORT | stop | Verify ORA_HWM_ADMIN_LAYOUTSET_UI_ENABLED through verify_time_layout_sets_feature_enabled before all Time Layout Sets activity after the release gate; this is not an optional reuse lookup |
