# Fusion ABO Initial Full Publish Companion

## abo-initialization

This is an additional, separately approved ABO companion operation. It does
not change standalone Adaptive Search or relax the existing selective API.
Companion preparation and private status/receipt writes remain inside the selected
project through the shared ABO guarded writer. Reject linked directories, linked
record or lock files, and unsafe REST-output destinations before their use; do not
retry a persistence failure or recreate a possibly submitted operation.
For both ABO Full and Partial Publish, the parent resumes an unfinished workbook
or Core preflight handoff using its saved identity and consumed approval. Recheck
the fixed operation, required input files and output paths before returning it;
do not require a prepared-load record until Core preflight has produced one.
The complete parent sequence is defined in
`../../../../configure-price-quote/quoting/enable-fusion-asset-based-ordering/ora-resource/ora_initial_full_publish.md`.

`prepare_initialization_load` accepts only `submit_initial_full_publish`, v2,
the exact project/HTTPS-origin target, `publish_type=full`, a distinct `afi_`
identity and this ordered OOTB array:
`Account, Contact, Lead, Opportunity, Revenue, Activity, Asset, Product, CRMProductGroup`.
Require the matching consumed two-hour parent preparation permission, known
missing-metamodel/null/empty catalog blocker and exact verified CPQ predecessor.
For both ABO Partial and initial Full Publish, that predecessor is either exact
import success/readbacks or complete version 1.0 `preexisting_settings` proof
validated by the ABO `cpq_settings_readiness.py` contract. Reject foreign,
incomplete or unknown-mode evidence and proof mixed with CPQ import records.
The parent rechecks current readiness before preparation, submission and preview
refresh. This additional proof applies only to ABO companion operations; it is
never a standalone dependency or preparation/load approval.
This permission is not Core upload approval. Do not ask for a replacement
entity list in this fixed ABO initialization boundary; cancellation stops.

Only Entities' exact HTTP 400 `{"Error":"Could not find active meta model"}`,
null response, null `items` or empty `items` permits offering initialization.
Classify the final status and parsed JSON body from the declared REST adapter;
authentication diagnostics and message substrings are not catalog evidence.
All other errors, malformed responses and nonempty catalogs missing the ABO
pair stop. Recheck before the Full workbook handoff; a now-ready catalog returns
`not_required` so the parent can propose fresh Partial Publish without a Full
submission. A running publish or either stage's submission intent/receipt
blocks a new submission.

For initialization only, replace the normal six-field selective row rule with:
`RestAction=POST`, compact JSON `entities` containing the exact nine objects,
blank `publishType`, `Content-Type=application/json`, `REST-Framework-Version=9`,
`Preference=transient`. A blank optional `publishType` cell is omitted from the
REST body; do not let generated placeholders populate it. Validate the embedded
Full payload contract. During Core rule evaluation use its validated source records;
do not validate OOTB names against a missing catalog or change the prepared
archive. Reuse the exact saved Core preview only while it is current and bound
to this Full operation. Before the unchanged Core preview, show the separate `workbook_access` link once for optional viewing only; no review gate is added and file edits do not update the load. Then
require actual frozen-content matching to the independently approved Full operation, followed by independent approval of its current preview on the declared Core persisted-preflight route.
Repeat content matching before reservation and on pending resume; do not revalidate submitted receipt recovery. Reserve intent before sending approval; Core alone verifies and uploads the saved archive after load approval.

For an expired ABO Full or Partial load preview, the parent owns recovery through
`refresh-load-preview --load-stage initialization` or `--load-stage adaptive`.
It retains the frozen ZIP and completed CPQ work, requests fresh Core preflight
and Task Hook validation, and requires fresh preview approval. The old approval
cannot be reused. Submission intent, a receipt, or uncertain submission blocks
refresh. This is an ABO continuation and does not change standalone publish.

Save private correlation in `adaptive-initialization/operation.json`, purpose
`adaptive_search_initialization`, operation ID `afi_...`, status operation
`get_initial_full_publish_status`. Do not share private loader IDs with parent
JSON or use an initialization receipt on the normal selective status/ESS route.
Return submission and stop for an explicit initialization status request. Full
Publish can take 10 minutes or longer; ask the user to wait about 8–10 minutes
before requesting the same status again. Do not add automatic polling.

`initialization_status` returns a Core status handoff for the exact loader only
on that request and accepts its bound result. Loader
success permits new-job discovery distinct from the pre-submit baseline.
Persist the new job; on a later check require its exact echoed ID. After job
success freshly require both ABO catalog entries present (not yet enabled).
Persist a proof bound to operation/project/target/job and exact loader success.
Always return `eligible_for_ess=false`. Only this proof lets the parent present
a new Partial Publish preparation proposal; require new preparation and Core
approvals. Final enabled-entity checks and ESS still belong to the later
Partial Publish. Failed/blocked/uncertain outcomes stop without republish;
possibly-sent intent recovery is status/reconciliation only.

The initialization task nodes are in [REST execution](ora_rest_execution.md#task-nodes).
