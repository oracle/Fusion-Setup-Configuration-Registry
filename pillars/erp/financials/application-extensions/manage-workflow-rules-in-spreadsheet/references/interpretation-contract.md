# Policy interpretation and SRC JSON output

The LLM interprets end-user policy using the selected workflow's product
knowledge and template metadata, and authors SRC rules JSON directly. The policy
can be in any format that can be read faithfully. Neither a document layout nor
a deterministic transformation procedure is prescribed. The required structured
result is the native SRC rules JSON; an extracted-rules intermediate is not
required.

## What to keep in mind

- Preserve the entire intended policy: conditions, outcomes, order, exceptions,
  effective scope, dependencies and no-match behavior. Do not add defaults from
  sample policies or fill omissions from the existing deployed configuration.
- Select the object and workflow fact alias before the attribute. Resolve any
  relevant attribute against the selected template and object-qualified product
  dictionary; preserve exact label, code, type, language and provenance. Attribute
  choices are not restricted to fields used in a fixture.
- Keep identifiers, lookup codes, display meanings and synonyms distinct. Confirm
  customer-specific values, flexfield context and effective identities through
  the owning workflow when needed. Missing or ambiguous bindings remain unresolved.
- Preserve numeric precision, sign, units, currency, inclusive/exclusive bounds,
  dates, null meaning and same-child/aggregate scope. Use supported SRC expressions
  with the intended semantics; do not approximate a requirement to make it fit.
- An empty `conditions: []` may be intentional, including Invoice Request Approval
  Rules. A descriptive block/rule name does not create an implicit condition.
  Preserve supplied native JSON values, ranges, case and overlapping criteria;
  do not silently repair them based on assumptions about business intent.
- Preserve action/recipient type, hierarchy start and stopping behavior, sequence,
  serial/parallel structure, voting, pending/rejection behavior and notification
  timing when specified. Resolve omissions that affect the result.
- Check actual workflow/template exposure. A dictionary entry or shared framework
  feature alone does not prove that the selected consumer supports it. Report
  product support gaps separately from local-validator or adapter gaps.
- Review policy coverage and unresolved decisions before presenting the workbook.
  Source references and reasoning belong in evidence, not new import-JSON fields.

## Established interpretation defaults

These authoring conventions were explicitly supplied by the workflow owner.
Apply them without another clarification question, disclose them in the business
review and record their provenance in the sidecar. An explicit source policy
choice or subsequent user instruction overrides a default.

- If currency is omitted, use **USD** for monetary thresholds. Do not assume the
  asset book or transaction currency instead. This does not authorize inventing
  an exchange-rate type/date or comparing an unconverted non-USD amount to USD;
  resolve any required conversion through the supported selected-template fields.
- An unspecified **between L and U** means **L <= amount < U**. Preserve explicit
  comparison operators and explicitly stated endpoint inclusion. Do not change
  thresholds or adjacent rules to fill gaps; flag resulting gaps separately.
- For Asset Transactions Approval, use its product-owned guidance for comma-separated
  User recipients with first-responder behavior and direct, supervisory or
  job-level FYI routing. These are supported policy forms, not missing voting or
  recipient decisions. Do not impose group creation or all-responder voting.
- A known default is not a reason to ask again. Genuine policy conflicts,
  unsupported representations and unresolved tenant identities remain distinct.

## Required SRC rules JSON

Use the selected template's native producer/importer contract. The common
approval-workbook shape observed in the current product references is below;
it is a structural illustration, not policy content or a universal contract for
other consumers. Obtain exact fields, enum values, stage identities, expressions
and action parameters from the selected workflow/template. Unsupported or unknown
consumer shapes require their own reviewed output contract.

