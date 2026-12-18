"""Verify a selected HCM location through its own reference-set-scoped LOV."""
from datetime import date
import re

API = '/hcmRestApi/resources/11.13.18.05/locationsLov'
MAIN_ADDRESS_API = '/hcmRestApi/resources/11.13.18.05/locations'
ADDRESS_FIELDS = ('AddressLine1', 'AddressLine2', 'AddressLine3', 'AddressLine4',
                  'TownOrCity', 'Region1', 'Region2', 'Region3', 'PostalCode', 'Country')


def verify_legacy_main_address(rows, parent, expected, effective_date):
    """Verify the documented locations resource's explicit MAIN address.

    https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-locations-get.html
    The caller must still verify the independent reference-set-scoped Learning LOV.
    """
    when = date.fromisoformat(str(effective_date))
    if not isinstance(rows, list) or len(rows) != 1:
        raise ValueError('MAIN address fallback must return exactly one location')
    row = rows[0]
    for key in ('LocationId', 'SetId'):
        if _identifier(row.get(key), allow_zero=key == 'SetId') != _identifier(
                parent.get(key), allow_zero=key == 'SetId'):
            raise ValueError('MAIN address fallback location or reference set differs')
    if any(row.get(key) != parent.get(key) for key in ('LocationCode', 'LocationName')):
        raise ValueError('MAIN address fallback location identity differs')
    _identifier(row.get('MainAddressId'))
    start = date.fromisoformat(str(row.get('EffectiveStartDate')))
    end = date.fromisoformat(str(row.get('EffectiveEndDate')))
    if (row.get('ActiveStatus') != 'A' or not start <= when <= end
            or str(start) != parent.get('EffectiveStartDate', '')[:10]
            or str(end) != parent.get('EffectiveEndDate', '')[:10]):
        raise ValueError('MAIN address fallback is inactive or has different effective context')
    if any(str(row.get(key, '')) != str(expected[key]) for key in ADDRESS_FIELDS if key in expected):
        raise ValueError('MAIN address fallback differs from the approved input')
    return {'source': MAIN_ADDRESS_API, 'mainAddressId': str(row['MainAddressId'])}


def _identifier(value, *, allow_zero=False):
    pattern = r'(?:0|[1-9][0-9]*)' if allow_zero else r'[1-9][0-9]*'
    if isinstance(value, bool) or not re.fullmatch(pattern, str(value)):
        raise ValueError('Read the selected location identity and SetId from HCM; never default them')
    return str(value)


def query(parent, effective_date):
    """SetId 0 is a real selected set, not an omitted/false value."""
    identifier = _identifier(parent.get('LocationId'))
    set_id = _identifier(parent.get('SetId'), allow_zero=True)
    when = date.fromisoformat(str(effective_date)).isoformat()
    return {'finder': 'findBySet;SetId=' + set_id,
            'q': 'LocationId=' + identifier, 'effectiveDate': when}


def selected(rows, parent, effective_date):
    """A broader finder result, another set, or a partial record cannot verify selection."""
    expected = query(parent, effective_date)
    if not isinstance(rows, list) or len(rows) != 1:
        raise ValueError('Selected location is not uniquely visible in its reference-set-scoped LOV')
    row = rows[0]
    if (str(row.get('LocationId')) != str(parent['LocationId'])
            or str(row.get('SetId')) != str(parent['SetId'])
            or not parent.get('LocationCode') or row.get('LocationCode') != parent['LocationCode']):
        raise ValueError('Location LOV identity, code or reference set differs from the selected HCM location')
    when = expected['effectiveDate']
    for record in (parent, row):
        if (record.get('ActiveStatus') != 'A' or not record.get('EffectiveStartDate')
                or not record.get('EffectiveEndDate')
                or not (record['EffectiveStartDate'][:10] <= when <= record['EffectiveEndDate'][:10])):
            raise ValueError('Selected location must be active and effective in HCM and the scoped LOV')
    if not isinstance(row.get('SingleLineAddress'), str) or not row['SingleLineAddress'].strip():
        raise ValueError('Selected location LOV omitted its usable address')
    return row
