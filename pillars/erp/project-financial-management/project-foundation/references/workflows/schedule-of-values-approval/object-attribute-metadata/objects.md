# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

Each attribute dictionary explicitly classifies NER eligibility as Yes or No. Use the linked [enterprise context and NER resolution profiles](../dependent-objects/src-enterprise-context.md) for entity examples, scoped lookups, canonical values and ambiguity handling before generating a policy condition.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Schedule of Values | Schedule of Values | SovVersions | Submitted SOV version owned by one project; contains version totals, lifecycle, currency, requester and derived linked-contract fields. | [Schedule of Values](attributes/src-sov-versions.md) |
| Project | Project | Project | Project owning the submitted SOV, including its BU, type, project status and primary manager. | [Project](../dependent-objects/src-project.md) |
| Project Resources | Project Resources | ProjectResources | Repeating eligible resource-to-project assignments, with a role and nullable user/person details on each row. | [Project Resources](../dependent-objects/src-project-resources.md) |
| Contract | Contract | Contract | Current project-linked contract/version, including contract type/status and distinct contract-wide and project-scoped amount calculations. | [Contract](../dependent-objects/src-contract.md) |

## Workflows

- [Schedule of Values Approval](../policy-interpretation.md) — `PrjPjfScheduleOfValuesApproval`

The configuration and ObjectSD agree on 51 product attributes across these four objects. FactSD registers the workflow-prefixed fact names; display aliases and object codes remain as listed above. See [source mappings](../source-mapping.md) for exact VO attributes and the separate `Task.creator` framework mapping. Do not add Task to the product-object dictionary solely from that mapping.
