# Dependency Readiness

## Required Dependency Order

For UPDATE_SHORTHAND_FLAG, unchanged structure/segment/value-set design and cube readiness are not rerun as creation dependencies. Require unique existing identity, a fresh approved same-task baseline, expected-current evidence and the exclusive-difference check. This never authorizes changing preserved fields or claiming cube readiness.

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | COA instance existence check | For both operations, COAINS.READY requires lookup inputs only; COAINS.LOOKUP requires a successful, complete find_chart_of_accounts result before FSM export or package preparation. Confirmed absence permits CREATE only; UPDATE_SHORTHAND_FLAG requires one exact existing match and its detail. Referenced structure and value-set verification remain CREATE prerequisites only. |
| 2 | Referenced value-set metadata | CREATE only: resolve every inherited or override ValueSetCode and its compatible datatype and MaximumLength before instance package work. Not applicable to UPDATE_SHORTHAND_FLAG, which preserves the existing design. |
| 3 | Referenced value-set datatype | CREATE only, when an instance segment default is supplied: resolve its value set and datatype before validating the default-value field. No defaults or segment edits are applied during UPDATE_SHORTHAND_FLAG. |
| 4 | Segment sequences and values | CREATE only, before cube-ready approval: resolve every segment sequence and its associated values for Essbase member-ID conflict validation. UPDATE_SHORTHAND_FLAG does not claim cube readiness. |
| 5 | Complete same-task FSM export | CREATE: export populated CSV data and ASM_SETUP_CSV_METADATA.xml after confirmed absence to resolve package fields/defaults. UPDATE_SHORTHAND_FLAG: export after the unique existing lookup, then verify the exported current flag against expected and retain all business fields for exclusive-difference verification. |
| 6 | Template-only FSM export | CREATE only: use as a supplement when the complete export needs file-shape clarification. A template never supplies UPDATE_SHORTHAND_FLAG baseline/current-state evidence. |
| 7 | Data Loader import path | Submit the immutable FSM package only through core.data-loader after task validation, preview, and explicit approval |
| 8 | Oracle functional and EDM documentation | CREATE only: resolve documented defaults. UPDATE_SHORTHAND_FLAG applies no creation defaults. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| existing_object | COA instance existence check | Yes | CREATE and UPDATE_SHORTHAND_FLAG, at COAINS.LOOKUP before FSM export or package preparation | Verify | Completed find_chart_of_accounts evidence; get_chart_of_accounts only when one unique match is found | find_chart_of_accounts, get_chart_of_accounts | Prevent duplicate creation and bind updates to an existing target | A successful zero-match lookup permits CREATE preparation only; it blocks UPDATE_SHORTHAND_FLAG. Compare one exact match; stop on ambiguity or failed/incomplete evidence. Existing-detail identity is required only when a match exists. | CREATE absence outcome, or exact existing instance identity and detail |
| referenced_value_sets | Referenced inherited or override value sets | Yes | CREATE only, before creation export, defaulting or package preparation; not applicable to UPDATE_SHORTHAND_FLAG | Verify | GET valueSets for every inherited or override ValueSetCode | find_value_set | A creation package must use only verified structure-linked or override value sets | For CREATE, stop if any value set is absent, incompatible or ambiguous. For UPDATE_SHORTHAND_FLAG, preserve the existing design without rerunning creation dependencies. | Existing ValueSetId, ValueSetCode, ValueDataType, ValueSubtype, MaximumLength, and flags |
| default_value_datatype_context | Referenced value-set datatype | Conditional | CREATE only, when an instance segment default is supplied; not applicable to UPDATE_SHORTHAND_FLAG | Verify | GET valueSets or approved same-task export | find_value_set | The populated creation default-value field must match the referenced value-set datatype | Provide the referenced ValueSetCode and DefaultType with the proposed creation default; apply no defaults during flag-only updates. | ValueSetCode, ValueDataType, DefaultType, DefaultValue, DefaultValueNumber |
| essbase_member_id_context | Segment sequences and associated values | Yes | CREATE only, before declaring the structure instance cube-ready; not applicable to UPDATE_SHORTHAND_FLAG | Verify | Approved COA structure and requested or existing value-set values | compare_generated_member_ids | Prevent a value from colliding with a generated segment_sequence-value member ID | For CREATE cube-ready approval, resolve every segment sequence and value. Flag-only updates do not establish cube readiness. | Segment sequence, SegmentCode, ValueSetCode, Value |
| data_loader_import_path | Data Loader authorization | Yes | Before any live import | Ready | Approved immutable FSM ZIP and core.data-loader task-validation result |  | The FSM ZIP is package evidence only; it must not be submitted through a direct FSM import endpoint | Approve the exact package fingerprint and target environment | Approved source path, checksum, preview, and Data Loader handoff |
| flag_update_baseline | Existing target and current shorthand flag | Yes | UPDATE_SHORTHAND_FLAG | Verify | Exact existing lookup and approved fresh complete same-task export | read_shorthand_flag | Bind existing identity and current state | Stop on absent/ambiguous identity, expected-current mismatch or incomplete export; never fall back to CREATE | Existing identity, exported flag and baseline fingerprint |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COAINS.READY | step | 3 | resolve_dependency | ready->COAINS.LOOKUP | COAINS.VALIDATE | stop | Always |
