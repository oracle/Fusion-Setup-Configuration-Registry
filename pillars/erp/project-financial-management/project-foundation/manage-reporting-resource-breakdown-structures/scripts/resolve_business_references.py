#!/usr/bin/env python3
"""Resolve one business reference with live, read-only routed Fusion GETs.

Evidence is task-owned ORIGINAL input evidence, before Data Loader capture. It
is not a loader capture, preview, or approval. The caller must verify execution
of the core GET client; an evidence file alone is not proof of a live call.
"""
import argparse
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[6]
CLIENT = ROOT / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'
AUTH = ROOT / 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'
PROPERTIES = ROOT / 'core/auth/fusionEnv.properties'
TASK = 'PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES'
ENDPOINTS = {'person': '/hcmRestApi/resources/11.13.18.05/publicWorkers',
             'job': '/hcmRestApi/resources/11.13.18.05/jobsLov',
             'job_set': '/hcmRestApi/resources/11.13.18.05/hcmSetsLOV'}
FIELDS = {'person': 'FullName,DisplayName,PersonNumber,PersonId',
          'job': 'JobName,JobCode,SetName,SetCode', 'job_set': 'SetName,SetCode'}
PAGE_LIMIT = 2
MAX_PAGES = 10

def quote(value):
    return "'" + value.replace("'", "''") + "'"

def checked_paths(project, output):
    project = Path(project).resolve(strict=True)
    projects = (ROOT / 'project').resolve()
    if project.parent != projects or project.name == '_template':
        raise ValueError('project must be a selected project workspace')
    artifacts = (project / 'artifacts').resolve(strict=True)
    if artifacts.parent != project:
        raise ValueError('invalid project artifacts directory')
    output = Path(output).resolve()
    if not output.is_relative_to(artifacts) or output == artifacts or output.exists():
        raise ValueError('output must be a new file under project artifacts')
    if not output.parent.is_dir():
        raise ValueError('output parent directory must exist')
    return artifacts, output

