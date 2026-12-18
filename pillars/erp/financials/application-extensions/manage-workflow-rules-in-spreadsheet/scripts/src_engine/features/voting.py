"""Stage-scoped voting values and block consistency for native documents."""
from decimal import Decimal, InvalidOperation
from ..validation import VOTES, require, actions_for_sheet


def validate(rule, metadata, sheet, previous, first):
    votes = {key: rule[key] for key in VOTES if key in rule}
    if not votes:
        return previous
    records = actions_for_sheet(metadata, sheet)
    for key, value in votes.items():
        require(isinstance(value, str) and bool(value.strip()), key + ': expected string')
        options = [a for a in records if a['alias'] == key]
        require(len(options) <= 1, 'Ambiguous worksheet voting metadata')
        if 'compilerVersion' in metadata:
            require(bool(options), 'Voting field is not exposed on selected sheet')
        if options and options[0].get('values'):
            require(value in options[0]['values'].split(','), 'Voting value not exposed')
        if options and options[0].get('enable_criteria'):
            require(rule['action'].get('routing') in options[0]['enable_criteria'].split(','),
                    'Voting field is not enabled for selected routing')
    if 'votePercentage' in votes:
        try:
            percentage = Decimal(votes['votePercentage'])
            require(percentage.is_finite() and 0 <= percentage <= 100, 'Invalid vote percentage')
        except InvalidOperation as error:
            raise ValueError('Invalid vote percentage') from error
    require(previous is None or votes == previous, 'Conflicting voting policies in one block')
    require(previous is not None or first, 'Voting must appear on first rule')
    return votes
