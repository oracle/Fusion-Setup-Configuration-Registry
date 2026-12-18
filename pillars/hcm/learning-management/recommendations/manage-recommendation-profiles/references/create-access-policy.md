# Access assessment for administrator creation

Apply this policy to supported administrator creation through Core Data Loader,
including single and bounded multi-profile loads, conversational input, linked
workbooks and raw captured input. It defines the access assessment required by
REC-DEPENDENCIES; it does not change profile eligibility or business validation.
Updates follow [profile maintenance](profile-maintenance.md), and no-change reuse,
processing recovery and excluded operations retain their own contracts.

## Preparation and assessment

Ordinary creation does not require a separate Role Access Check provider,
standalone administrator-create permission reader or access-check certificate.
Do not block solely because that reader or a permission mapping is unavailable,
or ask the customer to supply one. No additional role assertion, workbook field
or saved access artifact is required.

Establish the configured target, active project/Run Book, actual unwaived task
plan and authenticated principal through the selected Core route. Perform each
declared metadata, dependency and reference check at its existing workflow step.
REC-DEPENDENCIES must not require a lookup result from a later node before that
node can run. A successful secured read establishes access to that read only;
it does not certify profile creation, UCM upload, load initiation or ESS rights.

Assess the current operation from those observations and any applicable known
authorization failures. When the required checks for the reached stage succeed
and there is no unresolved applicable denial, continue through the existing task
graph even if effective write grants have not been independently verified.
Record the basis and unverified write-grant limitation in the existing task
findings. Passing this assessment means the creation preparation policy is
satisfied, not that all privileges have been verified.

Local input validity, a role label, a supplied success flag, a token-cache entry
or a historical successful load cannot replace current required checks. The
workflow obtains its observations through the selected Core clients; supplied
evidence does not authenticate itself. Do not turn an absent grant evaluator into
a missing required observation.

## Decisions and scope changes

| Evidence at the reached step | Action |
| --- | --- |
| Required observations are complete, no applicable known denial, write grants independently unverified | Continue the declared creation route and retain the limitation in task findings and preview. |
| Applicable authorization denial | Stop the affected operation; retain the scoped failure and supported recovery action. A role statement, unrelated successful read or old receipt cannot clear it. Require current reassessment after remediation. |
| Required read or prerequisite is failed, incomplete, stale or unavailable | Stop with its actual failure class and next action. Missing evidence, transport errors and ambiguous empty results are not proof of a missing administrator grant. |
| Environment, principal, operation, selected subset or relevant input changes | Reassess affected evidence and invalidate the affected preview. Never transfer an observation or approval to another scope. |
| A conditional audience, recommender, objective or feature contract requires further evidence | Complete that declared check. This policy does not waive it or select an alternative reader. |

Keep the current-role Popular/Trending with User Group qualification block,
skills-feature checks, objective prerequisites and reference eligibility rules.
Apply the policy to every selected create unit; a sibling's assessment cannot
hide another unit's failed prerequisite. Excluded and held rows remain excluded.

## Core preview and execution

Use the existing ordered `ruleResults` entries (`source`, `status`, `issues`,
`changes`). Attribute completed observations to their declared nodes. A resource
can report `passed` only after all its applicable checks pass; an access
assessment does not complete its other dependency checks or later nodes.
Missing or failed required checks remain blockers. Do not introduce new Core
statuses or mark a failure overridden to implement this policy.

For assessed access, retain a warning in the dependency resource's issues and
carry it into Core's in-memory Task Hook preview, for example:

> Write permissions have not been independently verified; Fusion will enforce
> them during the approved load.

Explain this limitation when reporting the access assessment during preparation,
before requesting Core's preview. Core's customer-facing preview Markdown has a
fixed format and does not display these technical findings. Display that Markdown
verbatim; do not insert the warning or another question into its approval table.
The warning needs no separate confirmation. Core still validates and captures
the exact input, presents its immutable preview and obtains its normal exact-load
approval. No local proposal, assessment or task-rule result authorizes a write.
Use only the declared loader route; no permission-probe write or ACS/REST/browser
fallback is selected here. An actual upload or load denial remains a failure:
retain confirmed receipts and partial results, stop, and reconcile without
automatically replaying the operation. Normal saved-state and processing checks
remain required before claiming completion.


## Conditional native saved-list selection

For explicit native saved lists, REC-LOOKUPS performs the
[saved-list selection assessment](saved-list-selection-access.md) using the
current verified subject and existing Core GET session. A reviewed role mapping
may satisfy this conditional check while preserving unverified-grant/deployment
warnings, consistent with the policy above. Custom/unmapped roles need a current
owner audit; denies and incomplete/stale evidence block. This does not introduce
a general administrator-write certificate or a permission-probe mutation.
