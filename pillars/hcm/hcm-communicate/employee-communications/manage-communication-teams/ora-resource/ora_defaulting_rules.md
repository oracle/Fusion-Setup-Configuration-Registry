# Manage Communication Teams Defaulting Rules

## REST child session boundary

For REST child associations, use `scripts/build_child_association_archive.py` under the task's declared child session route.
Use one current XLSX, one verified persisted TeamId, and the selected active Run Book task context.
The core validates captured source bytes, current registered UCM schema, and task binding once.
The adapter retains root METADATA with zero parent records and preserves every validated child tuple.
Require direct registered child relationships, exact TeamId references, and POST child operations.
Evaluate task rules using captured records, then obtain approval through the same retained core session.
Generate DAT and ZIP only after approval in memory; do not persist payloads, hashes, previews, approvals, or validation reports.
For this child route, these rules replace disk-archive, file-path, immutable-file, and persisted-SHA requirements below.
Do not use the legacy offline archive builder or another endpoint for live submission.
Parent creation, FSM, lifecycle, identity, business-default, and readback rules retain their existing boundaries.

## Team Member Policy

These are user-defined skill values, not verified automatic Fusion defaults.
Apply role codes when current TeamMembers metadata, template headers, and the selected operation support `MemberTypeCode`.
Use current exact Fusion metadata and core `is_mandatory` semantics, regardless of release label.
`MandatoryStatus=Yes` or `MandatoryStatusCode=ORA_Y` means mandatory.
For new rows, core `is_required_for_create` also recognizes `MandatoryStatus=For new records` or `MandatoryStatusCode=ORA_W`.
Retain core case and whitespace normalization; a DAT header proves field names only.

| Classification | MemberTypeCode | Administrator when mandatory | Administrator when optional |
|---|---|---|---|
| Team creator | ORA_TEAM_MEMBER | Y | Blank |
| Team manager | ORA_TEAM_MANAGER | N | Blank |
| Any other Team Member | ORA_TEAM_MEMBER | N | Blank |

Mandatory and optional describe `MemberTypeCode` for the selected operation, not the administrator field.
When optional, leave `IsTeamMemberAdministrator` blank for every classification.
Classify the persisted creator only after exact worker and primary-assignment resolution.
An omitted noncreator role defaults to ordinary Team Member; an unsupported explicit role requires correction.
Require correction for conflicting supplied codes or administrator flags, including a nonblank flag when optional.
Never silently replace or clear supplied values.
Clarify creator-versus-manager classification and conflicting duplicate references before preparing one row per resolved identity.
Stop on unverifiable mandatory status, missing required headers, incompatible operations, or unresolved identity.
If metadata independently requires an administrator value while this policy requires blank, report the conflict and stop.

## Standard Defaults

