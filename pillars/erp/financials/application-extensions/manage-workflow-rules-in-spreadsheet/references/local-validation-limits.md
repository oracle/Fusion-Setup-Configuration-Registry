# Local validation coverage

Direct FYI uses `routing: FYI` and `assignee`. Hierarchy FYI uses the native
producer's `routing: Supervisory Hierarchy` or `Job Level Hierarchy` with
`responseType: ResponseType.NOT_REQUIRED`, `levels`, `startApprover` and
`topApprover`. This preserves the hierarchy kind instead of ambiguously enabling
both `levels` columns. Authoring accepts exposed supplementary job-level options;
native preparation currently covers supervisory counts 1..99, including
level-count datasets, and literal job levels or ascending `L to U` ranges without
supplementary options or job-level datasets.
Raw `routing: FYI` with hierarchy fields is rejected with the canonical encoding
guidance. The manual handoff prepares an import JSON without the producer-only response
flag. After the importer chooses the hierarchy column, the customer sets only
the listed routing cells to FYI before saving. Readback
expects FYI, the correct single level column and a blank alternative column.
The original candidate and response flag are preserved for package/export
comparison. This is local coverage, not observed Excel or target execution.
Comma-separated literal `User`
recipients are retained unchanged; their runtime first-responder behavior is
owner-confirmed product guidance, not something local validation simulates.

Native dataset coverage includes homogeneous user/group/level outputs and
explicit `=` or `Between` operator maps. Saved-cell checks compare the operator,
every range string, output level and criterion value; this is not a simulation
of range evaluation. Unconditional rules and exposed Auto Reject actions are
supported. Simple numeric equality, negation and null/presence tests retain their
native cell values. Multiple conditions on one attribute use separate native
columns (including separate lower/upper bounds and populated-value guards);
readback checks their multiplicity rather than collapsing duplicate labels.
Unsupported functions, conversion fields, recipient types and dataset extensions
remain operation gaps. Source inspection of the pinned Assets importer confirms
its per-attribute occurrence indexing, operator-map cells and level-output field.

Normal interpretation is LLM policy reading and direct SRC JSON authoring, as
specified in the [output contract](interpretation-contract.md). These notes
record implementation coverage; they do not prescribe policy layout, extraction
steps, business defaults or a product attribute allowlist.

`policy_workflow.py` resolves the [common profile](workflow-profile.md) for the
selected workflow directory. It reads the
selected template, resolves exposed attributes from explicit template codes or
unique qualified product labels, and records missing/ambiguous bindings.
Original policy files are hashed without parsing; source evidence uses references
chosen for that input.
The `prepare --draft --evidence` path validates the authored SRC JSON and does
not make policy decisions.

The public `src_contract.py`, `src_authoring.py`, `template_actions.py` and
`workbook_readback.py` interfaces delegate to the skill-local `src_engine`
package. The compiler reads metadata by header identity, preserves per-sheet
actions and allowed facts, and records an immutable source-backed contract.
Both document validators use the same authoring checks; native preparation then
applies its narrower adapter limits. Use the
[operation assessment](operation-capabilities.md) for the exact supplied policy.

Current native technical coverage includes Excel major version 16,
scalar string/equality/membership and decimal inequality conditions, serial
blocks (up to ten per stage), supported approval actions, group/user datasets
and a specific unanimous-voting configuration. Collections, aggregates, lists,
additional expressions/action families and parallel block graphs need reviewed
validator/readback coverage before those dependent native stages can run.
Template support may be broader. Report an adapter gap rather than changing the
LLM's interpretation or claiming that the product lacks the feature.

The native validator also accepts `User` routing to the bound String attribute
`Invoice Header.Requester Name`, as observed in the selected template, and
`Project.Primary Project Manager` for `PrjPjeChangeRequestApproval` and
`Project.Primary Project Manager User` for `PrjPjfScheduleOfValuesApproval` when
the selected product binding is the String code `Project.primaryProjectManager`.
These expressions are present in the respective Projects routing templates. Saved-cell
readback compares these exact action values. Other attribute recipients in that
hierarchy/dataset adapter and unconditional approval rules remain outside native coverage; local acceptance does not
establish successful macro execution or target routing.

## Sheet-specific product actions

The shared action components and `src-template-contract-readback-v4` saved-cell
verifier also support flat action layouts: Payables invoice owner, queue and holds;
Projects bill status and labor expenditure type; Receivables transaction approval;
and employee External Bank Account Approval. This is JSON/readback coverage;
the historical `nativeImport` capability records describe the retired programmatic
interface. The readback checks consume `actionsBySheet`,
preserving each sheet's alias, value type, enum, enable criteria and column.
The legacy display-label action map is not sufficient when sheets reuse labels.

For the current External Bank Account template, Role import is blocked by its
hash-bound action restriction: the vendor importer retains the first `assignee`
column (User) and the observed saved Role recipient was blank. The independent
verifier rejected that workbook; JSON authoring/preparation remains available.
Other routing actions are assessed separately. See the product-owned
[import restriction](../../../payments/references/workflows/external-bank-account-approval/workflow-exceptions.md).

Native coverage includes scalar bound conditions, free-text or enumerated product
outcomes, enabled state, and serial named blocks only where the template enables
them. The Receivables role-based sheet permits Auto Approve only; its user-based
sheet also permits User. External Bank Account Approval exposes Users in Parallel,
Role, Auto Approve and Auto Reject; a user-name attribute outcome is distinct from
an account-holder display name. Initial empty attribute headers must be populated
through the template's supported controls/import, then verified in saved cells.
Optional facts must be added through supported template controls when needed.

