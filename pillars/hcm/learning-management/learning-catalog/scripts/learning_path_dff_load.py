"""Learning Path global DFF loader qualification; no transport or write approval."""
from copy import deepcopy
from urllib.parse import urlsplit

from catalog_access import validate_envelope, fingerprint
from catalog_component_contract import component_path, assess as component_assess
import learning_path_dff as intake

SOURCE = 'learning_path_dff_load.collect'
PROVIDER = 'core.fusion-api.apps-common.descriptive-flexfields'
ROOT = 'learningPaths'


def segment_columns(child, values, contexts, columns, attributes):
    matching=[context for context,name in contexts.items() if name==child]
    if len(matching)!=1:
        raise ValueError('One exact deployed DFF context is required for template mapping.')
    context=matching[0];mapped={};registered={}
    for name in values:
        candidates=[c for c in columns if c in (name,name+'('+context+'=Global Data Elements)')]
        if len(candidates)!=1:
            raise ValueError('DFF segment template mapping is missing or ambiguous: '+name)
        column=candidates[0]
        matches=[a for a in attributes if a.get('AttributeName') in {name,column}]
        if len(matches)!=1:
            raise ValueError('DFF segment needs one registered attribute mapping: '+name)
        mapped[name]=column;registered[column]=matches[0]
    return mapped,registered


def prepare(request, schema, registration, describe, contexts, current=None):
    operation = request.get('operation')
    if request.get('task') != 'manage-learning-paths' or operation not in ('create', 'update') or request.get('execution_route', 'data_loader') != 'data_loader':
        raise ValueError('Select Learning Path create/update through Data Loader.')
    checked = intake.inspect(describe, contexts, request.get('dff_values', {}), operation=operation)
    if checked['missing_required']:
        raise ValueError('Supply required DFF segments: ' + ', '.join(checked['missing_required']))
    if (schema.discriminator != ROOT or schema.schema_source != 'UCM_TEMPLATE'
            or registration.get('ObjectType') != 'ADF_REST'
            or registration.get('BusObjTopDiscriminator') != ROOT
            or str(registration.get('BusinessObjectId')) != str(schema.business_object_id)):
        raise ValueError('Current exact REST registration and UCM template required.')
    parent = request.get('inputs', {}).get('learning_path', {})
    rows = {}
    for child, values in checked['validated_values'].items():
        if child not in schema.components:
            raise ValueError('DFF template columns do not establish registration: '+child+' is absent from current registered components; the REST loader requires a registered flex child.')
        component = schema.components.get(child, {})
        if component_path(schema, child) != ROOT + '/' + child or component.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
            raise ValueError('DFF component ancestry or MERGE support is not verified.')
        columns = list(schema.sections_by_discriminator[child].attribute_names)
        attrs = schema.attributes[child]
        mapped,registered_segments=segment_columns(child,values,contexts,columns,attrs)
        required = ['RestAction']
        method = 'POST' if operation == 'create' else 'PATCH'
        decision = component_assess('manage-learning-paths', ROOT+'/'+child, operation, {}, describe, schema)
        if decision['errors']:
            raise ValueError('DFF Describe/template operation or fields are not writable.')
        # Intake checks deployed segment writability/types; this operation check
        # checks ancestry/methods. Exact template/registered aliases are checked
        # separately, retaining the target's context-qualified wire headers.
        row = {mapped[name]:value for name,value in values.items()}
        if operation == 'create':
            key = 'PathImportKey'
            references = [a for a in attrs if a.get('AttributeName') == key]
            if (len(references) != 1 or references[0].get('AttributeMapKeyReferenceType') != 'PARENT'
                    or references[0].get('AttributeType') != 'ORA_PARENT_SURROGATE_KEY'):
                raise ValueError('Generated-parent DFF import-key correlation is not registered.')
            value = parent.get(key)
        else:
            snapshot = (current or {}).get(child, {})
            if snapshot.get('parent_number') != parent.get('learningItemNumber') or snapshot.get('parent_id') != parent.get('learningItemId'):
                raise ValueError('DFF baseline must belong to the exact selected parent.')
            keys = [a for a in attrs if a.get('AttributeType') in ('ORA_SURROGATE_KEY', 'ORA_USER_KEY')]
            if len(keys) != 1:
                raise ValueError('Require one registered DFF item key; do not guess singleton addressing.')
            key = keys[0]['AttributeName']; value = snapshot.get('item', {}).get(key)
            patch_url = component.get('PatchUrl')
            if not isinstance(patch_url, str) or '/'+child+'/' not in patch_url or '{'+key+'}' not in patch_url:
                raise ValueError('Registered DFF PATCH URL does not establish exact item addressing.')
            expected = patch_url.replace('{'+key+'}', str(value))
            expected_url, selected_host = urlsplit(expected), urlsplit(request['host'])
            if expected_url.netloc and (expected_url.scheme, expected_url.hostname, expected_url.port or 443) != (selected_host.scheme, selected_host.hostname, selected_host.port or 443):
                raise ValueError('Registered DFF URL leaves selected target.')
            actual = snapshot.get('self_link', '')
            url, host = urlsplit(actual), urlsplit(request['host'])
            if ((url.scheme,url.netloc) != (host.scheme,host.netloc) or url.query or url.fragment
                    or '..' in url.path or url.path != urlsplit(expected).path):
                raise ValueError('Current DFF self link differs from the registered item URL.')
        if value is None or not str(value).strip() or any(c in str(value) for c in '|\r\n\x00'):
            raise ValueError('DFF parent/import/item key is missing or unsafe.')
        row.update({key: str(value), 'RestAction': method}); required.append(key)
        if any(columns.count(k) != 1 or sum(a.get('AttributeName') == k for a in attrs) != 1 for k in required):
            raise ValueError('DFF template and registered fields/controls differ.')
        for name, val in row.items():
            registered = registered_segments[name] if name in registered_segments else next(a for a in attrs if a.get('AttributeName') == name)
            if registered.get('DataLength') is not None and len(str(val)) > int(registered['DataLength']):
                raise ValueError('DFF value exceeds registered loader length.')
            if any(c in str(val) for c in '|\r\n\x00'):
                raise ValueError('DFF loader literals must not contain delimiters or line breaks.')
        rows[child] = [row]
    return rows


