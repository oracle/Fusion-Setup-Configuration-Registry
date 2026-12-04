# Manage Collections Scoring and Strategy Assignments

Evidence: refreshed PT source label FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261102.1801.S; deliverable 26.10. Target export observed 27A; deployed compatibility remains unverified. SRC-ADE-REFRESH-VERIFIED and SRC-DEVELOPER-HELPER-CONFIRMATION establish source applicability and trusted framework results; helper internals were not independently reviewed.

## Task Nodes

|Rule ID|Node Type|Sequence|Action Type|Transitions|Prerequisites|On Failure|Applies When|
|---|---|---|---|---|---|---|---|
| ASSIGN-DEPENDENCIES | decision | 20 | resolve_dependency | ready->ASSIGN-LOOKUPS;missing->ASSIGN-DEPENDENCY-HANDOFF;blocked->ASSIGN-DEPENDENCY-BLOCKED | ASSIGN-INPUT | stop | Check the applicable references in the normalized assignment request; classify every affected row before preview |

## Required Dependency Order

|Sequence|Dependency|What Must Happen|
|---|---|---|
| 1 | Target task activation and access | Verify exact scoring and strategy assignment option and required privileges in target environment |
| 2 | Existing references | Confirm BU, profile class, scoring formula, strategy groups, currency and business level |
| 3 | Processing prerequisites when requested | Confirm applicable opt-in and successful Collections Delinquency Management before requested scoring/strategy processing; not applicable to assignment-only setup intent |

## Dependency Rules

|Dependency ID|Dependency|Mandatory|Applies When|Status|Value Source|Resolver|Why|User Guidance|Values to Fill|
|---|---|---|---|---|---|---|---|---|---|
| BU | Business unit | Yes | All rows | Environment verification required | Approved BU name | assignment_business_unit | EO BuId required | Choose existing BU in tenant | Name |
| PROFILE | Customer profile class | Conditional | Ordinary delinquent references | Environment verification required | Approved existing name | assignment_profile_class | EO ProfileClassId required | Do not use unproven All Others sentinel | Name1 |
| SCORE | Scoring formula | Conditional | Formula referenced | Environment verification required | Approved existing formula | assignment_score | EO ScoreFormulaId required | Confirm enabled/date/object eligibility separately from import name resolution | ScoreName |
| GROUP | Strategy groups | Conditional | Any group referenced | Environment verification required | Approved existing group names | assignment_strategy_group | Default and segment group identities | Confirm category, level, dates and BU set eligibility | GroupName, GroupName1, GroupName2, GroupName3 |
| CURRENCY | BU primary ledger currency | Conditional | Segment or predelinquent amount requested | Environment verification required | Verified BU ledger currency | assignment_ledger_currency | UI derives currency; FSM hook does not | Serialize approved currency explicitly | LowSegmentCurrencyCode, HighSegmentCurrencyCode, PredelinqCurrencyCode |

## Dependency Classification

|Result Category|When Used|Can Run Lookup/Create?|
|---|---|---|
| READY | Exact reference and eligibility verified | Read-only lookup only |
| BLOCKED | Ambiguous, inaccessible, incomplete or ineligible required contract | No create; stop affected row |

## Dependent FSM Setup Check

Evaluate the existing named resolvers before assignment design or candidate preparation.
For create, check each applicable reference. For update, check changed references and
the context needed to establish their eligibility; preserve unrelated references from
the current assignment export. An EnabledFlag-only update does not authorize changing
or rebuilding its scoring formula, groups, BU or profile class. Include effective
context when an update changes business level, BU or dates, even if a reference name
is unchanged. Evaluate every supplied GroupName, GroupName1, GroupName2 and GroupName3
separately; never treat the default group's existence as proof for a threshold or
predelinquent group.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| READY | Every applicable reference has one exact target match and required eligibility evidence for this request | Continue through ASSIGN-LOOKUPS; this is no approval to write |
| MISSING | A successful authorized read with complete scope and coverage establishes zero exact matches for at least one reference, and no other applicable reference remains blocked | Return ASSIGN-DEPENDENCY-HANDOFF; proposed prerequisite work only |
| BLOCKED | Any read is unavailable, incomplete, stale, inaccessible or ambiguous; a match is ineligible; required context is absent; or prerequisite execution is uncertain | Return ASSIGN-DEPENDENCY-BLOCKED; report missing references separately but do not prepare their imports |

