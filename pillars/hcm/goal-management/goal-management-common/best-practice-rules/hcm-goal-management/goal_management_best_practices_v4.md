# Goal Management Configuration Best Practices v5

## Source and applicability

This advisory supplement adopts the supplied **Goal Management Best Practices
v5.docx**, titled **Goal Management Configuration Best Practices**, for
performance and development goal configuration. It covers goal settings,
libraries, review periods, performance goal plans, approvals, notifications,
and page configuration. Goal Plan Sets are excluded from this adoption at the
user's request; this exclusion does not remove or change existing support.

| Provenance | Value |
| --- | --- |
| Source file | Goal Management Best Practices v5.docx |
| Source SHA-256 | aafbe559833e8a33b26396d159fe673cea40b4b05b6464bf346dac39bbbe3fd1 |
| Review date | 2026-10-30 |
| Previous source | Goal Management Best Practices v4.docx, reviewed 2026-10-29 |
| Previous source SHA-256 | be485f61393dd7ed786015164d862c0b710542d39002ec6c3e6cfae21139407c |
| Adoption | All source sections and GM01-GM08, except Goal Plan Sets |
| Source treatment | Paraphrased advisory supplement with explicit compatibility qualifications; not a byte-for-byte copy |
| Reviewer comments | V5 retains organizational-scope and Alert Composer comments; both clarifications now appear in its body. The Goal Plan Set comment was removed. |

The existing filename is retained to preserve repository links. This document
now reflects v5. Compared with v4, v5 removes alignment and Goal Plan Sets
from the optional-feature examples, names target outcomes explicitly, lists
the organizational restriction fields, and names Alert Composer in the
notification recommendation. GM01-GM08 are unchanged. Removing alignment
from an example list does not establish that the feature is unsupported.

The [reference index](README.md) defines authority and task ownership. Current
Oracle documentation, target-tenant behavior, and the owning task contract
govern applicable behavior. This supplement does not supply tenant facts,
configuration values, execution authorization, or new mandatory Task Nodes.
Recommendations become configuration choices only through the existing
workflow and its input, preview, approval, and verification requirements.

The canonical baseline and its `source-integrity.json` remain separate from
this supplement. The checksum above identifies the supplied Word document,
not the canonical baseline or this paraphrase.

## Best practices to apply first

1. **Reuse common configuration.** Reuse a goal plan or library goal where
   populations share the same process. Separate them when requirements
   materially differ; do not automatically merge existing records.
2. **Plan foundation settings first.** Decide relevant profile options,
   lookup values, and the library approach before dependent configuration.
   Existing suitable setup can be reused; optional setup is not a universal
   prerequisite.
3. **Make eligibility explicit.** Identify approved population criteria such
   as Business Unit, Legal Employer, Department, Job Family, or Location when
   restriction is needed. Distinguish plan eligibility from library
   availability; resolve the supported fields and values through the owner.
4. **Govern reusable libraries.** Maintain a small, current, searchable set
   of performance and development goals relevant to recurring needs.
5. **Design the performance cycle.** For an annual process, define plan
   dates, optional goal-setting windows, editing rules, and population scope.
   Annual planning guidance does not prohibit other supported cycles.
6. **Use approvals selectively.** Identify initial submissions and material
   changes that need business approval. Avoid unnecessary routing for minor
   changes while preserving the configured process and FSCR execution gates.
7. **Enable features for a stated need.** Consider weights, measurements,
   tasks, target outcomes, and sharing individually. Do not enable
   omitted features or infer their configuration codes from this guide.

## Setup objects and relationships

| Setup object | Purpose and recommendation | Owning guidance |
| --- | --- | --- |
| Goal profile options | Enable required capabilities only; include decimal weights or requested feedback when the business process needs them. | Goal Management Common profile definition/value tasks; retain the distinction between definitions and configured values |
| Lookups and values | Establish appropriate categories, priorities, statuses, and related values before dependent goals or plans. | Common lookup/value-set providers; current metadata determines supported values |
| Descriptive flexfields | Capture approved information only when delivered fields do not meet the need. Flexfields and lookup values are different setup objects. | Common descriptive-flexfield task and its provider |
| Goal libraries | Provide reusable templates with clear names, descriptions, and success criteria. | Separate Performance and Development Library Goal tasks |
| Library-goal availability | Decide who can see and add each goal; restrict by Business Unit, Legal Employer, Department, or Job Family only where needed and supported. | Library Goal availability and scope resolution; role audience and organizational scope remain distinct |
| Review periods | Define the performance calendar; establish the period before its related regular goal plans. | Review Periods task |
| Performance goal plans | Define population and cycle dates, eligibility or included workers, optional counts and weights, and editing rules. | Goal Plans task with regular/Primary applicability preserved |
| Development goals | Support ongoing learning and growth outside or alongside the annual performance cycle. Use development libraries and applicable feature/profile configuration. | Development Library Goal task and declared Career Development dependencies |
| Approval rules | Define which changes require manual approval and keep manual/automatic conditions complementary. | Existing HCM approval owner |
| Notifications | Inform workers, managers, and HR of meaningful actions only; use applicable Alerts Composer events and templates for Redwood goals. | Existing alert/notification owner for the applicable experience; retain the GM08 qualification |
| Page configuration | Show useful fields and require only information essential to a quality goal. | Existing page-configuration guidance and supported owner; field visibility does not grant security privileges |

