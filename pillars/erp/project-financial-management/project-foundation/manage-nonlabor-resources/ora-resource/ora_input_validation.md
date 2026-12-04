# Input Validation

User-authorized change: validate candidate input locally; native FSM owns expenditure-type and organization reference resolution. Applicable reference and DFF evidence is acquired before local rule evaluation through the declared read-only preparation handoff.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| New resource | Nonlabor Resource Name and Expenditure Type name; an omitted Resource Start Date reaches the declared business-date resolver; Equipment Resource is explicit or independently resolved from the declared non-UI authority | Block missing required business value or unresolved Equipment | Supply missing business values; resolve omitted Equipment through the declared preparation handoff or request Yes/No | New resource row | |
| Existing-resource change | Exact Nonlabor Resource Name and explicitly requested non-key changes; unchanged required native values come from the independently acquired baseline | Block missing identity, baseline or unresolved changed value | Use the task baseline workflow and validate the complete merged candidate; do not request unchanged values again | Existing-resource update or ensure/no-op | |
| Assignment | Organization Name; start may be supplied, defaulted for a new key or preserved for an existing key | Block missing organization or unresolved start | Apply the business-date resolution contract before native candidate validation | Assignment requested | resolve_nlr_assignment_start |
| DFF | Scoped segment values and complete target mapping/constraints from declared read-only metadata handoff or supplied verified configuration | Block unresolved requested fields before approval | Acquire through reference handoff first; ask only for unresolved business choices; omit requested values only on explicit withdrawal | DFF requested only | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Nonblank resource name up to 240 characters; description up to 2000; nonblank reference names; no surrogate IDs | Supplied fields | |
| Dates | Require real calendar dates in YYYY-MM-DD | Dates supplied | |
| Equipment | Require Yes/No or Y/N; serialize Yes as Y and No as N; an unchanged existing flag may be carried forward from the baseline | Every complete candidate resource | |
| Input duplicates | Reject repeated resource names or resource-plus-organization keys in input | Batch | |
| Package | Preserve inspected native XML, member names, exact ordered headers, CSV escaping and row widths | Package supplied/prepared | |
| DFF | Validate scope, row key, resolved mapping, context and value constraints below using supplied verified configuration or independently acquired evidence; this local check makes no external call | DFF requested | |
| Baseline carry-forward | Validate the complete merged candidate and unchanged keys/row associations; opaque DFF cells carried forward byte-for-value need no newly supplied segment mapping | Existing rows; no requested DFF change | |
| Update intent | Retain a presence map for each business field: omitted, supplied value or explicit clear. Accept partial changes to every mapped field except Nonlabor Resource identity; the complete native candidate must still satisfy required-value and type rules | Existing-resource change | |
| Explicit optional clear | Serialize an explicitly cleared optional text, optional date or optional writable DFF as an empty cell; do not carry its baseline value back. A required field cannot be cleared; a required DFF follows its acquired constraints | Requested clear only | |
| Derived Equipment | Require the target-bound result of resolve_nlr_equipment_default or explicit Yes/No; never infer from labels or comparison evidence | Omitted Equipment on a new resource | resolve_nlr_equipment_default |
| New resource dates | Allow omission at business intake; require a valid resolved native start. Reject invalid/blank/null/clear supplied dates | New resource | resolve_nlr_resource_start |
| New assignment dates | Allow omission at business intake; require a valid resolved native start. Reject invalid/blank/null/clear supplied dates | New assignment, including additive child | resolve_nlr_assignment_start |
| New versus existing identity | Require complete independently acquired baseline evidence before every live candidate; apply create defaults only to exact keys established absent, merge baseline values for existing upserts and reject existing keys under create-another intent | Live create, update, ensure or unqualified upsert | |

## Business text fidelity

Keep the original business request alongside each parsed field and its presence
state. Preserve every complete supplied text value, including resource and
reference names, context/segment names, descriptions and custom values, with its
case, punctuation, numbers and words. Quotation marks are not required.
For example, a request to set the description to Revised again requests that
entire value, not Revised or a repeat of the existing description. Do not
paraphrase the value or infer it from the saved baseline.

For native name fields `NlrName`, `ExpenditureTypeName` and assignment `Name`,
compare the complete requested business name with the prepared CSV cell. Do not
drop a suffix, shorten a shared prefix or substitute a similar reference. Ordinary
words such as "for" can be part of a name. Keep all requested assignments in this
comparison; checking only the first child is insufficient. A declared name-to-code
resolver may produce a different native representation only with its retained
requested name, exact matched reference, authority and resolved value; that does
not authorize changing verbatim FSM name fields. A mismatch holds the whole
affected resource before ZIP release or approval. Preserve the failed draft and
generate a separately identified corrected candidate from the original request.

