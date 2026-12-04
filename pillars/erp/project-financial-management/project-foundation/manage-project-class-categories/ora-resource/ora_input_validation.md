# Project Class Category Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Create identity | Exact target/project/task, operation=create, ClassCategory and category StartDateActive | Return missing fields without preview | Supply a unique category and explicit start date | Create | |
| Class codes | At least one ClassCode with explicit StartDateActive and one or more SetCode values | Return missing hierarchy | Supply the requested codes and existing sets; no prerequisite creation | Create | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Names and descriptions | Require nonblank category/code names at most 240 characters; optional Description at most 2000. Preserve exact case and text | Create | |
| Dates | Require real calendar start dates. Accept ISO YYYY-MM-DD; serialize YYYY/MM/DD. End may be blank or omitted; a supplied end cannot precede that row's start | Category and every code | |
| Flags | Supplied MandatoryFlag, AutoaccountingFlag, PickOneCodeOnlyFlag, AllowPercentFlag, Total100PercentFlag and AllTypesValidFlag must be Y or N | Create | |
| Presence and surface | Reject explicit null, blank identities/flags/start dates, internal IDs, unknown inputs, translations and DFF values. Allow blank Description and open EndDateActive for new rows. ObjectType, if supplied, must be PA_PROJECTS | Create | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.INPUT | step | 10 | validate_input | valid->PJFCC.ARTIFACTS;invalid->PJFCC.ERROR | none | stop | Every create request; validate shape before reference resolution |
