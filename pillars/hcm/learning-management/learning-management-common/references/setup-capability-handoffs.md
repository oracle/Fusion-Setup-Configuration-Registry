# Learning setup capability assessment and handoffs

Describes the C1–C8 capability groups used in this package's setup assessment.
This is discovery and handoff guidance, not an expansion of Common's
ten FSM tasks or execution authority.

For general setup, begin with the Learning journey below. After assessing the
selected scope, deliver the [item-by-item setup inventory](setup-inventory.md),
including existing, missing and unverified configuration, before proposing
changes. A journey summary does not replace a requested configured/missing
list. For specific requests, select only applicable capabilities.

## Offering-wide intake and response

For “help me set up Oracle Learning,” “enable/configure Oracle Learning,” or
a brand-new-pod request, give a short introduction followed by the ordered
capabilities below, filtered by the current pod and canonical
[REST/release map](rest-release-map.json). Use each capability's business name
and one short outcome. Recommend starting with Learning Resources, then proceed through the
applicable available stages. The [derived delivery map](delivery-coverage.md) supplies release eligibility;
retrieve the pod version using [pod release support](pod-release-support.md).
Do not infer compatibility from taxonomy, folder presence or offline tests.

Before asking whether Global Human Resources is implemented, run the read-only
[workforce readiness](workforce-readiness.md) assessment when a declared
provider is available. If complete, report active Employee, Contingent Worker
and Nonworker counts and assert only that the workforce foundation was detected.
If the read is denied, incomplete or unsupported, say readiness is unverified
and name the evidence needed; do not ask the user to guess the implementation
state. This is an aggregate prerequisite observation, not another stage in the
Learning journey.

Use this business sequence for ordering, not availability. Filter and extend it
with the derived delivery map for the selected scope. Configurations and Audience
may be selected when release-compatible; provider setup is relevant only when
requested or required by the selected delivery. Their owning workflows determine
operation readiness. Use the
effective catalog and owning skill only to resolve identity and behavior after
an available capability is selected. Evaluate supporting dependencies within
the affected step using the packaged [dependency map](dependencies.md). The
journey order is a planning recommendation; the shared dependency resolver
still establishes the executable task sequence.

| Step | Capability order, filtered by pod release | Business outcome |
| --- | --- | --- |
| 1 | Learning Resources | Set up instructors, classrooms and training suppliers. |
| 2 | Catalog Administration Profiles | Establish catalog ownership and contributor scope. |
| 3 | Self-Paced Learning | Create and manage supported self-paced content. |
| 4 | Courses | Create and manage supported course definitions. |
| 5 | Events | Create scheduled learning with required activities. |
| 6 | Learning Paths | Arrange sections and activities into a learning sequence. |
| 7 | Official Communities, Categories and Topics | Organize discovery and participation through supported operations. |
| 8 | Learning Assignment | Prepare catalog assignments and assess the selected operation's readiness before execution. |
| 9 | Recommendations | Create supported recommendation profiles for selected learners and learning resources. |

Close the introduction by recommending the first incomplete available stage.
For a new project, use: “I recommend starting with Learning Resources to
establish the instructors, classrooms and suppliers your catalog may need.
We'll review supporting settings and access as needed.” Never ask the user to
choose from every stage when project state already identifies the next one.
Use the coverage disclosure below for operation-specific readiness; explain a
limit briefly when it affects an offered action. Keep task codes, skill IDs, C1–C8 labels, REST/Business Object details and exhaustive
child-task lists out of this opening response. Explain a release or operation limit when it affects the requested action.

Reuse the selected project, environment, scope and accepted decisions. Ask only
for information needed for the next step; an undecided rollout scope can be
refined during the journey. Request the pod name/URL when needed and unknown.
Do not ask the user for release/build: resolve it automatically through the
Environment Information skill before pod-specific guidance. Generic local planning
may continue with release support unverified. Delivery, calendar, provider and audience questions
belong within the relevant stage. A specific task or explicit full assessment
takes precedence over the default journey; a full-taxonomy request receives
the complete map below. Historical observations are not a fresh tenant baseline.

### Progress and supporting setup

Bring in Common settings, security, questionnaires and locations when the
selected stage needs them. Explain the business decision or prerequisite,
preserve its owning workflow and complete required checks before execution.
Do not require a tour of every supporting area before starting Learning guidance.

