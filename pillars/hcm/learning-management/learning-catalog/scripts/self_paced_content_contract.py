"""Request-bound eligibility for one URL, uploaded-file or Assessment content record.

This is not content usability, permission, load approval, or a REST executor.
"""
from copy import deepcopy
import csv
import hashlib
import ipaddress
import re
from urllib.parse import parse_qs, urlsplit
import zipfile

from catalog_access import validate_envelope
from community_create_resolver import attributes, resource, resolve_lookup, VERSION
from community_registration_contract import resolve_parent_post
import self_paced_registration as registration_contract
import self_paced_create_linkage as create_linkage

ROOT = "learningSelfPacedItems"
PROVIDER = "learning-catalog.manage-self-paced-learning"
SOURCE = "self_paced_content_contract.collect_observation"
CONTENT_KEYS = {"content", "content_url", "sourceLaunchURL", "content_format_intent",
                "content_format", "children", "child", "binary_reference", "binary_sha256",
                "binary_length", "binary_mime", "SelfPacedContentImportKey", "storageProviderNumber",
                "deliveryProviderNumber", "CategoryName", "source_selection", "questionnaire_name", "questionnaire_number", "evaluation"}
OPTIONS = {"displayMode", "autoLaunchOnPageOpen"}


def validate_url_format(url):
    """Validate learner URL syntax locally; never contact its destination.

    Licensed and authenticated content is valid input. Syntax cannot establish
    destination availability, learner entitlement or playback.
    """
    if (not isinstance(url, str) or not url or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)
            or any(c in url for c in ('|', '\\')) or re.search(r'%(?![0-9A-Fa-f]{2})', url)):
        raise ValueError('Web URL requires valid HTTP(S) syntax without whitespace or control characters')
    parsed = urlsplit(url)
    if (parsed.scheme not in ('http', 'https') or not parsed.hostname
            or parsed.username is not None or parsed.password is not None):
        raise ValueError('Web URL requires an absolute HTTP(S) URL without credentials')
    # Python 3.9 urlsplit accepts malformed bracketed hosts; validate explicitly
    # so hosted AICC packages and direct URLs enforce the same syntax on all runtimes.
    if parsed.netloc.startswith('['):
        ipaddress.IPv6Address(parsed.hostname)
    # Accessing port also rejects nonnumeric/out-of-range ports.
    parsed.port
    if any(c in parsed.hostname for c in '/?#%') or parsed.netloc.endswith(':'):
        raise ValueError('Web URL has an invalid host or port')
    return parsed


def url_format_observation(request, envelope, now=None):
    """Current create content findings from syntax and target capability only."""
    if not validate_envelope(request, envelope, now):
        raise ValueError('Fresh request-bound content evidence required')
    selected = intent(request)
    capability = envelope.get('foundations', {}).get('child_eligibility')
    if assess(request, capability, now).get('status') != 'satisfied':
        raise ValueError('Resolve current target content capability')
    import self_paced_assessment as assessment
    if assessment.applies(request):
        return {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
                "provider": PROVIDER, "source": "self_paced_content_contract.url_format_observation",
                "checks": [{"name": name, "result": "pass", "evidence_ref": "foundations.child_eligibility"}
                           for name in ("content_type_supported", "content_usable")],
                "limitations": "Existing active questionnaire reference only; learner/observer execution is not tested."}
    validate_url_format(selected['url'])
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': PROVIDER, 'source': 'self_paced_content_contract.url_format_observation',
            'validation_scope': 'format_only', 'destination_accessed': False,
            'checks': [
                {'name': 'content_type_supported', 'result': 'pass',
                 'evidence_ref': 'foundations.child_eligibility'},
                {'name': 'content_usable', 'result': 'pass',
                 'evidence_ref': 'inputs.content_url/sourceLaunchURL:local_format_validation'}],
            'limitations': 'URL syntax and target content compatibility only; availability, licensing, learner access and playback are not assessed.'}


