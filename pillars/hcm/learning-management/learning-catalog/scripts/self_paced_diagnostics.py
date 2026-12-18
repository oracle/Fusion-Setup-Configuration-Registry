"""Public, classified diagnostics without raw exceptions or remote response bodies."""
import re

MESSAGES = {
    'SPL-COMPLETION-REGISTRATION': ('catalog_mismatch', 'The current loader registration differs from the accepted load contract.', 'Review the retained registration-check evidence with the registration owner. Restore the accepted contract or qualify a supported receipt-recovery path before resuming read-only completion. Preserve the original receipt and item state; never repeat the load or request another approval for that accepted action.'),
    'SPL-DEACTIVATION-PREFERENCES': ('catalog_mismatch', 'The current Fusion timezone profile could not be resolved or changed before approval.', 'Refresh FND_TIMEZONE through the Apps Common Profile Options REST reader for the exact authenticated account. Use the effective session value or, after a complete empty session result, its explicit configured user value. Rebuild the preview after a change. Do not navigate preferences, infer a timezone from the computer/chat, or replace missing/failed reads with site UTC.'),
    'SPL-DEACTIVATION-DISCOVERY': ('catalog_mismatch', 'Current deactivation choices are missing, expired or inconsistent.', 'Refresh the saved preference and current enabled reasons. Preserve a previously selected reason when its code remains available; present the current choices only when a business selection is unresolved.'),
    'SPL-DEACTIVATION-TIMEOUT': ('process_timeout', 'Deactivation processing did not verify within the bounded wait.', 'Use the retained deactivation-processing record for environment, receipt, change-request IDs, last states and elapsed wait. Resume read-only completion for this receipt; never repeat the PATCH.'),
    'SPL-DEACTIVATION-DATE': ('input_validation', 'The deactivation date is invalid or has rolled over.', 'Refresh the discovered Fusion preference, resolve today and rebuild a fresh preview while preserving the selected reason. Resume accepted receipts without replaying the write.'),
    'SPL-DEACTIVATION-SCOPE': ('input_validation', 'This request exceeds the immediate deactivation route.', 'Separate deactivation from other changes; keep future scheduling, provider items, reactivation and deletion on their qualified lifecycle workflows.'),
    'SPL-DEACTIVATION-STATE': ('catalog_mismatch', 'The item is not an unscheduled Active item.', 'Refresh the exact item snapshot and reconcile its current lifecycle before preparing another preview.'),
    'SPL-DEACTIVATION-REASON': ('input_validation', 'The selected inactive reason is not currently verified.', 'Choose a currently enabled and effective reason from this target and refresh the bound snapshot.'),
    'SPL-DEACTIVATION-ACCESS': ('auth_authz', 'The current item does not advertise deactivation access.', 'Resolve the current administrator grant and item action hint through the security owner. Do not infer access from a successful read.'),
    'SPL-DEACTIVATION-IMPACT': ('catalog_mismatch', 'Usage or visible dependency evidence is incomplete or malformed.', 'Refresh exact metrics and complete visible dependency pages; nonzero counts are permitted and must be disclosed in the approval preview.'),
    'SPL-DEACTIVATION-PENDING': ('process_failed', 'Existing item changes or messages remain unresolved.', 'Read the exact item change requests and messages through the owner before a new mutation. Never replay an accepted load.'),
    'SPL-PACKAGE-FORMAT': ('input_validation', 'The ZIP does not identify the selected supported learning format.', 'Provide a package containing one root or nested SCORM imsmanifest.xml or cmi5.xml, or the supported complete AICC course files. Do not assume an arbitrary ZIP is AICC, rewrite it silently, or upload before fresh validation.'),
    'SPL-PACKAGE-AMBIGUOUS': ('input_validation', 'The ZIP contains multiple manifests or competing learning formats and the intended course is ambiguous.', 'Provide one unambiguous learning package. Desktop metadata is ignored for discovery; do not choose the first manifest, repackage silently, or upload until resolved.'),
    'SPL-PACKAGE-PATH': ('input_validation', 'The ZIP contains unsafe paths, symbolic links or conflicting member names.', 'Obtain a safe package with unique member paths. Do not extract, normalize unsafe paths, or upload this archive.'),
    'SPL-PACKAGE-MANIFEST': ('input_validation', 'The learning package manifest or launch references are missing or invalid.', 'Provide a valid ZIP with a readable SCORM/cmi5 manifest or valid supported AICC files and the referenced local launch resources. Preserve the original archive and resolve the input before preparing an upload.'),
    'SPL-SCORM-DETECTION': ('input_validation', 'The SCORM manifest does not reliably identify its declared edition to Fusion.', 'Correct and validate a separate package copy with an xsi:schemaLocation matching the declared edition: adlcp_v1p3 for SCORM 2004 or imscp_rootv1p1p2 for SCORM 1.2. Retain the original file and any existing item receipt. Review a new preview before uploading; never silently rewrite content or replay creation.'),
    'SPL-LOAD-SERVER-ERROR': ('fusion_api', 'Fusion reported an HTTP 5xx server error during this load; the requested item changes have not verified.', 'Retain the original receipt and independently verify every affected item. Request the HCM Data Loader Error Analysis Report or backend logs for this request. Do not retry the load or run dependent indexing until the cause and a separately approved correction are qualified.'),
    'SPL-URL-LIFECYCLE': ('input_validation', 'The staged URL publication request or phase evidence is inconsistent.', 'Preserve the accepted status and original receipt. Rebuild a changed staged request from its accepted intent; activate only the same independently verified Draft item through a separate Core preview. Ordinary direct creation needs current target checks, not historical publication proofs.'),
    'SPL-URL-ACTIVATION': ('approval_blocker', 'URL content is ready and its parent is Draft; publication still needs activation.', 'Use the saved same-item activation handoff, refresh its existing-item checks and review the exact Core activation preview. Draft creation is not completion.'),
    'SPL-PUBLICATION-PENDING': ('fusion_api', 'The content is Active, but its learning item is still Pending Processing and unpublished.', 'Retain the original item and load receipt. Inspect the exact item messages, change requests and catalog job status through the owner. Use a qualified repair route if available; do not replay creation, rerun media/indexing, or patch derived publication flags.'),
    'SPL-AUDIENCE-LOOKUP-EMPTY': ('catalog_mismatch', 'No exact audience match was returned; current availability is unverified.', 'Retain the selection and any original receipt. Check the same target/account and declared directory route; UI visibility does not replace API identity verification. Do not infer deletion or missing privileges from an empty result.'),
    'SPL-AUDIENCE-LOOKUP-AMBIGUOUS': ('input_validation', 'The audience lookup returned multiple candidates.', 'Resolve the selection with an exact group number or person number/email. Do not select the first candidate or repeat the query automatically.'),
    'SPL-AUDIENCE-LOOKUP-MISMATCH': ('catalog_mismatch', 'The audience lookup returned a different reference.', 'Verify the exact reference and current directory query contract through the owning workflow; do not substitute the returned candidate.'),
    'SPL-AUDIENCE-IDENTITY-CHANGED': ('catalog_mismatch', 'The audience now resolves to a different identity from the retained selection.', 'Reconcile the changed identity before preparing a new audience preview. Preserve the original parent receipt and approval checks; do not adopt the replacement or replay creation.'),
    'SPL-AUDIENCE-REGISTRATION': ('catalog_mismatch', 'The standalone audience Data Loader registration is unavailable, changed or unsupported.', 'Resolve the current learningItemAudiences registration and template through Core, then validate a fresh preview; never use direct REST writes.'),
    'SPL-LIFECYCLE-ROUTE': ('input_validation', 'This file upload route publishes the item after processing and cannot preserve Draft.', 'Keep the Draft choice. Prepare and separately approve a verified deferred upload, qualify Draft preservation for that route, and obtain a new load preview; alternatively ask whether publication is intended. Never relabel an accepted Draft request or replay its load.'),
    'SPL-PDF-DEFAULTS': ('catalog_mismatch', 'This environment has not confirmed support for automatic PDF storage setup.', 'Retain the prepared items and ask the Learning integration owner to resolve the provider-omission contract; do not copy settings from another PDF.'),
    'SPL-PDF-PROVIDERS': ('fusion_api', 'Fusion has not confirmed the PDF storage setup consistently.', 'Retain the receipt and reconcile the existing upload and Learning provider configuration; do not create the item again.'),
    'SPL-VISIBILITY': ('input_validation', 'Catalog visibility or override choices are invalid.', 'Choose Open or Private and select Specialization, Community, both or neither.'),
    'SPL-AUDIENCE': ('input_validation', 'The selected audience could not be resolved or verified.', 'Retain the choices, resolve exact User Group or Person references and current metadata, then resume the owning stage.'),
    'SPL-AUDIENCE-ACCESS': ('auth_authz', 'Audience creation privileges are unverified or denied.', 'Resolve explicit denials, invalid audits, identity or scoped directory-read failures; then repeat the registered audience Data Loader checks.'),
    'SPL-AUDIENCE-PENDING': ('approval_blocker', 'The item exists and its selected audience still needs configuration.', 'Continue self_paced_audience_load with the original parent checkpoint; approve its captured audience-only Core load and verify associations before resuming original completion.'),
    'SPL-AUDIENCE-APPROVAL': ('approval_blocker', 'The audience plan has changed, expired or lacks exact approval.', 'Prepare a fresh audience-only Core Data Loader session and obtain approval of its captured input.'),
    'SPL-AUDIENCE-REPLAY': ('approval_blocker', 'This audience association has an earlier reserved attempt.', 'Read the exact associations and reconcile the journal; do not replay the parent or audience create.'),
    'SPL-AUDIENCE-API': ('fusion_api', 'A legacy audience REST attempt was not confirmed.', 'Read and reconcile the reserved association without replaying it.'),
    'SPL-APPROVAL-EXPIRED': ('approval_blocker', 'The displayed approval window expired before submission.', 'Keep the accepted title, file, language and options. Refresh current evidence and show a new exact preview when the customer is ready; obtain fresh approval. Do not resubmit an accepted receipt.'),
    'SPL-BINARY-TYPE': ('catalog_mismatch', 'The content type differs from the approved format.', 'Inspect the content type and processing state for this receipt; do not index or upload a replacement automatically.'),
    'SPL-BINARY-STATUS': ('process_failed', 'Content processing has not produced Active content.', 'Check the retained processing job and item messages; resume this receipt after resolving the processing state.'),
    'SPL-BINARY-COMMIT': ('catalog_mismatch', 'The derived content commit mode differs from the format contract.', 'Reconcile the format-specific readback contract: imported SCORM, cmi5 and AICC use P; PDF, video and presentation use Y. Do not patch derived fields.'),
    'SPL-BINARY-BYTES': ('catalog_mismatch', 'The server attachment bytes are missing or differ from the approved file.', 'Retain the item, attachment and job IDs. Reconcile the exact server attachment length and SHA-256; do not replay the upload.'),
    'SPL-BINARY-IDENTITY': ('catalog_mismatch', 'The attachment identity or parent/content linkage differs.', 'Compare the original file and exact attachment association for the retained receipt; do not index or replay creation.'),
    'SPL-BINARY-OPTIONS': ('catalog_mismatch', 'Content settings differ from the approved options.', 'Compare the retained approved settings with independent content readback; do not silently change options.'),
    'SPL-DATE-OVERRIDE-MISSING': ('catalog_mismatch', 'The REST date override link or content is unavailable.', 'Refresh the selected business object and its exact MetadataOverride enclosure through the declared reader; do not substitute LoadAdapterConfig.'),
    'SPL-DATE-OVERRIDE-ACCESS': ('auth_authz', 'The REST date override could not be read with the current access.', 'Resolve the selected session or metadata read privileges through the owning workflow, then repeat preparation.'),
    'SPL-DATE-OVERRIDE-INVALID': ('catalog_mismatch', 'The REST date override is malformed or does not declare its date semantics.', 'Ask the loader metadata owner to reconcile MetadataOverride with the current persisted mapping; do not add a technical pass flag.'),
    'SPL-REGISTRATION-DATE': ('catalog_mismatch', 'Current loader date-effectivity interpretation is unverified.', 'Refresh the current public registration, exact date controls and EffectiveDated metadata override; reconcile contradictions through the loader owner. A template column alone does not qualify PATCH.'),
    'SPL-REGISTRATION': ('catalog_mismatch', 'Current loader registration, keys or date/header mapping could not be qualified.', 'Refresh the complete deployed template, registration and Describe; inspect the named mapping rather than resubmitting or adding technical pass flags.'),
    'SPL-BASELINE-DRIFT': ('catalog_mismatch', 'The item, content or catalog profile changed since the preview.', 'Read the current item and prepare a fresh exact preview; no approval was sent.'),
    'SPL-COURSE': ('catalog_mismatch', 'The Course association needs its owning workflow.', 'Retain the verified SPL receipt, resolve the exact Course identity and status, and continue its declared association preflight and approval.'),
    'SPL-CAP': ('catalog_mismatch', 'The catalog profile replacement is unresolved.', 'Verify the current and destination profiles separately and obtain destination eligibility through the security owner when required.'),
    'SPL-CAP-ACCESS': ('auth_authz', 'Access to the destination catalog profile is unresolved or denied.', 'Use the security owner to establish destination eligibility for the exact signed-in principal; retain the current item scope.'),
    'SPL-COMPLETION-AUTH': ('auth_authz', 'Core ESS authentication or authorization failed.', 'Renew the selected session or resolve ESS access, then reconcile the retained job. Never replay uncertain submission.'),
    'SPL-COMPLETION-API': ('fusion_api', 'Core ESS returned an API failure.', 'Inspect the retained job through Core and reconcile its outcome before any separately approved retry.'),
    'SPL-COMPLETION-TRANSPORT': ('transport_environment', 'The Core ESS connection failed.', 'Resume reads for the retained ID. A reservation without an ID remains uncertain and cannot be retried.'),
    'SPL-COMPLETION-BINDING': ('catalog_mismatch', 'Completion evidence, target or consent differs from the accepted receipt.', 'Reconcile the original receipt and exact approved plan; never create replacements.'),
    'SPL-COMPLETION-EVIDENCE': ('catalog_mismatch', 'The task owner could not collect current processing evidence.', 'Resolve the named current read/metadata contract and resume completion for the same receipt. Never supply technical pass flags.'),
    'SPL-COMPLETION-LOAD': ('process_failed', 'The original load is not terminal and reconcilable.', 'Monitor or reconcile that same accepted receipt; never replay its import.'),
    'SPL-COMPLETION-READBACK': ('catalog_mismatch', 'Independent item/content reads are incomplete.', 'Resume readback against the original receipt after resolving its read dependency.'),
    'SPL-COMPLETION-STATE': ('input_validation', 'Independent item/content verification has not passed.', 'Inspect row differences for the original receipt; do not index unverifiable rows.'),
    'SPL-COMPLETION-SCOPE': ('catalog_mismatch', 'The item needs an operation-specific processing review.', 'Use the declared owner for the changed operation or learner impact; retain the receipt.'),
    'SPL-COMPLETION-PENDING': ('process_failed', 'Content, changes or messages require reconciliation.', 'Inspect the exact pending work and resume that receipt when it is resolved.'),
    'SPL-COMPLETION-MEDIA': ('catalog_mismatch', 'An attributable approved media outcome is unavailable.', 'Reconcile the retained media journal and exact file readback; do not rerun media automatically.'),
    'SPL-COMPLETION-JOURNAL': ('approval_blocker', 'A retained job is reserved, uncertain or bound to a different request.', 'Reconcile its journal/request ID before considering a separately approved retry.'),
    'SPL-COMPLETION-DUPLICATE': ('approval_blocker', 'An existing job needs reconciliation.', 'Verify its exact parameters and predecessor timing; track its request ID without a duplicate submission.'),
    'SPL-COMPLETION-JOB': ('process_failed', 'The approved ESS follow-up reported a failure.', 'Retain its ID and inspect Core status/logs; a retry needs explicit approval.'),
    'SPL-COMPLETION-TIMEOUT': ('process_timeout', 'The bounded ESS polling window expired.', 'Resume completion for the saved request ID; never submit a replacement automatically.'),
    'SPL-AUTH-SESSION': ('auth_authz', 'The saved login session is unavailable or expired.', 'Renew the selected environment login through Core authentication, then resume the same request.'),
    'SPL-AUTH-DEPENDENCY': ('input_validation', 'The selected Python runtime lacks cryptography support for identity verification.', 'Resume with the provisioned Python runtime that includes cryptography. The saved login is retained; another sign-in does not resolve this local dependency.'),
    'SPL-AUTH-IDENTITY': ('auth_authz', 'The signed-in identity could not be verified.', 'Verify the selected account and target through Core authentication before resuming.'),
    'SPL-EVIDENCE-EXPIRED': ('catalog_mismatch', 'Current request evidence is stale or bound to a different request.', 'Refresh request-specific observations while retaining accepted choices and historical capability.'),
    'SPL-SESSION': ('input_validation', 'The retained session or captured input did not pass its current check.', 'Correct the named session stage and prepare a new session only if no submission could have started.'),
    'SPL-GENERATED-QUALIFICATION': ('catalog_mismatch', 'Generated-number query qualification is incomplete.', 'Refresh the registration, source review and independent positive/negative query controls.'),
    'SPL-NUMBERING-CHOICE': ('input_validation', 'This catalog has too few suitable existing items to verify automatic-number recovery.', 'Ask the user for an exact learning item number to use with the supported explicit-number creation route, or retain automatic numbering and pause. Preserve title, format, language, source and other accepted choices. Do not invent a number, create control items, weaken identity checks or submit the current request. An explicit number requires a revised proposal, current checks and the normal final Core approval.'),
    'SPL-GENERATED-TITLE-COLLISION': ('input_validation', 'An existing item has the requested exact title.', 'Review the existing item or choose a distinct title; retain the default numbering choice unless explicitly changed.'),
    'SPL-CAPABILITY-MISSING': ('catalog_mismatch', 'No matching retained capability was found.', 'Qualify this environment, principal, route and registration through the declared acceptance workflow.'),
    'SPL-CAPABILITY': ('catalog_mismatch', 'Retained capability does not match current technical evidence.', 'Refresh current registration and retained acceptance evidence; preserve customer choices.'),
    'SPL-PROPOSAL': ('input_validation', 'The execution request differs from the accepted proposal.', 'Rebuild the request from the current proposal revision and invalidate earlier approval.'),
    'SPL-SIZE': ('input_validation', 'The encoded source or Core message exceeds its declared limit.', 'Reduce the source or metadata before opening a new session.'),
    'SPL-LIFECYCLE': ('input_validation', 'The requested publication status and lifecycle evidence are inconsistent.', 'Preserve the accepted Active or Draft intent, reconcile the exact parent/content state, and correct the named lifecycle check before completion.'),
    'SPL-NO-REPLAY': ('approval_blocker', 'An earlier attempt remains reserved or unresolved.', 'Reconcile its receipt; release only a proven zero-attempt reservation.'),
    'LC-CAP-INACTIVE': ('input_validation', 'The selected catalog profile is inactive.', 'Select an active profile or ask its owner to resolve the status.'),
    'SPL-REGISTRATION-DRIFT': ('catalog_mismatch', 'The loader registration changed.', 'Refresh preparation and obtain approval of the resulting details.'),
    'SPL-SOURCE-DRIFT': ('catalog_mismatch', 'An execution dependency changed.', 'Restart local preparation before obtaining final approval.'),
}