def collect(request, envelope, schema, registration, describe, contexts, current=None):
    fact = {**{k:deepcopy(envelope[k]) for k in ('binding','checked_at','expires_at')},
            'provider':PROVIDER,'source':SOURCE,'status':'unverified'}
    try:
        if not validate_envelope(request, envelope):
            raise ValueError('Fresh request-bound DFF evidence required.')
        rows = prepare(request, schema, registration, describe, contexts, current)
        fact.update(status='satisfied', rows=rows, describe=deepcopy(describe), context_children=deepcopy(contexts),
                    schema_contract=fingerprint({'rows':rows,'bo':schema.business_object_id}),
                    intent=deepcopy(request.get('dff_values', {})), baseline=deepcopy(current or {}))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        fact['reason'] = str(exc)
    return fact


def assess(request, fact, now=None):
    if (not validate_envelope(request, fact, now) or fact.get('provider') != PROVIDER
            or fact.get('source') != SOURCE or fact.get('status') != 'satisfied'
            or fact.get('intent') != request.get('dff_values', {})):
        return {'status':'unverified','reason':(fact or {}).get('reason','Fresh qualified DFF mapping required.')}
    return {'status':'satisfied','reason':'DFF mapping qualified; capture and Core approval remain separate.',
            'rows':deepcopy(fact['rows'])}


def validate_records(request, fact, records, now=None):
    try:
        decision = assess(request, fact, now)
        if decision['status'] != 'satisfied' or request.get('capture_fingerprint') != fingerprint(records):
            raise ValueError('Fresh qualification for the same live capture required.')
        from learning_path_duplicate_check import captured_roots
        captured_roots(records)  # Strict shape and duplicate-header checks.
        found = {}
        known = set(fact['context_children'].values())
        for source in records:
            for section in source['sections']:
                name = section['discriminator']
                if name in known:
                    if name in found: raise ValueError('Duplicate DFF captured section.')
                    found[name] = [dict(zip(section['headers'],r)) for r in section['rows']]
                    if name not in decision['rows'] or set(section['headers']) != set(decision['rows'][name][0]):
                        raise ValueError('Unexpected DFF fields or child.')
        if found != decision['rows']:
            raise ValueError('Captured DFF values/keys differ from qualified intent.')
        return []
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return [str(exc)]


