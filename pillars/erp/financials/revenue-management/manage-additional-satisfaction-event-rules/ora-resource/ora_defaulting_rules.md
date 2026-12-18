# Additional Satisfaction Event Rule Defaults

Task: Manage Additional Satisfaction Event Rules (ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES).

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| SetId | 0 | New root rule using confirmed COMMON-set import contract; SRC-ASE-VO | No; another set needs separate evidence |  |
| EnabledFlag | No implicit root default | Ask for explicit intent; UI defaultY is not an import VO default; SRC-ASE-UIVO / SRC-ASE-VO | Never replace supplied intent |  |
| Query.EnabledFlag | Y | Materialize Y before validating a new query when its flag was omitted. Preserve an explicit N; EO default is confirmed; SRC-ASE-QB-EO | No |  |
| Priority and fulfillment basis | No default | Business intent always supplied or preserved | No |  |
| ContingencyId and InUseFlag | Do not manufacture customer values | Qualified import identity mapping and observed system state only | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASE_DEFAULTS | step | 20 | apply_default | pass->ASE_DEPENDENCIES;missing->ASE_RETURN_ISSUES;invalid->ASE_RETURN_ISSUES | ASE_VALIDATE | stop | Selected task; evaluate only the documented applicability conditions |
