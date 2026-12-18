# Check-In Templates Defaulting Rules

## Create Defaults

Apply these values only when creating a Check-In Template and the input omits the field. An explicit requester value takes precedence unless a dependency rule below requires normalization.

| Field | Default Value |
|---|---|
| Template active/inactive status | Active business meaning, resolved by resolve_check_in_template_status and mapped only to the actual verified exported header; do not invent a StatusCode CSV column |
| AllManagerTypesCode | ORA_HRA_ALL_MANAGER_TYPES only when reviewed intent explicitly accepts all manager types; named roles require specific resolved types, and omitted or ambiguous scope stays pending rather than broadening |
| AllReviewPeriodsFlag | Y only when the request does not name the current or a specific review period |
| IncludeInPerfDocFlag | Y |
| ManagerCanCreateFlag | Y |
| ManagerCanDeleteFlag | Y |
| TemplateTypeCode | Resolved Touchpoints type when recurring monthly or quarterly intent is stated; otherwise resolve the type from the stated purpose |
| WorkerCanCreateFlag | Y |
| WorkerCanDeleteFlag | Y |
| NudgesFlag | N |
| AnytimeFeedbackFlag | N |
| CompetencyFlag | N |
| DevGoalsAutoPopulateFlag | N |
| DevelopedSkillFlag | N |
| DevelopingSkillFlag | N |
| DevelopmentGoalsFlag | N |
| GeneralDiscussionTopicFlag | N |
| PerfGoalsAutoPopulateFlag | N |
| PerformanceGoalsFlag | N |
| QuestionnaireFlag | N |
| RequestedFeedbackFlag | N |
| CalendarInviteFlag | N when calendar intent is absent; explicit automatic Outlook intent below takes precedence |
| WkrQstnrScoringFlag and MgrQstnrScoringFlag | N unless the selected role's questionnaire and business intent require scoring |
| HideWkrQstnrUntilWkrMarksAsDoneFlag and HideMgrQstnrUntilMgrMarksAsDoneFlag | N unless delayed disclosure until that role marks done is explicitly requested and the corresponding reciprocal visibility is enabled |

## Business-Intent Defaults

Apply these defaults from an explicit business requirement. They are not
generic create defaults.

| Business Signal | Required Result |
|---|---|
| Request names the current review period | Set AllReviewPeriodsFlag to N and resolve the one period active on DateFrom. |
| Request names one or more review periods | Set AllReviewPeriodsFlag to N and resolve the stated distinct periods. |
| Request omits effective dates | Set DateFrom to the request date and DateTo to the supported far-future end date. Disclose both values in the blueprint. |
| Request includes monthly or quarterly recurring check-ins | Resolve the Touchpoints template type; do not create a cadence field or ask a type question unless the source explicitly conflicts. |
| Request requires performance goals, development goals, or general discussion | Enable the corresponding topic flags. Enable goal auto-population only when the request says active goals should be available in the check-in. |
| Request says a questionnaire may be required or treats it as optional | Keep QuestionnaireFlag N unless the requester selects structured question content or an existing questionnaire. |
| Request does not mention nudges | Keep NudgesFlag N. |
| A requirement from the prompt, conversation, or a document is global across several templates | Apply it to every applicable template and retain its agent-owned source reference. Apply a template-specific exception only when explicitly stated; differing eligibility or create permissions do not erase global intent. |
| Automatic Outlook meeting creation, updates, cancellations, or synchronization is selected | Set CalendarInviteFlag Y for every applicable template. Preserve the intended value in the safe blueprint while the effective Microsoft 365 Calendar or Microsoft Office Calendar profile gate or external integration work is pending. Do not silently choose ICS or default the flag to N. |
| Complete worker or manager question text and response options are supplied | Treat that role as selected structured-questionnaire intent; enable QuestionnaireFlag and resolve its exact active content. A general optional-feature statement does not override an explicit selected question set. |
| An existing worker or manager questionnaire is selected by name or ID | Preserve QuestionnaireFlag and the enabled-role completion/visibility/scoring defaults while resolving the exact target reference. Missing readback is a planning dependency warning and import/functional blocker, not a reason to turn the role off or require retyped questions. Freeze verified identity and complete content in the preview context. |
| A worker questionnaire role is enabled and its completion-action preference is omitted | Set ShowMarkAsDoneForWkrQstnrFlag Y as a disclosed default. Preserve an explicit N preference. |
| A manager questionnaire role is enabled and its completion-action preference is omitted | Set ShowMarkAsDoneForMgrQstnrFlag Y as a disclosed default. Preserve an explicit N preference. |
| A worker questionnaire role is enabled and its response-visibility preference is omitted | Set MgrCanViewWkrQstnrFlag Y as a disclosed default independently of manager questionnaire enablement. Preserve explicit privacy restrictions and any stated visibility requirement. |
| A manager questionnaire role is enabled and its response-visibility preference is omitted | Set WkrCanViewMgrQstnrFlag Y as a disclosed default independently of worker questionnaire enablement. Preserve explicit privacy restrictions and any stated visibility requirement. Enabling both roles defaults both visibility flags to Y. |
| The requester states that both participants can view associated questionnaire responses | Set both reciprocal visibility flags Y; do not ask the requester to repeat the decision. A conflicting explicit privacy restriction is a genuine unresolved choice and blocks that mapping until resolved. |
| Skills discussion is selected without a developed/developing distinction | Set DevelopedSkillFlag Y and DevelopingSkillFlag Y as disclosed business-intent defaults, subject to the same Skill section subscriber prerequisite. If the source narrows the category, enable only the stated category. Use verified CSV headers; never invent an includeSkillFlag column. |
| No template name is supplied | Propose a unique population-and-purpose name, such as People Team Goal Check-In or Organization 1:1 Check-In, and disclose it. Preserve explicit user names, participants, and manager roles. |
| A manager relationship is named without its Fusion code | Resolve that specific relationship through the declared provider. Do not default to all manager types. If authorized context cannot resolve a materially missing relationship, retain a business-scope prerequisite and ask only that unresolved choice. |
| Attachments, uploaded transcripts, locking, retention, document editing, notes, or runtime record fields are stated | Preserve the source-bound runtime requirement and its owner/verification work item. Do not invent a CSV flag, enable generated transcript capture merely from an upload requirement, or enable a general topic merely because notes are needed. |

