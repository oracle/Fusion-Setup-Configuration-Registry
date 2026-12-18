"""Shared pure parsing of exact-account roles and current owner access audits.

Consumers own permission/role policy, verified identity, routing and transport.
An audit/digest is not self-authenticating; the workflow supplies owner evidence.
"""
from datetime import datetime
import math

def _text(value):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= 2048
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _fresh(stamp, now, maximum):
    observed = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    return (isinstance(now, datetime) and now.tzinfo is not None and observed.tzinfo is not None
            and type(maximum) in (int, float) and math.isfinite(maximum) and 0 <= maximum <= 300
            and 0 <= (now-observed).total_seconds() <= maximum)


def audit_grant(audit, context, observed_at, permission, privilege):
    """Consume current security-owner evidence, never a caller allow flag.

    The host obtains/normalizes the audit through its owner. This local contract
    validates attribution and binding; a digest cannot authenticate an input.
    """
    if (not isinstance(audit, dict) or audit.get('owner') != 'hcm-security'
            or not _text(audit.get('report_reference')) or audit.get('context') != context
            or audit.get('complete') is not True
            or not _fresh(audit.get('observed_at'), observed_at, 300)
            or not isinstance(audit.get('rows'), list) or not audit['rows']):
        raise ValueError()
    matching = []
    for row in audit['rows']:
        if (not isinstance(row, dict) or row.get('userName') != context['principal']
                or not _text(row.get('resource')) or not _text(row.get('operation'))
                or row.get('decision') not in {'allow', 'deny'}):
            raise ValueError()
        if row['resource'] == permission and row['operation'] == 'view':
            matching.append(row)
    if (not matching or any(r['decision'] == 'deny' for r in matching)
            or not any(r.get('privilege') == privilege for r in matching)):
        raise ValueError()
    return audit['report_reference'], audit['observed_at']


def assigned_roles(payload, principal):
    """Require the complete exact active account, as in Learning Catalog.

    Do not guess inherited/custom-role hierarchies from display names.
    """
    if (not isinstance(payload, dict) or not isinstance(payload.get('Resources'), list)
            or len(payload['Resources']) != 1 or payload.get('hasMore', False) is not False
            or type(payload.get('totalResults', 1)) is not int or payload.get('totalResults', 1) != 1
            or type(payload.get('startIndex', 1)) is not int or payload.get('startIndex', 1) != 1):
        raise ValueError()
    user = payload['Resources'][0]
    if (not isinstance(user, dict) or not isinstance(user.get('userName'), str)
            or user['userName'].casefold() != principal.casefold()
            or not (user.get('active') is True or user.get('active') == 'true')
            or not isinstance(user.get('roles'), list) or user.get('rolesHasMore', False) is not False):
        raise ValueError()
    roles = set()
    for role in user['roles']:
        if not isinstance(role, dict):
            raise ValueError()
        code = role.get('value') or role.get('name')
        if not _text(code):
            raise ValueError()
        if role.get('value') and role.get('name') and role['value'] != role['name']:
            raise ValueError()
        roles.add(code)
    return sorted(roles)
