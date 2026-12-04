# Burden Cost Base Type Input Validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.VALIDATE | step | 10 | validate_input | valid->PJFBCBT.DEPENDENCIES;delete_blocked->PJFBCBT.DELETE_BLOCKED;issues->PJFBCBT.ISSUES | none | stop | Every request; classify delete as delete_blocked before any lookup |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request identity | Operation and selected project/environment; fixed task parent | Return MISSING | Obtain exact operation and target; reject a different parent | Every supported request | |
| Export content | Explicit business choice of blank template or current setup data, stated in the request or an answer | Return MISSING when export content is unspecified or contradictory | Ask which content is required before export planning or submission; accept an already explicit choice without asking again | Export or template request | |
| Code identity | Exact LookupCode or business Meaning for resolution | Return MISSING if both absent | Resolve business name to exact identity without inventing a code | Specific-row review or REST mutation | resolve_pjf_cost_base_type_meaning |
| Create values | LookupCode and Meaning | Return MISSING | Request only missing required values | Create, including each new import row | |
| Change values | Exact code and requested business delta | Return MISSING | Require at least one supported changed field; preserve omission | Update, disable, end-date | |
| Parent change values | Explicit parent-update and intended name/description/module/rest_access_secured | Return MISSING | Obtain exact intended parent text; no code required | Parent-update only | resolve_pjf_parent_update |
| Package | Immutable native ZIP, baseline export, and requested row changes | Return MISSING | Obtain native task artifacts; approval is not an input to validation | Supplied-package import or completed prepare_create handoff; not business intake | |
| Business create batch | Nonempty business records with code and name; optional description, enabled, display_sequence, start_date, end_date, tag | Return MISSING | Use prepare_create mode; candidate ZIP is an output, not an intake prerequisite | prepare_create before import | |
| Preparation output destination | Existing selected project and a new bundle directory inside its artifacts folder | Return blocked before creating output | Supply --project-root or infer the same project from the business input; reject conflicting projects, parent traversal and resolved paths outside that project's artifacts, including symlink escapes. Dry-run remains read-only and needs no output destination | prepare_fsm.py when writing a bundle | |
| Mixed business updates | Optional exact existing code and nonblank description of at most 240 characters only | Omission means none | Reject protected, missing, duplicate or overlapping targets and unsupported fields or clears | prepare_create with existing-row description changes | |
| DFF values | Exact existing code and nonempty dff object mapping business segment labels to nonempty text | Return MISSING | Retain requested labels and values; no technical property names required from the customer | DFF value update through Apps Common | |
| Context values | Exact existing code, business context label and business segment text | Return MISSING | Resolve deployed context/subtype/value-set contract; do not infer codes or defaults | Context update through Apps Common | resolve_pjf_lookup_context_values |

The Package group applies to supplied-package import and to the completed
prepare_create handoff, not to initial business-input validation. Map business
keys using SKILL.md Business-to-native create preparation; validate all records
before any output. Required baseline and current-state evidence are checked by
the subsequent nodes. scripts/prepare_fsm.py is a local partial check, not an
executor or replacement for the graph.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Lookup type | Accept only literal PJF_COST_BASE_TYPE; omitted parent is fixed by task scope | Every request | |
| LookupCode lexical form | Require 1–30 characters matching ^[A-Z0-9_-]+(?:\.[A-Z0-9_-]+)?$ for a new code; allow at most one embedded period and preserve the literal code. Preserve exact existing identity, including spaces, for reads and updates. Other period positions or repeated periods remain outside this released task profile; do not present them as proven Fusion-invalid values | Create or new import row; do not revalidate unchanged baseline rows as creates | |
| Meaning | Require 1–80 characters and at least one non-whitespace character; reject null | Create or Meaning update | |
| Create Meaning duplicates | Reject exact duplicate Meaning in the complete create baseline or batch; do not invent a replacement label | Create | |
| Description | Reject values longer than 240 characters; blank create is optional; omitted update preserves current text | Create or Description update | |
| Explicit optional clear | Exact empty string requests clearing only Description, Tag, EndDateActive or DisplaySequence; null and whitespace are not omission or clear | Existing-code ordinary update | resolve_pjf_business_update |
| EnabledFlag | Native EnabledFlag accepts only Y or N. Business enabled accepts yes/no or boolean and maps to Y/N; reject null or other values | Supplied on create or changed on update | |
| DisplaySequence | Native input must be integer with at most 18 digits. Business JSON fractions use exact Decimal parsing and disclosed truncation toward zero; reject bool, null, nonfinite values and nonempty strings; zero is a value. Exact empty update string requests clear | Supplied value; omission has operation-specific semantics | resolve_pjf_sequence_normalization |
| Effective dates | Parse real calendar dates: YYYY-MM-DD for business/REST input, YYYY/MM/DD for native FSM CSV. Blank create means absent; omitted update preserves; exact empty end_date update requests clear. Start-date clear is unsupported | Create or supplied update date | |
| Tag | Accept text up to 150 characters; business key tag maps to native Tag; reject business null; blank allowed on create; exact empty update string requests clear | Create or business update; omitted update Tag preserves current | resolve_pjf_business_update |
| DFF shape | Accept business label/value pairs; reject native property injection and clears. Global-only uses resolve_dff.py; context selection uses the separate complete LOV/subtype/value-set evidence contract | Existing-code DFF value or context request; omission skips discovery | |
| Parent text | Explicit parent-update accepts nonempty name/description, independently resolved module and validated rest_access_secured; preserve identifier, omitted values and configuration level | Parent-update only | resolve_pjf_parent_update |
| Allowed field delta | Reject parent fields on a code update, LookupCode PATCH, translation mutation fields, and unlisted fields; parent-update has a separate metadata-bound parent boundary | All mutations; unchanged native audit/baseline columns are not requested deltas | |
| Translation mutation | Return unsupported_translation_mutation_method when deployed item actions advertise GET only; attribute updatable flags do not release a write method | Translation mutation; review GET remains supported | |
| Operation | Only review, create, update, disable, end-date, parent-update, export, import; context/DFF values use existing-code update. Delete permanently returns delete_blocked and UNSUPPORTED_DELETE_OPERATION; other operations return issues | Every request | |