No match in an incomplete export, a 401/403, an empty error response or a failed
lookup is not absence proof. Import helper name-to-ID resolution does not establish
enabled state, effective dates, business-level/category or BU/reference-set eligibility.
Do not change the existing field-scoped conditional blockers or present this workflow
as a new public API resolver. A governed FSM-validation fallback, where the existing
contract permits it, remains a separately disclosed choice; it does not establish
MISSING or authorize prerequisite creation.

## Prerequisite Ownership

| Dependency ID | Assignment Fields | Owning FSM Task Code | Owning Setup | Handoff Boundary |
|---|---|---|---|---|
| SCORE | ScoreName | ORA_IEX_MANAGE_COLLECTIONS_SCORING | Manage Collections Scoring | Request the exact missing formula and business level; its owner resolves required data points and formula details |
| GROUP | GroupName, GroupName1, GroupName2, GroupName3 | ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES | Manage Collections Strategies | Request the exact missing strategy group and delinquent or predelinquent intent; its owner resolves strategies and strategy-task dependencies |
| PROFILE | Name1 | AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES | Manage Receivables Customer Profile Classes | Manual user step when creation is requested; retain the parent assignment and verify the resulting profile before resuming. An executable Profile Classes skill is not required for this manual route; do not invent defaults |
| BU | Name | Resolve the exact owning task from the effective catalog | Business Units | Hand back to the active implementation workflow for exact BU scope and owner selection; never create organization setup inside Assignments |
| CURRENCY | LowSegmentCurrencyCode, HighSegmentCurrencyCode, PredelinqCurrencyCode | No prerequisite creation route in this task | BU primary ledger currency | Resolve existing BU and ledger evidence; no currency creation or ledger modification |
| DFF | AttributeCategory, Attribute1 through Attribute15 | No prerequisite creation route in this task | Deployed descriptive flexfield contract | Retain the existing metadata/value-set gap; no automatic value or context creation |

The ownership table identifies catalog tasks, not installed executable skills.
For automated prerequisite routes, the active router/workflow must resolve exactly
one available owning skill and load its contract. If absent, disabled or ambiguous,
retain MISSING with an owning-workflow availability blocker. PROFILE has the
explicit manual route below: unavailable Profile Classes automation alone does
not block offering that user-performed step. The assistant must not substitute
another checkout, a direct API, an automated browser save or a task-local creator.
Do not add sibling tasks to this assignment package.

## Manual Profile Class Creation

Use this route only for the exact requested customer profile class. An existing,
eligible profile continues through normal reference verification without a manual
creation step. For a confirmed missing profile, if creation has not been requested,
ask whether the user wants to select an existing profile or perform manual
creation. Failed, incomplete, ambiguous or ineligible lookup evidence remains
BLOCKED; it does not establish that a new profile should be created.

| Stage | Required manual route behavior | Evidence and continuation boundary |
|---|---|---|
| Record manual prerequisite | When profile creation is requested and absence is confirmed, return ASSIGN-DEPENDENCY-HANDOFF with a manual user step for AR_MANAGE_RECEIVABLES_CUSTOMER_PROFILE_CLASSES | Retain the exact profile name, environment, applicable request scope and complete parent assignment intent; mark the prerequisite pending manual completion, not ready or passed |
| User performs setup | Ask the user to create the requested profile using Manage Receivables Customer Profile Classes in the selected Fusion environment | The user supplies and reviews that task's required business settings and saves it manually; the assistant does not create the profile, generate its import, choose defaults or automate the save |
| Capture completion | Obtain the user's completion report and relevant task/record evidence | A completion statement alone does not satisfy Name1 eligibility or prove a successful save; failed, partial or uncertain manual completion stays blocked without automatic retry |
| Verify resulting reference | Obtain a fresh supported Profile Classes read/export and review the exact profile and source-backed eligibility for the retained assignment context | Require complete authorized scope, one exact eligible match, current environment/provenance and operation-bound reference evidence. Normal export-job approval applies. Zero/many matches, inactivity or unavailable evidence stop continuation |
| Resume assignment | After verification, resume the retained parent request at ASSIGN-INPUT with fresh assignment data and affected reference checks | Keep unrequested fields/rows, rebind the new assignment design and require its normal design confirmation and exact-candidate approval. Manual profile creation authorizes no assignment import or release of another execution hold |

