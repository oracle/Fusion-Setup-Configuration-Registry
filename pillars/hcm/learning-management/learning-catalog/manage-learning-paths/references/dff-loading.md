# Learning Path DFF loading

This route supports global FORMAT_ONLY literal segments on the deployed
WLF_LEARNING_ITEM and WLF_LI_SPECIALIZATION children. It does not enable or
deploy DFFs. Context-sensitive segments, unresolved LOV/value-set segments and
clears remain unsupported. Preserve exact deployed names; never guess a child
or turn an inherited ID/effective-date attribute into a segment.

## Discovery and preparation

Enter through the implementation router and active project/Run Book. Retain
business values in request.dff_values keyed by deployed child and segment.
For updates, resolve the existing path number and ID first; for creates retain
its PathImportKey. The foundation collector obtains Describe and both deployed
context mappings through the existing DFF owner. Existing literal validation
still checks requiredness, defaults, writeability, type, bounds, scale and length.

When values are supplied, catalog_foundations selects learning_path_dff_load.
It reads the current exact learningPaths registration and UCM template through
Core. For updates, read_current uses the exact-number finder, verifies the
selected parent ID, follows its same-origin self and child links and retains one
complete current DFF item per selected child. Missing or multiple child items
block; do not invent a singleton PATCH address or create an absent child during
an update.

prepare requires exact ADF_REST registration identity, direct registered child
ancestry, MERGE support, current writable POST/PATCH Describe, and every selected
segment/key/RestAction in both registration and current template exactly once.
Global segments may use either bare or exact context-qualified template names,
such as `segment(WLF_LEARNING_ITEM=Global Data Elements)`. Resolve one unique
column against the deployed context and one registered attribute; preserve the
wire header in captured rows. Reject ambiguous bare/qualified alternatives.
Creation requires a registered PathImportKey parent-surrogate PARENT mapping.
Update requires one registered item key and a registered PatchUrl whose key
substitution matches the current returned DFF self link. Unresolved placeholders,
parent keys, URLs and controls block. No direct REST write or HDL substitution
is declared. Existing full loader-registration checks remain authoritative;
passing the DFF check never proves independent load privileges.

Use prepare's rows as the DFF sections in the existing business source alongside
approved parent/section/activity rows. For sparse DFF maintenance, retain only
required registered parent references and intended DFF fields; do not add a
parent lifecycle change. Omission preserves segments; no null/blank clearing.
The metadata qualifier returns request-bound rows, not approval or payload bytes.

## Exact capture and approval

At awaiting_task_rules, set capture_fingerprint from the complete live records,
then collect fresh foundations.required_dff. Final catalog_preflight automatically
calls validate_records; missing, duplicated, changed or extra DFF columns/rows
block the existing Task Hook. Bind the entire load, including non-DFF work, to
the same session. Multi-path DFF loading is not supported by this per-parent
checker; separate requests may not validate a partial bulk capture.

Show segment labels and before/after values, parent identity and supported
operation in Core's existing exact preview. Core Data Loader owns conversion,
payload generation, its single approval, submission and monitoring. Do not
persist captured values or approval proofs for recovery or introduce a second
approval. Keep secrets and sensitive DFF values out of project artifacts.

## Completion and recovery

After a successful load, call learning_path_dff_load.readback with the original
request/fact and existing Core reader. For creation, also provide created_parent
with the number and ID independently established by load reconciliation.
The reader follows the authoritative parent and returned child links with
complete bounded paging; verify compares every requested segment and, for
updates, preserves all previously observed unrequested global segments.
Missing/multiple children, wrong parents, incomplete pages, changed values or
expired qualification prevent VERIFIED completion. Refresh read qualification
through the same owner when expired; never recreate execution approval.

On mismatch, report partial effects, retain the original receipt and use the
existing project diagnostic route. Do not replay create/update as repair. Missing
mapping is catalog mismatch, malformed values are input validation, denied reads
are auth/authz, and failed reads use Core transport/Fusion API classification.
No new mutation transport, authentication or retry policy is introduced.

This implementation is tested with synthetic mappings. A target's actual DFF
registration/PatchUrl/import linkage may differ; those differences must block
rather than being treated as verified support. Live loading is not certified
until the selected target passes qualification, load approval and readback.

## Template sections without registered flex children

A generated DFF section does not by itself prove a registered REST child.
Check current components before interpreting missing attribute mappings. Report
`template_present_registration_missing` for a section with no corresponding
registered component. Do not synthesize a component or copy parent keys/URLs to
make qualification pass.

The REST loader's metadata persistence requires a registered flex child; it
accepts an exact child-resource/discriminator match or an existing legacy DFF
registration. Discovery of deployed segments and generated template sections
must remain distinct from execution registration. Retain internal source
provenance in the project investigation record, outside customer guidance.

When live registered metadata exposes no matching child, keep the DFF update
pending and record the exact missing registration. The registration owner must
supply/publish the supported DFF child and refresh its metadata/template through
its authorized setup workflow. Then rerun live qualification, exact Core preview,
load monitoring and independent value/preservation readback. This skill does not
modify server registration, run SQL or substitute direct REST writes.