Use [dependent setup routing](../../dependent-setup-routing.md) for concrete
shared-object requests. A recommendation here does not authorize maintenance
of eligibility profiles, workforce structures, approvals, alerts, or other
providers from a Goal Management object payload.

## Recommended setup sequence

The source recommends the following planning sequence. Its required steps
describe regular performance-plan implementation, not every Goal Management
request. Reuse existing valid objects. Keep the approved runbook's ordering,
dependency checks, and separately approved operations authoritative.

| Order | Area | Source recommendation and applicability |
| --- | --- | --- |
| 1 | Goal features and profile options | Optional configuration of required features, for example decimal weights or requested feedback. |
| 2 | Lookups and values | Optional categories/priorities and approved custom flexfield information, prepared before dependent goals or plans. |
| 3 | Goal libraries | Optional performance/development templates with approved titles, descriptions, and success criteria; scope by Business Unit, Legal Employer, Job Family, or Department when required and supported. |
| 4 | Review periods | Required period readiness for related regular performance plans; use the organization's performance calendar. |
| 5 | Performance goal plans | Required for the regular performance-plan scenario: dates and eligibility or included employees; optionally goal-setting windows, counts, weights, plan goals, and editing rules. |
| 6 | Approvals | Optional manager approval configuration where policy requires it. Establish the policy before launching affected transactions. |
| 7 | Notifications | Optional notifications for relevant assignment, status-change, and detail-change actions. |

This sequence does not insert a library-creation dependency into all plan
requests, require a performance plan for standalone development-library work,
or defer a dependency that the owning task needs earlier.

## GM01 Reuse goal plans when the process is the same

Prefer one performance plan when populations share process, dates, rules, and
content. Consider separate plans for different cycles or goal-setting dates,
editing requirements, eligibility populations, or count/weight policies.
Use meaningful business names and include the cycle when useful. Similar
names alone are not proof that records can be reused or merged; preserve
the task's identity and duplicate-resolution checks.

## GM02 Align goal-plan dates with the review period

For regular plans, establish the review period first and keep plan dates
within it. Configure a goal-setting period when goal entry must be time-bound.
Review add, edit, cancel, and delete permissions for each actor.

**Compatibility qualification:** the source discusses employee and manager
editing together. Existing FSCR Goal Setting Info restrictions apply to
workers only. Manager/HR permissions use their separate supported controls.
Preserve the [Goal Plan design contract](../../../goal-plan/goal-plans/ora-resource/ora_design_enforcement.md),
including Primary-plan exceptions and confirmation of proposed missing
goal-setting dates. Do not attach a review period to a Primary plan.

## GM03 Keep goal counts and weights simple

Use minimum/maximum counts only for an explicit organizational policy and
avoid unnecessarily large required goal counts. Enable weights when relative
weighting serves the performance process. When weights are required, consider
100-percent enforcement and agree how decimal precision and rounding work.

These are decisions, not new defaults. Preserve existing regular/Primary
defaulting, nullable maximum-enforcement semantics, and the verified
maximum-before-enforcement sequence. Do not infer enforcement from a count,
invent a rounding algorithm, or repeat backend validation as a new blocker.

## GM04 Make population access deliberate

Use plan eligibility or supported included-worker selection to identify the
intended population. Plan tests with both included and excluded employees
before assignment or launch. Different organizations alone do not require
separate plans when their process and requirements match.

Testing is a recommendation requiring the selected validation workflow; it
does not add an unsupported pre-assignment population-count requirement or
start worker transactions. Eligibility-profile maintenance stays with its
owner. Configuration, activation, and assignment retain their existing gates.