## Questionnaire Control Meanings

| Field family | Behavior |
|---|---|
| ShowMarkAsDoneForWkrQstnrFlag and ShowMarkAsDoneForMgrQstnrFlag | Display the selected participant's Mark as Done action. The enabled-role default is Y; a disabled role requires N. |
| MgrCanViewWkrQstnrFlag and WkrCanViewMgrQstnrFlag | Control reciprocal response visibility. An enabled worker questionnaire defaults manager viewing to Y; an enabled manager questionnaire independently defaults worker viewing to Y. Both roles yield both Y unless explicit privacy says otherwise. |
| HideWkrQstnrUntilWkrMarksAsDoneFlag and HideMgrQstnrUntilMgrMarksAsDoneFlag | Delay cross-role response disclosure until completion; default N. They do not enable the Mark as Done action. |
| Worker/manager scoring and score visibility | Separate from questionnaire availability and response visibility; default N and require compatible scored questionnaire evidence before enabling. |

## Dependent-Field Rules

These are non-bypassable data invariants, not optional defaults. Apply them after create defaults and whenever the controlling field is supplied or changed, including when a request, approval, import artifact, or instruction explicitly asks to bypass them. A dependent reset overrides a contradictory supplied value. After normalization, reject the payload if any required dependent value is still inconsistent; do not preview, approve, import, or mutate the template.

| Controlling Condition | Required Dependent Values |
|---|---|
| WkrQstnrScoringFlag = N | MgrCanViewWkrScoresFlag = N; WkrCanViewWkrScoresFlag = N |
| MgrQstnrScoringFlag = N | MgrCanViewMgrScoresFlag = N; WkrCanViewMgrScoresFlag = N |
| QuestionnaireFlag = N | MgrQstnrSubscriberCode = null; WkrQstnrSubscriberCode = null; ShowMarkAsDoneForWkrQstnrFlag = N; ShowMarkAsDoneForMgrQstnrFlag = N; HideMgrQstnrUntilMgrMarksAsDoneFlag = N; HideWkrQstnrUntilWkrMarksAsDoneFlag = N; MgrCanViewMgrScoresFlag = N; MgrCanViewWkrQstnrFlag = N; MgrCanViewWkrScoresFlag = N; MgrQstnrScoringFlag = N; WkrCanViewMgrQstnrFlag = N; WkrCanViewMgrScoresFlag = N; WkrCanViewWkrScoresFlag = N; WkrQstnrScoringFlag = N |
| Worker questionnaire role is disabled | ShowMarkAsDoneForWkrQstnrFlag = N; MgrCanViewWkrQstnrFlag = N; HideWkrQstnrUntilWkrMarksAsDoneFlag = N; WkrQstnrScoringFlag = N; MgrCanViewWkrScoresFlag = N; WkrCanViewWkrScoresFlag = N |
| Manager questionnaire role is disabled | ShowMarkAsDoneForMgrQstnrFlag = N; WkrCanViewMgrQstnrFlag = N; HideMgrQstnrUntilMgrMarksAsDoneFlag = N; MgrQstnrScoringFlag = N; MgrCanViewMgrScoresFlag = N; WkrCanViewMgrScoresFlag = N |
| PerformanceGoalsFlag = N | PerfGoalsAutoPopulateFlag = N |
| DevelopmentGoalsFlag = N | DevGoalsAutoPopulateFlag = N |
| TopicsPriorCheckInsFlag = N | OpenTopicsNoOfMonths = null |
| MgrCanViewWkrQstnrFlag = N | HideWkrQstnrUntilWkrMarksAsDoneFlag = N |
| WkrCanViewMgrQstnrFlag = N | HideMgrQstnrUntilMgrMarksAsDoneFlag = N |
| AllowTranscriptFlag = N | StoreTranscriptFlag = N; ShowConsentForTranscriptFlag = N |
| AllManagerTypesCode = ORA_HRA_ALL_MANAGER_TYPES | ManagerTypes = null |
| AllManagerTypesCode = ORA_HRA_SPECIFIC_MANAGER_TYPES | ManagerTypes must contain one or more comma-delimited manager-type codes, each resolved from PER_SUPERVISOR_TYPE |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHECKIN.APPLY_DEFAULTS | step | 40 | apply_default | applied->CHECKIN.ENFORCE_DEPENDENT_FIELD_INVARIANTS;invalid->CHECKIN.HANDLE_INPUT_ERROR | CHECKIN.RESOLVE_REFERENCES | stop | A documented default or dependent-field reset applies |
