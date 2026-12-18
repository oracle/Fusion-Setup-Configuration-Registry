# SRC spreadsheet rule setup

Use this reference for configuration questions and spreadsheet entry plans.
Read the relevant section: workbook layout; conditions; approval routing;
datasets; lists; blocks and voting; non-approval actions; advanced features;
generation and troubleshooting. Product meanings, attribute dictionaries and
customer setup values remain in the owning product's references.

## Establish the applicable template

For a general question, explain the feature directly. For exact configuration,
identify the workflow, template/release and desired behavior. Inspect the actual
workbook's headers, tooltips, action dropdowns and available additional settings.
The examples below use the inspected English SRC templates and fictional values;
they are entry plans, not customer-ready configurations. Do not hard-code Excel
column letters or row numbers: adding attributes and options changes positions.

The shared framework can support a feature that a product template does not
expose. In the inspected source, `Users in Parallel` exists in shared routing
configuration but is absent from the inspected Invoice Approval routing dropdown.
Position routing has a draft design document; that alone does not establish
availability. Similarly, dataset, list, add-block, block-configuration and
notification features must each be checked in the selected template.

For an answer, give the selected feature, prerequisites relevant to that feature,
sheet/column entries, expected results and a small set of meaningful test cases.
For a request to create rules, additionally resolve real identities and product
attributes, require the complete desired rule configuration, and prepare the actual supported
artifact. Do not turn a request for explanation into a live upload.

## Workbook layout and a new rule

| Location | What to configure |
| --- | --- |
| `Instructions` | Read workflow identity and template usage. Use its supported generation, update and import controls. |
| Product rules sheet | Enter description, rule outcome/action fields and conditions. Approval examples use `Invoice Approval Rules` and `Invoice Request Approval Rules`; non-approval workflows can have different sheets for different exception categories. |
| `Data Sets` | Where enabled, map varying conditions to routing values. Some documentation calls this `Data Set`; use the workbook's actual name. |
| `Lists` | Define named collections for membership conditions. Enable through the template's additional settings when available. |
| `Rule Blocks Configuration` | Where exposed, place named blocks in serial levels or in parallel within a level. Some documentation uses the singular “Block”. |
| Notification/settings sheets | Configure only options supported by the selected workflow, such as notification content or task settings. |

1. Start from the correct workflow template, or the authoritative last successful
   workbook for an update. A sample's seeded rules illustrate mechanics; they are
   not the customer's policy.
2. Select the sheet for the intended stage/category. For approval templates with
   blocks, use an existing appropriate block or the supported `Add Block`
   command. Name blocks when using block configuration. Use template commands
   to insert rule rows so validation and formatting are retained.
3. Enter `Rule Description`, choose the routing/action, then fill only its
   applicable outcome parameters. Set priority where exposed.
4. Add conditions by selecting the fact/category and then the attribute from
   its dropdown. Use the product dictionary to bind the policy term to the exact
   SRC label and code. Do not type a synonym as a replacement column header.
5. Enter condition values using the template's syntax. Define referenced datasets
   or lists, then verify the references and logical coverage.
6. Review exceptions and the behavior when no row matches. Add a complementary
   row only when the policy requires it. Do not invent an auto-approve, reject,
   skip or default queue merely to make the sheet appear complete.

Hidden metadata sheets describe template behavior. Do not edit them to expose
unsupported features or replace the template's macros with hand-built formulas.

## Conditions, AND/OR and boundaries

In the inspected basic row format, populated condition columns constrain the
same rule together. Separate rows express alternative rule matches; several
rows can match. An OR policy with identical outcomes can therefore use separate
rows with the same outcome fields. Do not assume the first matching row wins.

For `(A OR B) AND C`, a basic entry plan can contain `A AND C` and `B AND C`,
provided the workflow's handling of overlapping matches preserves the intended
action. If A and B can both match, check duplicate recipients/actions. For more
complex grouping, use a verified advanced condition editor or representation;
do not paste Boolean pseudocode into a basic value cell.

Example: two alternative sources with the same additional amount condition:

