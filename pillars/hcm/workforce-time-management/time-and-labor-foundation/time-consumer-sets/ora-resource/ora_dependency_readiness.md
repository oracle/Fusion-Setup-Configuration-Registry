# Time Consumer Sets Dependency Readiness

## Source Basis

- User-directed dual-profile update usage checks and authorized live response-shape evidence, 29 October 2026: Time Profiles use the exact current Consumer Set Name filter; Time Processing Profiles use the persisted Consumer Set ID filter and ProductArea CORE. Both tested collections returned profile identity, business name and complete root pagination without expanded association children.

- Time Consumer Sets authoring pack: 01-functional-specification.md, 06-rest-describe-evidence.md, and 07-ui-field-rest-service-matrix.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Environment release support | Retrieve environment_version_details through shared.baseline-assessment.topology-manager.environment-info. For a release before 27A, display the exact Unsupported release message from ora_error_handling.md Disclosure Rules and stop. |
| 2 | REST capability | For 27A and later, or unavailable release details, resolve one exact usable current timeConsumerSets Data Loader registration and metadata set. Do not select an FSM or direct REST alternative. |
| 3 | Time Consumer Sets Redwood page availability | Pass verify_time_consumer_sets_feature_enabled before validation or Consumer Set activity |
| 4 | Request identity and selection | Validate parent fields, routing, and at least one selected consumer. |
| 5 | Consumer Set criteria search or duplicate check | Retrieve all pages, apply every supplied search criterion, and complete the required candidate selection or duplicate decision before shaping changes. |
| 6 | Update usage prerequisites | For Update, complete check_time_consumer_set_time_profile_usage and check_time_consumer_set_processing_profile_usage before shaping changes. Create and reuse without Update skip both. |
| 7 | Time Categories | Resolve the Time Category for every selected consumer. |
| 8 | Defaults and design checks | Apply documented defaults and verify the parent and child configuration shape before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| time_consumer_sets_feature | Time Consumer Sets Redwood page availability | Yes | Every request after release and REST-capability checks | Verify | Time and Labor Common Manage Profile Options | verify_time_consumer_sets_feature_enabled | Prevents Consumer Set processing without verified availability | Ask the Time and Labor administrator to enable the Time Consumer Sets Redwood page, then start a new session. This task does not change profile options. | Verified availability and evidence source |
| environment_release_support | Environment release | Yes | Every Time Consumer Sets request | Verify | environment_version_details from shared.baseline-assessment.topology-manager.environment-info | resolve_environment_release_support | Prevents unsupported pre-27A processing | For a release before 27A, display the exact Unsupported release message from ora_error_handling.md Disclosure Rules and stop | Release name and version, when available |
| time_consumer_sets_rest_capability | REST capability | Yes | The release is 27A or later, or release details are unavailable | Lookup | Exact target dataLoaderBusinessObjects registration and generated metadata workbook | resolve_time_consumer_sets_rest_capability | Confirms the REST-only route is currently usable | Continue only when one exact usable current registration is available | Confirmed REST route and metadata evidence |
| selected_time_category | Time Category | Yes | Project Costing or Payroll is selected | Lookup | Live Fusion GET collection at {FA_HOST}/hcmRestApi/resources/11.13.18.05/timeCategoriesLOV | resolve_time_category | Every selected consumer requires TimeCategoryId | Provide the displayed Time Category for one exact TcatName match | TimeCategoryId and verified Time Category name |
| time_consumer_set_criteria_search | Consumer Set criteria search or duplicate check | Yes | A search or update provides at least one criterion, or a create provides Name | Lookup | Every supplied search parameter; for create, Name and then supplied non-Name criteria when name matching finds no candidate | search_time_consumer_sets_by_criteria | Search and update results must meet every supplied condition; creates must not silently duplicate a candidate found by name or all supplied non-Name criteria | Provide one or more search parameters; if a matching set is presented for a create, choose use existing or create new | Matching business values, selected complete record when applicable, and a private identity only for an authorized update |
| existing_configuration | Existing configuration identity | Conditional | An existing child configuration is changed or deleted through a separately authorized route | Verify | Parent detail read with expanded configurations | resolve_existing_configuration | Existing child writes require the returned ConfigurationId | Select one current configuration from the loaded Time Consumer Set | ConfigurationId and current child values |
| check_time_consumer_set_time_profile_usage | Time Profile usage | Conditional | Every Update | Lookup | Complete current evidence from the named resolver | check_time_consumer_set_time_profile_usage | Prevents updating without complete shared-impact evidence | Complete this check before update preparation and review | Complete typed usage evidence |
| check_time_consumer_set_processing_profile_usage | Time Processing Profile usage | Conditional | Every Update | Lookup | Complete current evidence from the named resolver | check_time_consumer_set_processing_profile_usage | Prevents updating without complete shared-impact evidence | Complete this check before update preparation and review | Complete typed usage evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required values are already verified and match the selected consumer | No lookup required |
| Lookup | A selected consumer needs a Time Category identifier | Read-only lookup only |
| Verify | An existing child configuration is targeted | Read-only parent detail verification only |
| Blocked | A required value is missing, ambiguous, or unavailable from the documented lookup | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TCS.CHECK_DEPENDENCIES | step | 20 | resolve_dependency | ready->TCS.RESOLVE_TIME_CATEGORIES;blocked->TCS.HANDLE_ERROR | TCS.SEARCH_TIME_CONSUMER_SETS | stop | Create passed its duplicate decision, or Update completed both profile-usage checks after selecting the complete current Consumer Set |
