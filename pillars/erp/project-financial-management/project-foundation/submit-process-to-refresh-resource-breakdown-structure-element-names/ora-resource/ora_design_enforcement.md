# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Submit | Error |  | A scoping parameter is supplied or the preview conceals the global effect | Approval must describe the global name/translation refresh and possible duplicate cleanup. Reject unsupported scoping parameters. | No |
| Submit | Error |  | The plan promises preservation of duplicate cached-name IDs | Cleanup can keep the lowest name identity, repoint dependent elements and delete redundant names/translations in committed batches. Disclose reference changes and do not promise stable duplicate name IDs. | No |
| Submit | Error |  | ESS success is presented as proof that duplicate cleanup completed | Cleanup can skip on its lock timeout or log an error while the refresh continues. A successful refresh does not prove duplicate cleanup succeeded. | No |
| Submit | Error |  | The plan promises full rollback after a later refresh error | The refresh rolls back its own uncommitted work and raises an error, but previous cleanup commits can remain. Inspect current state before any new preview. | No |
| Submit | Error |  | The request supplies date/language overrides or promises stale-translation preservation | The process uses target current-date predicates for effective-dated persons, jobs and organizations and rebuilds source translations. Do not supply a date/language override or promise preservation of stale source translations. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RBN.DESIGN | step | 5 | design_enforcement | passed->RBN.GATE;failure->RBN.ISSUES | RBN.REFERENCES | stop | Enforce task scope, side effects and accurate completion claims |
