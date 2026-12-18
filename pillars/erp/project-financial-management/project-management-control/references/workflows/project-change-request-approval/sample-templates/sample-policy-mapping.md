# Sample workbooks and FSCR policies

The three supplied sample workbooks are included unchanged as examples for Project Change Request Approval. All identify workflow `PrjPjeChangeRequestApproval` and template version `11.13.26.01.0`.

| Sample workbook | Policy documents | Populated rule behavior |
| --- | --- | --- |
| [Simple Routing](ProjectChangeRequestApprovalRulesTemplate_Simple_Routing.xlsm) | [Simple project-manager routing](../policy-documents/simple-project-manager-policy.md) | Submitter different from manager: User routing to primary project manager. Submitter equal to manager: Auto Approve. |
| [By Project Role](ProjectChangeRequestApprovalRulesTemplate_By_Project_Role.xlsm) | [Approval by project role](../policy-documents/project-role-policy.md) | Project Role equals the sample role: User routing to Project Resources.User Name. Project Role does not equal the sample role: Auto Approve. |
| [Custom Role Multilevel](ProjectChangeRequestApprovalRulesTemplate_Custom_Role_Multilevel.xlsm) | [Raw-cost threshold routing](../policy-documents/cost-threshold-policy.md); [Custom-role threshold example](../policy-documents/custom-role-threshold-policy.md) | Raw Cost Change in Project Currency below 5,000 and corresponding sample role: User routing. Amount at or above 5,000 and corresponding sample role: User routing. No serial block assignments are populated. |

`Project Administrator`, `Steerco` and `Chief Budget Manager` are illustrative project-role values. They are not requirements or assertions of seeded target setup. Policy placeholders explain their purpose; the supplied workbooks retain their original example values. When adapting a sample, substitute valid target-environment values in both its workbook and policy.

The amount 5,000 is also an illustrative sample threshold, not a required business value. The threshold policies use `<Sample Threshold>`; the table above reports the unchanged workbook's example conditions. When adapting the example, replace the threshold consistently in the policy and both workbook branches, retaining the `<` and `>=` comparisons.

[Intentionally ambiguous policy](../policy-documents/ambiguous-policy.md) remains a separate clarification test and does not correspond to a completed workbook example.

The policies reproduce the populated conditions and actions without adding fallback rules or project/currency filters. A nonmatching role predicate is not the same as an empty resource collection. Null amounts, absent or duplicate resources, multiple matches and resulting transaction behavior require separate runtime validation; no outcomes are inferred here.

Source-alignment caveat: the inspected SRC Submitter binding reads LastUpdatedBy. The Simple Routing policy preserves the workbook's term and comparison without certifying that value as the workflow submission actor.

The packaged base template also contains the manager-comparison and Auto Approve example. It has been preserved unchanged. Template versions, workbook ZIP integrity and unchanged copies were checked statically. VBA macros, Generate Rule File, imports, activation and live workflow behavior have not been executed or certified.