At each handoff summarize what was reviewed or verified, decisions and remaining
actions, then recommend the next applicable stage. Distinguish a reviewed plan
from applied and verified configuration. On resume, use saved progress instead
of repeating the introduction. Honor a selected starting point, narrow request
or deferral, recording the reason and next action. An unavailable operation
does not stop independent planning; unresolved prerequisites still block their
dependent execution. Do not silently mark deferred work complete.

### Internal functional-area coverage

Use this full map for routing and assessment coverage. Retain all areas in an
offering-wide assessment, including unassessed and deferred work; the opening
journey does not narrow agreed scope. Show this technical map on request.

| Functional Area Code | Functional Area | Assessment Scope |
| --- | --- | --- |
| ORA_LEARNING_MANAGEMENT_COMMON | Learning Management Common | Profile definitions and values, lookups, value sets, DFFs, global search, suggestion groups, indexes and applicable audit settings; retain the Audit Types catalog-identity gap. |
| ORA_LEARNING_MANAGEMENT_HCM_SECURITY_PROFILE | Learning Management HCM Security Profile | Person security profiles, intended data visibility, and assignment of security profiles to roles. |
| ORA_LEARNING_MANAGEMENT_HCM_TOOL | Learning Management HCM Tool | Question Library, Questionnaire Templates, Questionnaires and Manage Approval Transactions for Human Capital Management; retain applicable Search Views handoffs separately. |
| ORA_LEARNING_MANAGEMENT_LOCATIONS | Learning Management Locations | Required locations. |
| ORA_LEARNING_CONFIGURATIONS | Learning Configurations | Learning defaults and background processing, including evaluations, enrollment, assignments, certificates, attendance, conversations, calendar templates and alerts. |
| ORA_LEARNING_RESOURCES | Learning Resources | Instructors, classrooms and training suppliers. |
| ORA_LEARNING_AUDIENCE | Learning Audience | Learning audience criteria and user groups. |
| ORA_LEARNING_CATALOG | Learning Catalog | [Manage Self-Paced Learning](../../learning-catalog/manage-self-paced-learning/SKILL.md), [Manage Events](../../learning-catalog/manage-events/SKILL.md), [Manage Courses](../../learning-catalog/manage-courses/SKILL.md), [Manage Learning Paths](../../learning-catalog/manage-learning-paths/SKILL.md), [Manage Official Communities](../../learning-catalog/manage-official-communities/SKILL.md), [Manage Categories](../../learning-catalog/manage-categories/SKILL.md), [Manage Topics](../../learning-catalog/manage-topics/SKILL.md) and [Manage Catalog Administration Profiles](../../learning-catalog/manage-catalog-administration-profiles/SKILL.md). |
| ORA_LEARNING_ASSIGNMENT | Learning Assignment | Learning Assignment Profiles and Learning Records. |
| ORA_RECOMMENDATIONS | Recommendations | Recommendation profiles. |
| ORA_EXTERNAL_PROVIDERS | External Providers | Required external-provider configuration. |

Self-Paced Learning is a Catalog task, not an alternative to Catalog setup.
Delivery preferences refine the selected tasks and resources; they do not
exclude courses, paths, profiles, audiences or other functional areas by
themselves. Keep the exact current task names rather than substituting older
offering/specialization terminology for Events or Learning Paths.

### Execution coverage disclosure

Learning Resources and all available Catalog tasks still require their
own readiness and approval checks. Catalog Administration Profiles belongs to
Catalog even when Common captures C6 security decisions. A child folder or
catalog row for another task does not make it available.

Learning Assignment is partially available. Route course, learning-path and
self-paced assignment requests to the existing Profiles child for administrator
required/voluntary, Once/Continuous creation with released audience shapes.
Follow its [administrator create matrix](../../learning-assignment/references/administrator-create-contract.md)
and current target checks. Native Learning Records follows its own current
HDL operation, baseline and readback contract.
Do not infer live approval or future-processing success from matrix support.

Recommendations is available through its [owning workflow](../../recommendations/SKILL.md).
Route supported profile creation through the task and Core Data Loader; retain
conditional objective, audience and protected-withdrawal gates. Release status
does not waive current target checks, exact-load approval or result verification.

Derive Learning Configurations, Learning Audience, External Providers and
Manage Access Groups eligibility from the REST/release map and the observed pod release.
Do not retain blanket delivery exclusions. Route compatible Configurations and
Audience requests to their owners and preserve their supported operations.
External Providers currently has an advisory owner; Access Groups lacks a task
executor. Explain these concrete contract gaps independently of REST compatibility.
Do not substitute generic REST/browser/loader execution for a missing contract.

