"""Recommendations observation policy; no transport, UI or log collector.

An ordinary verification request never authorizes deeper diagnostics. Owning
readers still enforce identity, security, completeness and supported operations.
"""
import recommendation_contract as C

REST_CHECKS = ('load_status_errors', 'saved_profile_children', 'automatic_processing_status',
               'supported_recipient_results')
DIAGNOSTICS = ('application_ui', 'recipient_ui', 'processing_logs')


def plan(*, deeper_diagnostics=False):
    C.require(type(deeper_diagnostics) is bool, 'Explicit diagnostic selection must be boolean')
    return {'schemaVersion': 1, 'mode': 'deeper_diagnostics' if deeper_diagnostics else 'normal_rest',
            'checks': list(REST_CHECKS), 'deeperDiagnosticsExplicitlyRequested': deeper_diagnostics,
            'applicationUIAllowed': deeper_diagnostics, 'recipientUIAllowed': deeper_diagnostics,
            'processingLogCollectionAllowed': deeper_diagnostics,
            'unavailableResultAction': 'report_unverified_without_fallback',
            'automaticEscalation': False, 'submitOrRetryAllowed': False}


def require_operation(operation, *, deeper_diagnostics=False):
    """Hosts call before selecting an observation route, never infer consent.

    The boolean represents an explicit current user request for deeper
    diagnostics. Availability, errors, missing IDs or a generic visibility
    assertion do not supply that request. This is policy, not an access grant.
    """
    selected = plan(deeper_diagnostics=deeper_diagnostics)
    C.require(isinstance(operation, str) and operation in REST_CHECKS + DIAGNOSTICS,
              'Undeclared Recommendations verification operation')
    C.require(operation in REST_CHECKS or selected['deeperDiagnosticsExplicitlyRequested'],
              'UI inspection and process-log collection require an explicit deeper-diagnostics request')
    return selected