def binary_applies(request):
    inputs = request.get('inputs', {})
    return request.get('task') == 'manage-self-paced-learning' and request.get('operation') == 'create' and (
        request.get('scope', {}).get('binary_content') is True or
        isinstance(inputs, dict) and bool({"binary_reference", "binary_sha256", "binary_length", "binary_mime"} & inputs.keys()))


def applies(request):
    inputs = request.get("inputs", {})
    return request.get("task") == "manage-self-paced-learning" and (
        request.get("scope", {}).get("new_children") is True
        or isinstance(inputs, dict) and bool(CONTENT_KEYS.intersection(inputs)))


def intent(request):
    """Accept flat intake or one explicit content row; never discard extra scope."""
    import self_paced_assessment as assessment
    if assessment.applies(request):
        return assessment.intent(request)
    if binary_applies(request):
        import self_paced_binary_contract as binary
        return binary.intent(request)
    if request.get("operation") != "create" or request.get("execution_route", "data_loader") != "data_loader":
        raise ValueError("Only new parent creation through Data Loader is supported by this check")
    inputs = request.get("inputs", {})
    if not isinstance(inputs, dict):
        raise ValueError("Content intent must be an object")
    if any(inputs.get(k) for k in ("children", "child", "binary_reference")) or request.get("scope", {}).get("binary_content"):
        raise ValueError("Additional children and binary content retain their existing operation contracts")
    rows = inputs.get("content", [{}])
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        raise ValueError("This check supports exactly one new content row")
    child = rows[0]
    if set(child) - {"sourceLaunchURL", "content_url", "content_format_intent", "content_format", "type"} - OPTIONS:
        raise ValueError("Additional content fields require their own operation contract")

    def value(keys, sources):
        values = [s[k] for s in sources for k in keys if k in s]
        if not values or any(not isinstance(v, str) or not v.strip() for v in values) or len(set(values)) != 1:
            raise ValueError("Missing or conflicting " + keys[0])
        return values[0]

    number = None if create_linkage.generated(request) else value(("learningItemNumber",), [inputs])
    url = value(("content_url", "sourceLaunchURL"), [inputs, child])
    format_name = value(("content_format_intent", "content_format"), [inputs, child])
    meanings = {'web url': 'Web URL', 'aicc url': 'AICC URL'}
    if format_name.casefold().strip() not in meanings:
        raise ValueError('Choose explicit Web URL or AICC URL content')
    meaning = meanings[format_name.casefold().strip()]
    parsed = validate_url_format(url)
    navigation = inputs.get("application_navigation_url")
    if ((navigation and urlsplit(navigation)._replace(query="", fragment="") ==
         parsed._replace(query="", fragment="")) or
            parsed.path.rstrip("/") == "/fscmUI/redwood/learning-catalog/main/manage-learning-catalog-items"):
        raise ValueError("Application navigation is not a learner content URL")
    if any(c in (number or '') + url for c in "|\r\n"):
        raise ValueError("Item number and URL must be safe DAT values")
    codes = [s['type'] for s in [child] if 'type' in s]
    if codes and (not isinstance(codes[0], str) or not codes[0]):
        raise ValueError("Content type must be a nonblank code")
    options = {k: value((k,), [inputs, child]) for k in OPTIONS if k in inputs or k in child}
    if options.get('autoLaunchOnPageOpen', 'N') not in ('Y', 'N'):
        raise ValueError('autoLaunchOnPageOpen must be Y or N')
    if meaning == 'AICC URL' and options.get('displayMode') not in (None, 'ORA_WLF_NOT_EMBED'):
        raise ValueError('AICC URL launches in an external player')
    return {"number": number, "url": url, "meaning": meaning, "supplied_type": codes[0] if codes else None, "options": options}