class VerificationMismatch(ValueError):
    """Only bounded local fields/values may enter a public mismatch diagnostic."""
    def __init__(self, code, field, expected=None, actual=None):
        if code not in MESSAGES or field not in ('content.type', 'content.status', 'content.autoCommit',
                'attachment.bytes', 'attachment.identity', 'content.options'):
            raise ValueError('SPL-COMPLETION-READBACK: unsupported mismatch detail')
        super().__init__(code + ': verification mismatch')
        self.detail = {'field': field}
        if field in ('content.type', 'content.status', 'content.autoCommit'):
            def safe(value):
                return value if isinstance(value, str) and re.fullmatch(r'(?:ORA_[A-Z0-9_]{1,64}|[YNP])', value) else 'unavailable'
            self.detail.update(expected=safe(expected), actual=safe(actual))


class AudienceLookupError(ValueError):
    """Bounded lookup facts only; names, identifiers and remote bodies stay private."""
    def __init__(self, code, *, selection_index, audience_type, reference_kind,
                 returned_counts, checked_at, previously_resolved):
        if (code not in {'SPL-AUDIENCE-LOOKUP-EMPTY', 'SPL-AUDIENCE-LOOKUP-AMBIGUOUS',
                         'SPL-AUDIENCE-LOOKUP-MISMATCH', 'SPL-AUDIENCE-IDENTITY-CHANGED'}
                or type(selection_index) is not int or selection_index < 0
                or audience_type not in ('Person', 'User Group')
                or reference_kind not in ('name', 'number', 'email')
                or not 1 <= len(returned_counts) <= 2
                or any(type(n) is not int or not 0 <= n <= 2000 for n in returned_counts)
                or type(previously_resolved) is not bool):
            raise ValueError('SPL-AUDIENCE: invalid lookup diagnostic')
        from datetime import datetime
        if not datetime.fromisoformat(checked_at).tzinfo:
            raise ValueError('SPL-AUDIENCE: timestamped lookup diagnostic required')
        super().__init__(code + ': audience lookup verification blocked')
        self.detail = {'selection_index': selection_index, 'audience_type': audience_type,
                       'reference_kind': reference_kind, 'returned_counts': list(returned_counts),
                       'checked_at': checked_at, 'previously_resolved': previously_resolved,
                       'revalidation_attempted': len(returned_counts) == 2}


