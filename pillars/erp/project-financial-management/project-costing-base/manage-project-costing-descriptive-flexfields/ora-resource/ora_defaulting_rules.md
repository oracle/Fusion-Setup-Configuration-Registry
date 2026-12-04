# Costing Descriptive Flexfield Defaults

Never promote repeated export values to product defaults. The operation, branch and channel below determine applicability. Null is supplied input, not omission.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Global ContextCode | Global Data Elements is the fixed branch context; it is not a requester-defined context. | A new global segment is created. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| Context discriminator ContextCode; SegmentCode | Context Data Element and Context Segment are fixed identities. | The context discriminator branch is used. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| Context discriminator SequenceNumber; EnabledFlag | SequenceNumber 1 and EnabledFlag Y are fixed, not editable input columns in its template. | The discriminator is created. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| Context discriminator DisplayType | Default HIDDEN. A supplied empty cell explicitly sends null and is not the same as omission. | A new discriminator omits the attribute. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| Global or context-sensitive SequenceNumber | Persistence chooses an available order below 999 within its branch, including disabled segments, preferring increments of 10 when space remains. With no existing segments the result is 10; after 10 it is 20; after 990 it is 991; after 997 it is 998. With 996 and 998 it uses 997; with 997 and 998 it searches an earlier gap. Explicit nonsentinel order is retained, subject to uniqueness and native conflict resolution. | A new segment still has sentinel 999. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| BIEnabledFlag | Default N. Do not reset an existing Y to N during update. | A new global, context-sensitive or discriminator segment has no supplied setting. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| Context ProtectedFlag | N is inserted by the importer. This field is not a caller-editable context CSV column. | A context is imported through the task CSV transformation. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |
| SegmentIdentifier | A service-friendly code may be derived within the identifier length; invalid derivation can leave it unset. A supplied valid identifier is preserved. Supply required native API names explicitly rather than rely on a derivation that may fail. | SegmentCode setter runs while identifier is null in customer mode, including this native CSV route. | No overwrite of supplied valid values unless the stated fixed identity or explicit UI event requires its disclosed reset |  |

For native typed inputs use DefaultValueDate as yyyy-MM-dd and DefaultValueTimestamp as yyyy-MM-dd HH:mm:ss with an optional fractional second; validate the calendar value strictly before generation. A timestamp date-only input is interpreted at midnight, so include the time when it matters. Canonical DefaultValue must instead follow its value-set format. Do not copy locale-dependent UI formats or supply audit columns as business inputs. Preserve translations and identities unless an approved change names them.

## Segment Preparation Rules

Apply these task preparation choices only after the selected branch's actual
business inputs, registration, current assignments and references are resolved.
They are not universal Oracle persistence defaults. Preserve supplied valid
values and unchanged existing-row settings; report an unresolved technical
choice before native package assembly rather than guessing it.

Native-package ColumnName proposals follow the preparation policy below. The
UI's first-eligible-column event is separate and does not select native-package
values. Numeric suffix describes column-name ordering, not NUMBER storage. A
supplied compatible, verified free column may differ from the automatic
proposal; automatic gap filling remains disabled.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ColumnName | Select only a verified unassigned compatible registered SEGMENT column. For a registered numeric-suffix family, the deterministic proposal is highest applicable assigned or earlier proposed suffix plus one, or the first registered suffix when empty. Validate family bounds and compatibility; never wrap, fill a gap automatically or substitute another family. For other registrations, present eligible candidates and resolve the choice | New segment omits ColumnName; global allocation counts every ordinary context, while ordinary allocation counts global plus its selected context | No; validate an explicit supplied column against the same applicable occupancy and compatibility rules | find_costing_flexfield_registration |
| SequenceNumber | Propose highest valid existing or earlier proposed order in the same branch plus 10; use 10 when empty. Include disabled rows and validate native precision and uniqueness. An out-of-range proposal needs a reviewed explicit order; do not wrap or silently switch to the native sentinel-999 algorithm | New segment omits sequence during preparation; distinct from native sentinel persistence behavior above | No | find_costing_flexfield_baseline |
| Name and Prompt | Preserve the customer's complete display name. Copy Name to Prompt only when omitted; preserve a supplied valid prompt | New segment has an agreed nonblank business name | No |  |
| SegmentCode and SegmentIdentifier | Apply the common naming rules and this task's precision, reserved-name and collision checks. Resolve the technical proposal separately from the display label. Do not truncate or rename the customer's label to fit a technical identifier | New segment omits technical identities | No; review the valid exact technical proposal before preparing native rows |  |
| ShortPrompt | Copy the reviewed Prompt when omitted, within its declared precision; require a reviewed shorter prompt if necessary. Include it only in the native declared member | New segment omits ShortPrompt | No |  |
| ValueSetCode and DisplayType | Resolve the actual business data type, permitted values, length or precision, dependencies and requested control against an existing compatible value-set definition and registered storage. There is no universal value set or display control | New or changed segment needs a value set or display control | No; unresolved or incompatible choices hold only their dependent operation | find_costing_flexfield_value_set |
| EnabledFlag; RequiredFlag; ReadOnlyFlag | Apply supplied business choices. When omitted on a new row, use only the separately established branch/channel default and include every flag required by the native schema. Optional/editable is a customer choice, not a task-wide profile | New or changed segment flags are prepared | No |  |
| DefaultType and canonical/typed default fields | Prepare requested constant, parameter, SQL or expression fields after their applicable preflight requirements pass. Native import-stage validators remain pending under Native Parameter Validation in ora_reference_lookups.md; do not claim parameter registration passed before import. An explicit no-default request clears the applicable default fields; omission on an existing row preserves current settings | A default is requested, explicitly removed, or an existing row is updated | No |  |
| BIEnabledFlag and reporting fields | Use the declared new-row BIEnabledFlag N only when no reporting enablement is requested. Preserve existing enabled reporting settings; requested enablement requires its reporting dependencies | Reporting settings are prepared | No |  |

A requested maximum length, precision, value restriction or default is business
input. Derive the actual native representation from the verified selected
reference and storage contract. Never choose a shorter value set, truncate data,
substitute another data type or silently relax a requested maximum. Preserve
explicit blank/null intent under the native presence rules; it does not waive
required new-row values. The conservative column/order proposals above are
preparation policies; an explicit valid available column or unique order may be
reviewed without claiming that automatic gap reuse was implemented.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.DEFAULTS | decision | 4 | apply_default | applied->CDFF.DEPENDENCIES;invalid->CDFF.ISSUES | CDFF.ASSIGNMENTS | stop | Apply only branch/channel-specific defaults; retain omitted existing attributes and disclose UI resets |