def lookup_route(content, host, field="type"):
    """Follow only the exact LOV link advertised for content.type, same origin."""
    attr = attributes(content)[field]
    lov = attr.get("lov", {})
    if {"source": "LookupCode", "target": field} not in lov.get("attributeMap", []):
        raise ValueError("Content type lacks its LookupCode mapping")
    ref = lov.get("childRef")
    links = [x for x in content.get("item", {}).get("links", [])
             if ref and x.get("name") == ref and x.get("rel") == "lov"]
    if len(links) != 1:
        raise ValueError("Content type requires one advertised LOV link")
    target, origin = urlsplit(links[0]["href"]), urlsplit(host)
    if target.netloc and (target.scheme, target.hostname, target.port or 443) != (origin.scheme, origin.hostname, origin.port or 443):
        raise ValueError("Content type lookup differs from the selected target")
    query = parse_qs(target.query)
    finder = query.get("finder", [])
    if (target.fragment or not re.fullmatch(r"/(?:hcm|fscm)RestApi/resources/[^/]+/commonLookupsLOV", target.path)
            or set(query) != {"finder"} or len(finder) != 1
            or not re.fullmatch(r"LookupTypeFinder;LookupType=[A-Za-z0-9_]+", finder[0])):
        raise ValueError("Content type lookup link is incomplete or unsupported")
    return target.path, {"finder": finder[0]}