| Rule description | Routing/action fields | Source attribute cell | Amount attribute cell |
| --- | --- | --- | --- |
| Review channel A | Same verified outcome on both rows | Channel A | `>= 5000.00` |
| Review channel B | Same verified outcome on both rows | Channel B | `>= 5000.00` |

The attribute headings above are conceptual. Replace them with the selected
product's verified labels. `in (Channel A, Channel B)` can express membership in
one cell when that operator is supported; it does not express arbitrary OR
between different attributes.

Basic templates accept literal values and supported comparisons such as
`>= 5000.00`, `< 5000.00`, `in (A, B)`, `not in (A, B)`, `null` and `not null`.
Use the selected template's operator documentation for ranges, dates, pattern
matching and case-insensitive comparisons. A blank cell is not an explicit null
test. Preserve string codes and leading zeros. Avoid adding JSON quotation marks
around ordinary text cells; the generator handles encoding. Test thresholds
below, at and above the boundary, and null/empty values separately.

For conditions on repeating children, preserve the same line/distribution scope
when required. “Some line has A and some line has B” differs from “one line has
both A and B”. Use the product associations and supported advanced condition or
aggregate builder when the basic row cannot express the required correlation.

## Choose approval routing and populate its fields

These are inspected approval-template captions. A leading `*` marks a required
header in the workbook; conditional requirements also appear in tooltips.

| Requested behavior | `Approval Routing` | Fields and configuration |
| --- | --- | --- |
| Follow management reporting levels | `Supervisory Hierarchy` | `Approver Level`, `Start Approver`, `Top Approver`. Choose the starting identity and number of supervisory levels; verify the top boundary in the actual hierarchy. |
| Follow job-level authority | `Job Level Hierarchy` | `Job Level Range`, `Start Approver`, `Top Approver`; use supplementary job-level options when relative levels or participant filtering matter. Job levels are not a count of managers. |
| Notify group members in order | `Group in Serial` | Existing approval group in `Group/ User/ Role Name`; group membership/order belongs to the group setup. |
| Notify group members together | `Group in Parallel` | Existing group in `Group/ User/ Role Name`; inspect effective voting settings to explain completion. |
| Any one group member may respond | `Group First Responder` | Existing group in `Group/ User/ Role Name`. Distinguish this from a percentage vote across the group. |
| Route to one application user | `User` | Valid application user in `Group/ User/ Role Name`; do not assume a person's display name is their login. |
| Route through an application role | `Role` | Valid role reference in `Group/ User/ Role Name`; a business job title is not automatically an application role. |
| Send information without requesting approval | `FYI` | Populate the supported recipient mechanism. In the inspected generator, a populated job-level range or supervisory level selects that hierarchy with response not required. Use the template's allowed fields; do not populate conflicting mechanisms. |
| Explicit automatic approval/rejection | `Auto Approve` / `Auto Reject` | Conditions defining the exact automatic decision; no invented assignee. These outcomes need explicit policy intent. |
| Bypass this approval participant for matching transactions | `Skip Approval` | Conditions defining the exemption in the relevant block. Skip does not mean automatic approval of the entire workflow. |

Validate that referenced users, roles and groups exist and are effective for the
target. Do not create identities or change group membership as part of answering
how to configure the rule. For user lists or multiple actions, use only the
selected template's supported mechanism; a comma-separated name string is not
proof that multiple recipients will be created.

### Supervisory hierarchy example

For “transactions at or above 5000 require two managerial levels, starting with
the creator's manager”, an approval-template entry plan is:

| Field | Entry |
| --- | --- |
| Rule Description | Two-level managerial review |
| Approval Routing | `Supervisory Hierarchy` |
| Approver Level | `2` |
| Start Approver | The template's creator-manager option |
| Top Approver | The actual policy-approved upper boundary user |
| Amount condition | `>= 5000.00` on the verified amount attribute |

Resolve currency and amount basis before applying this threshold. In the
inspected AP template the creator-manager option is `Manager of Invoice Creator`.
Its tooltips require the top approver for this routing. Do not copy a sample
username. Trace the actual management chain to confirm the selected start, level
count and top boundary yield the intended people; test a short/missing chain.

