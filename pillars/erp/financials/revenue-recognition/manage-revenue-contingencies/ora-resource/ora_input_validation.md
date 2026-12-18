# Revenue contingency input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Setup identity | Reference data set code and contingency name | Return missing identity | Ask for the missing business key | Every request |  |
| Requested behavior | Specific settings and intended operation | Return missing intent | Ask for the change to review and its intended outcome | Every request |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Task-specific inputs | Confirm the removal event, date basis and any expiration interval. Check start/end order, the reserved ORA_ prefix on a nonseed create, and name/description/notes limits of 80/240/4000 characters. | Design review |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCONT.INPUT | decision | 10 | validate_input | valid->ARCONT.DEPENDENCIES;invalid->ARCONT.ERROR | none | stop | Review identity and requested changes |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_REVENUE_CONTINGENCY::ContingencyName, AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes, AR_REVENUE_CONTINGENCY::PolicyAttached, AR_REVENUE_CONTINGENCY::RevrecEventCode, AR_REVENUE_CONTINGENCY::SetCode -->
<!-- fscr-update-fields: AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes -->