The durable workflow owns the manual work item and pending/completion state. The
assignment graph remains local and returns a handoff; it does not launch a user
interface or another task. The absence of an automated Profile Classes package
is an explicit manual dependency; it does not prevent using this manual route.
Actual manual-completion/verification/resume qualification remains distinct from
documented routing and offline evidence-gate tests.

## Handoff and Continuation

Assignments preparation now also enforces request-bound reference proofs and
effective-context invalidation in its offline adapter. This gate consumes reviewed
owner evidence; it does not make an unavailable owning workflow executable.
Scoring and Strategies packages are available in the current checkout. Profile
Classes creation is the user-performed manual route above; its missing automated
package is no longer an availability blocker under this declared scope. Actual
automated or manual prerequisite completion, verification and resumed assignment
qualification remain open until evidenced. No sibling package is substituted.

| Stage | Required Behavior | Evidence or Resume Context |
|---|---|---|
| Hold assignment request | Stop affected assignment preparation and retain the complete normalized batch and exact create/update intent in the active project's durable workflow record | Parent request fingerprint, environment, selected task, assignment keys, supplied values, preserve intent, current export reference and affected fields |
| Propose prerequisite | Deduplicate only the same exact owner, reference and context; keep per-row and per-field links. Resolve business input through the owning automated skill, or through the user's owning FSM form for manual PROFILE creation | Exact missing names, authoritative absence evidence, business level, BU/reference scope, dates and delinquent/predelinquent intent; no guessed formula, group, profile defaults or task definition |
| Obtain scope authority | If the parent request already explicitly authorizes this exact prerequisite scope, reuse that scope authority. Otherwise ask once whether to create the named missing setups | Separate prerequisite-creation scope approval; assignment creation or retention approval alone does not authorize it |
| Return handoff | ASSIGN-DEPENDENCY-HANDOFF is a MISSING terminal; it returns a proposed owning-task handoff or the manual PROFILE user step, not success or a cross-task execution edge | The durable workflow owns dispatch and dependency order; the assignment graph performs no mutation and launches no other task |
| Execute through owner | Scoring/Strategies use their supported owning skill, design, immutable candidate and applicable Run Book/core.data-loader approvals; PROFILE creation uses the explicit manual user route above | Verify actual prerequisite completion and current existence/eligibility; a prepared package, user statement, HTTP acceptance or import status alone is insufficient |
| Resume parent | After verified prerequisite completion, the durable workflow resumes the retained assignment request automatically at ASSIGN-INPUT without requiring the user to re-enter it | Compare request/environment fingerprints, take fresh same-task assignment data and fresh reference/eligibility evidence, rerun affected dependency checks, and create a fresh assignment preview/candidate with its own normal approvals |
| Stop recovery | Failed, partially successful, timed-out or uncertain prerequisite execution stays with its owner at its recorded recovery stage | Do not replay a prerequisite, infer completion, reuse an old assignment candidate approval, or reset the parent submission reservation |

For a bulk request, report all affected rows and do not silently submit the remaining
rows. An explicitly approved split is a new normalized scope with new preview and
candidate bindings. Shared references may reuse current complete evidence for the
same context within the batch, but not stale evidence from a previous request.

## Processing Boundary

For supplied DFF intent, use assignment_dff_context in ora_reference_lookups.md.
Do not make populated-DFF evidence a blanket prerequisite for unrelated updates
or omission-only requests. Preserve unrelated DFF values. The existing Core DFF
provider can route the exact catalog-backed Collections DFF data export and
deployment-state read with its own identity, privilege and export approval checks.
An empty export is not absence proof; sibling configuration is not target evidence.
No DFF configuration or deployment change is implied.

Successful Collections Delinquency Management and the applicable feature opt-in
are prerequisites for requested scoring/strategy processing. They are not proof
that a formula or group exists, and this resource does not submit scheduled jobs
or make processing completion a blanket gate for preparing an assignment-only
setup request. Record the processing prerequisite as not applicable to setup-only
intent, or unresolved when processing is requested without its required evidence.

Sources: existing assignment import/VO/EO and resolver evidence above; effective
FSM catalog identities; repository Asset Locations and Asset Categories owning-skill
handoff precedents. Oracle Help 26D describes assignment references and the separate
processing sequence. The equivalent 27A Help page was unavailable during this
review; this adds no release-parity or live-eligibility claim.
