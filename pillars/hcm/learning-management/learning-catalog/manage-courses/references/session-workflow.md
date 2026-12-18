# Course live-session execution

This is the Course Data Loader execution route. It replaces saved Course
prepare/preview handoffs and automatic monitoring for Data Loader Course operations.
Copy uses its [separate live REST session](copy-course.md); retirement retains its
conditional assisted route. Unsupported operations remain blocked.

## Routed preparation

Begin with the implementation router, select the project and active Run Book,
then resolve `Manage Courses` / `CUSTOM_COURSES` and its exact sequence. Use the
existing dependency resolver and catalog ordering fallback when graph enrichment
is absent; diagnose the gap locally without regenerating the central catalog.

For multiple creates, updates or activations, use [one combined session per operation](batch-and-monitoring.md)
and `course_workbook.stage_batch`; all requested items share one Core approval and
submission. The following per-item contracts still apply to every member.

Normalize one request per Course with a stable `row_id`; omit `artifact_sha256`
or set it to null. Collect independent current identity/access, CAP, DFF requirements,
mapping and operation-specific references, impact, child eligibility and lifecycle findings.
Activation reports learner readiness separately and does not require assignment counts.
Preservation follows current Describe metadata, not a universal legacy field list.
`catalog_foundations.collect` also captures all registered section headers as
`course_source_sections`. Missing evidence blocks; never renew old envelopes.
At the final session gate, `course_session_readiness` can assess current raw loader
observations against the exact captured operation/fields. It also assesses the
documented Active default CAP exception for Public or Private Draft parent creation, retaining the
observed processing status separately. Draft creation and scalar maintenance also
qualify Active, processed custom CAPs with Everyone or Contributors only visibility,
under independent Course permission and exact CAP scope. See
[CAP integration](cap-integration.md) for state, selection and access requirements.
Sparse maintenance requires the complete snapshot proving the CAP is preserved.
Association and activation require their own complete operation
evidence plus the exact observed unchanged Course/CAP identity; combined
creation requires its complete mapping and child eligibility before applying the
Draft-parent exception. Maintenance may also preserve the exact already-associated
custom CAP when fresh owner observations resolve one Active, non-default, Everyone or Contributors only
profile with successful processing, the operation-specific Course snapshot proves
that CAP is unchanged, and current all-items access and object scope pass. This
all-items preservation route does not establish contributor access. Replacement
uses its separate current-Course and destination qualification; learner visibility
changes retain the source-backed access-effects contract. Missing, inactive,
failed/pending custom processing, mismatched or stale observations
remain blocking; explicit denials take precedence. Other CAP cases require their existing owner findings. Existing
negative or unresolved findings are never replaced by this path.

For conversational input, call Catalog `course_workbook.stage(request, evidence,
live_schema)` with the schema from the declared Core metadata reader. It uses
Learning's workbook writer to create a private input XLSX. Supplied input can be
XLSX, CSV, DAT, TXT or a loader-compatible ZIP containing one text DAT/TXT member.
The adapter never generates execution DAT/ZIP files. The runner selects Common's
`learning_data_loader.py`: Core's execution validation uses Learning's independent
parser transport and retains the existing Task Hook, preview and approval.

## One retained process

Launch Catalog `scripts/course_session_runner.py` with `--request`, `--evidence`,
`--source`, `--task-context`, `--properties`, `--run-config`, `--sequence`, and a
new project-local `--checkpoint`. Use `--staged-source` only for a workbook returned
by `course_workbook.stage`. Keep the process and stdin/stdout connection attached;
do not redirect session events to project files. Core owns source capture,
authentication, conversion, approval, upload and initiation.

The runner checks live `records` and `nativeSources` against independent Course
intent: every populated section, ordered row, action, field, value and parent link.
Header-only sections must match current registration. Empty roots are allowed for
child-only association. Unexpected writes, duplicate identities, unsupported children,
binary members and malformed rows block. Captured sources are never reopened.
Adapter-owned staging is deleted after capture or failure; supplied files are retained.

Final Catalog readiness requires complete business checks and captured-input validation;
there is no dummy hash or omitted final gate. Ordered rule results cover every actual
Core resource. Unknown resources and unresolved checks block the preview.

Display Core's approval Markdown unchanged. After explicit approval of that preview,
send `{"command":"approve","previewId":"<current live ID>","user_authorized":true}`
to the same runner. Status/cancellation use `{"command":"status"}` and
`{"command":"cancel"}`. Preview IDs and captured execution data stay in memory.
Core's one approval is authoritative; never replay it into another process.

Evidence expiry is checked before preview and approval without refreshing metadata;
Core enforces session expiry. Known changes require cancellation, fresh validation
and fresh approval. Never refresh metadata, rebuild inputs or retry writes after
approval. Unobserved concurrent changes remain a limitation; no atomic protection
is claimed.

## Receipt and verification

For creates, the runner emits conditional ESS follow-up Markdown immediately
before Core's unchanged preview. Display both before the one load approval;
`include_followups=false` selects setup only. The accepted submission retains the
receipt-bound Common ESS authorization, including one global index plan for a
creation batch. After successful load and independent Course verification, follow
[search verification and conditional indexing](search-and-indexing.md): check
specialist search first, skip an already-searchable Course, and submit only a
qualified still-needed approved job. Poll at 30 seconds for up to 30 minutes;
honor interruption and resume the same request without replay.

A sanitized attempt marker is persisted before the first possible write. Persistence
failure blocks submission. Only the successful event on the retained Core connection
supplies accepted identifiers, parsed from its Data Set Name and Content ID (Request ID)
report rows. Missing, duplicate or changed report structure, EOF or a broken connection
after an attempt require reconciliation without replay.

`course_submission` version 1 retains business binding, task/row/operation, target/
principal, original baseline fingerprint, validation/acceptance times, expected line
count and accepted request/content/data-set name. Status observation adds the data-set
ID. It contains no preview ID, approval object, captured payload, ZIP or Core execution
hash. Historical archive evidence remains readable and never authorizes a new load.

After accepted submission, use [Course monitoring](batch-and-monitoring.md)
automatically unless the user requested submit-only. Complete
Core diagnostics and operation-appropriate counts establish processing separately.
`course_readback.collect/assess` dispatches independent parent, field, association,
combined-create or activation verification using the versioned submission and original
baseline. Refresh read authorization, not the pre-write baseline. Generated parent
identity uses exact title and finder/item agreement; combined creation uses authoritative
child-parent identity. Activation must preserve fields and complete membership and
change status to Active.

Retain partial outcomes, sanitized diagnostics and external IDs. Unknown acceptance
without a request ID needs reconciliation; never invent a receipt or resubmit.
Corrected work requires fresh intent, validation and Core approval. Runtime evidence
and token usage belong in the selected project. See [acceptance traceability](session-acceptance.md)
for separate offline and test-pod gates; historical acceptance does not certify this route.