## GM05 Maintain a small high-quality library

Create reusable goals for recurring business priorities, common role
expectations, and development needs. Review each goal for:

- a clear name, brief description, and useful success criteria;
- an appropriate category where applicable;
- relevant Business Unit, Department, Legal Employer, or Job Family scope
  where restriction is needed and the current contract supports it;
- active status when the goal is ready for use.

Keep libraries searchable and current. Prefer inactivating outdated goals
over deleting goals that may already have been copied to employee records.
Follow existing usage and deletion safeguards; no automatic retirement is
implied. Name/description/category quality recommendations do not make every
field mandatory. Category requirements remain metadata-dependent.

**Compatibility qualification:** active status when ready follows the current
inactive staging, verification, and separately authorized activation flow.
Changes to a library goal do not automatically change existing worker copies.

## GM06 Separate performance and development library goals

Performance library goals support measurable work outcomes such as quality,
customer delivery, operational improvements, and business results.
Development library goals support skills, learning, experience, career
growth, and capability development. Preserve their separate task owners,
variants, categories, and applicable dependencies even though both catalog
tasks are named Goal Library.

Allow tailoring of copied goals to a person's role and circumstances where
the applicable permissions allow it. **Compatibility qualification:** this
recommendation does not enable assignee editing automatically. For a new
HR performance goal in a regular plan, including a library copy, preserve
the [existing create-only edit-permission default](../../../goal-plan/goal-plans/ora-resource/ora_defaulting_rules.md#hr-performance-goal-edit-permission-create-only):
omitted `AllowKeyAttrUpdateFlag` resolves to false, and an explicit supported
choice follows the owning task contract. Do not propagate that specific
default to unrelated development-goal operations or unspecified updates.

## GM07 Keep approval rules clear

Use manager approval for initial submissions and material changes where
policy requires it. For performance and development goals, identify the
transactions requiring manual approval and make the related automatic
conditions their logical inverse. Plan coverage for in-scope new goals,
updates, deletions, cancellations, and completions.

Delegate actual configuration to the existing approval owner. Preserve
process-specific attributes and delivered special rules; the general
recommendation is not an executable rule expression. Business approval
policy and FSCR authorization of configuration changes remain separate.

## GM08 Limit notifications to meaningful actions

Select useful notifications for assignment, cancellation, detail changes,
and status changes. Identify the intended worker, manager, or HR recipient
and avoid routine notifications that require no attention.

For Redwood performance and development goals, use the applicable Alerts
Composer events and templates through the existing owner. The cumulative
Goal Management guide also documents Goal Management Notification Settings;
do not apply that path universally to Redwood or replace all notification
routes with Alerts Composer. Confirm the target experience and supported
event before proposing configuration. This guidance supplies no new alert
codes, templates, or live execution route.

## Source coverage and supporting references

| Source section | Coverage here |
| --- | --- |
| Scope and applicability | Source and applicability |
| Best practices to apply first | Seven principles with the v5 optional-feature examples |
| Setup objects and their relationships | All eleven object rows |
| Recommended setup sequence | All seven steps with applicability qualifications |
| Performance goal plan recommendations | GM01-GM04 |
| Library goal recommendations | GM05-GM06 |
| Approval and notification recommendations | GM07-GM08 |

The Word document supplies the recommendations. Repository task contracts
supply the explicit compatibility qualifications. Public Oracle cumulative
guidance and 26D readiness were reviewed on 2026-10-29 for the notification
and approval clarifications; the cumulative pages are not presented as
versioned 26D books. Release-specific 26D implementation-book URLs were not
available during review. Recheck current documentation for future updates.

- [Oracle Redwood Goals Center implementation overview](https://docs.oracle.com/en/cloud/saas/talent-management/faigc/overview-of-implementing-redwood-goals-center.html)
- [Oracle Alerts Composer templates for performance and development goals](https://docs.oracle.com/en/cloud/saas/talent-management/faigc/alerts-composer-templates-for-performance-and-development-goals.html)
- [Oracle performance goal approval rules](https://docs.oracle.com/en/cloud/saas/talent-management/faigm/overview-of-performance-goal-approval-rules.html)
- [Oracle cumulative Goal Notifications guidance](https://docs.oracle.com/en/cloud/saas/talent-management/faigm/goal-notifications.html)
- [Oracle 26D assignment guidance and Alerts Composer considerations](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/tama-26d/26D-talent-mgmt-wn-f51177.htm)