### Job-level example and supplementary options

For “start with the selected manager and obtain approvals for absolute job levels
3 through 5”, use `Job Level Hierarchy`, `Job Level Range` = `3 to 5`, and the
resolved start/top approvers. Enable `Supplementary Job Level Options` through
the available additional-settings control. Set both `Relative-to: Minimum Job
Level` and `Relative-to: Maximum Job Level` to `Absolute` for this example.

The inspected options also allow `Starting Approver` and the product's creator
as relative bases. Do not let a default silently convert an absolute limit into
a relative offset. `Effective Approvers` selects `All Approvers`, `Starting and
Final Approver`, or `Final Approver Only`. `Include all Managers at Last Level`
controls inclusion of following managers at the same final job level. Select
these from policy. A maximum job level does not imply escalation to the next
higher level when the requested level does not exist.

## Data sets: varying conditions and routing values

A dataset maps transaction conditions to different routing values under a common
rule. It is useful when the rule and routing type stay the same while the group,
user, role, level or start approver varies. A list only supplies membership
values. Confirm dataset support; shared API/resource presence alone does not
enable it for every workflow, especially non-approval workflows.

1. In `Data Sets`, create a set using `Add Data Set` where supplied. Enter its
   exact `Set Name` in the set's name cell.
2. Select the varying attributes using the template's attribute selection/add
   column controls. Bind each qualified label through the product metadata.
3. Enter one mapping row for each combination of conditions and routing value.
   The inspected outcome header is `Approval Group /Supervisory Level/Job Level
   Range/ User / Role`. Its value must match the parent rule's routing type.
4. In the rules sheet, prefix the exact set name with `$` in the appropriate
   parameter: `Group/ User/ Role Name`, `Approver Level`, or `Job Level Range`.
   `$ReviewGroups` references `ReviewGroups`; do not add `$` to the set definition.
5. If the starting approver varies, use `Add Start Approver` when available and
   populate each mapping's start approver. Set the parent rule's `Start Approver`
   to its `Use Dataset` option. Merely filling a dataset start column is not enough.

Example with fictional values, using verified product BU/cost-center bindings:

| Set | Routing value: approval group | Business unit condition | Cost center condition |
| --- | --- | --- | --- |
| ReviewGroups | Finance North | North Operations | `0100` |
| Same set, next mapping row | Finance South | South Operations | `0200` |

In the parent rules sheet choose `Group in Serial`, enter `$ReviewGroups` in
`Group/ User/ Role Name`, and enter the shared threshold condition. Write the
set name once at its block start, following the workbook layout; the words
“Same set” above explain the example and are not cell input. Substitute actual
existing groups, BU names and COA-specific segment values before generation.

All varying conditions within a mapping row must match for that mapping to
apply, in addition to the parent rule's conditions. Inspect overlapping rows:
multiple mappings may produce multiple applicable outcomes, not an implicit
first-match lookup. Missing mappings are not automatic approval. Define the
required unmatched behavior explicitly in the appropriate rule scope.

Where a dataset attribute has a column-level operator selector, use that operator
consistently down the column. The reviewed FAQ permits row-specific operators
when no column operator is selected. Check the actual template before mixing
formats. Preserve range inclusivity and avoid overlapping amount bands.
The parent rule's priority applies to its dataset-derived rules. Verify both
the main sheet and mapping rows after template upgrades or dataset changes.

For a request to maintain only dataset/list values, a verified workflow API may
support that scope. Consult the existing route and authorization before using
it; do not silently replace the whole ruleset or infer a rule-upload API from a
dataset endpoint.

## Lists: reusable membership values

Enable `Lists` through the available additional settings. In the inspected
layout, each list occupies one column: enter the list name in the highlighted
name row and one value in each cell below it. For a list named `ReviewUnits`,
enter the desired BU names beneath that name. In the BU condition cell use
`in (Lists.ReviewUnits)` or `not in (Lists.ReviewUnits)` where supported.

