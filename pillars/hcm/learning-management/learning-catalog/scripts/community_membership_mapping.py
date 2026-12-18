"""Derive operation-specific preparation mappings from captured loader discovery.

Mapping availability is not authorization, freshness, approval or execution proof.
"""
from community_parent_proposal import require
from community_membership_preparation import OPERATIONS


def derive(discovery, operation):
    require(isinstance(discovery, dict) and discovery.get('status') == 'discovery_complete', 'Complete discovery required.')
    require(operation in OPERATIONS, 'Unsupported membership preparation operation.')
    component, method = OPERATIONS[operation]
    c = discovery.get('components', {}).get(component)
    require(isinstance(c, dict) and c.get('registered') is True and c.get('parent') == 'learningCommunities'
            and c.get('supported_actions') in ('MERGE','MERGE_DELETE') and not c.get('issues'), 'Incomplete direct child registration.')
    local = 'membershipCriteriaId' if component == 'membershipCriteria' else 'userAccessNumber'
    require(c.get('key_candidates') == {'PARENT':['learningItemNumber'],'LOCAL':[local]}, 'Unverified parent/local key mapping.')
    require(method in c.get('collection_methods' if method == 'POST' else 'item_methods', []), 'Missing described method.')
    columns = {'parent':'learningItemNumber','action':'RestAction'}
    if operation == 'add_member':
        columns.update(person='membershipCriteriaTypeId',method='membershipCriteriaType',type='membershipType')
    elif operation == 'add_manager':columns.update(person='userAccessPersonId',type='userAccessType')
    elif operation == 'change_member_type':columns.update(local=local,type='userAccessType')
    elif operation in ('remove_member', 'remove_manager'):
        columns.update(local=local,status='userAccessStatus',status_change_type='userAccessStatusChangeType')
    else:columns.update(local=local,type='userAccessType')
    attributes=c.get('attributes',[]); described=c.get('describe_attributes',[])
    require(isinstance(attributes,list) and all(isinstance(a,dict) and isinstance(a.get('AttributeName'),str) for a in attributes), 'Malformed registered attributes.')
    require(isinstance(described,list) and all(isinstance(a,dict) and isinstance(a.get('name'),str) for a in described), 'Malformed described attributes.')
    attrs={a['AttributeName']:a for a in attributes}; desc={a['name']:a for a in described}
    require(len(attrs)==len(attributes) and len(desc)==len(described), 'Ambiguous attributes.')
    template=c.get('template_columns',[])
    require(isinstance(template,list) and all(isinstance(x,str) for x in template) and len(set(template))==len(template), 'Ambiguous template.')
    require(all(v in template and v in attrs for v in columns.values()), 'Missing mapped column.')
    for semantic, field in columns.items():
        if semantic in ('parent','action','local'):continue
        a=desc.get(field,{})
        require(a.get('updatable') is True and a.get('allowChanges') in (None,'always','inCreate' if method=='POST' else 'inUpdate'), 'Field not writable for operation.')
    constants = {}
    if operation in ('remove_member', 'remove_manager', 'change_member_type'):
        require('effectiveOf' in template and 'effectiveOf' in attrs,
                'Membership PATCH requires registered userAccess effectiveOf; enable Is Effective Date, publish and reconcile the registration.')
        constants['effectiveOf'] = 'RangeMode=UPDATE'
    required=[field for field,a in attrs.items() if method=='POST' and a.get('MandatoryStatusCode')=='ORA_W']
    require(set(required)<=set(columns.values()), 'Unmapped create-required field.')
    # ORA_Y is not a blanket DAT requirement: core validates selected schema,
    # while the service validates operation-specific required values at load.
    lengths={}
    for field in [*columns.values(), *constants]:
        raw=attrs[field].get('DataLength')
        if raw is not None:
            require(not isinstance(raw,bool) and str(raw).isascii() and str(raw).isdecimal() and int(raw)>0, 'Invalid explicit DataLength.')
            lengths[field]=int(raw)
    from community_parent_proposal import fingerprint
    contract = discovery.get('metadata_contracts', {}).get(operation)
    metadata_hash = fingerprint(contract) if contract else discovery['metadata_fingerprint']
    return {'component':component,'parent':'learningCommunities','method':method,'columns':columns,
            'constants':constants,'registered_fields':template,'required_fields':required,'lengths':lengths,
            'metadata_fingerprint':metadata_hash,'approval_ready':False}
