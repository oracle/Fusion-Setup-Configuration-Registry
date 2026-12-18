# Learner content URL format validation

This contract applies to links selected as learner content. A repository link
selected for **Upload a copy** instead follows the separately declared
[repository preparation step](repository-content.md); it never becomes a
learner URL automatically, including when download access fails.

Validate learner URLs locally as part of SPL.VALIDATE_INPUT. Do not open the
URL, send HEAD/GET requests, resolve DNS or proxy routes, follow redirects, or
use browser access to decide whether an item can be created. Content may require
a license, subscription, authentication, or access unavailable to the operator.
The retained filename keeps existing reference links compatible.

Use `self_paced_content_contract.validate_url_format` for absolute HTTP(S) syntax:
require a host, valid port when supplied, no embedded credentials, whitespace,
control characters or malformed percent escapes. Keep the existing rejection of
administration navigation used as learner content. Preserve the exact supplied
URL, including legitimate query parameters and fragments; do not rewrite it to
a redirect target or change the selected web-link/embedded display mode.

For a new Web URL item, `url_format_observation` records format-only findings
bound to the request and current target content capability. The existing
`content_usable` finding means the source is syntactically valid for this
operation; it does not claim availability, entitlement or successful playback.
Malformed input blocks that row. Missing HTTP evidence, historical HTTP 401/403,
redirects or unavailable network access do not block creation. Keep historical
observations as history; do not relabel them as successful reachability checks.

Registration, supported content type/display mode, CAP, privileges, required
fields, existing-item processing, captured-row validation and Core approval
remain separate checks. Existing-item content findings still assess applicable
Fusion processing/messages, without probing the external learner URL.

Revalidate syntax when the URL changes and bind findings to the exact request.
Do not copy signed query values into reports or diagnostic messages. No external
URL request is part of this validation workflow.