The full condition binds the verified BU attribute to that expression. Do not
enter the whole `Fact.Attribute ...` expression into a value cell whose header
already identifies the attribute. Match the list name exactly. A list of BU
values does not map each BU to a different approver; use a dataset for that.
Check type compatibility, missing/duplicate values and null behavior. Empty
lists and negation need explicit expected cases; do not assume null matches
`not in`. Lists used with another product must be validated in that template.

## Rule blocks, priorities, serial/parallel execution and voting

Three settings answer different questions:

- Routing chooses recipients and how an approval group is notified.
- Rule-block configuration orders independent participants/blocks.
- Voting determines how a parallel participant reaches an outcome.

To run Finance and Compliance blocks together, followed by a Director block,
name those blocks on the rules sheet. Enable `Rule Blocks Configuration` if
available. Under that sheet's appropriate stage section, place Finance and
Compliance in separate slots under `Level 1`; place Director under `Level 2`.
Same-level blocks run in parallel; successive levels are serial. The inspected
sheet has levels 1 through 10, which is a layout observation, not a universal
capacity promise. Keep names unique and references valid. An unnamed block is
not automatically included in the intended parallel group; configure explicitly.

Add-block availability does not itself prove that parallel block configuration
is enabled. Use the selected template's capabilities. Do not infer stage ordering
from worksheet tab order or confuse block levels with supervisory/job levels.

`Rule Priority` controls evaluation precedence inside a block. The inspected
dropdown is `Highest`, `Higher`, `High`, `Medium`, `Low`, `Lower`, `Lowest`.
Do not claim priority defines first-match-only behavior, makes overlapping rules
exclusive, or serializes independent blocks. For multiple actions, verify the
template's supported row/action representation and participant compatibility;
do not combine incompatible routings into one row or block arbitrarily.

For a parallel group, expose `Voting Outcome Properties` when available and
review `Vote Outcome`, `Vote Percentage`, `Default Outcome`, and `Outcome Trigger
Policy`. The inspected choices include APPROVE/REJECT/ANY, numeric percentages
1–100, APPROVE/REJECT defaults, and Immediate/All Responders trigger policies.
For an explicitly requested 60% approval threshold, configure `APPROVE`, `60`
(without `%`), the policy's default outcome, and its trigger policy. Check the
actual participant/voting semantics for group size and mixed responses; do not
describe `Group in Parallel` as “any one” or assume its default is a custom vote.

## Non-approval workflows: configure the product outcome

Use the same condition-binding and validation process, but fill the action
columns exposed by the non-approval template. The product's action metadata
defines action headers, types, required fields and valid values. Approval
routing, approver levels and voting are not generic non-approval action fields.

A verified example is the Payables Queue Management template. Its rules sheets
are `Import Rejections`, `Holds`, and `Approval Rejections`. Each has
`Rule Description`, the required `Queue` outcome, and category-specific condition
columns. The `Holds` sheet assigns existing hold exceptions to queues; this
example does not define a new hold-placement rule.

Example entry plan for “send approval rejections above 5000 USD to the priority
queue”, assuming that queue and currency behavior are confirmed:

| Location | Entry |
| --- | --- |
| Sheet | `Approval Rejections` |
| Rule Description | Route high-value approval rejections |
| Queue | Actual configured priority queue label |
| Invoice Header / Invoice Amount | `> 5000.00` |
| Invoice Header / Rule Evaluation Currency | `USD`, only with verified conversion configuration |

This categorizes already rejected/withdrawn invoices; it does not reject an
invoice or send an approval notification. Evaluate equality, lower amounts,
multiple matching rules and missing rates according to this workflow's semantics.
Other non-approval workflows may derive values, place holds or select processing
modes. Obtain their exact action fields and return-value rules from their own
metadata; do not reuse `Queue` as a universal output or assume dataset support.

## Advanced configuration and related questions