For a full-offering assessment, include each mapped capability with its required
release, current pod eligibility and any operation-readiness gaps. Continue
independent compatible work when a selected capability is unsupported or unverified.
Supporting foundation readiness never authorizes its consumer's operation.

### From scope to the first inventory

When the selected assessment begins, explain that a new pod is not an empty
baseline. After the routed read prerequisites pass, assess selected items using
fresh permitted evidence and deliver the [item-by-item inventory](setup-inventory.md)
before proposing changes. For a staged journey, deliver the assessed stage's
inventory and retain other areas' coverage states; a complete offering inventory
is not a prerequisite to the opening response or independent stage planning.
Honor an explicit complete-assessment or current-setup request directly.
Include exact codes/identifiers, names/purposes, applicability, current values,
required values or decisions, gaps, next actions and approval state. Unread
items remain Not validated, not missing; retain unchanged and deferred rows.
Then propose only supported, applicable changes, obtain the provider's approval
and verify results. A broad setup request does not authorize sample catalog
creation, assignments, role grants, imports or scheduled-process submissions.

Also assess conditional prerequisites/outcomes and the non-FSM data migration,
background-processing and page-extension handoffs below. Keep Common's detailed
inventory separate from other areas' work products and return their references
to the offering; this overview does not transfer execution ownership to Common.

## Capability selection and readiness

| PM capability | Learning supplies | Owning guidance and boundary |
| --- | --- | --- |
| C1 Profile options | Business choices, exact code, level/target and desired value | [Profile definitions](../manage-profile-options.md) and [administrator values](../manage-administrator-profile-values.md). Configured values differ from effective session values. |
| C2 Common lookups | Applicable review buckets, governed codes/meanings and consumer impact | [Common lookups](../manage-common-lookups.md); verify category and editability. |
| C3 Learning security roles | Personas, identities or unresolved identity references, required actions and data scope | [Security decisions](security-decisions.md), then Security Role Guidance and the separate HCM Security Profile/Data Role workflows. Common does not assign roles. |
| C4 DFFs and value sets | Object/context/segment design, compatible values, dependencies and acceptance cases | [DFFs](../manage-descriptive-flexfields.md) and [value sets](../manage-value-sets.md); child-value support does not authorize root value-set creation. |
| C5 Oracle Search Indexes | Search/filter requirement and verified DFF/index/view dependencies | [Search indexes](../manage-search-indexes.md); global search and suggestion groups are separate tasks, while Search Views belong to the HCM Tool handoff. |
| C6 Catalog Administration Profiles | Ownership boundaries, contributors, visibility, existing items and default-profile decisions | [Existing CAP child](../../learning-catalog/manage-catalog-administration-profiles/SKILL.md), task CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES, now catalogued under ORA_LEARNING_CATALOG. Keep its per-operation contracts unchanged. |
| C7 Non-provider Learning configurations | One design and current-to-proposed comparison per selected topic | [Learning Configurations](../../learning-configurations/SKILL.md) (ORA_LEARNING_CONFIGURATIONS), as detailed below; no new executor in Common. |
| C8 Learning prerequisites/outcomes | Intended sections/fields and Talent profile dependencies | Profile-type design below; do not confuse Talent/Model Profiles with CAPs or invent a mutation provider. |

Provider availability does not prove target readiness. Current resource-graph
gaps and provider gates remain in force; a missing contract blocks its affected
operation without preventing independent supported work. Advisory assessment
is not end-to-end automation.

Hand C6 CAP intent to the existing CAP child, never to the profile-value
provider. CAP maintenance is not a profile-value operation, even when a supplied
requirement confuses the two. Common does not create CAPs, assign contributors
or roles, or assume an empty baseline. Preserve any input discrepancy for
clarification without changing the child contract.

External provider configuration, audiences/groups, resources, catalog master
data, assignments and other transactions are outside Common's own task scope,
not outside the offering-wide assessment. Capture their applicability and route
selected work through the offering's owning child workflow.
Preserve the working Audience Data Loader/criteria contracts. Approval-rule
customization is separate HCM Tool work, not an implicit Common setup change.

## C7: non-provider task intake