def collect_observation(envelope, schema, registration, describe, reads, request=None):
    """Use existing owner readers; fetch only the metadata-advertised lookup."""
    if request is not None and binary_applies(request):
        import self_paced_binary_contract as binary
        fact = binary.collect_observation(envelope, schema, registration, describe, reads, request)
        if 'evaluation' in request.get('inputs', {}) and fact.get('status') == 'satisfied':
            from self_paced_evaluation import collect as collect_evaluation
            fact['evaluation'] = collect_evaluation(request, envelope, schema, describe, reads)
            if fact['evaluation']['status'] != 'satisfied':
                fact.update(status='unverified', reason=fact['evaluation']['reason'])
        return fact
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE}
    try:
        resolve_parent_post(schema, registration, ROOT, "ORA_HCM_REST")
        expanded = any(a.get('AttributeName') in registration_contract.IMPORT_KEYS
                       for attributes in schema.attributes.values() for a in attributes)
        fact['registration_contract'] = registration_contract.contract(
            schema, registration, content=True, all_sections=expanded, describe=describe,
            request=request, qualification=envelope.get('foundations', {}).get('registration_qualification'))
        assessment = request is not None and intent(request)["meaning"] in ("Assessment", "Observation Checklist")
        content_fields = ("questionnaireId", "questionnaireCode", "questionnaireVersion") if assessment else ("sourceLaunchURL",)
        root = resource(describe, ROOT)
        content = root.get("children", {}).get("content", {})
        for node in (root, content):
            if not any(a.get("name") == "create" and a.get("method") == "POST"
                       for a in node.get("collection", {}).get("actions", [])):
                raise ValueError("Parent and content must both advertise Create")
        fields = {ROOT: ("learningItemNumber", "learningItemTitle", "learningItemVisibility", "learningItemStatus", "RestAction"),
                  "content": ("learningItemNumber", "type", *content_fields, "RestAction")}
        if request is not None and create_linkage.selected(request):
            fields[ROOT] += (create_linkage.KEY,)
            fields['content'] = ('learningItemNumber', create_linkage.KEY, 'type', *content_fields, 'RestAction')
        if schema.discriminator != ROOT or schema.schema_source != "UCM_TEMPLATE":
            raise ValueError("An exact live UCM template is required")
        component = schema.components.get("content", {})
        if component.get("BusObjFileDiscriminator") != "content" or component.get("ParentBusObjFileDiscriminator") != ROOT:
            raise ValueError("Content is not registered beneath the self-paced parent")
        if component.get("SupportedActionsCode") not in ("MERGE", "MERGE_DELETE"):
            raise ValueError("Content registration does not support create")
        for section, names in fields.items():
            if section not in schema.sections_by_discriminator or section not in schema.attributes:
                raise ValueError("Missing template section or registered attributes for " + section)
            columns = schema.sections_by_discriminator[section].attribute_names
            registered = [a.get("AttributeName") for a in schema.attributes[section]]
            if any(columns.count(n) != 1 or registered.count(n) != 1 for n in names):
                raise ValueError("Template/registered columns do not agree on " + section)
        for name in ("type", *content_fields):
            a = attributes(content)[name]
            if a.get("type") != "string" or a.get("creatable", a.get("updatable")) is not True or a.get("allowChanges") not in ("always", "inCreate"):
                raise ValueError("Content type/source fields are not confirmed create-writable")
        path, query = lookup_route(content, reads.host)
        rows = reads.pages(path, query)
        # Business wording is not a wire code. Accept the target's exact Web
        # link label as the Web URL intent, but never choose between candidates.
        meaning = intent(request)['meaning'] if request is not None else 'Web URL'
        fact['content_intent'] = meaning
        labels = (meaning.casefold(),) if assessment else ('hacp',) if meaning == 'AICC URL' else ('web url', 'web link')
        candidates = [r for r in rows if isinstance(r.get("Meaning"), str)
                      and r["Meaning"].casefold() in labels]
        if len(candidates) != 1:
            raise ValueError(meaning + ' requires one target ' + '/'.join(labels) + ' lookup value')
        selected = deepcopy(candidates[0])
        lookup_type = query["finder"].split("=", 1)[1]
        if selected.get("EnabledFlag") is None:
            # Existing common-lookup owner route supplies validity omitted by
            # compact LOVs. Match exactly; never infer enabled from presence.
            setup = reads.pages(f"/fscmRestApi/resources/{VERSION}/commonLookups/{lookup_type}/child/lookupCodes")
            matched = [r for r in setup if r.get("LookupCode") == selected.get("LookupCode")]
            if len(matched) != 1:
                raise ValueError("Current lookup setup must identify one content type code")
            selected.update({k: matched[0][k] for k in ("EnabledFlag", "StartDateActive", "EndDateActive") if k in matched[0]})
        code = resolve_lookup([selected], meaning=selected["Meaning"])
        fact.update(status="satisfied", content_type=code,
                    checks=["exact_registration", "create_actions", "content_parent", "template_columns", "writable_url_type", "enabled_aicc_url_lookup" if meaning == 'AICC URL' else "enabled_web_url_lookup"],
                    lookup_type=lookup_type)
        if assessment:
            import self_paced_assessment as questionnaire
            selection = intent(request)['questionnaire_selection']
            fact['questionnaire'] = questionnaire.resolve(reads.pages(
                f'/hcmRestApi/resources/{VERSION}/questionnairesLOV', questionnaire.query(selection, purpose=meaning)), selection, purpose=meaning)
            label = 'observation_checklist' if meaning == 'Observation Checklist' else 'assessment'
            fact['checks'] = ['exact_registration', 'create_actions', 'content_parent', 'template_columns',
                              'writable_questionnaire_type', 'enabled_' + label + '_lookup', 'exact_active_' + label + '_questionnaire']
        from self_paced_evaluation import collect as collect_evaluation
        if request is not None and 'evaluation' in request.get('inputs', {}):
            fact['evaluation'] = collect_evaluation(request, envelope, schema, describe, reads)
            if fact['evaluation']['status'] != 'satisfied':
                raise ValueError(fact['evaluation']['reason'])
        fact['options'] = {}
        for name, value in (intent(request)['options'] if request is not None else {}).items():
            attr = attributes(content).get(name, {})
            if (schema.sections_by_discriminator['content'].attribute_names.count(name) != 1
                    or [a.get('AttributeName') for a in schema.attributes['content']].count(name) != 1
                    or attr.get('type') != 'string' or attr.get('creatable', attr.get('updatable')) is not True
                    or attr.get('allowChanges') not in ('always', 'inCreate')):
                raise ValueError('URL option mapping or writability unresolved: ' + name)
            from self_paced_fields import metadata
            attr = deepcopy(attr)
            registered = next(a for a in schema.attributes['content'] if a.get('AttributeName') == name)
            if registered.get('DataLength') is not None:
                attr['loaderLength'] = registered['DataLength']
            metadata(name, value, attr, 'POST')
            path, query = lookup_route(content, reads.host, name)
            rows = reads.pages(path, query)
            typ = query['finder'].split('=', 1)[1]
            definitions = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes')
            if len([r for r in rows if r.get('LookupCode') == value]) != 1:
                raise ValueError('URL option is not an exact advertised value: ' + name)
            resolve_lookup(definitions, expected=value)
            fact['options'][name] = {'value': value, 'lookup_type': typ, 'writable': True, 'enabled': True}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        fact.update(status="unverified", reason=str(exc))
    return fact


