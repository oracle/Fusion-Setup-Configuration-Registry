"""Community business defaults; no reads, serialization or execution authority."""
from copy import deepcopy


def evaluation(value=None, withdraw=''):
    """Resolve omitted Required/Voluntary evaluation, preserving explicit choices."""
    if value in (None, ''):
        return 'Continuous', True
    return value, False


def criteria(value=None, withdraw=''):
    """Apply UI defaults independently; leave invalid combinations to validation.

    The shared Fusion membership fragment defaults processingRule to Automatic
    and withdrawOnProcessing to true. Its save chain sends the checkbox as Y/N.
    This is intake policy, distinct from the REST server's omitted-rule Once.
    """
    choice, defaulted = evaluation(value, withdraw)
    notes = ['Evaluation defaulted to Continuous.'] if defaulted else []
    if choice == 'Continuous' and withdraw == '':
        withdraw = 'Yes'
        notes.append('Remove members who leave the criteria defaulted to Yes.')
    return choice, withdraw, notes


def workbook(intake, selected=None, withdraw=None):
    """Apply per-field criteria defaults without altering the original cells."""
    result = deepcopy(intake)
    # Operational templates can contain unused rows with only a reference,
    # parent or role filled in. Keep explicit actions and partial selections
    # for normal validation; a placeholder must not become a group criterion.
    for sheet, fields in (('Members', ('Find Person By', 'Person')),
                          ('Member Groups', ('Find User Group By', 'User Group'))):
        if sheet not in result['records']:
            continue
        included = []
        for record in result['records'][sheet]:
            values = record['values']
            request_fields = ('Action', *fields)
            if sheet == 'Member Groups':
                request_fields += ('Evaluation', 'Remove Members Who Leave Group')
            if not any(values[field].strip() for field in request_fields):
                result.setdefault('notes', []).append({**record['source'], 'action':
                    'Skipped optional membership row: no action, selection method or person/group supplied; no membership requested.'})
            else:
                included.append(record)
        result['records'][sheet] = included
    for record in result['records'].get('Member Groups', []):
        values = record['values']
        before = (values['Evaluation'], values['Remove Members Who Leave Group'])
        if values['Role'] == 'Manager':
            # Manager groups are a separate, one-time person expansion flow.
            if before != ('', ''):
                continue
            choice, removal = selected or 'Once', withdraw or ''
        elif values['Role'] in ('Required', 'Voluntary'):
            if values['Evaluation'] == 'Once':
                continue
            choice, removal, _ = criteria(values['Evaluation'] or selected,
                values['Remove Members Who Leave Group'] or withdraw or '')
        else:
            continue
        values['Evaluation'], values['Remove Members Who Leave Group'] = choice, removal
        if before != (choice, removal):
            result.setdefault('notes', []).append({**record['source'], 'action':
                'Applied omitted membership settings: evaluation=' + choice
                + (', remove members who leave group=' + removal if removal else '') + '.'})
    return result


def summary(inputs, *, required, limit):
    """Return authored text, omission or a disclosed title-derived create default."""
    if 'summary' in inputs:
        return inputs['summary'], False
    if not required or inputs.get('generate_summary', True) is False:
        return None, False
    # Reuse the title verbatim: no invented purpose, population or business facts.
    # Never truncate authored text to satisfy a field constraint.
    title = inputs['title'].strip()
    if not 0 < len(title) <= limit:
        raise ValueError('A title-derived description exceeds the target length limit; supply a summary.')
    return title, True
