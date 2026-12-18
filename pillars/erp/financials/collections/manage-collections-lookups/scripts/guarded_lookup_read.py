#!/usr/bin/env python3
"""Read IEX lookup context through the unchanged Core and Collections actor gate."""
from pathlib import Path
import argparse
import importlib.util
import json
import re
import sys
from urllib.parse import urlsplit

COLLECTION = '/fscmRestApi/resources/11.13.18.05/genericLookups'


def assess_rest_contract(metadata, parent):
    """Report the advertised IEX contract; metadata never establishes permission."""
    if (not isinstance(parent.get('LookupType'), str) or not parent['LookupType'].strip()
            or type(parent.get('ViewApplicationId')) is not int
            or parent['ViewApplicationId'] != 695
            or parent.get('ApplicationShortName') != 'IEX'):
        raise ValueError('REST assessment requires an existing IEX parent at view 695')
    try:
        codes = metadata['Resources']['genericLookups']['children']['lookupCodes']
        translations = codes['children']['translations']
        def methods(resource, scope):
            actions = resource[scope]['actions']
            if (not isinstance(actions, list) or not actions
                    or any(not isinstance(a, dict) or not isinstance(a.get('method'), str) for a in actions)):
                raise ValueError('Missing REST action metadata')
            return sorted({a['method'] for a in actions})
        attributes = codes['attributes']
        if (not isinstance(attributes, list) or any(not isinstance(a, dict)
                or not isinstance(a.get('name'), str) for a in attributes)
                or len({a['name'] for a in attributes}) != len(attributes)):
            raise ValueError('Missing or duplicate code attribute metadata')
        editable = {'Meaning', 'Description', 'DisplaySequence', 'EnabledFlag',
                    'StartDateActive', 'EndDateActive', 'Tag'}
        update_fields = sorted(a['name'] for a in attributes if a['name'] in editable
            and a.get('updatable') is True and a.get('allowChanges') == 'always')
        return {
            'evidenceLayer': 'advertised_rest_service_contract',
            'codeCollectionMethods': methods(codes, 'collection'),
            'codeItemMethods': methods(codes, 'item'),
            'codeUpdateFields': update_fields,
            'codeSetAttributes': sorted(a['name'] for a in attributes if a['name'] in {'SetId', 'SetCode'}),
            'translationCollectionMethods': methods(translations, 'collection'),
            'translationItemMethods': methods(translations, 'item'),
            'nestedTranslationWrites': 'UNQUALIFIED: establish the exact operation request and deep-write semantics; child attributes are insufficient',
            'permissionStatus': 'unverified',
            'writeReadiness': 'BLOCKED',
            'requirements': ['Exact reference-set association', 'Independent effective write-privilege evidence',
                'Qualified operation-specific request and preservation contract',
                'Active project workflow binding', 'Separate business-design confirmation and exact execution approval'],
        }
    except (KeyError, TypeError) as error:
        raise ValueError('Incomplete Generic Lookup REST metadata') from error


def load_parent():
    path = Path(__file__).resolve().parents[2] / 'scripts/consumer_security.py'
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('Missing fixed Collections parent')
    name = '_collections_consumer_security_bootstrap'
    module = sys.modules.get(name)
    if module is None:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            sys.modules.pop(name, None)
            raise
    elif (Path(getattr(module, '__file__', '')).resolve() != path
          or Path(getattr(getattr(module, '__spec__', None), 'origin', '')).resolve() != path):
        raise ValueError('Foreign cached Collections parent')
    return module


def _origin(url):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or parsed.username or parsed.password or parsed.fragment:
        raise ValueError('Invalid protected lookup URL')
    return parsed.hostname, parsed.port or 443


def returned_link(record, relation_name, base_url):
    matches = [item.get('href') for item in record.get('links', [])
               if item.get('rel') == relation_name or item.get('name') == relation_name]
    matches = list(dict.fromkeys(matches))
    if len(matches) != 1 or not isinstance(matches[0], str):
        raise ValueError('Missing or ambiguous returned ' + relation_name + ' link')
    link = matches[0]
    parsed = urlsplit(link)
    if _origin(link) != _origin(base_url) or not parsed.path.startswith(COLLECTION + '/') or parsed.query:
        raise ValueError('Returned lookup link has a foreign origin or resource')
    return link


def paged(get, path, query):
    rows = []
    for page in range(1000):
        body = get(path, {**query, 'limit': '100', 'offset': str(page * 100)})
        items = body.get('items')
        if (not isinstance(items, list) or any(not isinstance(x, dict) for x in items)
                or type(body.get('hasMore')) is not bool or body.get('count') != len(items)):
            raise ValueError('Incomplete lookup paging response')
        rows.extend(items)
        if not body['hasMore']:
            return rows
        if not items:
            raise ValueError('Empty nonterminal lookup page')
    raise ValueError('Lookup paging safety bound reached; result incomplete')


