# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Person Assignment | Person Assignment | PersonAssignment | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Person Assignment](../dependent-objects/src-person-assignment.md) |
| Labor Cost Distribution | Labor Cost Distribution | LaborScheduleCostDistribution | Product transaction object; interpret its attributes only at this object scope. | [Labor Cost Distribution](attributes/src-labor-schedule-cost-distribution.md) |

## Workflows

- [Labor Schedule Cost Distribution Derivation](../policy-interpretation.md) — `PrjPjcLaborDistTxnDrv`