| Field | Default Value | Applies When | Explicit input behavior | Resolver |
|---|---|---|---|---|
| TypeCode | ORA_CAMP_COMM_TEAM | A new standard Communication Team top-level row is prepared through the selected route | Preserve an explicitly requested supported team type | |
| StatusCode | ORA_DRAFT | A new top-level row is prepared through the selected route | Use the standard draft default unless the selected service supports and the user explicitly requests another creation status | |
| CampaignPurposes | `ORA_GENERAL` and `ORA_GET_RESPONSE` only | A REST-capable standard Communication Team child-association load is prepared and the request omits Campaign Purposes | Resolve both exact enabled values through Manage Communicate Lookups from Common Lookup type `ORA_IRC_EMP_CAMP_PURPOSE`, then populate CampaignPurposes.PurposeCode and leave the new local CampaignPurposeKey blank after parent TeamId resolution. An explicit Campaign Purposes list, including an explicit empty selection, replaces this default | resolve_campaign_purposes_from_communicate_lookups |
| Templates | One exact active `Blank` template for each ORA_BASIC, ORA_ADVANCED, and ORA_HTML editor type | The first REST team create omits Templates | Automatically prepare the child rows after parent TeamId resolution. An explicit Templates list, including an explicit empty selection, replaces this default; never apply on FSM fallback | resolve_default_blank_templates |
| TeamMembers | One Team Members child row for the recorded parent creator | A REST parent team create is requested with `include_persisted_creator`, then succeeds | Before the parent preview, record the creator-membership intent. After parent readback, read CreatedBy and CreatedByDisplayName, resolve exactly one active worker and primary assignment, and merge that creator with any requested distinct members. This requirement cannot be removed by an explicit empty Team Members selection; never apply on FSM fallback. The later child archive still requires its own immutable approval. | find_team_member_by_word |
| TeamMembers.MemberTypeCode | Creator ORA_TEAM_MEMBER; manager ORA_TEAM_MANAGER; any other member ORA_TEAM_MEMBER | The current template and operation support MemberTypeCode | Use the Team Member Policy classification table. Correct conflicting supplied values before preview; do not overwrite them | find_team_member_by_word |
| TeamMembers.IsTeamMemberAdministrator | Creator Y; manager N; any other member N only when MemberTypeCode is mandatory; otherwise Blank | Current exact metadata establishes MemberTypeCode mandatory status for the selected operation | Require compatible metadata and header support. A conflicting supplied value requires correction; never silently replace or clear it | |
| SubscriberCode | EMP_EVENT | A new Express Communication Team or ORA_BU_COMM_TEAM row is prepared | Apply only to the Express-team type; do not add it to a standard team | |
| Unrequested optional REST root fields | Blank | A root field is optional in current registered metadata and exposed by the generated template | Do not derive a default for new flags, including IsUserCommTeamManager; preserve the required Draft/type/name/blank-TeamId create semantics | |
| RestAction | POST | A REST-capable top-level, child association, Activate, or Inactivate row is prepared for REST Data Loader | Use POST for a requested create or lifecycle action through communicateUICommTeams_updateTeamDetails. Use the requested documented activate or inactivate payload; never reuse a placeholder from a generated sample | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCT.APPLY_DEFAULTS | decision | 4 | apply_default | applied->MCT.ENFORCE_DESIGN;preserved->MCT.ENFORCE_DESIGN;blocked->MCT.HANDLE_ERROR | MCT.CHECK_DEPENDENCIES | stop | For a new standard Communication Team, apply ORA_CAMP_COMM_TEAM and ORA_DRAFT through either route. With confirmed REST capability, also apply POST, resolve omitted CampaignPurposes through Manage Communicate Lookups from ORA_IRC_EMP_CAMP_PURPOSE only to ORA_GENERAL and ORA_GET_RESPONSE, and after parent creation resolve the recorded creator to one active worker and primary assignment and prepare its Team Members child row; also resolve omitted Templates to the Basic, Advanced, and HTML active Blank defaults. On FSM fallback, preserve the FSM task-CSV shape and do not add REST fields or child rows. Apply EMP_EVENT only for ORA_BU_COMM_TEAM without changing unrelated supplied values. For TeamMembers, apply user-defined role policy after exact persisted-creator and active worker/primary-assignment resolution: creator ORA_TEAM_MEMBER, manager ORA_TEAM_MANAGER, other member ORA_TEAM_MEMBER. Determine MemberTypeCode mandatory status from current exact metadata using core is_mandatory and operation-applicable is_required_for_create, regardless of release label. When mandatory, IsTeamMemberAdministrator is Y for creator and N for others; when optional, keep it blank for every classification. Require current compatible metadata and template headers. Stop for unverifiable mandatory status, missing required fields, operation or independent administrator-requiredness conflicts, unresolved identity, contrary supplied values, or ambiguous creator-versus-manager and duplicate classifications. Require correction; never silently replace or clear supplied values. For REST child associations, use build_child_association_archive.py with current captured XLSX and registered UCM schema, zero parent records, one verified TeamId, direct child relationships, and POST operations. Use same-session core preview and later approval; generate payloads only in memory after approval. Never require disk payloads, saved previews, or persisted hashes for this route. For new CampaignPurposes rows, fill PurposeCode from each enabled LookupCode and leave the local numeric CampaignPurposeKey blank; never use a lookup code as that surrogate. |

## Open TBD Items

| TBD Item | Owner | Blocker | Next Action |
|---|---|---|---|
