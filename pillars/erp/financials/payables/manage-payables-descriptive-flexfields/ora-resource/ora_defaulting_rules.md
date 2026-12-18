# Payables DFF Defaulting Rules

Sources: core DFF references/defaulting-rules.md and enclosing task SKILL.md,
Payables Column Selection Override. Apply only to omitted values that cannot
be preserved from an exact current update row. Preserve supplied values and
existing identities; stop on conflicting cues or unclear naming.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ApplicationId | 200, Defaulted — Payables application identity; derive an unambiguous DFF code from the inventory; no user confirmation | Payables-owned DFF with omitted application ID; explicit conflicts require scope resolution | No | resolve_payables_dff_baseline |
| Parent Name | Preserve the exact exported Name or use the exact Name from the 19-DFF seed catalog when the export omits it | Blueprint and native parent serialization | No | resolve_payables_dff_parent_metadata |
| Parent Delimiter | Apply a replacement only when the user explicitly asks to update Delimiter. Otherwise serialize the resolved saved value verbatim, including an explicit blank. Require saved evidence from the export, authorized setup UI or user | All native parent rows | No | resolve_payables_dff_parent_metadata |
| Parent Description | Include the column and paired metadata when any selected DFF requests a Description update. For each included parent use its explicit value, clear or requested seed restore, or the full saved UI value when no explicit value is supplied. Omit the column and paired metadata when no selected DFF requests a change | All native parent rows | Yes, to request a Description update or supply its value | resolve_payables_dff_parent_metadata |
| Name and SegmentCode | Copy the supplied counterpart after interpreting only standalone trailing descriptive Attribute or Segment, then a descriptive type suffix; retain meaningful words such as Phone Number; ask if literal naming or separate values conflict | New segment with one counterpart omitted; both absent requires user input | No | |
| SegmentIdentifier | Lower camel case of resolved Name: remove spaces, lowercase first initial and uppercase subsequent word initials while preserving remaining letters; show for review; stop for invalid syntax, reserved word, length or collision | New segment API name omitted | No | |
| Data Type | Use description first: text/string/alphanumeric -> Character, numeric-only/number -> Number, date-and-time/timestamp -> Date Time before date-only -> Date. Otherwise use clear ValueSetCode cues CHAR/CHARACTERS, NUMBER, DATE_TIME/DATETIME/TIMESTAMP before DATE; otherwise exact supported supplied column family; request type if unresolved and stop for conflicting cues | Segment Data Type omitted | No | resolve_payables_dff_baseline |
| ColumnName | Use highest assigned numeric suffix plus 1 within resolved family and conflict scope; start at 1 when the resolved baseline has no assignments in that family and conflict scope. Apply Payables table-specific bounds, context-reuse scope below and the availability policy in ora_design_enforcement.md; report Pending resolution if next column is unavailable or exceeds bounds | New segment column omitted | No | resolve_payables_dff_baseline |
| ValueSetCode | No default; show Pending user input and request exact code | Missing segment value set | No | |
| Prompt | Resolved Name; show in reviewed blueprint and require nonblank | Segment prompt omitted | No | |
| ShortPrompt | Resolved Prompt internally; include only if selected format declares the field; omit from user-visible blueprint | ShortPrompt omitted | No | |
| DisplayType | No default; show Pending user input and present primary choices from input validation; accept explicitly supplied secondary code | Missing display control | No | |
| BIEnabledFlag | Use N for a new segment unless the user explicitly requests BI enablement, which uses Y. Preserve the current flag on an existing segment unless the user explicitly changes it. Show the resolved flag and whether it was defaulted, requested or preserved in the blueprint and package preview | Global, context-sensitive and context selector segment rows in the native FSM package | No | |
| SequenceNumber | Highest valid existing or proposed sequence plus 10 in global scope or exact parent context; 10 when that scope has no segments; include disabled and earlier proposed rows and reject malformed evidence | Segment sequence omitted | No | resolve_payables_dff_baseline |
| MultirowUniqueKeyFlag | Blank in every included context-sensitive row only when the authoritative format declares the header; stop if a multirow contract requires a key or an unrelated row has a nonblank value | Preparing context-sensitive segment candidate | No; a nonblank included value is a blocker | |
| ContextCode and Name | Copy supplied counterpart exactly; request one if both absent; preserve existing context identity on update | New context with counterpart omitted | No | |
| ContextIdentifier | CamelCase resolved context Name, removing spaces and uppercasing word initials while preserving remaining letters; show for review and stop for invalid syntax, reserved word, length or collision | New context API name omitted | No | |
| forceDeployment | String false via core deployment workflow | Deployment force value omitted by caller, after successful import | No | |

