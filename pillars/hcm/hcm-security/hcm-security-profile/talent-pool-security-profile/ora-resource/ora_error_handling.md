# Talent Pool Security Profile Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| A new profile has no Business Unit, Department, or Job Family scope selected | Stop before preview or submission and request at least one explicit scope selection; do not choose a scope automatically |
| The profile name is blank or not uniquely confirmed | Stop and request a unique profile name; do not submit a duplicate or guessed name |
| A selected Business Unit, Department, or Job Family cannot be resolved | Stop and request an exact selection from the applicable LOV response |
| Fusion reports that Business Unit security criteria require at least one value | Confirm that the FSM import contains a Business Unit child CSV row with the parent profile Name, child Name, BusinessUnitName, ViewInstanceName, and GroupingKey relationship fields |
| Fusion reports that BusinessUnitId is invalid or cannot be resolved | Stop before retry; resolve the Business Unit again and place its BusinessUnitId in the Business Unit child CSV row rather than leaving that field blank |
| Fusion reports that DepartmentId is invalid or cannot be resolved | Stop before retry; resolve the Department again and place its OrganizationId value in the DepartmentId child CSV field rather than leaving that field blank |
| Fusion reports that JobFamilyId is invalid or cannot be resolved | Stop before retry; resolve the Job Family again and place its JobFamilyId in the Job Family child CSV field rather than leaving that field blank |
| An unsupported access dimension is requested | Explain that the guide documents Business Unit, Department, and Job Family only for nonprivate-pool access |
| A role-specific profile assignment is attempted without IT Security Manager access | Stop and use an administrator with the required role or privileges |
| The Talent Pool Access check boxes are required by the request | Refuse the unsupported action because the guide states those check boxes are disabled |
| The role association is not verified | Do not claim the profile's access restrictions are effective |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Profile identity or selected scope input is missing or invalid | Correct the supplied values |
| lookup mismatch | A profile name already exists, or an LOV search returns no matching value | Choose a unique profile name or provide a different search term |
| lookup ambiguity | An LOV search returns more than one candidate | Require an explicit selection; do not choose a candidate automatically |
| FSM CSV relationship | A Business Unit child row is absent or cannot be linked to its parent profile | Correct the documented ViewInstanceName and GroupingKey values, validate a new archive, and request fresh approval |
| foreign-key resolution | Fusion rejects BusinessUnitName because BusinessUnitId is blank or invalid | Re-resolve the Business Unit, populate BusinessUnitId, validate a new archive, and request fresh approval |
| foreign-key resolution | Fusion rejects DepartmentName because DepartmentId is blank or invalid | Re-resolve the Department, populate DepartmentId from OrganizationId, validate a new archive, and request fresh approval |
| foreign-key resolution | Fusion rejects JobFamilyName because JobFamilyId is blank or invalid | Re-resolve the Job Family, populate JobFamilyId, validate a new archive, and request fresh approval |
| authorization | IT Security Manager access is missing for role association | Use an authorized administrator |
| unsupported configuration | The request requires a disabled Talent Pool Access check box or an undocumented scope dimension | Use the documented configuration options only |
| readiness missing | Required role association or prerequisite verification is incomplete | Complete and verify the prerequisite |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Lookup blocker | The unresolved or ambiguous value type and the required correction or selection |
| FSM CSV relationship blocker | The affected parent or child CSV row and the exact relationship field that must be corrected |
| Design-rule blocker | The blocked configuration choice and the documented correction path |
| Role-assignment blocker | The target role and the required Assign Security Profiles to Role task |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A profile-name or LOV lookup is unresolved or ambiguous | Do not guess a matching value or submit the profile |
| SecureByBusinessUnit is Y and a Business Unit child CSV row has a blank BusinessUnitId | Do not upload or retry the archive until the resolved BusinessUnitId is populated and the changed archive is revalidated |
| SecureByBusinessUnit is N and a Business Unit child CSV row is present | Do not upload or retry the archive until the Business Unit child row is removed and the changed archive is revalidated |
| SecureByDepartment is Y and a Department child CSV row has a blank DepartmentId | Do not upload or retry the archive until the resolved OrganizationId is populated as DepartmentId and the changed archive is revalidated |
| SecureByDepartment is N and a Department child CSV row is present | Do not upload or retry the archive until the Department child row is removed and the changed archive is revalidated |
| SecureByJobFamily is Y and a Job Family child CSV row has a blank JobFamilyId | Do not upload or retry the archive until the resolved JobFamilyId is populated and the changed archive is revalidated |
| SecureByJobFamily is N and a Job Family child CSV row is present | Do not upload or retry the archive until the Job Family child row is removed and the changed archive is revalidated |
| Talent Pool Access check boxes are disabled | Do not attempt to select or override them |
| Role association is unverified | Do not represent access as effective |

