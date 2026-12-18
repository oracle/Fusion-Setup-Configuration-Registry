# Customer execution and results

Collect the environment, title, content language and file or supported URL.
Confirm whether each file is main learning content or related material; the
SPL main-content route does not test related-material attachments. Show the
existing defaults together and ask only for missing business choices. Never
ask customers for MIME codes, hashes, import keys, processing parameters,
technical pass flags or a generic processing-review file.

Use the existing file intake to detect supported format, raw length and SHA-256.
`self_paced_intake.resolve_file` accepts an omitted staged `format` and calls
`self_paced_binary_contract.inspect_source` on the private staged file. The
inspection also returns the SCORM manifest schema version for the review.
Validate the PPTX presentation structure and the uniquely identified root or nested SCORM manifest/version
through the binary contract; a filename alone is not format proof. Do not
require the customer to name the SCORM edition when the manifest resolves it.
If evidence conflicts with the supplied format, explain the conflict together
with any other missing intake information before preparing a load.

## Approval window

Prepare current validation when the customer is ready to review. Show the
request-evidence deadline from the runner preview, converted to the customer's
timezone when known and with that timezone stated. It is a deadline, not a
guarantee that the Core session or all prerequisite observations remain valid.
Core's idle timeout is independent. Do not extend timestamps, keep a preview
alive with artificial activity or accept a late reply against a replacement
preview. Expiry before submission retains the accepted proposal, title, language,
file and options; refresh the required current evidence and show a new exact
preview for fresh approval. Check the attempt before doing so: an accepted or
uncertain write always follows receipt recovery, never a new create.

## Login recovery

The completion owner renews a missing/expired saved session once through Core
authentication and its enrolled trust, private external cache and normal browser
sign-in. It then re-verifies the original target and principal before continuing
reads. It never retries a loader or ESS write to repair authentication. Other
identity/privilege/target failures and unsuccessful sign-in remain blocked with
the receipt and job IDs retained. Customers complete normal sign-in themselves;
do not request passwords in chat. Keep any customer-approved proxy policy local
to the running process; certificate validation remains enabled.

## Results

Single and batch completion write customer-results.json and customer-results.md
under the unique completion run folder. The CLI exposes their project-relative
paths and each item's number, title, observed language/type/publication, source
file identity and attachment check, raw loader result, processing/index job IDs
and states, and exact specialist search result. A raw loader Warning remains
Warning even when independent attachment reconciliation passes. Report all
partial successes and the specific blocked stage. Reports are summaries, never
execution evidence or authority to replay a write.

Keep learner validation explicitly `not_performed` unless its supported route
was actually exercised and evidence retained. Server checks and search do not
prove MP4 playback, PPTX slide rendering or SCORM learner launch, progress,
resume and completion. Do not claim full format certification from file
structure, media-job success or these three sample creates.

## Optional video playback

Video playback validation runs only when the user explicitly requests it.
It is not required for upload, item creation or completion after the required
server, processing, publication and search checks pass. Do not open a browser
or ask whether to perform a playback check during ordinary creation. Report
playback as `not_performed` when it was not tested; this does not leave creation
pending or require a manual playback handoff.

When requested, use the documented specialist **Preview → Preview Content**
route without enrolling the item. Inspect any separate preview tab, retain the
observed result and keep signed playback URLs out of artifacts. If access
prevents the requested check, report that check separately and preserve the
completed server results.