Hand off to [Learning Configurations](../../learning-configurations/SKILL.md)
with known decisions and evidence. Its task files own detailed defaults and
background-processing guidance; preserve the intake below for Common callers.
The child includes a full configuration inventory and explicitly incomplete
live contracts, not a new execution fallback.

The current catalog has two tasks in ORA_LEARNING_CONFIGURATIONS:
`CUSTOM_CONFIGURE_LEARNING_DEFAULTS` and
`CUSTOM_CONFIGURE_BACKGROUND_PROCESSING`. Both have CSV and export/import
support false. The older CUSTOM_LEARNING_SETUP grouping and five individual
task identities must not be used as the current catalog route.

Use the five business topics below without treating each as a
separate current FSM task. The first four require the Learning Configurations
owner to bind the requested fields to the supported defaults/configuration
workflow; the taxonomy does not by itself prove those fields or operations.

| Topic | Ask only for unresolved decisions | Completion evidence to request |
| --- | --- | --- |
| Conversation defaults | Which Learning conversation behavior, audience and default should change? Resolve actual current fields; do not reinterpret this as AI-agent deployment. | Before/after values and the agreed persona scenario. |
| Calendar event templates | Which learner/instructor templates, languages, event details and delivery channels? Keep profile enablement separate from template content. | Approved template revision and a sample event/ICS for each audience. |
| Assignment and catalog defaults | Which exact defaults/populations, and what new/existing-item behavior? Obtain current supported fields first. | Saved defaults plus representative creation/assignment behavior; do not assume existing records were rewritten. |
| Alerts | Which alerts, recipients, conditions, timing and channel? Reconcile with calendar integration and notification-pattern choices. | Configuration, processing evidence and expected delivery/non-delivery cases. |
| Background processing | Which process, workload, schedule/timezone and concurrency requirement? Reuse a suitable schedule. | Exact approved job/parameters/schedule, terminal status and downstream effect when an executor is declared. |

Do not flip flags, invent import modes/business objects or substitute generic
REST/ESS calls. Preserve a design proposal and identify the missing task
contract and owner. Recommendations require source-confirmed fields and
permitted values; never invent concurrency defaults or job identifiers.
An alert configuration does not prove delivery, and a submission does not
prove process completion.

## C8: prerequisites and outcomes

Confirm Talent Management availability and whether the requirement concerns
prerequisites, outcomes or both. Capture relevant content sections, displayed
fields and intended Learning pages. The reviewed
[Oracle setup guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/set-up-oracle-learning.html)
distinguishes the Prerequisite profile type from Person sections with the
Learning Outcomes subscriber. Check Dynamic Skills applicability separately.
Do not confuse these with CAPs or create worker/person records to configure
them. Keep the design pending a selected profile-type workflow, and validate
administrator setup and learner-facing behavior after authorized configuration.

## Non-FSM foundation handoffs

These three capability handoffs have no invented FSM task codes:

- **Data Load and Migration Foundation Skill**: Learning Assignment / Learning
  Record Data Load; capture object, operation, source data/artifact, target and
  reconciliation needs. Use its declared Data Loader route. HDL, HSDL, FSM
  export/import, setup migration and integrated workbooks are available only
  when the selected provider explicitly supports that operation.
- **Background Process Foundation Skill**: Learning Configurations; capture the
  exact job contract, parameters, existing schedule, timezone and monitoring
  requirements. Use the selected ESS or already-declared loader workflow,
  never a job package inferred from a display name. The reviewed
  [process guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
  distinguishes Oracle-managed/customer-scheduled and Support-only jobs.
  Verify language prerequisites, avoid duplicate schedules, and monitor the
  original request rather than resubmitting an uncertain operation.
- **Visual Builder and Redwood Extension Foundation Skill**: Learning Resources,
  Catalog and Assignment; capture page, persona, business rule/page property,
  agent-access requirements and publication environment. Select an approved
  extension workflow before changing/publishing anything. Profile enablement
  does not deploy an extension or grant agent access. No extension executor
  is supplied by this Common skill.

## Coverage and evidence limits

Common owns its profile, lookup and flexfield decision guidance; CAP detail
belongs to the CAP child. Security, search, configuration and Talent-profile
work require the appropriate supported execution contracts beyond this intake.
Record unsupported or uncertain steps explicitly and ask users
only for business information they can provide, not for a guessed API.
Use [Common workflow](workflow.md) for source handling, proposals and results.
