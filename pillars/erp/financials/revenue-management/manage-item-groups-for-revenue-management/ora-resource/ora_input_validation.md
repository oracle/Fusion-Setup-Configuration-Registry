# Item Groups Input validation

## Request and Identity Rules

| Condition | Result | Applies When | Resolver |
| --- | --- | --- | --- |
| Group identity missing | Ask for the exact group Name | Group or membership request |  |
| Existing assignment selected | Identify the group, organization, item number and original start date. Require one match. | Assignment update |  |
| EndDate precedes StartDate | Reject the row and identify the conflicting dates | Both dates supplied |  |
| Assignment periods overlap for the same organization and item number | Reject the proposed change within or across groups. Compare the final batch with the fresh export, replacing each updated assignment's original interval. Both endpoints are inclusive and a blank end is open-ended. | Assignment creation or end-date change |  |
| Duplicate assignment identity | Reject a second row for the same resolved item, group and start date | Create or bulk request |  |
| Unreviewed field or operation | Hold the request for evidence and clarification before preparing a candidate | Every request |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IG.INPUT | decision | 10 | validate_input | valid->IG.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |
