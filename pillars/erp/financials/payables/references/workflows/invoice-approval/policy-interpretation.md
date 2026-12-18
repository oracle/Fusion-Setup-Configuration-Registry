# Invoice Approval policy interpretation

Workflow: `FinApInvoiceApproval` (Invoice Approval). FSM entry: Manage Workflow Rules in Spreadsheet, `ORA_MANAGE_WORKFLOW_RULES_IN_SPREADSHEET`.

## Approval stage scope

At least one of `Invoice Approval Rules` and `Invoice Request Approval Rules`
must contain rules; either stage may be empty. Keep both template stages in the
candidate, representing an unused stage with `ruleBlock: []` and
`blockParticipant: ""`. Do not populate it with sample, skip or automatic
approval rules merely to satisfy completeness. Honor an explicitly supplied
stage scope without asking for a separate empty-stage confirmation.

Invoice Request Approval Rules applies to Supplier Portal invoice requests.
Use Invoice Approval Rules for other invoice types, including Standard invoices,
Debit memos, Credit memos and Prepayments. A single populated stage can be the
complete replacement configuration; omitted existing rules are still removed
under the shared replacement and review contract.

Amount is not mandatory in an approval rule. A currency-only or other
attribute-only rule applies without an inferred amount condition. When the user
identifies the supplied rules as the complete set, preserve that scope; do not
require an additional missing-amount rule merely to make amount bands exhaustive.
Apply explicit user clarifications over draft policy questions, retaining their
provenance separately from the executable rules.

## Currency authoring default

When a policy omits currency, use USD as the authoring default unless the user
specifies another currency. Preserve explicit policy currency conditions.
Do not infer that an omitted currency requires a test for a null invoice value,
and do not generate duplicate null-currency branches merely to express the
authoring default. Leave an unconstrained Invoice Currency Code cell empty;
blank means no condition, not `null` and not a runtime currency assignment.
The authoring default alone does not authorize currency conversion or establish
how Fusion handles an invoice whose actual currency is missing.

Express currency selection with currency codes and membership operators. For
"currencies other than USD", use `Not In (USD)` rather than a text-pattern
condition or a list limited to example currencies such as INR and EUR.

Source: Oracle Financials [26D invoice approval spreadsheet guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/how-you-create-invoice-approval-rules-using-a-spreadsheet.html),
Points to Consider. The empty-stage JSON representation is the repository's
template contract, not a public Oracle JSON API contract.

## Display-name and code mapping

Interpret the supplied policy with the LLM regardless of its readable source
format or layout. Use the [shared interpretation considerations and SRC JSON
output contract](../../../../application-extensions/manage-workflow-rules-in-spreadsheet/references/interpretation-contract.md)
to author native SRC rules JSON directly. No typed intermediate or deterministic
policy transformation is required. Resolve unreadable content and material
ambiguity before claiming complete coverage.

Use the [invoice authoring patterns](nlp-policy-patterns.md) to distinguish stages
and translate complex conditions. Verify each binding against the selected template.

The policy can refer to any Invoice Approval attribute. Check the complete
product dictionaries and selected workflow/template exposure for the attributes
actually needed; the fields used in a sample policy are not an allowlist. Keep
missing, ambiguous or unsupported terms explicit rather than inventing a mapping.

Keep the policy display name/synonyms, exact SRC attribute display name and SRC attribute code as separate fields. Build a qualified SRC display label from the selected workflow fact alias and seeded attribute display name, for example `Invoice Header.Invoice Amount` → object `InvoiceHeader`, attribute `invoiceAmount`. Do not send a policy synonym as the SRC label merely because it has the same business meaning.

SRC has a display-name metadata lookup scoped by workflow, fact alias and attribute display name, as well as a code-based lookup. The display-name path returns the fact/object and attribute codes; its map key is `FactAlias.AttributeDisplayName`. These are SRC metadata codes, not physical AP transaction-table column names. Confirm the selected template's aliases and target-language metadata before conversion. An ambiguous seeded label/code or unresolved binding stays unresolved.

Load only the objects and referenced dependencies named by the policy. Match display names and the listed synonyms within an identified object; keep the exact SRC object and attribute code with each condition. A shared display label, missing code or multiple seeded codes requires resolution rather than choosing the first match.

| Policy concept | Interpretation needed |
| --- | --- |
| Invoice, line or distribution | Select the object before interpreting Amount, Requester, Project or Cost Center. Preserve same-child conditions and any/all/subset scope. |
| Amount threshold | Identify gross/line/distribution/group/base amount, sign, currency and whether equality is included. Do not silently use absolute values or compare unlike currencies. |
| Matched or unmatched | Establish header versus line/distribution scope and treatment of mixed invoices. PO presence, match status and validation status are different facts. |
| Cost-center total | Identify eligible allocations, grouping, currency and tax/freight/reversal treatment. Do not repeat parent amounts over children. |
| Requester, creator or submitter | Bind the intended person. For a manager, establish the starting person, effective assignment, hierarchy type and required level/stop. |
| Approval group or named approver | Resolve an exact active group/user. A business-role phrase alone does not identify a routing mechanism or person. |
| Project or cost-center manager | Resolve the owning project's effective responsibility or account-context manager mapping. Project ID or a valid segment value alone does not provide an approver. |
| Serial/parallel approval | Preserve sequence, whether all or one must approve, and escalation or fallback only when stated. These settings are distinct. |
| DFF or account segment | Resolve customer context, segment/value set, stored value and SRC exposure using the flexfield guidance. |
| Exceptions, priority or fallback | Keep explicit ordering, exclusions, effective dates and no-match outcomes; leave missing policy decisions unresolved. |

Record source-policy references, verified bindings, unresolved terms and
policy-derived runtime dependencies in evidence separate from SRC rules JSON.
References may be sections, pages, tables, cells or other locations appropriate
to the input. Do not impose fixed paragraph/line numbering. Runtime recipients,
hierarchy depth, voting, thresholds and notifications come from this policy and
verified setup, never from acceptance fixtures. Common output validation,
spreadsheet preparation and execution belong to the shared SRC workflow.
