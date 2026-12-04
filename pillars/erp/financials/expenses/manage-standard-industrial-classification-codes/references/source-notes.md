# SIC source notes

This draft covers one task under Financials / Expenses. Review owner: Expenses
(EXM), pending. No successful import, update, rollback or deletion is claimed.

| Source ID | Source | Supported claim | Limitation |
|---|---|---|---|
| SRC-CATALOG | knowledge/setup-task-catalog/effective/setupTasksAll.json at 8ab9da5fad66d5a782829b50102947a8c52cfe85 on erp-pillar-maintenance-26.10 | Exact task identity, Financials/Expenses placement and Y CSV support | Does not establish field operations |
| SRC-SIC-TEMPLATE | Same-task template export; immutable digest in package-structure.json | Four CSV headers, XML types, batch/node structure and EXM_SIC_CODE scope | Empty template; build 11.13.27.04.0 |
| SRC-SIC-CURRENT | Same-task current-data export; immutable digest in package-structure.json | Same task and four headers; zero data rows | No existing values, field defaults or mutation proof |
| SRC-HELP-26D-MAPPING | https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html | SIC values support corporate-card mapping; documents ORA_EXM_SIC_CODES | Does not establish this task's EXM_SIC_CODE import contract |
| SRC-RELEASE-INDEX | https://docs.oracle.com/en/cloud/saas/financials/index.html | Latest public index resolved to 26D on 2026-11-05; 27A exact topic unavailable | Environment build and Git branch are separate release evidence |
| SRC-REPO-GOVERNANCE | AGENTS.md, governance/skill-design-standards.md and active core/runbook and core/data-loader contracts | Workflow routing, artifact ownership, preview/approval, failure handling | No new external-operation authority |

The template and current export have different valid node-sequence profiles.
Preserve the chosen package's metadata; do not rewrite sequence values to match
another independent export. The retained JSON contains schema facts only, with
no environment hostname, user identity, exported values or credentials. Raw ZIPs
remain untracked in the authorized project exports workspace.

The reviewed implementation source includes appsLookupServiceAMImpl and its AM,
LookupGenericVO/LookupTypeGenericVO, entity and translation definitions, and exact
task/business-object seed metadata. The project source register retains paths,
line evidence and hashes. Import resolves portable SetCode to SetId; missing set
references can remove rows with a warning, so job success alone is insufficient.
The service can commit root groups separately; no atomicity guarantee is asserted.

LookupGenericEO supplies the code/type/view/set identity, required Meaning,
source field lengths, Y EnabledFlag and N ChangeSinceLastRefresh create defaults.
Translation identity retains the parent set through the CSV's parent-prefixed
columns. Only code rows are implementor targets in this adapter.

The two independent same-task current exports reviewed can contain zero rows
because the source export filters seed/unmodified data. Current reference reads
must therefore establish full destination identity and absence. No live mutation
result is implied by source review or export contents.

Supported read references were checked against Oracle applications-common 26D:
`genericLookups` and `setIdSets`; the 27A index/topic was unavailable during this
review. Use runtime response-contract checks and update documentation evidence
when a newer published reference is accessible. Target builds and repository
maintenance branches are separate from documentation release numbers.
