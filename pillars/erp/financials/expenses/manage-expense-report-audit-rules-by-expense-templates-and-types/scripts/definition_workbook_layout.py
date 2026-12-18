"""Independent-entry worksheet and exact legacy layout compatibility constants."""

SHEET = 'Audit Rules'
GROUPS = {'A1': 'Audit Rule', 'E1': 'Expense Templates and Types'}
HEADERS = ['Operation', 'Name', 'Business Unit', 'Description', 'Operation',
           'Expense Template', 'Expense Type', 'Currency', 'Amount',
           'Cumulative Amount', 'Period']
DISPLAY_HEADERS = ['Operation *', 'Name *', 'Business Unit *', 'Description',
                   'Operation *', 'Expense Template *', 'Expense Type',
                   'Currency *\n(Create)', 'Amount *\n(Create)',
                   'Cumulative Amount', 'Period *\n(if cumulative)']
PREVIOUS_DISPLAY_HEADERS = list(DISPLAY_HEADERS)
DISPLAY_HEADERS[0] = 'Rule Operation *'
DISPLAY_HEADERS[4] = 'Criterion Operation *'
HEADER_ROW = 2
FIRST_ROW = 3
LAST_ROW = 502
STARTER_ROWS = 30
COLUMN_WIDTHS = (13, 29, 23, 29, 13, 24, 19, 10, 12, 16, 11)
ZOOM = 85

# Current layout: each entry repeats the rule action and keys for its criterion.
GROUPED_HEADERS = ['Operation *', 'Name *', 'Business Unit *', 'Description',
                   'Expense Template *', 'Expense Type', 'Currency *\n(Create)',
                   'Amount *\n(Create)', 'Cumulative Amount', 'Period *\n(if cumulative)']
PREVIOUS_GROUPED_HEADERS = list(GROUPED_HEADERS)
GROUPED_HEADERS[6:10] = ['Currency *', 'Amount *', 'Cumulative Amount', 'Period']
OPERATION_GROUPED_HEADERS = list(GROUPED_HEADERS)
GROUPED_HEADERS[0] = 'Action *'
GROUPED_HEADER_VARIANTS = (GROUPED_HEADERS, OPERATION_GROUPED_HEADERS, PREVIOUS_GROUPED_HEADERS)
# Explicit reference: Expense-Audit-List-Rules-Updated.xlsx, columns A:J.
GROUPED_WIDTHS = (12, 25, 28, 34, 34, 24, 34, 34, 34, 34)