Approval is checked by the owning executor after preview, not by this input node.
Review of the parent and export/template planning require no LookupCode or package.

## Export content selection

An explicit request for a blank template selects template/spec mode. An explicit
request for current setup values or a setup-data baseline selects data mode.
An unqualified export request does not select either: return MISSING at
VALIDATE, follow issues to ISSUES, and ask for the content choice. After the
answer, resume validation with that choice before the existing export handoff.
The selected shared export workflow owns the mode arguments and execution.
This task does not override its defaults or treat planning as a completed export.

## Maintenance field presence

| Supplied business value | Accepted meaning | Applies When |
|---|---|---|
| Field omitted | Preserve the independently acquired current value | Any update |
| Exact empty string | Clear description, tag, end_date or display_sequence only | Existing-code ordinary update; not native FSM update |
| Numeric zero | Actual sequence value zero, never blank | Display sequence |
| Explicit null or whitespace-only text | Reject; do not reinterpret as omission or clear | Ordinary update |

This allow-list is the task's maintenance input contract. Reference resolution
checks deployed metadata and records its authority. Design enforcement owns
preservation and saved-state checks. Historical test artifacts are not required
customer inputs. Meaning, start-date, parent and DFF clearing remain excluded.

## Business numeric profile

Accept business JSON integer or decimal numbers through the task-local exact
Decimal reader. Retain original input bytes, hash and numeric lexeme. Truncate
toward zero: 1.5 becomes 1, -1.5 becomes -1, -0.9 becomes 0, and
1.9999999999999999 becomes 1. This is an explicit business derivation,
never a default or a statement that the native service accepts fractional cells.

For display_sequence only, reject binary floats, booleans, null, nonfinite
values, numeric strings and results beyond 18 integer digits. Business enabled
values accept yes/no or boolean under the EnabledFlag rule.
Never use binary-float rounding. Do not
rewrite input through a forensic serializer that quotes decimal numbers.
Native FSM sequence cells remain integers; supplied/captured archives are immutable.
The reference resolver binds this profile to fresh deployed integer metadata.
Historical conversion evidence is optional and never acquired by normal execution.

## Parent REST access choices

Explicit parent-update accepts name and description (nonblank, limits 80 and
240), independently resolved module and rest_access_secured. No native Module
ID or native security code is accepted as a business choice. Parent clears,
LookupType and CustomizationLevel changes are not released.

| Business rest_access_secured | Native RestAccessSecured |
|---|---|
| Anonymous | ANON |
| Authenticated | AUTH |
| Secure | SECURE |

## Context value contract

Receipts bind request path/query, target, response bytes, timestamps and hashes.
Validate complete collections, context identity, writable metadata, conditional
required fields/defaults, property/storage mapping and resulting values before
preview. The released profile supports fully described optional FORMAT text
segments; unknown constraints, required/default semantics and unsupported
profiles block. No defaults, truncation, context clearing or deployment changes
are inferred. Switching away from populated old contextual values is blocked
as context_data_loss. Preserve the original request and all old values; no
preserve/discard override is accepted by the current input profile.
