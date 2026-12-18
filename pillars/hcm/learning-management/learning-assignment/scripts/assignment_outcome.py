"""Plain-language facts from existing sanitized readback; no reads or inference."""


def summarize(*, load_succeeded, profile_saved, readback, search_verified=False):
    """Creation, observed learner success, coverage and search are separate facts.

    Supply the original complete/partial readback result. This helper never
    promotes a loader receipt, criterion count or ingestion result to coverage
    or search proof. It returns aggregate text only, with no learner identities.
    """
    messages = []
    if profile_saved:
        messages.append('The assignment was created.')
    elif load_succeeded:
        messages.append('The load succeeded, but the saved assignment has not been verified.')
    else:
        messages.append('Assignment creation has not been confirmed.')
    def count(key):
        value = readback.get(key)
        return value if type(value) is int and value >= 0 else None
    verified = count('verified_assignment_count')
    observed = count('observed_records')
    criterion = count('criterion_count_sum')
    errors = count('assignment_error_count')
    pending = count('pending_records')
    if verified is not None:
        messages.append(f'Successful learner assignments confirmed: {verified}.')
    if errors:
        messages.append(f'Learner assignments with reported errors: {errors}.')
    if pending:
        messages.append(f'Learner assignments still pending: {pending}.')
    if (readback.get('status') == 'VERIFIED' and readback.get('complete') is True
            and not errors and not pending and not readback.get('errors')):
        messages.append('Audience coverage passed the available readback checks.')
    else:
        messages.append('I could not confirm that everyone intended received the assignment.')
        if criterion is not None and observed is not None and criterion != observed:
            messages.append(f'Fusion shows an audience criterion total of {criterion}, while the learner check returned {observed} records. '
                            'These counts have not been reconciled; the difference does not prove anyone was missed.')
    messages.append('Appearance in Learning search was verified.' if search_verified else
                    'Appearance in Learning search has not been verified.')
    return messages