| Question | Setup guidance and checks |
| --- | --- |
| “No child meets these conditions” | Where exposed, add the `Count` aggregate through `Advanced Configuration` (some UI text says `Advance Configuration`). Double-click the rule's aggregate cell, define the child conditions in its builder, add conditions with its `+` control, and submit. Compare the matching count to zero using the builder's supported configuration. Confirm empty collections and same-child scope. |
| “Total qualifying lines exceeds a limit” | Select a supported sum aggregate; identify collection, numeric attribute, filters, currency and comparison. Use the aggregate builder rather than inventing cell syntax. Average/min/max and group-by are capability-dependent. Group-by is not available in every workflow. |
| “Ignore case, take absolute value or negate” | Use exposed string/numeric functions only for attributes enabled for them. Taking an absolute amount changes credit/negative-value policy and needs explicit intent. |
| “Compare against today's date” | Check whether the template exposes the system-date operand and its time basis. Do not substitute the authoring date as a constant for a runtime condition. |
| “Compare to another attribute” | Use an exposed attribute operand/editor and compatible fact/type mapping. Do not assume typing an attribute label into a literal cell makes it an expression. |
| “Use DFF or account segments” | Follow the owning product's DFF/KFF guidance to resolve context, deployed segment mapping, COA and values; then select exposed SRC attributes. A customer prompt or physical ATTRIBUTE column alone is insufficient. |
| “Use a threshold in a common currency” | Resolve the amount attribute, source and evaluation currency, conversion date/type and rates. Use `Rule Evaluation Currency` only where supported. Check configured defaults; changing it can change which rule matches. |
| “Prevent self approval, add reminders or change notifications” | Inspect available task/notification settings and product semantics. These may be workflow-wide settings rather than per-row actions. Preserve unrelated task settings and do not infer flag polarity from an ambiguous caption. |
| “Deactivate or remove a rule/block” | Use the template's supported enable/disable or removal operation. Verify replacement scope and runtime cleanup for previously deployed blocks; deleting a sheet block alone does not prove deployed participant artifacts were removed. |
| “Use SQL or arbitrary code in a rule” | Translate the business condition into supported facts, attributes and operators. Raw SQL is not a supported SRC spreadsheet condition. Escalate genuinely unrepresentable logic to the product owner with the exact gap. |

For unsupported or unfamiliar requests, explain what is established, inspect the
relevant template/source, and identify the missing capability. Do not invent a
setting merely to supply an answer to every possible configuration question.

## Generate, validate and troubleshoot

For an explicitly selected manual-template workflow, the template's
`Generate Rule File` control on `Instructions` validates and produces a ZIP.
For assisted preparation, follow [direct workbook/JSON packaging](steps/workbook-to-zip.md)
instead; do not run Generate Rules or the ZIP macro first. Keep the populated
workbook for maintenance.
The selected FSM entry owns the upload route; a question about setup needs no
upload. A real upload can replace the selected workflow's full configuration,
so follow the main skill's complete-input review and execution-handoff requirements.

For upgrades, use the supported `Update Spreadsheet` operation in the newer
template and inspect the copied rules, datasets, lists, block configuration and
settings. `Import Rules into Spreadsheet` uses a supported export/import format;
arbitrary JSON is not valid just because that button exists.

| Symptom | What to check |
| --- | --- |
| Routing option/column missing | Selected workflow, template version, allowed actions and additional settings; shared backend support does not establish exposure. |
| Dataset ignored or incorrect approver | Exact set name and `$` reference, correct routing parameter, varying conditions, `Use Dataset` for variable start, overlapping or missing mappings. |
| Unexpected repeated approvals/actions | Several rows or dataset mappings match, child collections expand, or multiple blocks apply. Priority alone does not eliminate overlap. |
| Hierarchy stops early or selects wrong people | Start identity, actual hierarchy, top boundary, job level versus level count, relative bases, effective approver selection and active assignments. |
| Invalid user/group or attribute | Exact target identity and selected-workflow SRC label/code; do not bypass validation with a display-name guess. |
| Parse/generation failure | Template validation messages, malformed condition syntax, accidental quotes/control characters, broken references or altered metadata. Fix cells and regenerate. |
| Upload reports an error | Retrieve the documented error CSV/file, identify the rule/field, correct the workbook and regenerate. Preserve existing request references. |
| Upload succeeded but behavior differs | Confirm current active configuration, product runtime application/readback and representative transactions; generation/upload success alone is insufficient. |