def assess(request, fact, now=None):
    if binary_applies(request):
        import self_paced_binary_contract as binary
        decision = binary.assess(request, fact, now)
        if decision.get('status') == 'satisfied' and 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import assess as assess_evaluation
            evaluation = assess_evaluation(request, fact.get('evaluation'), now)
            if evaluation['status'] != 'satisfied':
                return evaluation
        return decision
    try:
        selected = intent(request)
        import_mode = create_linkage.selected(request)
    except (ValueError, TypeError) as exc:
        return {"status": "unsupported", "reason": str(exc)}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE):
        return {"status": "unverified", "reason": "Collect fresh owner evidence bound to this content request"}
    if fact.get("status") != "satisfied" or not isinstance(fact.get("content_type"), str) or not fact["content_type"]:
        return {"status": "unverified", "reason": fact.get("reason", "Complete content capability evidence is required")}
    if import_mode:
        contract = fact.get('registration_contract', {})
        if (contract.get('version') != create_linkage.version(request) or contract.get('linkage') != create_linkage.matching_identity(request)
                or contract.get('create_linkage', {}).get('mode') != request['create_linkage']):
            return {'status': 'unverified', 'reason': 'Current explicit-number/shared-key content registration required'}
    if fact.get('content_intent', 'Web URL') != selected['meaning']:
        return {'status': 'unverified', 'reason': 'Content lookup evidence belongs to another source format'}
    expected = {"exact_registration", "create_actions", "content_parent", "template_columns", "writable_url_type", "enabled_aicc_url_lookup" if selected['meaning'] == 'AICC URL' else "enabled_web_url_lookup"}
    if selected['meaning'] in ('Assessment', 'Observation Checklist'):
        label = 'observation_checklist' if selected['meaning'] == 'Observation Checklist' else 'assessment'
        expected = {'exact_registration', 'create_actions', 'content_parent', 'template_columns',
                    'writable_questionnaire_type', 'enabled_' + label + '_lookup', 'exact_active_' + label + '_questionnaire'}
        import self_paced_assessment as questionnaire
        q = fact.get('questionnaire', {})
        try:
            resolved = questionnaire.resolve([{'QuestionnaireId': q.get('questionnaireId'),
                'QuestionnaireCode': q.get('questionnaireCode'), 'QstnrVersionNumber': q.get('questionnaireVersion'),
                'Name': q.get('name'), 'SubscriberCode': q.get('subscriber'), 'Status': q.get('status'),
                'ScoredFlag': q.get('scored')}], selected['questionnaire_selection'], purpose=selected['meaning'])
            selected['questionnaire'] = resolved
        except (ValueError, TypeError):
            return {'status': 'unverified', 'reason': 'Current exact active ' + selected['meaning'] + ' questionnaire required'}
    checks = fact.get("checks")
    if (not isinstance(checks, list) or any(not isinstance(c, str) for c in checks)
            or len(checks) != len(expected) or set(checks) != expected
            or not isinstance(fact.get("lookup_type"), str) or not fact["lookup_type"]):
        return {"status": "unverified", "reason": "Content evidence lacks required capability findings"}
    if selected["supplied_type"] not in (None, fact["content_type"]):
        return {"status": "unsupported", "reason": "Supplied content type does not match the selected target URL format"}
    for name, value in selected['options'].items():
        option = fact.get('options', {}).get(name, {})
        if option != {'value': value, 'lookup_type': option.get('lookup_type'), 'writable': True, 'enabled': True} or not option.get('lookup_type'):
            return {'status': 'unverified', 'reason': 'Current writable URL option and enabled value required: ' + name}
    from self_paced_evaluation import assess as assess_evaluation
    if 'evaluation' in request.get('inputs', {}):
        evaluation = assess_evaluation(request, fact.get('evaluation'), now)
        if evaluation['status'] != 'satisfied':
            return evaluation
    return {"status": "satisfied", "reason": 'New ' + selected['meaning'] + ' child is supported; other readiness and approval gates remain',
            "content_type": fact["content_type"], **selected}


