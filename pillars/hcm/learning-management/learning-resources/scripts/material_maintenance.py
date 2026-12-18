"""Item-specific classroom materials maintenance over the existing REST client."""
import hashlib
import json
import os
from pathlib import Path
import time

import related_materials as rm


def require(condition, message):
    if not condition:
        raise rm.MaterialError(message)


def item_state(row):
    return {k: row.get(k) for k in ('AttachedDocumentId', 'DatatypeCode', 'Title', 'Description',
                                   'FileName', 'Url', 'LastUpdateDate')}


def item_rows(client, collection):
    result = {}
    for row in rm.collection(client, collection):
        path = rm.link_path(client, row, 'self', collection + '/')
        require('/' not in path[len(collection) + 1:] and path not in result, 'Ambiguous material identity')
        result[path] = row
    return result


def snapshot(client, row, path):
    state = item_state(row)
    if row.get('DatatypeCode') == 'FILE':
        enclosure = rm.link_path(client, row, 'enclosure', path + '/enclosure/', 'FileContents')
        require(enclosure == path + '/enclosure/FileContents', 'Unexpected file enclosure')
        state['contentSha256'] = hashlib.sha256(client.request('GET', enclosure, binary=True)).hexdigest()
    return state


def preview(client, request):
    require(set(request) == {'resource', 'parentKey', 'operations'} and request['resource'] == 'classroom',
            'Item maintenance is declared only for classrooms')
    require(isinstance(request['operations'], list) and request['operations'], 'No material operations supplied')
    # Reuse parent validation from the established client without creating anything.
    key = request['parentKey']
    import re
    require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_-]+', key), 'Use exact server-returned parent key')
    parent = rm.API + 'learningClassrooms/' + key
    record = client.request('GET', parent)
    require(rm.link_path(client, record, 'self', rm.API + 'learningClassrooms/') == parent, 'Parent identity mismatch')
    schema = client.request('GET', rm.API + 'learningClassrooms/describe')['Resources']['learningClassrooms']
    operations, selected, additions = [], set(), []
    for supplied in request['operations']:
        require(isinstance(supplied, dict), 'Each operation must be an object')
        action = supplied.get('action')
        visibility = supplied.get('visibility')
        require(visibility in rm.CHILDREN, 'Select explicit material visibility')
        child = schema.get('children', {}).get(rm.CHILDREN[visibility], {})
        path = parent + '/child/' + rm.CHILDREN[visibility]
        if action == 'add':
            require(set(supplied) == {'action', 'visibility', 'material'}, 'Unexpected addition fields')
            require(not set(supplied['material']) & {'visibility'}, 'Visibility belongs to the operation')
            m = rm.material('classroom', {**supplied['material'], 'visibility': visibility})
            additions.append(m)
            operations.append({'action': action, 'collection': path, 'material': m, 'payload': rm.payload(m)})
            continue
        require(action in {'edit', 'replace', 'remove'}, 'Use add, edit, replace or remove; visibility moves are unsupported')
        require(not set(supplied) - {'action', 'visibility', 'itemPath', 'changes', 'file'}, 'Unknown material operation fields')
        methods = {a.get('method') for a in child.get('item', {}).get('actions', [])}
        require({'GET', 'DELETE' if action == 'remove' else 'PATCH'} <= methods,
                'Live child item contract does not advertise this operation')
        item = supplied.get('itemPath')
        require(isinstance(item, str) and item not in selected, 'Select each existing material once using its exact item link')
        rows = item_rows(client, path)
        require(item in rows, 'Selected material does not belong to this classroom and visibility')
        selected.add(item)
        row = rows[item]
        changes = supplied.get('changes', {})
        require(isinstance(changes, dict) and not set(changes) - {'Title', 'Description', 'Url'},
                'Only Title, Description and URL may be edited; visibility is immutable here')
        require(action != 'remove' or not changes and 'file' not in supplied, 'Removal cannot contain other changes')
        require(action == 'replace' or 'file' not in supplied, 'File is valid only for replace')
        require(action != 'edit' or changes, 'Edit needs changed values')
        attrs = {a['name']: a for a in child.get('attributes', [])}
        payload = dict(changes)
        m = None
        if action == 'replace':
            require(row.get('DatatypeCode') == 'FILE' and 'Url' not in changes, 'Replace requires an existing file material')
            m = rm.material('classroom', {'kind': 'file', 'value': supplied.get('file'), 'visibility': visibility})
            require({'GET', 'PUT'} <= {a.get('method') for a in attrs.get('FileContents', {}).get('actions', [])},
                    'Replacement and binary verification are not advertised')
            payload['FileName'] = Path(m['value']).name
        for field, value in payload.items():
            attr = attrs.get(field, {})
            require(attr.get('updatable') is True and attr.get('allowChanges') == 'always', 'Material field is not updateable: ' + field)
            require(isinstance(value, str) or value is None and attr.get('mandatory') is False,
                    'Material clear/type is invalid: ' + field)
            if value is not None and attr.get('maxLength'):
                require(len(value) <= int(attr['maxLength']), 'Material field exceeds live length')
            if field == 'Url':
                require(row.get('DatatypeCode') == 'WEB_PAGE', 'URL edit requires an existing URL material')
                rm.material('classroom', {'kind': 'url', 'value': value, 'visibility': visibility})
        operations.append({'action': action, 'collection': path, 'item': item,
                           'before': snapshot(client, row, item), 'payload': payload, 'material': m})
    if additions:
        rm.verify_schema(client, 'classroom', additions)
        rm.check_duplicates(client, parent, additions)
        keys = [(m['visibility'], m['kind'], m['value'] if m['kind'] == 'url' else Path(m['value']).name) for m in additions]
        require(len(keys) == len(set(keys)), 'Duplicate additions in proposal')
    plan = {'version': 2, 'resource': 'classroom', 'parent': parent, 'origin': client.origin,
            'environment': client.environment, 'operations': operations, 'created': time.time(),
            'concurrency': 'Read comparison only; no atomic revision precondition is verified'}
    return {'plan': plan, 'sha256': rm.digest(plan)}