Before generating a ZIP, compare the parsed business input and candidate text
against the original request. A zero-delta result is valid only when the requested
value itself matches the baseline. If the boundary of the requested value is
genuinely ambiguous, clarify it before preparing the candidate; never silently
shorten it. Retain this comparison as preparation evidence separately from native
import and saved-state verification.

## DFF Identity and Mapping Contract

The two flexfield identities identify the resource and assignment extension
points. Resolve their actual target configuration through the declared metadata
handoff; a seeded code does not establish the customer's configured segments. Configuration is target-specific.

| Scope | Flexfield Code | Native CSV | Row Key |
|---|---|---|---|
| Resource | PJF_NONLAB_RES_DESC_FLEX | PJF_NON_LABOR_RESOURCE.csv | NlrName |
| Organization assignment | PJF_NONLAB_RES_ORG_DESC_FLEX | PJF_NON_LABOR_RESOURCE_ORG.csv | NlrName plus Name (organization name) |

Accept supplied mapping details and values in natural language or a table; a
table is not mandatory. Alternatively, resolve existing configuration through
the read-only handoff in ora_reference_lookups.md. Once an unambiguous mapping
is established for the selected target, the user can give segment names and
values without repeating Attribute columns. Supplied configuration remains
customer-confirmed evidence; independently acquired configuration retains its
own target-bound metadata and constraint evidence; optional deployment state
is retained separately under the reference contract.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Mapping identity | Require target environment and resource or organization-assignment scope; scope determines the flexfield code above. If a code is supplied, require it to agree with scope | Each mapping | |
| Segment definition | Require segment name, exact native Attribute1 through Attribute15 column, global or context-sensitive designation, data type and applicable length/format/value-set restrictions. Distinguish supplied from independently acquired configuration; apply the optional deployment-state and known-blocker contract in reference lookups | Each requested segment | |
| Context | Accept a business context name or code; resolve exactly one exported context within the correct flexfield scope, then serialize its exact ContextCode to AttributeCategory; never serialize the display label or flexfield code | Context-sensitive values | |
| Context transition/clear | Apply the bounded resolver contract in reference lookups: unique writable selector, exact enabled old/new contexts, complete unambiguous ownership, explicit final intent for every affected contextual column and verified final constraints. Clear requires the selector and old fields to be optional. Preserve globals and unrelated cells | Existing context changes or explicit selector clear | |
| Row identity | Require resource name and, for assignment values, organization name; bind only to the matching input row | Each DFF value | |
| Name matching | Match exact segment name within scope and context; a prompt label is acceptable only when supplied verified configuration or independently acquired metadata maps it unambiguously to that segment | Named segment values | |
| Explicit attributes | Accept direct Attribute columns only with the same complete resolved mapping and scope; technical column names do not bypass configuration requirements | Direct attribute input | |
| Conflicts | Reject ambiguous segments, conflicting codes, multiple contexts on one scoped row, or conflicting writes to one Attribute cell; global and contextual segments may coexist only without column conflicts | DFF supplied | |
| Value shape | Check resolved type, length, format and applicable value-set constraints locally against captured evidence. A value-set name alone does not establish its rules. Acquire missing technical constraints through the declared handoff or obtain complete supplied verified configuration; ask for unresolved business choices. Claim membership validation only when the declared acquisition route and independently acquired evidence establish the applicable check; never invent a lookup | DFF requested | |
| Mapping reuse | Reuse only for the same target and confirmed configuration. After target or configuration changes, refresh supplied confirmation or independently acquired evidence through its declared route | Existing mapping | |

### Synthetic Input Example

Suppose the customer confirms two deployed global text segments in the selected
target, each allowing up to 30 characters with no restricted value list:

| Scope | Segment Name | Table Column |
|---|---|---|
| Resource | Sample Resource Tag | Attribute1 |
| Organization assignment | Sample Assignment Tag | Attribute1 |

They can then request: “For Sample Excavator, set resource Sample Resource Tag to
EQ-001 and the Sample Services assignment's Sample Assignment Tag to LOC-001.”
Populate Attribute1 in the resource CSV with EQ-001 and Attribute1 in that
assignment's CSV with LOC-001. Leave AttributeCategory blank for these global-only
values on create. These mappings are illustrative, never defaults for a customer.

## Independently Acquired Existing Configuration

The read-only handoff in ora_reference_lookups.md is an alternative to supplied
mapping details. It must establish the same scope, segment identity, exact
column, context, compatible type, enabled/writable state, applicable known deployment blockers and
applicable value restrictions. Customer confirmation is needed for missing
business intent, not as a substitute for metadata that the supported route can
read. Keep source provenance explicit. Existing opaque values carried forward
unchanged are not new DFF writes. Do not use unrelated segment configuration or
assume that FORMAT, independent, dependent and table validation are equivalent.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.VALIDATE_INPUT | step | 1 | validate_input | valid->NLR.CHECK_EVIDENCE;invalid->NLR.RETURN_ISSUES | none | stop | Supplied input and native artifact shape |
