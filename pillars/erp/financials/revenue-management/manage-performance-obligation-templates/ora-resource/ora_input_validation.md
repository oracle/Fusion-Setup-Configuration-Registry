# Performance obligation templates: input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Satisfaction method | SatisfactionMethod | Ask which satisfaction method applies | Use the selected enabled satisfaction-method lookup code | Template creation |  |
| Template identity | Name | Ask for the template name if missing | Match exactly one header by Name in the fresh baseline. Read existing priority from that row | Existing template |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Uniqueness | Check Name and Priority independently across existing templates and the full batch. Reject collisions. | create |  |
| Effective dates | When both dates are present require start before end. Equal dates fail. | date supplied |  |
| In-use template | Read InuseFlag from the fresh baseline. If usage is active or unknown, allow only an end-date change. Keep unknown usage unclassified. | update |  |
| Package | Match the environment, task, three CSV members, metadata, ordered headers and baseline hash. Reject the batch on a mismatch. | always |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.INPUT | step | 10 | validate_input | success->POT.LOOKUPS;failure->POT.RETURN_ISSUES | none | stop | always |