## Existing-Profile Update Diagnostics

| Situation | What Happens |
|---|---|
| Unsupported removal, replacement, clearing, rename, SecureBy disable, or other parent edit | Return invalid for malformed input or blocked at TPPSP.ENFORCE_UPDATE_DESIGN for unsupported operations, then RETURN_ISSUES. Disclose the unsupported delta; do not prepare a partial update or use omission as deletion. No HDL or direct REST fallback is authorized |
| Enable choice is omitted, invalid or contradictory | Preserve the live EnabledFlag when omitted. Reject invalid or contradictory supplied values at TPPSP.VALIDATE_INPUTS before lookups; do not rewrite Disabled as Enabled in task notes or previews |
| BU, Department or Job Family security is disabled and its addition lacks explicit flag consent | Return blocked at the update design gate and request the exact SecureBy flag change; do not activate scope implicitly |
| Baseline is incomplete, an added value is unresolved, or an unrelated value/ID would change | Stop before preview and disclose the affected field or collection; do not invent IDs or reuse an old baseline |
| All requested changes are already present | Report no change; submit no archive and claim no new load success |
| A revision is blocked while an earlier load succeeded | Report this revision as blocked with no new request ID. Identify earlier results as earlier execution evidence; do not label this revision completed or reuse its previous load status as a new result |

## Validation-Stage Diagnostics

| Situation | What Happens |
|---|---|
| Initial input has valid identity and selected scope names, but derived IDs or relationship defaults are unset | Continue to the declared resolver/defaulting nodes; do not classify those unset outputs as invalid initial input. |
| Lookup cannot resolve a selected scope or confirm uniqueness | Return unresolved and stop; defaulting cannot supply a guessed value. |
| Defaulting encounters a conflicting supplied value | Return defaults_blocked; require correction rather than overwriting it. |
| Completed CSV still has a blank scope ID, missing child or invalid relationship | Return prepared_invalid at TPPSP.VALIDATE_PREPARED_CSV; do not report readiness or request upload approval. |

## Terminal Semantics

| Situation | What Happens |
|---|---|
| New-profile branch reaches TPPSP.READY | Return task-rule validation readiness only; no import or role-assignment success is implied |
| Delivered-profile branch reaches TPPSP.READY_DELIVERED | Return delivered-selection readiness only; no creation defaults are applied and no role-assignment success is implied |
| Reporting effective role access | Require verified role association on either branch; otherwise return issues |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPPSP.READY | terminal | 80 | terminal | none | TPPSP.ENFORCE_DESIGN | stop | All documented validation, dependency, lookup, and design gates pass |
| TPPSP.READY_DELIVERED | terminal | 85 | terminal | none | TPPSP.ENFORCE_DELIVERED_DESIGN | stop | Delivered-profile selection passes its applicable design gates; this does not create a profile or prove an unverified role association |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | A validation, dependency, lookup, authorization, or design gate fails |
| TPPSP.READY_UPDATE | terminal | 86 | terminal | none | TPPSP.ENFORCE_UPDATE_DESIGN | stop | Existing-profile update gates pass; return preparation validation only, not import success |