def check_target(target, properties=PROPERTIES):
    spec = importlib.util.spec_from_file_location('fusion_auth', AUTH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    props = module.read_properties(properties)
    if not target or props.get('environment', '').casefold() != target.casefold():
        raise ValueError('configured Fusion environment does not match target')
    return props

def fetch_primary_pages(path, query, artifacts, properties=PROPERTIES):
    rows, offset, seen = [], 0, set()
    for _ in range(MAX_PAGES):
        fd, filename = tempfile.mkstemp(prefix='.rbs-reference-', suffix='.json', dir=artifacts)
        os.close(fd)
        try:
            cmd = [sys.executable, str(CLIENT), path, '--service', 'standard', '--method', 'GET',
                   '--properties', str(properties), '--token-cache', 'auto', '--no-open-browser', '--header', 'REST-Framework-Version=9',
                   '--query', 'limit=' + str(PAGE_LIMIT), '--query', 'offset=' + str(offset), '--output', filename]
            if query: cmd.extend(['--query', 'q=' + query])
            if path == '/hcmRestApi/resources/11.13.18.05/workers':
                cmd.extend(['--query', 'expand=emails'])
            result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if result.returncode: raise ValueError('primary email lookup failed')
            with open(filename, encoding='utf-8') as stream: body = json.load(stream)
            if (not isinstance(body, dict) or not isinstance(body.get('items'), list)
                    or not isinstance(body.get('hasMore'), bool) or type(body.get('offset')) is not int
                    or body['offset'] != offset or any(not isinstance(row, dict) for row in body['items'])):
                raise ValueError('invalid primary lookup pagination')
            items = body['items']
            fingerprint = json.dumps(items, sort_keys=True)
            if items and fingerprint in seen: raise ValueError('primary lookup repeated a page')
            seen.add(fingerprint); rows.extend(items)
            if not body['hasMore']: return rows
            if not items: raise ValueError('empty primary lookup page with hasMore')
            offset += len(items)
        finally:
            os.unlink(filename)
    raise ValueError('primary lookup pagination limit reached')

def resolve_primary_email(identity, candidate, origin, get, today):
    workers = get('/hcmRestApi/resources/11.13.18.05/workers', 'PersonNumber=' + quote(identity['person_number']))
    if len(workers) != 1 or workers[0].get('PersonNumber') != identity['person_number'] or str(workers[0].get('PersonId')) != identity['person_id']:
        raise ValueError('worker identity missing, ambiguous or inconsistent')
    if 'emails' in workers[0]:
        expanded = workers[0]['emails']
        if (not isinstance(expanded, dict) or expanded.get('hasMore') is not False
                or type(expanded.get('offset')) is not int or expanded['offset'] != 0
                or type(expanded.get('count')) is not int or type(expanded.get('limit')) is not int
                or expanded['limit'] <= 0 or not isinstance(expanded.get('items'), list)
                or expanded['count'] != len(expanded['items']) or len(expanded['items']) > expanded['limit']
                or any(not isinstance(row, dict) for row in expanded['items'])):
            raise ValueError('expanded worker emails incomplete or malformed')
        emails = expanded['items']
    else:
        links = workers[0].get('links')
        if not isinstance(links, list): raise ValueError('worker email link missing')
        hrefs = [link.get('href') for link in links if isinstance(link, dict) and link.get('rel') == 'child' and link.get('name') == 'emails']
        if len(hrefs) != 1 or not isinstance(hrefs[0], str): raise ValueError('worker email link missing or ambiguous')
        parsed, base = urlsplit(hrefs[0]), urlsplit(origin)
        if (parsed.scheme != 'https' or parsed.scheme != base.scheme or parsed.netloc.casefold() != base.netloc.casefold()
                or parsed.query or parsed.fragment or not re.fullmatch(r'/hcmRestApi/resources/11\.13\.18\.05/workers/[A-Za-z0-9_-]+/child/emails', parsed.path)):
            raise ValueError('unsafe worker email link')
        emails = get(parsed.path, None)
    current = []
    for row in emails:
        if not isinstance(row.get('PrimaryFlag'), bool): raise ValueError('invalid primary email flag')
        if 'ToDate' not in row: raise ValueError('invalid email effective dates')
        try:
            start = dt.date.fromisoformat(row['FromDate'])
            end = dt.date.fromisoformat(row['ToDate']) if row.get('ToDate') is not None else dt.date.max
        except (KeyError, TypeError, ValueError): raise ValueError('invalid email effective dates')
        if start > end: raise ValueError('invalid email effective dates')
        if row['PrimaryFlag'] and start <= today <= end: current.append(row.get('EmailAddress'))
    if len(current) != 1 or not isinstance(current[0], str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', current[0]):
        raise ValueError('primary email missing or ambiguous; provide a proper primary address')
    if candidate is not None and candidate != current[0]: raise ValueError('supplied primary email does not match worker primary email')
    return current[0]

def fetch(kind, expression, artifacts, properties=PROPERTIES):
    rows = []
    query = re.fullmatch(r"(FullName|DisplayName|JobName|SetName)='((?:[^']|'')*)'", expression)
    if not query:
        raise ValueError('unsupported exact reference query')
    field, expected = query.group(1), query.group(2).replace("''", "'")
    offset = 0
    seen_pages = set()
    semantic_matches = set()
    for page in range(MAX_PAGES):
        fd, path = tempfile.mkstemp(prefix='.rbs-reference-', suffix='.json', dir=artifacts)
        os.close(fd)
        try:
            cmd = [sys.executable, str(CLIENT), ENDPOINTS[kind], '--service', 'standard',
                   '--method', 'GET', '--properties', str(properties), '--token-cache', 'auto', '--no-open-browser',
                   '--header', 'REST-Framework-Version=9',
                   '--query', 'onlyData=true', '--query', 'fields=' + FIELDS[kind],
                   '--query', 'q=' + expression, '--query', 'limit=' + str(PAGE_LIMIT),
                   '--query', 'offset=' + str(offset), '--output', path]
            result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if result.returncode:
                raise ValueError('core Fusion GET failed; inspect authorized client diagnostics')
            with open(path, encoding='utf-8') as stream:
                body = json.load(stream)
            if not isinstance(body, dict) or not isinstance(body.get('items'), list) or not isinstance(body.get('hasMore'), bool):
                raise ValueError('invalid Fusion pagination response')
            if any(not isinstance(row, dict) for row in body['items']):
                raise ValueError('invalid Fusion response row')
            if type(body.get('offset')) is not int or body['offset'] != offset:
                raise ValueError('Fusion response offset mismatch')
            if any(not isinstance(row.get(field), str) or row[field] != expected for row in body['items']):
                raise ValueError('Fusion response did not honor exact reference filter')
            keys = {'person': ('PersonId', 'PersonNumber'),
                    'job': ('JobCode', 'SetCode'), 'job_set': ('SetCode',)}[kind]
            identities = [tuple(str(row.get(key) or '') for key in keys) for row in body['items']]
            fingerprint = tuple(sorted(identities))
            if identities and fingerprint in seen_pages:
                raise ValueError('Fusion pagination repeated a page')
            seen_pages.add(fingerprint)
            semantic_matches.update(identities)
            print(f'Reference lookup stage={field} offset={offset} count={len(body["items"])} hasMore={body["hasMore"]}', file=sys.stderr)
            if kind == 'job_set' and len(semantic_matches) > 1:
                raise ValueError('reference lookup has multiple distinct matches')
            rows.extend(body['items'])
            if not body['hasMore']:
                return rows
            if not body['items']:
                raise ValueError('empty page with hasMore')
            offset += len(body['items'])
        finally:
            os.unlink(path)
    raise ValueError('Fusion pagination limit reached')

def resolve(kind, name, set_name, get, person_number=None):
    if (not name or not name.strip() or (set_name is not None and (kind != 'job' or not set_name.strip()))
            or (person_number is not None and (kind != 'person' or not person_number.strip()))):
        raise ValueError('invalid business choice')
    if kind == 'person':
        rows = get(kind, 'FullName=' + quote(name))
        field = 'FullName'
        if not rows:
            field = 'DisplayName'
            rows = get(kind, 'DisplayName=' + quote(name))
        people = {}
        for row in rows:
            if row.get(field) != name:
                raise ValueError('Fusion response did not honor exact reference filter')
            pid, number = row.get('PersonId'), row.get('PersonNumber')
            if (isinstance(pid, bool) or not isinstance(pid, (str, int))
                    or not re.fullmatch(r'[0-9]+', str(pid)) or int(pid) <= 0
                    or not isinstance(number, str) or not number.strip()):
                raise ValueError('person identity is incomplete')
            pid = str(pid)
            identity = (number, row.get('FullName'), row.get('DisplayName'))
            if pid in people and people[pid] != identity:
                raise ValueError('conflicting person identity')
            people[pid] = identity
        matches = [(pid, identity) for pid, identity in people.items()
                   if person_number is None or identity[0] == person_number]
        if len(matches) != 1:
            raise ValueError('person identity is missing or ambiguous')
        pid, identity = matches[0]
        return {'person_id': pid, 'person_number': identity[0], 'matched_name_field': field}
    if kind == 'job_set':
        rows = get(kind, 'SetName=' + quote(name))
        codes = []
        for row in rows:
            if row.get('SetName') == name:
                code = row.get('SetCode')
                if not isinstance(code, str) or not code.strip():
                    raise ValueError('job set code missing')
                codes.append(code)
        if len(set(codes)) != 1:
            raise ValueError('job set name is missing or ambiguous')
        return {'set_code': codes[0]}
    rows = get(kind, 'JobName=' + quote(name))
    matches = {(r.get('JobCode') or '', r.get('SetCode') or '') for r in rows
               if r.get('JobName') == name and (set_name is None or r.get('SetName') == set_name)}
    if len(matches) != 1:
        raise ValueError('job name and set are missing or ambiguous')
    code, set_code = next(iter(matches))
    if not isinstance(code, str) or not code.strip() or not isinstance(set_code, str) or not set_code.strip():
        raise ValueError('job code or set code missing')
    return {'job_code': code, 'set_code': set_code}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root', required=True)
    p.add_argument('--properties', type=Path, default=PROPERTIES,
                   help='Selected existing Fusion properties file; defaults to this checkout configuration')
    p.add_argument('--target', required=True)
    p.add_argument('--type', choices=ENDPOINTS, required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--set-name')
    p.add_argument('--person-number', help='Person number supplied by the business to disambiguate a person')
    p.add_argument('--primary-email-address', help='Business-supplied candidate primary address; identity verification remains required')
    p.add_argument('--output', required=True)
    args = p.parse_args(argv)
    try:
        if args.primary_email_address is not None and (args.type != 'person' or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", args.primary_email_address)):
            raise ValueError('invalid candidate primary email address')
        artifacts, output = checked_paths(args.project_root, args.output)
        properties = args.properties.expanduser().resolve()
        props = check_target(args.target, properties)
        match = resolve(args.type, args.name, args.set_name, lambda kind, expr: fetch(kind, expr, artifacts, properties), args.person_number)
        evidence = {'schema_version': 1, 'stage': 'original_reference_before_loader_capture',
                    'task': TASK, 'target': args.target, 'endpoint': ENDPOINTS[args.type],
                    'business_choice': {'type': args.type, 'name': args.name, 'set_name': args.set_name},
                    'match': match, 'resolved_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
                    'provenance': 'core Fusion REST client GET; caller must verify actual execution'}
        if args.type == 'person':
            evidence['business_choice']['person_number'] = args.person_number
            evidence['business_choice']['primary_email_address'] = args.primary_email_address
            evidence['status'] = 'PERSON_IDENTITY_RESOLVED_NATIVE_EMAIL_PENDING'
            evidence['native_mapping_ready'] = False
            evidence['primary_email_status'] = 'BUSINESS_SUPPLIED_UNVERIFIED' if args.primary_email_address is not None else 'MISSING'
            email = resolve_primary_email(match, args.primary_email_address, props['restBaseUrl'],
                                          lambda path, query: fetch_primary_pages(path, query, artifacts, properties), dt.datetime.now(dt.timezone.utc).date())
            evidence['match']['primary_email_address'] = email
            evidence['status'] = 'PERSON_IDENTITY_AND_PRIMARY_EMAIL_RESOLVED'
            evidence['primary_email_status'] = 'WORKER_PRIMARY_VERIFIED'
            evidence['native_mapping_ready'] = True
            evidence['primary_email_provenance'] = 'workers PersonNumber with complete expanded emails or returned child-emails GET; caller must verify actual execution'
        fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(evidence, stream, indent=2)
            stream.write('\n')
        print('Original reference evidence written.')
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print('Reference resolution failed: ' + str(exc), file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