def read_lookup(core, props, gate, token, lookup_type, view=None, code=None, include_rest_contract=False):
    if not re.fullmatch(r'[A-Za-z0-9_]{1,30}', lookup_type):
        raise ValueError('Exact safe lookup type required')
    if code is not None and (not isinstance(code,str) or not code or len(code)>30 or any(ord(c)<32 for c in code)):
        raise ValueError('Exact safe lookup code required')
    def get(path, query):
        gate.verify(props, token)
        content, _headers, status = core.request_bytes(props, core.build_url(props, path, query),
            method='GET', access_token=token, headers={'Accept':'application/json'}, json_body=None, timeout=120)
        if status != 200:
            raise ValueError('Lookup read was not successful')
        body = json.loads(content.decode('utf-8'))
        if not isinstance(body, dict):
            raise ValueError('Invalid lookup response')
        return body
    q = "LookupType='" + lookup_type + "'"
    if view is not None:
        if isinstance(view, bool) or not str(view).isdigit():
            raise ValueError('Invalid view identity')
        q += ';ViewApplicationId=' + str(view)
    parents = paged(get, COLLECTION, {'q':q})
    if len(parents) != 1:
        raise ValueError('Lookup parent absent or ambiguous; exact view required')
    parent = parents[0]
    if (parent.get('LookupType') != lookup_type or parent.get('ApplicationShortName') != 'IEX'
            or (view is not None and str(parent.get('ViewApplicationId')) != str(view))):
        raise ValueError('Lookup parent ownership/context mismatch')
    detail = get(returned_link(parent, 'self', props['restBaseUrl']), {})
    if any(detail.get(k) != parent.get(k) for k in ('LookupType','ViewApplicationId','ApplicationShortName')):
        raise ValueError('Lookup parent changed between reads')
    child = returned_link(detail, 'lookupCodes', props['restBaseUrl'])
    codes = paged(get, child, {})
    if code is not None:
        codes = [item for item in codes if item.get('LookupCode') == code]
    for item in codes:
        if item.get('LookupType') != lookup_type or str(item.get('ViewApplicationId')) != str(parent['ViewApplicationId']):
            raise ValueError('Code is associated with a different parent')
        if code and item.get('LookupCode') != code:
            raise ValueError('Code filter did not match exact identity')
        code_detail = get(returned_link(item,'self',props['restBaseUrl']), {})
        if any(code_detail.get(k) != item.get(k) for k in ('LookupType','LookupCode','ViewApplicationId','SetId')):
            raise ValueError('Code identity changed between reads')
        item['verifiedTranslations'] = paged(get, returned_link(code_detail,'translations',props['restBaseUrl']), {})
        languages = [row.get('Language') for row in item['verifiedTranslations']]
        if any(not isinstance(lang,str) or not lang for lang in languages) or len(languages) != len(set(languages)):
            raise ValueError('Missing or duplicate translation identity')
        for translation in item['verifiedTranslations']:
            for field in ('LookupType','LookupCode','ViewApplicationId','SetId'):
                if field in translation and str(translation[field]) != str(item.get(field)):
                    raise ValueError('Translation belongs to another code/context')
    keys = [(r.get('LookupCode'),str(r.get('SetId'))) for r in codes]
    if len(keys) != len(set(keys)):
        raise ValueError('Duplicate code/set identity in lookup response')
    result = {'task':'IEX_MANAGE_COLLECTIONS_LOOKUPS','environment':props['environment'],
            'actor':gate.username,'parent':parent,'codes':codes,'complete':True,
            'permissionStatus':'unverified','limitation':'GET visibility does not prove write privilege or SetCode-to-SetId association.'}
    if include_rest_contract:
        metadata = get(COLLECTION + '/describe', {})
        result['restContract'] = assess_rest_contract(metadata, parent)
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--assess-rest-contract', action='store_true',
        help='GET service metadata and report advertised methods; never enables a write.')
    parser.add_argument('--project-id',required=True)
    parser.add_argument('--properties',type=Path,required=True)
    parser.add_argument('--expected-username',required=True)
    parser.add_argument('--force-login',action='store_true',required=True,help='Require a fresh supervised Core login; cache reuse is not qualified for this route.')
    parser.add_argument('--no-open-browser',action='store_false',dest='open_browser',default=False)
    parser.add_argument('--lookup-type',required=True)
    parser.add_argument('--view-application-id',type=int)
    parser.add_argument('--lookup-code')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(argv)
    parent=load_parent();binding=parent.binding_for('manage-collections-lookups')
    actor=parent.load_component(binding,'authenticated_actor')
    paths=parent.load_component(binding,'loader_output_paths')
    properties,_identity=parent.input_identity(args.properties)
    outputs=paths.OfflineOutputs(binding.root,args.project_id,{'output':args.output},[properties])
    try:
        with parent.native_dependencies('loader') as provider:
            core=provider('rest_client_common')
            props=core.read_properties(properties)
            token=core.get_access_token(props,open_browser=args.open_browser,token_cache='auto',force_login=args.force_login)
            gate=actor.ActorGate(binding.code,args.expected_username,core=core)
            if args.assess_rest_contract:
                report=read_lookup(core,props,gate,token,args.lookup_type,args.view_application_id,args.lookup_code,include_rest_contract=True)
            else:
                report=read_lookup(core,props,gate,token,args.lookup_type,args.view_application_id,args.lookup_code)
            def write(path):
                path.write_text(json.dumps(report,indent=2)+'\n')
                return path
            result=outputs.write_file('output',write)
            print(json.dumps({'status':'PASS','artifact':str(result),'permissionStatus':'unverified'}))
            return 0
    finally:
        outputs.close()


if __name__=='__main__':
    try:
        raise SystemExit(main())
    except Exception as error:
        status = getattr(error,'status',getattr(error,'status_code',None))
        failure = 'auth/authz' if status in (401,403) else 'input validation' if isinstance(error,ValueError) else 'transport/environment'
        print(json.dumps({'status':'FAIL','failure_class':failure,'error_type':type(error).__name__,'http_status':status,'message':'Protected lookup read stopped; review task inputs, identity and selected route. No write or retry was attempted.'}),file=sys.stderr)
        raise SystemExit(2)
