# Learning security decision support

Use these packaged design prompts alongside the public Oracle security and
catalog references below. They are not an entitlement list or authority to
assign roles. Select only relevant capability groups; mixed operating models
are valid. Missing access information means unknown/not applicable to assess,
not no privilege needed, all data access or permission to invent a role code.

## Three independent decisions

Capture **who**, **which actions**, and **which scope**. Functional roles,
duties and privileges determine actions. HCM person security/data roles define
people/record scope; hierarchy or area of responsibility must be established,
not assumed. CAPs define specialist catalog segments, while learner visibility
and access groups address a different access question. A CAP is not person
security and profile enablement is not a security grant.

This separation agrees with [Oracle's Learning catalog access guidance](https://docs.oracle.com/en/cloud/saas/talent-management/falct/how-the-oracle-learning-catalog-works.html).
Use current [Securing HCM and Security Reference links from Learning setup](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/set-up-oracle-learning.html)
when validating the selected release. Resolve exact role/duty/privilege codes
and inheritance using the separately selected security workflow; display names
from a design discussion must not be serialized as guessed codes.

## Focused discovery and handoffs

| Capability | Questions / proposed design | Boundary and validation |
| --- | --- | --- |
| Catalog | Who manages all items, only self-paced/events/courses/paths, or a defined segment? Who only views? Who maintains CAPs or may deactivate/delete? | Distinguish all-items management from segmented catalog management and CAP maintenance. Route segment design to the existing CAP child; verify action privileges independently. Never grant all-items access to solve a missing contributor assignment. |
| Assignments, audiences and assignment profiles | Who assigns/views for everyone, a defined population, their team or themselves? Who can perform mass actions, delete or withdraw completed assignments? | Separate action duties/privileges from HCM person security, data roles, hierarchy and AOR. Audience definitions and assignment profiles do not grant person access. Mass/delete/withdraw permissions need explicit scope and impact review. |
| Delivery resources | Who manages classrooms, instructors and suppliers; which resources and events may an instructor handle? | Verify the required duties, data policies and actual event/offering assignment. Do not assume supplier scope equals person scope. |
| Learner/manager | Which own required/voluntary learning and certificate actions are needed? Which team assignments should managers see, including hidden-assignment settings? | Keep self-service actions distinct from manager hierarchy and object visibility. Verify exact role type and code rather than inferring them from a display name. |
| Communities | Who administers, owns, joins or views communities? Which populations and membership rules apply? | Missing functional mappings need evidence. Membership, visibility and person scope require separate decisions; no automatic full access. |
| AI agents | Who builds/configures, invokes or monitors agents? Which external backends, collaboration channels, schedules and Learning actions are used? | Builder/admin duties are not runtime end-user access. Verify each exact release-specific permission and underlying HCM action/data security through the selected agent/security workflow; extension placement does not grant them. |
| Integrations and alerts | Who configures content/calendar/virtual providers or alerts; who receives/views messages? | Functional gaps remain unresolved. Route to External Providers or Learning Configurations after the relevant owner confirms supported security; recipients do not become configuration administrators. |
| Reporting | Who creates/administers versus views reports, for all people, a defined population or a team? | Separate report/catalog permission from HCM data scope and report execution identity. A missing report-creation mapping is not permission to assign a broad Learning role. |

Reuse known answers; ask only unresolved applicable questions. For example: “Should
regional specialists manage only their catalog segment, only their region's
learners, or both?” They are two independent scopes, not one security switch.

## Operating-model recommendations

This skill recommends discussing centralized catalog ownership for shared content,
with segment-specific administration where needed. Distributed geographic or
business-function models may combine central/shared catalog management with
regional/function CAPs. Assignment administration may similarly be centralized
or limited to governed populations, with line managers retaining team scope.
These are design choices to confirm, not defaults to apply to every tenant.

Agree whether delivered roles meet the required scope or governed custom-role
design is needed. Follow customer policy; do not claim Oracle universally
prohibits delivered production roles. Apply least privilege, segregation of
duties and the supported current-release design.

## Output and acceptance

Produce one decision row per persona/capability/scope: synthetic persona label,
business action, functional starting point, exact-code verification status,
person/record scope, catalog segment, visibility, configuration dependencies,
owner, source coordinates and unresolved questions. Never copy a real-user
roster into the skill or project records.

Route person-security design to HCM Security Profile and role-to-profile
association to HCM Data Role; use the existing
[CAP child](../../learning-catalog/manage-catalog-administration-profiles/SKILL.md) only for
catalog ownership. Broader design uses
[Security Role Guidance](../../../../../shared/best-practices/security-role-guidance/SKILL.md).
If a specific executable security workflow is absent, preserve the decision
handoff and name the missing contract. Do not assign a broader delivered role
as a shortcut or use direct REST, a loader or the browser as a fallback.

Require positive and negative tests with synthetic personas: permitted action
on an in-scope item/person; denied action or out-of-scope item/person; read
versus manage; regional/functional isolation; manager hierarchy/hidden records;
learner visibility; and agent actions honoring the same underlying security.
A successful role assignment alone is not proof of correct least-privilege
behavior. Role grants are outside this skill and need their own exact target,
payload, approval and readback workflow.
