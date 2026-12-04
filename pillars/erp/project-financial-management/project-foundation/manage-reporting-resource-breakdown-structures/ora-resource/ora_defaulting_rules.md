# Reporting RBS Defaults

Apply create defaults only to a new object. Never normalize existing setup during a description update or read.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| RbsType and CentrallyControlFlag | REPORTING and N, matching independently exported task UI creates | New global header | Reject conflicting unsupported flags | |
| AutoAddResFlag, disabled-class flags, UseForAllocFlag, UseForCmtCtrlFlag and UseForIcBillingFlag | N | New header | Reject conflicting unsupported flags | |
| Working version | Native header initializer creates VersionNumber 1 WORKING, copying Name, Description and dates with start set before end; VERSION CSV has no data rows | New header, no explicit version | No separate version override | |
| Staged Job Set | Stage 1 initialized version SetCode is blank and business completion is pending; a separately gated Stage 2 uses the saved version | Create with Job | Never treat child SetCode as version SetCode | resolve_reporting_resource_references |
| Job child SetName | Inherit the supplied working-version JobSetName when child SetName is omitted | Create with Job | An explicitly supplied child set must resolve to the same native SetCode; never guess another set or ask again for an already supplied JobSetName | resolve_reporting_resource_references |
| CurrentReportingFlag | Native empty, matching UI working creation; do not substitute N for blank | New version | Reject activation | |
| Root | Alias is header Name; type -1, enabled Y, rule N, level 1, user-created Y, order/outline 0; leaf Y with no children, otherwise N | New root | No | |
| Category reporting class | ResourceClassId and ResourceClassCode both empty when omitted; resolve and preserve an explicit choice | Category child | Explicit valid choice wins; never infer from category | resolve_reporting_resource_references |
| Resource child | Enabled Y, Rule N, level is outline depth plus one, leaf N for parents and Y for leaves, user-created Y; preserve sibling order and complete outline | New supported child | No arbitrary flag override | |
| Category alias | Exact category name | Alias omitted | Supplied valid alias wins | |
| Resource Class node | Canonical class display label as alias; resolved ResourceClassId, native ResourceClassCode empty | Resource Class child, alias omitted | Supplied valid alias wins | resolve_reporting_resource_references |
| Other child alias | Exact requested business name | Person, organization, job, nonlabor or expenditure type; alias omitted | Supplied valid alias wins; alias is not a reference lookup key | resolve_reporting_resource_references |
| Optional text/date | Empty Description and EndDateActive when absent or explicitly blank on create | New header/version | Preserve supplied valid value | |
| Existing unrequested fields | Preserve exact native values, including blank versus N, dates and descriptions | Description or Job Set update | Never apply create defaults | inspect_reporting_rbs_state |
| Formats and user translations | No requested rows | New supported graph | Reject unsupported customization | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RRBS.DEFAULTS | step | 30 | apply_default | applied->RRBS.REFERENCES;conflict->RRBS.REFUSED | RRBS.STATE | stop | Apply only new-object defaults; preserve existing unrequested values |
