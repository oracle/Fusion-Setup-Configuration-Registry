"""Customer-facing assignment section coordinates; no tenant data or I/O."""

UI_SHEET = 'Rule Assignments'
UI_SECTIONS = (
    ('AUDIT_RULE', 'Expense Report Audit Selection Rule'),
    ('EXPENSE_TYPE', 'Expense Template and Type Selection Rule'),
    ('AUDIT_LIST', 'Audit List Rule'),
    ('RECEIPT', 'Receipt and Notification Rule'),
)
UI_HEADERS = ('Action *', 'Name *', 'Start Date *', 'End Date')


def section_layout(rows=None):
    """Reserve five rows per group, growing only for explicitly supplied rows."""
    rows = {} if rows is None else rows
    if not isinstance(rows, dict) or set(rows) - {family for family, _ in UI_SECTIONS}:
        raise ValueError('Assignment layout rows must be keyed by a supported family.')
    result, heading = [], 4
    for family, title in UI_SECTIONS:
        values = rows.get(family, [])
        if not isinstance(values, list):
            raise ValueError('Each assignment layout family requires a list of rows.')
        capacity = max(5, len(values))
        entry = {'family': family, 'title': title, 'heading_row': heading,
                 'header_row': heading + 1, 'first_row': heading + 2,
                 'last_row': heading + 1 + capacity}
        result.append(entry)
        heading = entry['last_row'] + 2
    return result
