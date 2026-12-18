# Objective creation and processing prerequisites

Use this contract for automatic objective creation. It separates configuration
validation from prerequisites to immediate processing and from recipient outcomes.
It does not authorize prerequisite jobs, configuration changes or a different
load route. Core Data Loader still owns validation, capture and approval.

## Before preview

Check the active project/Run Book/task, target and principal, administrator and
audience privileges, live loader registration and columns, exact lookup codes,
Grow configuration, audience identity, schedule and guarded identity recovery.
Objective resources contain only SKILLS or CAREER_ROLES, with no objectId. Do not
apply automatic Learning Items matching switches to objective profiles.

For immediate processing, retain these objective-specific prerequisites:

| Objective | Required summary history |
| --- | --- |
| Career roles | Jobs AND (Person Talent Profiles OR Persons) |
| Nonskill talent-profile attributes | Skills |
| Similar talent-profile skills | Skills |
| Manager/peer popularity, career-interest popularity, current-role gaps | No summary-history gate identified in the inspected objective dispatcher |

Read the skill-suggestion SITE configuration through Core Profile Options for
skill objectives. Qualify its current value against the documented feature
configuration and target lookup; never change it implicitly. Consumer/lookup
support and known service failures remain relevant; do not require a speculative
similarity-service health endpoint or per-recipient matching proof before saving.
Current-role popularity/trending with User group remains blocked under
REC-DEPENDENCIES; it is not the current-role **gaps** objective. Work-system
objectives retain their separate external-input gate and are not released by
this correction.

## Read-only summary-history qualification

After the active project, target, principal and task checks, run
`scripts/recommendation_objective_prerequisites.py --input <private.json>` with
`choices`, current `scope` (environment, host, principal, runbook, task and
inputFingerprint), and optional exact integer `requestIds`. `--dry-run` checks
local shape without authentication.

The reader imports Core ESS for authentication, requests and classification.
Its declared history operation is GET
`/ess/rest/scheduler/v1/query/EarHcmEss/requests`, documented in
[Oracle 26D paginated job queries](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-ess-rest-scheduler-v1-query-application-requests-get.html).
Use exact jobDefinitionId
`JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/GenAISummaryGeneratorJob`
and a 30-day submission window, ascending submissionTime, pageIndex starting at
one (the target rejects zero with ESS-11008), and explicit fields: Core DEFAULT_STATUS_FIELDS plus requestParameters and
errorWarningDetail. Limit history to 20 pages/180 seconds. Validate returned page
index/count, exact job identity and unique request IDs. The older recent-job CLI
returns at most one page and can be dominated by one object type; do not infer
absence from it.

Inspect candidate parameters in memory and independently verify qualifying IDs
with Core ESS get_job_request using the same explicit field projection, then
Core build_result. Exact administrator-supplied IDs use that same reader, at most
100 within 180 seconds. Never submit a job or follow arbitrary response URLs.
Missing fields, denied access or a malformed page block qualification. Preserve
observed job failures and return bounded missing evidence, not global absence.
Keep raw system parameters out of output; emit only minimized witnesses. Refresh
observations before preview. This route performs only the documented reads; it
is not a generic ESS query or a new Core implementation.

Require a fresh, same-environment Core result with exact request identity and job
definition, terminal success, no reported warning/error, and exact parameters:
`submit.argument3=GENERATE_SUMMARY_AND_PUBLISH_FOR_OBJECT_TYPE` and
`submit.argument1` equal to `ORA_GEN_AI_OBJ_TYPE_JOB`,
`ORA_PERSON_TALENT_PROFILE`, `ORA_GEN_AI_OBJ_TYPE_PERSON`, or
`ORA_GEN_AI_OBJ_TYPE_SKILL`, as applicable. A parent All request, a similarly
named job, an ongoing request or status alone is insufficient. Missing parameter
visibility is a qualification blocker, not permission to query an invented API.
The observation must be within 15 minutes of preview; the successful job itself
may be older. Bind evidence to the current target, principal and selected inputs.
The projection is documented by Oracle [26D Get job request information](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-ess-rest-scheduler-v1-requests-requestid-get.html).
History proves the prerequisite run only, not complete summaries or healthy
matching for every recipient. Preserve known later failures separately.

## Processing and outcome checks

Normal objective verification uses supported REST checks. Do not inspect the UI,
collect processing logs, or initiate recipient sign-in without an explicit user
request for deeper diagnostics. Unknown or unavailable exact recipient IDs and
outcome projections remain reported verification gaps; they do not cause an
automatic diagnostic fallback. Generic requests to verify results/visibility
retain this normal REST scope.

After approved creation, verify terminal Data Loader status/errors, exact saved
root and children, and the automatic processing request through Core. Preserve
warnings, failures, skipped/no-phase processing and zero results. A successful
parent job alone does not prove generated recommendations. Recipient talent data,
effective job-profile/manager/career relationships, candidate eligibility,
semantic similarity and delivery are outcome checks; report them unverified
unless supported evidence establishes them. Do not block configuration creation
solely because exhaustive per-person outcome readers are unavailable.

## Basis and limits

Oracle's current documentation was checked against the latest published HCM
readiness release, 26D, on 12 November 2026. The unversioned current guides are
used because the topic-specific versioned 26D URLs were unavailable:
[Create skill recommendations](https://docs.oracle.com/en/cloud/saas/talent-management/faidy/create-skill-recommendations.html),
[Career role recommendations](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/recommend-ai-based-career-roles-using-recommendation-profiles.html),
and [Create Summaries Using Generative AI](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/create-summaries-using-generative-ai-scheduled-process.html).

Read-only source inspection of `jkaribee_v2` on that date found objective creation
inherits `RecommendationProfileDefaultProcessor`; summary-history checks occur
in `ProcessObjectiveRecommendationsExecutionPhase.getValidPhases`.
`GenAISummaryGeneratorUtil.getLatestGenAISummaryGeneratorobRunTimestamp` supplies
the exact object/execution parameters. The career branch has a later independent
if/else that can overwrite its decision; FSCR retains Oracle's documented summary
prerequisite rather than relying on that behavior. Source does not establish
deployed parity. The phase separation and conservative evidence rules above are
FSCR policy; current target qualification remains mandatory.

## Work-ticket verification adapter

Bug 40336477 supplies an internal, qualification-gated
[work-ticket input reader](work-ticket-input-readiness.md). It acquires existing
external inputs after current lookup/identity resolution and rechecks them before
preview. Its owning target-context provider is required; there is no default
private API, data-security or person-profile mapping pass. Other work-system
prerequisites and the independent current-role popularity guard are unchanged.
