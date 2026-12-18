"""Metadata-gated group identity GETs; read-only, no CAP mutation or eligibility claim."""
import re
from urllib.parse import quote
import cap_read as R
import cap_workflow as W
import cap_direct_person as P

PATH = '/hcmRestApi/resources/11.13.18.05/learningOrganizations'
FIELDS = ('learningOrganizationId', 'learningOrganizationNumber', 'title', 'status')
SELECTORS = {'name':'title', 'number':'learningOrganizationNumber', 'id':'learningOrganizationId'}


def resolve(read, selector, *, project_root, get=None):
    """Resolve exact accessible identity after live metadata checks.

    Exact title q is selected only when target Describe advertises queryability.
    This avoids treating a search label/first result as a unique identity.
    No approval or CAP parent creation is implied by a successful lookup.
    """
    W.validate_read_request(read)
    W.configured_context(read)
    P.binding(project_root, read)
    P.require(isinstance(selector,dict) and set(selector) == {'kind','value'}
              and selector.get('kind') in SELECTORS, 'Exact name, number or ID selector required')
    value = selector['value']; field = SELECTORS[selector['kind']]
    P.require(isinstance(value,str) and value == value.strip() and 0 < len(value) <= 250,
              'Nonempty exact text group selector required')
    if selector['kind'] == 'id':
        P.require(re.fullmatch(r'[1-9][0-9]{0,17}',value), 'Canonical positive group ID required')
    query = R.exact_query(field,value)
    fetch = P.bounded_get(read,get)
    desc = R.resource_description(fetch(PATH+'/describe',{}),'learningOrganizations')
    R.validate_metadata(desc,field,list(FIELDS))
    P.require(any(a.get('method')=='GET' for a in desc.get('collection',{}).get('actions',[])),
              'Group collection GET not advertised')
    result = R.collect_exact(lambda q: fetch(PATH,q),
        {'q':query,'fields':','.join(FIELDS),'onlyData':'false'},selector_field=field,
        value=value,identity_fields=('learningOrganizationId',),max_pages=20)
    if result['status'] != 'matched':
        return {**result,'eligibility_verified':False}
    row = result['matches'][0]
    P.require(all(isinstance(row.get(k),str) and row[k] for k in FIELDS), 'Incomplete group identity')
    P.require(re.fullmatch(r'[1-9][0-9]{0,17}',row['learningOrganizationId']), 'Malformed group ID')
    key = row.get('@context',{}).get('key')
    P.require(isinstance(key,str) and key and not any(ord(c)<32 for c in key), 'Opaque group key required')
    # Independent item read binds exact name discovery to a current canonical row.
    current = fetch(PATH+'/'+quote(key,safe=''), {'fields':','.join(FIELDS),'onlyData':'false'})
    P.require(all(current.get(k)==row[k] for k in FIELDS)
              and current.get('@context',{}).get('key')==key, 'Group identity changed during lookup')
    return {'status':'identity_resolved','group':{k:row[k] for k in FIELDS},
            'canonical_key':key,'write_eligible':False,'eligibility_verified':False,
            'limitation':'Accessible identity is not group eligibility, CAP write authorization or verified membership'}
