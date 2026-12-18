"""Known child-only add failures; no executor or registration override.

Keep this independent of capture/session modules. Owner qualification of a
repaired mapping must replace this restriction with evidence and regressions.
"""
FAILED_BO = '25046949126588874'


def require_contract(contract):
    if (not isinstance(contract, dict) or set(contract) != {'business_object_id', 'object_type'}
            or not isinstance(contract['business_object_id'], str) or not contract['business_object_id'].strip()
            or contract['object_type'] != 'ADF_REST'):
        raise ValueError('EVT-ACTIVITY-ADD-MAPPING: Current exact ADF REST BO identity is required for child-only additions; legacy evidence cannot authorize submission.')
    if contract['business_object_id'] == FAILED_BO:
        raise ValueError('EVT-ACTIVITY-ADD-MAPPING: Child-only addition is blocked for BO '+FAILED_BO+
                         '; previously observed target request 212942 failed backend processing with HTTP 400 (vAttr null). '
                         'No new activity persisted. Events backend/Data Loader owners must qualify a repaired contract before another attempt; no automatic replay or REST fallback.')


def collect(schema):
    contract = {'business_object_id': str(getattr(schema, 'business_object_id', '') or ''),
                'object_type': getattr(schema, 'object_type', '')}
    require_contract(contract)
    return contract