def verify(request, fact, observed, now=None, *, created_parent=None):
    """Compare complete owner readback with approved values and preserved segments."""
    decision = assess(request, fact, now)
    if decision['status'] != 'satisfied': return {'status':'mismatch'}
    try:
        for child, intended in request.get('dff_values', {}).items():
            snapshot = observed[child]
            if snapshot.get('complete') is not True or len(snapshot.get('items', [])) != 1:
                raise ValueError('One complete DFF item required.')
            parent = created_parent if request['operation'] == 'create' else request['inputs']['learning_path']
            if not parent or not parent.get('learningItemNumber') or not parent.get('learningItemId'):
                raise ValueError('Authoritative parent identity required.')
            if snapshot['parent_number'] != parent.get('learningItemNumber') or snapshot['parent_id'] != parent.get('learningItemId'):
                raise ValueError('DFF readback parent mismatch.')
            item = snapshot['items'][0]
            for name, value in intended.items():
                if str(item.get(name)) != str(value): raise ValueError('DFF readback mismatch.')
            segment_names = {a['name'] for a in fact['describe']['Resources'][ROOT]['children'][child]['attributes']
                             if a.get('properties', {}).get('FND_ACFF_IsGlobal') in ('true', True)
                             and a.get('properties', {}).get('FND_ACFF_SegmentName')}
            for name,value in fact.get('baseline', {}).get(child, {}).get('item', {}).items():
                if name in segment_names and name not in intended and item.get(name) != value: raise ValueError('Unrequested segment changed.')
        return {'status':'verified'}
    except (ValueError,KeyError,TypeError):return {'status':'mismatch'}


def read_current(request, reads, contexts):
    """Declared Core GET route: exact parent finder, returned self and DFF links."""
    from self_paced_state import pages, page_items
    import re
    parent = request['inputs']['learning_path']
    number = parent.get('learningItemNumber')
    if not isinstance(number,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', number):
        raise ValueError('DFF read requires a resolved exact Learning Path number.')
    path = '/hcmRestApi/resources/11.13.18.05/learningPaths'
    rows = page_items(pages(reads,path,{'finder':'findByLearningItemNumber;learningItemNumber='+number}))
    if len(rows)!=1 or rows[0].get('learningItemNumber')!=number or str(rows[0].get('learningItemId'))!=str(parent.get('learningItemId')):
        raise ValueError('DFF parent identity is unverified.')
    def link(item,rel,name=None):
        candidates=list(dict.fromkeys(x.get('href') for x in item.get('links',[])+item.get('@context',{}).get('links',[])
                    if x.get('rel')==rel and (name is None or x.get('name')==name)))
        if len(candidates)!=1 or not isinstance(candidates[0],str):raise ValueError('DFF returned link missing/ambiguous.')
        u,h=urlsplit(candidates[0]),urlsplit(reads.host)
        if ((u.scheme,u.hostname,u.port or 443)!=(h.scheme,h.hostname,h.port or 443)
                or u.username or u.password or u.query or u.fragment or '..' in u.path):raise ValueError('DFF link leaves selected target.')
        return candidates[0]
    self_url=link(rows[0],'self')
    if not urlsplit(self_url).path.startswith(path+'/'):raise ValueError('DFF parent link leaves resource.')
    item=reads.get(self_url)
    if item.get('learningItemNumber')!=number or str(item.get('learningItemId'))!=str(parent['learningItemId']):raise ValueError('DFF parent changed.')
    result={}
    for child in request.get('dff_values',{}):
        if child not in contexts.values():raise ValueError('Unknown deployed DFF child.')
        href=link(item,'child',child)
        if urlsplit(href).path!=urlsplit(self_url).path+'/child/'+child:raise ValueError('DFF child leaves exact parent.')
        items=page_items(pages(reads,href))
        if len(items)!=1:raise ValueError('DFF update requires one existing child item.')
        child_self=link(items[0],'self')
        if not urlsplit(child_self).path.startswith(urlsplit(href).path+'/'):raise ValueError('DFF item leaves exact child.')
        result[child]={'parent_number':number,'parent_id':parent['learningItemId'],
                       'item':items[0],'self_link':child_self,'items':items,'complete':True}
    return result


def readback(request, fact, reads, *, created_parent=None, now=None):
    decision = assess(request, fact, now)
    if decision['status'] != 'satisfied':
        raise ValueError(decision['reason'])
    selected = deepcopy(request)
    if request['operation'] == 'create':
        if not created_parent: raise ValueError('Resolve created parent through load reconciliation first.')
        selected['inputs']['learning_path'] = deepcopy(created_parent)
    observed = read_current(selected, reads, fact['context_children'])
    return verify(request, fact, observed, now, created_parent=created_parent)
