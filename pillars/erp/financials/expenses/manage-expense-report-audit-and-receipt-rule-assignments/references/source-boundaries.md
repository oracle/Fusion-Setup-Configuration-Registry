# Source boundaries

These identifiers refer to direct source reviews retained in the project source
register. They do not assert equivalence to the deployed binary or publication
authorization for the underlying source.

| Source | Reviewed behavior | Limit |
|---|---|---|
| ASSIGN-TASK-UI | Exact task UI description covers audit, receipt, notification and expense template/type rule assignments to Business Units. | UI coverage does not establish native package coverage. |
| ASSIGN-TASK-BO | Task associations are EXM_RCPT_MANAGEMENT_RULE and ORA_EXM_RCPT_MANAGEMENT_RULE_ASSIGN. The completed exact-task native template and baseline independently confirm both files and their parent/child paths. | The other families use their separately qualified owning-task packages; live acceptance is limited to releases in live-qualification.json. |
| ASSIGN-RECEIPT-BO | ReceiptRuleSetVO root uses Name; XML is EXM_RCPT_MANAGEMENT_RULE.xml. | Source review does not prove deployed import acceptance. |
| ASSIGN-RECEIPT-CHILD-BO | Child path matches the native template. Seed alternate keys are BuName, EffectiveStartDate and RuleName; RuleName is the parent reference. | Package key differs from entity key; changing the rule may collide with an existing entity. |
| ASSIGN-RECEIPT-AM | Import resolves root key, Business Unit by name and tenant, child key, then readXML. | No blank Business Unit fallback; not proof of live acceptance. |
| ASSIGN-RECEIPT-VO | RECEIPT family only; expired assignments are filtered; RuleName and BuName are derived references. | Export cannot prove complete assignment history. |
| ASSIGN-EO | Entity key is OrgId, RuleSetType, EffectiveStartDate; start required; end must be on or after start. | Package key and field mutability require separate review. |
| ASSIGN-OVERLAP-JAVA | Inclusive intervals conflict for the same OrgId and RuleSetType, excluding the same RuleAssignmentId. | Requires complete history and resolved target identity. |

`scripts/assignment_semantics.py` provides offline guards for normalized rows
of all four source-reviewed types using their shared AuditRuleAssignmentEO.
It has no CSV mapper, workbook, package writer, lookup or live executor.
Its date-only edit helper preserves blank inputs and all retained fields;
reassignment, key changes and clearing are unqualified and rejected. Its guarded native candidate preparation hands execution to Core Data Loader. Complete target history must be
obtained through a qualified workflow before invoking the overlap guard; a
caller Boolean alone is not an external verification receipt.

The legacy normalized-row question collector remains receipt-specific. The
operation matcher and date-only reconciliation support all four shared-entity
types, with exact reference resolution and complete BU/type history as external
preconditions. They do not establish EBS header aliases. The separate
`assignment_intake.py` maps actual native headers and reviewed seed labels;
other headers require an explicit current-request mapping. Questions cover
required missing supported fields only; source-only
values stay in the caller's evidence. Matching uses the entity identity after
reference resolution and rejects ambiguity or a different rule at that identity.
Both helpers remain independent of target lookup and package preparation.

`reconcile_assignments` composes these guards into an offline proposed BU/type
inventory. Explicit Create/Edit requests are matched against the original
baseline; edits replace their own matched row and preserve retained identifiers
and unrelated fields. The final combined inventory is checked for inclusive
overlaps, including collisions between newly requested rows. Duplicate request
identities and ambiguous baseline identities fail. Source-only fields must remain
in source evidence rather than the normalized change. A rejected batch changes
neither input. This helper does not obtain or certify a complete live baseline,
serialize native FSM records, or qualify deployed import lifecycle. Keep global
and unrelated native records in the separate unchanged package inventory;
blank BU input never becomes an All Business Units mutation default.

The exact-task package associations cover receipt management. Audit-selection,
audit-list and expense-type assignment packages must not be injected into this
task based on its display name. Their source-qualified owning tasks and completed
native template structures are recorded in `assignment-routes.md` and
`assignment-family-contracts.json`. This qualifies routing and package reading
for all four families; guarded candidate preparation and separately verified live acceptance are
described in the skill and live-qualification.json.

The native package structure is now recorded in `package-contract.json`, without
customer data. The completed template and baseline use an explicit parent
`EXM_RCPT_MANAGEMENT_RULE.Name` column in the assignment CSV and YYYY/MM/DD
effective dates. Audit fields are present in the native CSV but are not required
customer inputs. The package reader verifies these contracts and preserves raw
source evidence; it does not itself prove saved behavior, clearing, or complete history.
Separate live qualification covers Create audit defaults and end-date Edit;
clearing remains unsupported. Runtime export IDs, hashes, tenant
values and release provenance remain in the active project only.

`package_identity` exposes the receipt seed child key separately from `identity`
(the tenant-resolved entity key). It explicitly rejects other families; use
their owning native contracts, including composite parent keys. Retain both
package and entity checks before any future serializer.
The seed marks these keys non-updateable. No new permission to reassign a rule,
change a start date, or move an assignment between Business Units is implied.

`assignment_intake.py` accepts UTF-8 CSV or ordered table cells from a qualified
spreadsheet reader. It maps fields without a source-system selection question,
retains original cells and extra columns as evidence, rejects conflicting
aliases/parent references/operations, and batches missing supported inputs.
Only the native receipt child parent header can supply an otherwise absent
RECEIPT discriminator. The other three native child signatures identify their
own families as described in the skill. Generic files must identify the family; no unrelated
family is inferred from an arbitrary rule name. Native audit columns cannot be
repurposed as inputs. This does not qualify EBS IDs as Fusion reference names,
workbook generation, package preparation or import execution. The separate
`assignment_spreadsheet.py` reader applies this mapping to XLSX tables and
retains typed source evidence. It supplies no live reference/history clearance.
