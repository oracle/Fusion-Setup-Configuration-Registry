# Organization Costing Rule Defaulting

Defaults affect only new working input and must be disclosed in preview. Supplied valid values take precedence. No default fills or clears existing Fusion rows.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ScheduleType | LABOR; serialize the resolved code explicitly | New logical request omits schedule type | No | |
| StartDateActive | Current calendar date of the computer running the skill, without timezone conversion; record and disclose the date used; hold if unavailable | New logical request omits start; never rely on CSV element omission or substitute Fusion's displayed date | No | |
| Scope and references | No guessed business unit, organization, labor rule or rate schedule | Every new row | No | |
| EndDateActive | Require an explicit end date in this first version; no automatic end-date default | New logical request omits end | No | |
| Organization joined dates | Derive only from a uniquely verified current organization record; not rule dates | Organization-scoped row | No | resolve_organization_rule_scope |
| Overtime defaults | Do not invent or copy a project/task default while this scope is held | Every new row | No | |
| Existing rows | Preserve every existing value; no new-record defaults | Verification or no-op | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFOCR.DEFAULTS | step | 20 | apply_default | resolved->PJFOCR.REFERENCES;issues->PJFOCR.ERROR | PJFOCR.INPUT | stop | Normalize new logical input without altering existing rows |