def diagnostic(error, stage, *, submission_possible=False):
    # Only recognize a code at the beginning. Never copy the rest of a remote error.
    raw = str(error)
    code = re.match(r'^(?:SPL|LC)-[A-Z-]+(?=:)', raw)
    code = code.group(0) if code else 'SPL-UNCLASSIFIED'
    if type(error).__name__ == 'IdentityError':
        code = {'Existing session unavailable; resume through core authentication': 'SPL-AUTH-SESSION',
                'Identity verification support unavailable: cryptography': 'SPL-AUTH-DEPENDENCY'}.get(raw, 'SPL-AUTH-IDENTITY')
    if code == 'LC-CAP' and raw == 'LC-CAP: selected profile is not active':
        code = 'LC-CAP-INACTIVE'
    failure, message, action = MESSAGES.get(code, ('fusion_api' if submission_possible else 'catalog_mismatch',
        'The declared check could not complete.', 'Resume the named stage with its owner; inspect restricted evidence without retrying a possible write.'))
    if code == 'SPL-UNCLASSIFIED' and isinstance(error, OSError):
        failure, message = 'transport_environment', 'The local session or connection could not complete.'
        action = 'Reconcile the retained attempt before any new write.' if submission_possible else 'Resolve the named session or persistence failure, then resume preparation.'
    result = {'code': code, 'stage': stage, 'failure_class': failure, 'message': message,
              'cause': code, 'next_action': action, 'submission_possible': submission_possible, 'automaticRetry': False}
    if isinstance(error, VerificationMismatch):
        result['mismatch'] = dict(error.detail)
    if isinstance(error, AudienceLookupError):
        result['audience_lookup'] = dict(error.detail)
    return result