def bounded_dat_events(content, *, single_member=False):
    import sys
    from community_create_resolver import REPO
    common = REPO / 'pillars/hcm/learning-management/learning-management-common/scripts'
    if str(common) not in sys.path:
        sys.path.insert(0, str(common))
    import learning_processing as processing
    try:
        yield from processing.dat_rows(content, single_member=single_member)
    except processing.Error as error:
        raise ValueError(f'{error.stage}: {error.message}') from error


def artifact_rows(content):
    headers, records = {}, []
    for event in bounded_dat_events(content, single_member=True):
        if 'dat_member' in event:
            continue
        row = event['dat_row']
        if not row or not any(row):
            continue
        if len(row) < 2:
            raise ValueError("Malformed DAT row")
        action, section = row[:2]
        if action == 'METADATA':
            if section in headers or not row[2:] or len(set(row[2:])) != len(row[2:]) or any(not x for x in row[2:]):
                raise ValueError("Duplicate or malformed DAT metadata")
            headers[section] = row[2:]
        elif action in ('MERGE', 'DELETE'):
            if section not in headers or len(row[2:]) != len(headers[section]):
                raise ValueError("DAT data differs from its metadata")
            records.append((action, section, dict(zip(headers[section], row[2:]))))
        elif action != 'COMMENT':
            raise ValueError("Unsupported DAT directive")
    return records


def validate_artifact(request, fact, content, now=None):
    """Inspect exact bytes; never accept a caller's assertion of final mapping."""
    if binary_applies(request):
        import self_paced_binary_contract as binary
        return binary.validate_artifact(request, fact, content, now)
    try:
        rows = artifact_rows(content)
        if not applies(request):
            return [] if all(s != 'content' for _, s, _ in rows) else ["Artifact content is absent from retained intent"]
        decision = assess(request, fact, now)
        if decision['status'] != 'satisfied':
            return [decision['reason']]
        if hashlib.sha256(content).hexdigest() != request.get('artifact_sha256'):
            return ["Artifact bytes differ from the request fingerprint"]
        expected_sections = {ROOT, 'content'}
        if 'evaluation' in request.get('inputs', {}):
            expected_sections.add('learnerFeedback')
        if len(rows) != len(expected_sections) or {s for _, s, _ in rows} != expected_sections:
            return ["Exactly the approved parent, content and optional feedback rows are required"]
        for action, section, data in rows:
            if (action != 'MERGE' or data.get('RestAction') != 'POST'
                    or section == ROOT and data.get('learningItemNumber') not in
                       ((decision['number'],) if decision['number'] is not None else (None, ''))):
                return ["Artifact action or parent reference differs from selected create"]
            if create_linkage.selected(request) and data.get(create_linkage.KEY) != request['inputs'][create_linkage.KEY]:
                return ['Shared import key differs from retained create request']
            if section == 'learnerFeedback':
                from self_paced_evaluation import row as evaluation_row
                if data != evaluation_row(request, fact.get('evaluation'), now):
                    return ['Evaluation row differs from qualified intent']
            if section == 'content':
                if data != create_linkage.content_row(request, decision):
                    return ['Content fields, options or routing differ from validated intent; omit status and autoCommit']
        return []
    except (ValueError, KeyError, TypeError, UnicodeError, csv.Error, zipfile.BadZipFile, RuntimeError):
        return ["Final DAT/ZIP content structure cannot be validated"]
