"""Classify reviewed native receipts without claiming unavailable build readback.

This pure task-local classifier neither reads exports nor verifies receipts.
The caller supplies outcomes from the owning workflow and saved-row comparison.
"""
PROCESSES = frozenset({'in_progress', 'succeeded', 'failed', 'warning', 'unknown'})
ERROR_REVIEWS = frozenset({'clear', 'errors', 'unavailable'})
COMPARISONS = frozenset({'verified', 'mismatched', 'not_verified'})


def classify_execution(*, process_status, error_review, configuration, preservation):
    for label, value, allowed in (
        ('process_status', process_status, PROCESSES),
        ('error_review', error_review, ERROR_REVIEWS),
        ('configuration', configuration, COMPARISONS),
        ('preservation', preservation, COMPARISONS),
    ):
        if not isinstance(value, str) or value not in allowed:
            raise ValueError('Invalid ' + label)
    if process_status == 'failed' or error_review == 'errors':
        outcome = 'execution_failed'
    elif configuration == 'mismatched' or preservation == 'mismatched':
        outcome = 'verification_failed'
    elif process_status == 'in_progress':
        outcome = 'in_progress'
    elif process_status in {'warning', 'unknown'} or error_review == 'unavailable':
        outcome = 'review_required'
    elif configuration != 'verified' or preservation != 'verified':
        outcome = 'execution_completed_readback_unverified'
    else:
        outcome = 'completed_with_verification_limits'
    return {
        'outcome': outcome,
        'native_process': process_status,
        'processing_error_review': error_review,
        'exported_configuration': configuration,
        'unrelated_exported_configuration': preservation,
        'compilation_validation_owner': 'Fusion business layer',
        'compiled_rates': 'not_independently_verified',
        'compiled_state': 'not_independently_verified',
        'global_pending_build_scope': 'not_independently_verified',
        'unrelated_compiled_effects': 'not_independently_verified',
        'automatic_retry_allowed': False,
    }