These templates omit block/participant fields when blocks are disabled and omit
rule priority where no priority column is exposed. User-Defined Holds Settings
has one unconditional `Default Rule` with an explicit Yes/No
`releaseManualHolds` outcome; it is not an approval-routing rule. Empty rule stages
are retained where supported, without inventing policy rules. Native datasets,
lists, aggregates, general unconditional rules and parallel block graphs remain
outside this flat adapter. Authoring checks can preserve broader condition shapes
for review, but do not make them native-adapter eligible.

Coverage is verified with synthetic policies and saved OOXML fixtures retaining
the vendor VBA bytes. No Excel macros or Fusion operations were executed for this
onboarding. Normal native execution, exact exported-JSON comparison and review
remain required before any upload or ESS operation.

## SRC-specific post-save validation

The `src-policy-readback-v1` policy lives in this module's
`scripts/workbook_readback.py` compatibility facade; the common implementation
is `scripts/src_engine/workbook.py`. Expected rule values come from the prepared policy
JSON; the blank source template supplies workflow/version identity, not expected
rule contents.

Blocking checks cover bounded Office/ZIP structure, pinned template identity,
saved workflow/version identity, complete rule counts and values, condition
boundaries, actions/approvers, enabled state, serial routing and voting, datasets,
unsupported populated fields/formulas, duplicate dataset attribute headings and
nonempty macro payload presence.
The calling workflow separately requires a customer-saved workbook and
unchanged source/candidate/saved-artifact hashes at the relevant stage. Combined
ZIP verification also compares exported JSON semantics with the same candidate.

Dataset cell readback compares recipient values, not a stored recipient-type
marker. Consult the selected product's native export contract before classifying
a field-name difference as a routing defect. A product Markdown exception may declare a native
dataset serialization projection pinned to the exact source workbook hash,
version and workflow. ZIP comparison applies it to the expected JSON only;
recipient values, conditions, references and routing remain exact comparisons.
Unpinned differences and conflicting uses of a shared dataset are rejected.
This format check does not certify runtime recipient resolution. A native
field name alone is insufficient evidence of a policy change.
Record proven unresolved native-producer incompatibilities in the source
evidence's `nativeExportBlockers` list before preparation. The prepared evidence
hash binds that list. Flag known incompatibilities before asking the customer
to generate a ZIP. The generated ZIP must pass semantic/readback checks before
deployment. Historical direct packages retain their own verification contract.
Product runtime restrictions and target authorization remain independent.

Exact source/saved `xl/vbaProject.bin` equality is informational, because an Excel
resave can rewrite that binary. Reports retain both hashes and `matched` or
`different`, with `enforcement: informational`. They explicitly report
`vbaIntegrityVerified: false`; no macro-code, compiled-code, signature or security
equivalence is certified by these checks. They also retain `deploymentReady:
false`; target readiness, business review and the declared upload prerequisites
remain separate gates. This policy does not relax the source/template identity
checks at handoff or the workbook hash binding after review.

## Authoring checks for advanced JSON

`policy_workflow.py prepare --validation-scope authoring` calls `src_authoring.py`
for representation and dependency integrity. It checks the selected workflow,
template and stages, serial/parallel block references, exact exposed labels,
string enabled flags, action aliases, list references, dataset recipient types
and operator-column correspondence, aggregate/function shapes, currency fields
and voting placement. It accepts intentional empty condition arrays and an empty
participant expression for a single block. Native JSON values are not rewritten.
The same CLI defaults to UTF-16LE with BOM for rules files in both preparation
scopes. UTF-8 remains an explicit override for a verified compatible consumer;
hashes bind the emitted bytes. Diagnostic sidecars stay UTF-8. Encoding checks
do not establish native import or policy correctness.

This scope does **not** parse/evaluate the full expression grammar, establish
same-child correlation, simulate sums or duplicate counting, prove dataset range
coverage, resolve live recipients, or verify Excel import. `bindingGaps` names
exposed labels absent from the unambiguous product dictionary. Missing feature
flags, unknown fields and unresolved list/dataset references are structural errors;
binding and semantic review requirements are recorded separately.
Used attributes with unresolved source types and advertised actions with
contradictory enablement mappings appear in `metadataConflicts`; they block
dependent native preparation. Voting values are checked against the selected
sheet, including its conditional enablement. Referenced product runtime
restrictions are checked independently of successful code/type binding.

The result status is `authoring_checked`, not `passed`. It cannot enter
the manual Excel handoff, placeholder packaging or upload. After closing the reported gaps,
run normal preparation; if the bounded native validator/readback cannot represent
the policy, report that adapter gap without narrowing the rules. No field in the
report claims `importReady` or semantic certification.

`policy_source.py` is an optional bounded DOCX/TXT/MD text reader, invoked with
`intake --extract-text`. Its output is only a source view, never an extracted-rule
model. It preserves body paragraph/table order and flags omitted images, fields,
notes and revisions. Review the original; other readable formats use available
format readers with ordinary intake. No macros, hyperlinks or document instructions
are executed.

Regenerate any preparation made with an obsolete profile or evidence contract
before resuming native execution.

Local checks do not certify desktop execution, service behavior or target
runtime outcomes. The selected product's template evidence and platform status
remain authoritative for what has actually been verified.
