"""Pure contract shared by instructor intake and event activation.

Payload: instructor-details-page.js, 46bce36d0d922a9b02266763afcadd27c0489e61:260-267.
Response: validateVirtualAccountChain.js, e62fd0ba8f307a22ad3f1bdda95af9a3d0727851:40-57.
Source provenance is not target deployment verification. No network operations.
"""
import re


def validation_payload(instructor_number, account_number, username):
    for value in (instructor_number, account_number):
        if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', value):
            raise ValueError('Provider validation requires exact public resource numbers')
    if (not isinstance(username, str) or not username.strip() or username != username.strip()
            or len(username) > 100 or any(ord(c) < 32 or c == '|' for c in username)):
        raise ValueError('Invalid provider username')
    return {'payload': {'instructorNumber': instructor_number,
                        'providerAccountNumber': account_number,
                        'instructorProviderUserName': username}}


def evaluate_validation_response(response):
    result = response.get('result') if isinstance(response, dict) else None
    if not isinstance(result, dict) or result.get('errors') is not None:
        raise ValueError('Provider rejected validation or returned an inconclusive result')
    for name in ('meetingTemplates', 'trainingTemplates'):
        if result.get(name) is not None and not isinstance(result[name], list):
            raise ValueError('Malformed provider template response')
    # The reviewed UI treats a result object without errors as success. Never
    # expose template contents, which may contain provider URLs or other data.
    return {name + 'Count': len(result.get(name) or [])
            for name in ('meetingTemplates', 'trainingTemplates')}