```json
{
  "workflowName": "<selected workflow code>",
  "templateVersion": "<selected template version>",
  "excelVersion": "<supported Excel version>",
  "workflowType": "<selected template workflow type>",
  "stageBlock": [
    {
      "stages": [
        {
          "stageKey": "<template stage key>",
          "sheetName": "<template rules sheet>",
          "blockParticipant": "<template-supported participant expression>",
          "ruleBlock": [
            {
              "blockName": "<unique supported block name>",
              "approvalRules": [
                {
                  "ruleDescription": "<policy-grounded description>",
                  "rulePriority": "<supported priority>",
                  "ruleEnable": "True",
                  "conditions": [
                    {
                      "label": "<exact workflow fact alias>.<exact attribute label>",
                      "value": "<template-supported SRC condition expression>"
                    }
                  ],
                  "action": {
                    "routing": "<supported action alias>"
                  }
                }
              ]
            }
          ]
        }
      ]
    }
  ],
  "datasets": [],
  "lists": []
}
```

### Sheet-specific flat consumers

Use `actionsBySheet` from the selected template. Non-approval actions retain
their actual alias (`user`, `queue`, `hold`, or `releaseManualHolds`); they do not
acquire a `routing` field. Receivables and employee External Bank Account Approval
retain approval routing, but their permitted actions differ by sheet.

Omit `blockParticipant` and each `blockName` when Add Blocks is disabled; retain
the `ruleBlock`/`approvalRules` wrappers. Omit `rulePriority` when that sheet has no
priority action column. Preserve intentional empty `ruleBlock` arrays for stages
without policy rules. User-Defined Holds Settings uses one unconditional
`Default Rule` with an explicit `releaseManualHolds` value from the policy.
This producer-defined representation does not supply a default business choice.
For approval workflows, one or more stages may be empty provided the workflow
contains at least one rule. Keep all template stages and set `blockParticipant`
to an empty string for an empty stage when that field is exposed. Empty blocks
with no `approvalRules` remain invalid; represent an empty stage with no blocks.

For interpretation evidence, name an unnamed block `<sheetName>#block1` in the
sidecar's `blocks` map. This locator is evidence only and never becomes an import
JSON field. Named blocks retain their existing evidence keys.
See [local coverage](local-validation-limits.md) for native versus authoring limits.

| Output area | Required invariant |
| --- | --- |
| Identity | Workflow, template version/type, stage keys and sheet names match the selected template; bind its actual hash in run evidence |
| Rules | Complete intended configuration with supported unique names, priorities and enabled-state representation; every `ruleDescription` must match `[A-Za-z][A-Za-z0-9 ]*` (letter first, then letters/numbers/spaces only; no underscores, punctuation, tabs or newlines); no commentary or unresolved placeholders in executable JSON |
| Conditions | Exact qualified labels and value encodings/types supported by that template; preserve repeated conditions and Boolean/correlation meaning |
| Actions | Exact aliases and applicable parameters, including assignee or hierarchy fields only where required |
| Voting | When used, native voting fields are siblings of `action`; use the template's supported values and block placement |
| Dependencies | Include every referenced dataset/list, exact names and recipient types; use the native dataset/list schema from the product template contract |
| Integrity | Valid JSON with no duplicate keys or fabricated fields; preserve values and semantics through workbook import/readback/export |

Optional fields, condition metadata, dataset shapes and participant expressions
must come from the selected template contract, not from this minimal illustration.
In the observed contract, enabled state and condition expressions are strings;
do not substitute generic JSON booleans or an invented expression AST.

## Evidence and completion

Retain traceability from policy requirements to rules and verified product
bindings in a separate sidecar. Use source references that suit the supplied
material; do not require fixed paragraph/line numbers. Record unresolved terms,
assumptions needing confirmation, and runtime dependencies derived from this
policy. Use file hashes where files exist and an immutable captured-source
reference for other inputs.

Output validation checks structure, bindings and supported encoding. It does
not infer meaning, transform the policy, certify completeness or authorize live
execution. The existing [local validator](local-validation-limits.md) covers a
bounded subset; a tool limitation must not become a restriction on what policy
attributes the LLM considers. Native import/readback and approved target outcome
verification remain separate stages.

Only complete replacement rule sets may be uploaded. Review the exact target,
complete rules and intentional removals through the shared deployment flow.
