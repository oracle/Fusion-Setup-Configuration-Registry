# Project Team Member attributes

An effective-dated project team-member assignment and its role, email and user identity.

SRC object code: `ProjectTeamMember`. Owner: Project Management. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Project Team Member`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Team Member End Date | — | Team Member End Date | `endDateActive` | End date of the project-team assignment; evaluate with the policy effective date. |
| Projects Track Time | — | Projects Track Time | `pjsTrackTime` | Project team-member time-tracking indicator; not an approval routing role. |
| Project ID | — | Project ID | `projectId` | Identifier of the project owning the team assignment. |
| Project Party ID | — | Project Party ID | `projectPartyId` | Identifier of the project party/team-member record. |
| Team Member Start Date | — | Team Member Start Date | `startDateActive` | Start date of the project-team assignment. |
| Team Member Email Address | — | Team Member Email Address | `teamMemberEmailAddress` | Email address of the project team member; not automatically a workflow user identifier. |
| Team Member Role Name | — | Team Member Role Name | `teamMemberRoleName` | Role on the project team; resolve the person and effective assignment before routing. |
| Team Member User Name | — | Team Member User Name | `teamMemberUserName` | Workflow-capable user name associated with the project team member; verify effective identity. |
