# Payables lookup reference resolution

Resolve the existing parent using the exact LookupType and view application ID
200. A sufficient current task export may supply the parent. If the export
omits the lookup type or required values, use the exact
[Generic parent GET](../references/generic-lookups.md#exact-parent-resolution)
or another authoritative task read to verify the existing type. Resolve Payables
ownership separately from the view and require the parent's Oracle seed
creator. Keep the parent's configuration level and current business values.

For an FSM update, require the exact existing code and reference set in the
current task export. If the export omits the code, block the FSM update even if
a GET confirms it exists. For an exported code, verify its base-row
`LastUpdatedBy` before collecting the CSV values.
For Extensible changes to Enabled or active dates, verify editability in the current
Manage Payables Lookups UI for that code and set under the selected account.
Retain the code/parent association and qualified source provenance. An empty
child response or omitted export row cannot establish that a key is available
for a new code. Parent and code rows qualify independently for export.

Resolve duplicate type Meaning in the same view and language, excluding the
current type. For code creation, resolve availability of the exact type,
view, code and set combination with current, complete visibility. For each
update, obtain the exact existing row and all fields needed to validate the
requested change and preserve the unaffected values. See the
[FSM evidence contract](../references/fsm-code-create.md#normalize-and-check-the-intended-change).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.LOOKUPS | step | 20 | reference_lookup | resolved->APLKP.DEPENDENCIES;unresolved->APLKP.ERROR | APLKP.INPUT | stop | Resolve the exact parent, row, and set, plus UI editability and uniqueness evidence as applicable |

## Read-only code inquiries

For a read-only request to show a code that guarded REST does not expose,
follow the [UI read fallback](../references/generic-lookups.md#show-a-code-in-the-ui-when-rest-does-not-show-it)
for the exact code and set under the selected account and target. A data export
is not required for this read.