## Payables Column Bounds and Scope

These bounds transcribe the enclosing task's documented inventory. They are
not proof of independently verified registration or free columns. Use the
baseline and all evidenced usages under the availability policy in
ora_design_enforcement.md. Honor restrictions in any supplied metadata. A
verified empty scope or an eligible create-only assumed empty scope can use
the first-column and sequence defaults. Proposed assignments still reserve
their columns and sequences.

| Storage tables | Character family | Number family | Date family | Date Time family |
|---|---|---|---|---|
| AP_INVOICES_ALL; AP_INVOICE_LINES_ALL; AP_INVOICE_DISTRIBUTIONS_ALL; AP_PAYMENT_SCHEDULES_ALL; AP_CHECKS_ALL; AP_INVOICES_INTERFACE; AP_INVOICE_LINES_INTERFACE | ATTRIBUTE1 through ATTRIBUTE15 | ATTRIBUTE_NUMBER1 through ATTRIBUTE_NUMBER5 | ATTRIBUTE_DATE1 through ATTRIBUTE_DATE5 | Not Available; requires verified target metadata |
| AP_DISCOUNT_OFFERS_ASSIGN | ATTRIBUTE1 through ATTRIBUTE20 | ATTRIBUTE_NUMBER1 through ATTRIBUTE_NUMBER5 | ATTRIBUTE_DATE1 through ATTRIBUTE_DATE5 | Not Available; requires verified target metadata |
| AP_HOLDS_ALL; AP_DISTRIBUTION_SETS_ALL; AP_DISTRIBUTION_SET_LINES_ALL; AP_TERMS_B; AP_TERMS_LINES; AP_AGING_PERIODS; AP_AGING_PERIOD_LINES; AP_OTHER_PERIODS; AP_OTHER_PERIOD_TYPES; AP_AWT_TAX_RATES_ALL; AP_TAX_CODES_ALL | ATTRIBUTE1 through ATTRIBUTE15 | Not Available; requires verified target metadata | Not Available; requires verified target metadata | Not Available; requires verified target metadata |

Character capacity is 150 except ATTRIBUTE15 on AP_INVOICES_ALL and
AP_INVOICES_INTERFACE, where it is 1000. Number uses NUMBER and Date uses
DATE; neither establishes Date Time storage. Do not extend these bounds with
GLOBAL_ATTRIBUTE columns or core's generic family maximums.

For a new global column, count global and every context-sensitive assignment
in the same application/DFF. For a new context-sensitive column, count global
and exact-parent-context assignments. Apply any exported restrictions on reuse
across other contexts; absent separate registration or usage metadata, apply
the Payables availability policy without requesting user confirmation.
Include disabled contexts/segments and earlier proposals,
reserving proposals across scopes to prevent global/context collisions.
Never fill an earlier gap, wrap, change type or free an existing column. If the
next suffix fails, show highest assignment, computed next column and supported
limit; request an explicit column decision and revalidate it before preparation.
Preserve an existing column on update unless supported change is requested.

## Blueprint Provenance

For a header-only update, show the exact DFF and target environment, the
current and requested values with their sources, and the fields being
preserved. Compare a requested Delimiter against the saved value. Segment
and context defaults apply only to segment and context operations.

Display each context and segment with exact application/DFF, parent context,
task and environment. Label values User supplied, Preserved from current
export, Verified from current setup-page evidence, Assumed empty from first-time
current-data export, Defaulted, Pending resolution
or Pending user input. Always show
ColumnName or its pending reason, but hide ShortPrompt. Label the selected
defaulted column Defaulted — core next-column rule with Payables table-specific
bounds and retain baseline member/row or setup-page observation references,
scope and rationale. For a first-time assumed empty baseline, show the export
reference, selected DFF and zero counts for all three assignment groups. State
that existing assignments may have been omitted. Pass the
resolved column and provenance to core so it does not default it again.
Return a draft blueprint with resolved values and pending fields before asking
for the remaining design inputs. If data type is unresolved, mark the column
pending and show the conditional proposal for supported storage. Missing
required evidence or a pending Run Book can block import preparation or handoff
at the applicable gate. Return the draft from available evidence while those
gates are pending. Review and resolve required fields before packaging.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.DEFAULTS | step | 40 | apply_default | resolved->PDFF.VALUE_SETS;blocked->PDFF.ERROR | PDFF.DEPENDENCIES | stop | Show the applicable header-only blueprint or resolve context and segment omissions using baseline evidence and the Payables override;show pending fields and any first-time assumption;require resolved and reviewed design before ZIP preparation |
