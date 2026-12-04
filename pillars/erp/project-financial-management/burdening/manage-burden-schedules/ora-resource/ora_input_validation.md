# Burden Schedule Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Identity and target | Selected project/target, operation create, exact IndSchName and IndRateScheduleType F or P | Return missing or unsupported scope; no import | Supply each new schedule identity; P is limited to one version and one line | New creates | |
| Schedule defaults | IndStructureName, StartDateActive, TreeStructureCode, TreeCode, TreeVersionName and Name | Hold incomplete hierarchy | Supply exact structure, start date, hierarchy and start organization | Header | |
| Version | Parent schedule, IndRateSchRevision, StartDateActive, IndStructureName and complete hierarchy/start organization | Hold missing values; do not assume native inheritance | State each version's values explicitly | Each new version | |
| Multiplier | Parent schedule/version, IndCostCode, MultiplierNum and organization Name | Return missing line fields | Supply each numeric multiplier and exact existing references | Each multiplier | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Names and lengths | Require nonblank schedule/version names at most 30 characters, structure/code names at most 30, Description at most 250, and organization names at most 240. Preserve supplied identity and whitespace; no case folding or trimming to merge records | Create | |
| Description | Optional blank Description is permitted, but its native column remains present. Reject reserved ORA_DATAFIX to avoid invoking maintenance behavior | Header | |
| Dates | Require real calendar dates, encode YYYY/MM/DD in the native package, and require nonblank start. End, when supplied, must be on or after start. Preserve supplied dates; never default to today's date | Header/version | |
| Multiplier | Require an exact decimal fitting precision 22 and scale 5, at most 17 integer and 5 fractional digits. `0.25` is valid at this precision and must be encoded exactly for the released dependent fixture variant. Zero and negative values are not rejected merely for their sign. Reject overflow, nonfinite values and excess scale; no silent rounding | Every line | |
| Readiness | Accept only Y or N for ReadyToCompileFlag. Omission differs from explicit blank/null; reject explicit blank/null | Version | |
| Native shape | Preserve all current headers, member names, field widths and parent columns. Reject unrecognized fields, unsafe members and customer-supplied internal IDs | Package | inspect_burden_schedule_artifacts |

For normal schedule records, parse the three captured schedule, revision and
multiplier CSV members into lists of dictionaries and apply
`scripts/input_checks.py`'s `validate_inputs`. Reject missing or duplicate
member names before parsing. Inspect the exact final native upload artifact
through the installed Loader's Task Hook workflow before preview; do not rewrite
it, reread the original source or rerun rules after approval. The helper
checks required input, keys, decimal/date boundaries, readiness, firm-version
containment and overlap. It does not apply defaults, validate references,
authorize any operation, or establish that a requested operation is within
the released scope. Run the separately declared native-shape, available standard reference, design and
handoff checks even if this helper passes. Evaluate Actual members and other
held operations only under their separately released contracts.

For the explicitly requested description-only update, apply
`validate_description_update` to the captured header, the complete current
native baseline headers and translations, and the other seven CSV member
counts from `validate_shape`. Require one matching standard Firm schedule,
only the description changed, zero child rows, and existing translation
descriptions matching the old header description. Disclose possible Fusion
propagation to those translation descriptions. This path is separate from
create validation and does not establish preservation or authorize execution.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBSC.INPUT | step | 10 | validate_input | valid->PJFBSC.ARTIFACTS;invalid->PJFBSC.ERROR | none | stop | Every request; input shape is distinct from reference validity |

Actual-copy preparation can apply `scripts/actual_input_checks.py`'s
`validate_actual_copy` to captured native record groups and a complete current
native baseline. It checks one existing Provisional schedule, one dated source
version, one new Actual name, explicit T, exact organization identity, a single
association and explicit copying of the source multiplier set. It rejects any
normal-member mutation, an existing Actual name or a previously associated
source. Its returned dates are readback expectations, not proven importer
behavior. Apply the manifest's 0.3.3 Actual-copy exception at the handoff gate;
this helper does not replace available standard reference, exported-preservation and approval checks.