def check_envelope(client, envelope, approved):
    p = envelope['plan']
    require(envelope['sha256'] == approved == rm.digest(p), 'Exact material approval mismatch')
    require(p['origin'] == client.origin and p['environment'] == client.environment, 'Material target changed')
    require(p['version'] == 2 and p['resource'] == 'classroom', 'Unsupported maintenance envelope')
    return p


def verify_operation(client, operation, item):
    rows = item_rows(client, operation['collection'])
    if operation['action'] == 'remove':
        require(item not in rows, 'Removed material remains visible')
        return
    require(item in rows, 'Material readback is missing')
    row = rows[item]
    require(not row.get('ErrorStatusCode') and not row.get('ErrorStatusMessage'), 'Material processing is not complete')
    require(all(row.get(k) == v for k, v in operation['payload'].items()), 'Material values differ from approval')
    m = operation.get('material')
    if m and m['kind'] == 'file':
        require(snapshot(client, row, item)['contentSha256'] == m['sha256'], 'File content hash differs from approval')


def execute(client, envelope, approved, journal):
    plan = check_envelope(client, envelope, approved)
    require(0 <= time.time() - plan['created'] <= 3600, 'Material proposal expired; refresh and approve separately')
    # Check every existing item before the first write. No schema refresh/rebuild.
    data = {}
    for index, op in enumerate(plan['operations']):
        if op.get('item'):
            rows = item_rows(client, op['collection'])
            require(op['item'] in rows and snapshot(client, rows[op['item']], op['item']) == op['before'],
                    'Material changed since selection; a new proposal is required')
        m = op.get('material')
        if m and m['kind'] == 'file':
            data[index] = Path(m['value']).read_bytes()
            require(len(data[index]) == m['size'] and hashlib.sha256(data[index]).hexdigest() == m['sha256'],
                    'File changed since approval')
    additions = [op['material'] for op in plan['operations'] if op['action'] == 'add']
    rm.check_duplicates(client, plan['parent'], additions)
    with Path(journal).open('x', encoding='utf-8') as log:
        def record(value):
            log.write(json.dumps(value) + '\n')
            log.flush()
            os.fsync(log.fileno())
        record({'approval': approved, 'state': 'started'})
        for index, op in enumerate(plan['operations']):
            item = op.get('item')
            record({'row': index, 'state': 'write_started', 'item': item})
            try:
                if op['action'] == 'remove':
                    client.request('DELETE', item)
                elif op['action'] == 'add':
                    created = client.request('POST', op['collection'], op['payload'])
                    item = rm.link_path(client, created, 'self', op['collection'] + '/')
                    require('/' not in item[len(op['collection']) + 1:], 'Unexpected material item link')
                    record({'row': index, 'state': 'metadata_created', 'item': item})
                    require(not created.get('ErrorStatusCode') and not created.get('ErrorStatusMessage'), 'Material processing error')
                else:
                    client.request('PATCH', item, op['payload'])
                if index in data:
                    row = client.request('GET', item)
                    enclosure = rm.link_path(client, row, 'enclosure', item + '/enclosure/', 'FileContents')
                    require(enclosure == item + '/enclosure/FileContents', 'Unexpected enclosure')
                    client.request('PUT', enclosure, data[index], binary=True)
                verify_operation(client, op, item)
                record({'row': index, 'state': 'verified', 'item': item})
            except BaseException:
                record({'row': index, 'state': 'unverified_do_not_replay', 'item': item})
                raise
        record({'state': 'complete'})
    return {'status': 'verified', 'operations': len(plan['operations'])}


def reconcile(client, envelope, journal):
    plan = check_envelope(client, envelope, envelope['sha256'])
    path = Path(journal)
    if not path.exists():
        return {'status': 'unverified', 'reason': 'No attempt journal; no writes replayed'}
    records = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    require(records and records[0].get('approval') == envelope['sha256'], 'Journal approval mismatch')
    results = []
    for index, op in enumerate(plan['operations']):
        rows = [r for r in records if r.get('row') == index]
        if not rows:
            results.append({'row': index, 'status': 'not_attempted'})
            continue
        item = rows[-1].get('item')
        if not item:
            results.append({'row': index, 'status': 'uncertain', 'reason': 'No returned item identity; reconcile manually'})
            continue
        try:
            verify_operation(client, op, item)
            results.append({'row': index, 'status': 'verified', 'item': item})
        except (ValueError, OSError):
            results.append({'row': index, 'status': 'unverified', 'item': item})
    return {'status': 'verified' if all(r['status'] == 'verified' for r in results) else 'unverified',
            'operations': results, 'automaticRetry': False}
