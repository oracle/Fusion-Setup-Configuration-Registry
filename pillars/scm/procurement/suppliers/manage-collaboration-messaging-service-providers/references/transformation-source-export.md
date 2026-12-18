# Transformation Source Package Export

Use only for acquiring the exact existing message definition selected as the
source for a requested new XSL definition. Do not silently reuse that saved
definition as the target. A null REST XsltFile or PayloadTemplate, even with an
enclosure link, is no downloadable-content evidence. Preserve prior failures;
this operation is a distinct package export, not a retry of an enclosure GET.

## Qualification and approval

The source-export task nodes own input, current GET qualification, approval and
result classification. Require an active project, target and Run Book, exact
source name/document/direction, and current immutable descriptor and source
bindings from qualify_cmk_transformation_source_export. Never infer a key from
an old URL example. No unbounded export, arbitrary endpoint or setup-write
operation is permitted. A complete current descriptor must advertise the
exact same-origin exportPackage action, POST, one MessageId parameter, JSON
action request and lob result; otherwise stop before preview.

Construct one request per selected source: POST the validated returned action
link ending /fscmRestApi/resources/11.13.18.05/b2bMessageDefinitions/action/exportPackage.
Content-Type is application/vnd.oracle.adf.action+json, Accept application/json,
and REST-Framework-Version 9. The entire body is {"MessageId": <qualified ID>}.
Require a positive decimal identity of at most 18 digits, with no float
conversion. Serialize as a decimal string for current string/BigInt metadata,
or as an exact JSON integer only when current metadata declares number/integer.
Other parameter types or unknown/extra fields block. Optionality in describe
never permits omission of this ID.

Preview the exact environment, source tuple, method, returned URL, headers,
body file/hash, descriptor/selection hashes, Run Book, private response path
and final ZIP path. Obtain explicit exact-operation approval immediately before
the action, as required by AGENTS.md. Setup/import/export approvals for another
operation do not cover this request. Material changes invalidate approval.
CMKSP.SOURCE_EXPORT_READY only authorizes the invoking Run Book to call
core.fusion-api.rest-api-client once with that bound body-file and action;
it does not perform a POST itself. Use Core's transport/auth handling only.
Never automatically replay an uncertain or failed POST. Record each source's
result independently; retain successes and errors without treating a partial
set as complete. An additional attempt needs idempotency or explicit approval.

## Result and artifact checks

Feed the actual approved request/result back through
verify_message_transformation_package. Require HTTP success and an application/json
or application/vnd.oracle.adf.actionresult+json response representation, with
one nonempty result string obeying the documented byte/base64 contract. Decode
strict base64 once; no data URI, file path, fallback decoding or arbitrary URL
fetch. A result that is not a complete valid ZIP is a failed source acquisition.

Keep protected raw responses private during processing. Before dispatch,
validate private nonexisting canonical output paths beneath the active project;
final ZIPs must be beneath project/{project_id}/exports/. Reject symlink parents,
traversal and overwrite. Create artifacts exclusively, with private permissions.
Validate ZIP CRCs and reject duplicate/case-colliding names, absolute or parent
paths, symlinks, encrypted entries and archives exceeding 1000 members or 100 MiB
uncompressed total or a 100:1 expansion ratio. These are local artifact limits;
report a limit failure for review rather than silently relaxing it. Never
extract to arbitrary paths or execute XSL while inspecting.

Require exactly one source stylesheet matching the current GenericXsltFileName
basename and a well-formed XSLT stylesheet root. Inventory source/target XSDs,
sample XML and stylesheet relative dependencies. Parse without DTD/entity/network
resolution; reject unresolved external includes/imports. A missing required
inbound sample remains a source-qualification blocker. Do not invent samples,
XSL or mapping files. Record each retained member's role, byte length and SHA-256,
source tuple, request/response hashes, target and time; keep source content out
of diagnostics. Bind the resulting source artifact to the original composition
request for downstream XSL Message Preparation and its unchanged semantic checks.

## Evidence boundaries

Authored rules and an offline graph check establish authored/structural support.
Only a successful approved action with validated actual source bytes establishes
native source-export acceptance. It establishes neither correct business mapping
nor a new message definition. FSM import acceptance, complete saved-state
comparison and business-message runtime behavior remain separate outcomes.
Keep missing-source blockers until the required actual bytes qualify.

## Oracle references

The latest available product guide is [26D: Export the Message Transformation
Package](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/export-the-message-transformation-package.html).
It describes XSL, source/target schemas and sample payload in the ZIP. The
26D REST detail page was unavailable during qualification; the older
[26B REST action contract](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/fasrp/op-b2bmessagedefinitions-action-exportpackage-post.html)
defines the byte result. Current live describe must independently qualify
method, link, parameter type and result; the older numeric example must not
override a current string/BigInt parameter. Current attachment nullability is
corroborated by live item fields and the older
[26B item contract](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26b/fasrp/op-b2bmessagedefinitions-messageid-get.html).
