"""Recheck workbook policy from verified history without trusting Excel caches.

The workbook's input reader validates its owned context before calling this
helper. Context markers cannot authenticate capture origin or authorize import.
The Classic UI policy is separate from direct CSV/FSM migration semantics.
"""
from collections.abc import Mapping
from copy import deepcopy
from datetime import date

from assignment_semantics import (AssignmentError, identity, reconcile_assignments,
                                  validate_nonoverlap)


def recheck_workbook_changes(changes, context, *, today=None):
    """Return the complete proposed inventory after semantic and UI checks.

    ``today`` is a calendar date, supplied by callers when a qualified target
    calendar is available; otherwise use the local runtime date, as Excel's
    TODAY uses its local calendar. This function does not apply policy to
    generic CSV input. Blank Edit End Date preserves the saved finite/open end.
    It never invents an automatic closing date for a previous assignment.
    """
    if (not isinstance(context, Mapping) or context.get('schema_version') != '1.0'
            or context.get('source') != 'verified_assignment_history'
            or context.get('complete') is not True
            or context.get('mode') not in ('classic_ui', 'fsm_migration')
            or not isinstance(context.get('business_unit'), str)
            or not context['business_unit']
            or not isinstance(context.get('history'), list)
            or len(context['history']) > 10000):
        raise AssignmentError('Verified complete workbook history is required; legacy or missing context cannot clear saved assignments.')
    if today is None:
        today = date.today()
    if type(today) is not date:
        raise AssignmentError('Workbook validation today must be a calendar date.')
    if isinstance(changes, (str, bytes, Mapping)):
        raise AssignmentError('Workbook changes must be a collection of assignment records.')
    try:
        changes = list(changes)
    except TypeError as exc:
        raise AssignmentError('Workbook changes must be a collection of assignment records.') from exc
    history = context['history']
    for row in history:
        if not isinstance(row, Mapping) or row.get('BuName') != context['business_unit']:
            raise AssignmentError('Workbook history must belong to its exact prepared Business Unit.')
    if not changes:
        keys = [identity(row) for row in history]
        if len(keys) != len(set(keys)):
            raise AssignmentError('Workbook history contains ambiguous assignment identities.')
        validate_nonoverlap(history, complete_inventory=True)
        return deepcopy(history)
    # Reuse the shared identity, exact Edit match, preservation and inclusive
    # overlap checks. Edits replace their saved rows before the final batch is
    # compared, so closing-and-creating does not depend on input row order.
    proposed = reconcile_assignments(changes, history, complete_inventory=True)
    saved_by_identity = {identity(row): row for row in history}
    for number, change in enumerate(changes, 1):
        row = change['assignment']
        if row['BuName'] != context['business_unit']:
            raise AssignmentError(f'Assignment {number}: Business Unit differs from the workbook context.')
        if context['mode'] == 'fsm_migration':
            continue
        start = date.fromisoformat(row['EffectiveStartDate'])
        end_text = row.get('EffectiveEndDate')
        end = None if end_text in (None, '') else date.fromisoformat(end_text)
        if change['operation'] == 'Create':
            if start < today:
                raise AssignmentError(f'Assignment {number}: Classic UI Start Date must be today or later.')
            if row['RuleSetType'] == 'AUDIT_RULE' and end is not None and end < today:
                raise AssignmentError(f'Assignment {number}: audit-selection End Date must be today or later.')
            continue
        saved = saved_by_identity[identity(row)]
        saved_end_text = saved.get('EffectiveEndDate')
        # Blank input preserves the saved value. Repeating a saved value is a
        # no-op, including a historical end date which is read-only in the UI.
        changed_end = end is not None and end_text != saved_end_text
        if not changed_end:
            continue
        saved_end = None if saved_end_text in (None, '') else date.fromisoformat(saved_end_text)
        if saved_end is not None and saved_end <= today:
            raise AssignmentError(f'Assignment {number}: the saved End Date is today or earlier and is read-only in Classic UI.')
        if row['RuleSetType'] == 'AUDIT_RULE' and end < today:
            raise AssignmentError(f'Assignment {number}: audit-selection End Date must be today or later.')
    return proposed
