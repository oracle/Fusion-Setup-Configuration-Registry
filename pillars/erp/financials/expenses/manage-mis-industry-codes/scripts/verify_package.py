#!/usr/bin/env python3
"""Offline semantic validation and export comparison; never submits to Fusion."""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from artifact_publication import publish_files, publish_json
import argparse
import csv
import copy
import datetime as dt
import hashlib
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import build_import_candidate as package_io
from intake_workbook import TASK, preflight

CODE = package_io.CODE
TL = package_io.TRANSLATION
CONTRACT = package_io.CONTRACT
KEYS = {
    CODE: package_io.KEY,
    TL: tuple('FUN_APP_GENERIC_LOOKUP.' + k for k in package_io.KEY) + ('Language',),
    'ORA_FINANCIALS_GENERIC_LOOKUP_TYPE.csv': ('LookupType', 'ViewApplicationId'),
    'ORA_FINANCIALS_GENERIC_LOOKUP_TYPE_TRANSLATION.csv': (
        'ORA_FINANCIALS_GENERIC_LOOKUP_TYPE.LookupType',
        'ORA_FINANCIALS_GENERIC_LOOKUP_TYPE.ViewApplicationId', 'Language'),
}
AUDIT = {'CreatedBy', 'CreationDate', 'LastUpdateDate', 'LastUpdateLogin', 'LastUpdatedBy'}
INPUT_FIELDS = {'LookupType':'lookup_type', 'LookupCode':'lookup_code', 'SetCode':'set_code',
                'Meaning':'meaning', 'Description':'description', 'EnabledFlag':'enabled',
                'StartDateActive':'start_date', 'EndDateActive':'end_date',
                'DisplaySequence':'display_sequence', 'Tag':'tag'}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def object_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def identity(member, row):
    return tuple(row[k] for k in KEYS[member])


def index(member, rows):
    result = {}
    for row in rows:
        key = identity(member, row)
        if any(not v for v in key) or key in result:
            raise ValueError('Blank or duplicate package identity: ' + member)
        result[key] = row
    return result


def read(path, environment):
    metadata, rows = package_io.package(Path(path))
    xml = ET.fromstring(metadata)
    if xml.findtext('.//ProcessEnv') != environment:
        raise ValueError('Package environment differs from selected target.')
    release = xml.findtext('.//ProcessRelease')
    if not release:
        raise ValueError('Missing package release.')
    for member, records in rows.items():
        index(member, records)
    return metadata, rows, release, xml


def issue(code, message, **details):
    return dict(code=code, message=message, **details)


def requested_value(model, member, key, field):
    if member != CODE or field not in INPUT_FIELDS:
        return None
    rows = [r for r in model['rows']
            if (r.get('lookup_type'), r.get('lookup_code'), r.get('set_code')) == (key[0], key[1], key[3])]
    value = rows[0].get(INPUT_FIELDS[field]) if len(rows) == 1 else None
    return value if value is not None and str(value).strip() else None


def expectations(model, snapshot, baseline, environment, now):
    # Reuse business preflight, but never call the package builder or compare
    # a candidate with a second build of the same implementation.
    checks = preflight(copy.deepcopy(model), snapshot, environment, now=now)
    if checks['status'] != 'ready_for_design_review':
        raise ValueError('Destination preflight is blocked: ' + json.dumps(checks['issues']))
    expected = {member: [] for member in CONTRACT['members']}
    before = index(CODE, baseline[CODE])
    for selected in checks['resolved_rows']:
        if selected['operation'] == 'update' and not selected['changes']:
            continue
        key = tuple(str(selected['identity'][k]) for k in package_io.KEY)
        old = before.get(key)
        if (selected['operation'] == 'update') != (old is not None):
            raise ValueError('Destination operation and schema-complete export baseline disagree.')
        if old:
            set_id = next(s['SetId'] for s in snapshot['sets'] if s['SetCode'] == key[3])
            fresh = next(r for r in snapshot['codes']
                         if (r['LookupType'], r['LookupCode'], str(r['ViewApplicationId']), str(r['SetId']))
                         == (key[0], key[1], key[2], str(set_id)))
            for field in ('Meaning', 'Description', 'EnabledFlag', 'DisplaySequence',
                          'StartDateActive', 'EndDateActive', 'Tag'):
                if field in fresh:
                    value = '' if fresh[field] is None else str(fresh[field])
                    if not equivalent(field, old[field], value):
                        raise ValueError('Export baseline and destination evidence disagree: ' + field)
        row = dict(old) if old else {h: '' for h in CONTRACT['members'][CODE]}
        row.update({k: str(v) for k, v in selected['identity'].items()})
        row.update({k: str(v) for k, v in selected['changes'].items()})
        if old is None:
            row['ModuleKey'], row['ModuleType'] = 'EXM', 'APPLICATION'
            row['ChangeSinceLastRefresh'] = 'N'
        for field in AUDIT | {'UpdateStartDate'}:
            row[field] = ''
        for field in ('StartDateActive', 'EndDateActive'):
            row[field] = package_io.import_date(row[field])
        related = [r for r in baseline[TL]
                   if tuple(r['FUN_APP_GENERIC_LOOKUP.' + k] for k in package_io.KEY) == key]
        if old and {'Meaning', 'Description'} & set(selected['changes']):
            from text_update_scope import source_language
            source_language(old, related, snapshot, environment, now)
            # Derive expected values independently of the serializer: identify
            # the retained self-source matching BOTH projected label fields,
            # then amend only requested text coordinates in that source group.
            root = next(r['Language'] for r in related
                        if r['Language'] == r['SourceLang']
                        and r['Meaning'] == old['Meaning'] and r['Description'] == old['Description'])
            related = copy.deepcopy(related)
            for translation in related:
                if translation['SourceLang'] == root:
                    for field in ('Meaning', 'Description'):
                        if field in selected['changes']:
                            translation[field] = selected['changes'][field]
        expected[CODE].append(row)
        expected[TL].extend(copy.deepcopy(related))
    if not expected[CODE]:
        raise ValueError('No changed code rows; no import candidate is required.')
    package_io.validate_import_rows(expected)
    return expected


def validate_candidate(model, snapshot, template, baseline, candidate, environment, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    result = dict(schema_version='mis-semantic-validation-v1', task_code=TASK,
                  environment=environment, validated_at=now.isoformat(),
                  evidence_level='offline_candidate_validation', execution_authorized=False,
                  model_sha256=object_digest(model), snapshot_sha256=object_digest(snapshot),
                  template_sha256=digest(template), baseline_sha256=digest(baseline),
                  candidate_sha256=digest(candidate), errors=[], requirements=[])
    try:
        template_xml, empty, release, _ = read(template, environment)
        baseline_xml, original, baseline_release, _ = read(baseline, environment)
        candidate_xml, actual, candidate_release, _ = read(candidate, environment)
        if any(empty.values()):
            raise ValueError('Template must contain headers only.')
        if len({release, baseline_release, candidate_release}) != 1:
            raise ValueError('Template, baseline and candidate releases differ.')
        for label in ('template', 'baseline'):
            if snapshot.get(label + '_sha256') != result[label + '_sha256']:
                raise ValueError('Snapshot is not bound to the exact ' + label + ' package.')
        if candidate_xml != baseline_xml:
            result['errors'].append(issue('METADATA_PROVENANCE',
                                         'Candidate metadata must equal current baseline metadata byte-for-byte.'))
        expected = expectations(model, snapshot, original, environment, now)
        result['expected_rows'] = expected
        for member in CONTRACT['members']:
            wanted, found = index(member, expected[member]), index(member, actual[member])
            for key in sorted(set(wanted) | set(found)):
                if key not in wanted:
                    result['errors'].append(issue('UNREQUESTED_ROW', 'Unrequested candidate row.',
                                                 member=member, identity=list(key)))
                    continue
                if key not in found:
                    result['errors'].append(issue('MISSING_ROW', 'Required candidate row is absent.',
                                                 member=member, identity=list(key)))
                for field in CONTRACT['members'][member]:
                    expected_value = wanted[key][field]
                    value = found[key][field] if key in found else None
                    requirement = dict(id='MIS-' + object_digest([member, key, field])[:24],
                                       member=member, identity=list(key), field=field,
                                       requested=requested_value(model, member, key, field),
                                       expected=expected_value, candidate=value,
                                       status='PASS' if value == expected_value else 'FAIL')
                    result['requirements'].append(requirement)
                    if value != expected_value:
                        result['errors'].append(issue('VALUE_OR_PRESERVATION_MISMATCH',
                            'Requested, derived or preserved value differs.', member=member,
                            identity=list(key), field=field))
        automatic=anticipated_translations(model,snapshot,original,environment,now)
        if automatic:
            result['anticipated_persisted_rows']={TL:automatic}
            for row in automatic:
                key=identity(TL,row)
                for field in CONTRACT['members'][TL]:
                    result['requirements'].append(dict(id='MIS-'+object_digest([TL,key,field])[:24],
                        member=TL,identity=list(key),field=field,requested=None,expected=row[field],candidate=None,
                        status='AWAITING_SERVER_GENERATION',requirement_kind='source-qualified-system-effect'))
        elif snapshot.get('translation_verification') is None and any(identity(CODE,row) not in index(CODE,original[CODE]) for row in result['expected_rows'][CODE]):
            result['warnings']=[{'code':'TRANSLATION_VERIFICATION_UNQUALIFIED','message':'CREATE language evidence is absent; candidate-only comparison does not qualify generated rows or live submission.'}]
            result['unresolved_warnings']=result['warnings']
        result['row_counts'] = {m: len(v) for m, v in actual.items()}
    except (ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError, csv.Error) as exc:
        result['errors'].append(issue('SEMANTIC_VALIDATION', str(exc)))
    result['status'] = 'FAIL' if result['errors'] else 'PASS'
    return result


def equivalent(field, left, right):
    if field in {'StartDateActive', 'EndDateActive'}:
        return package_io.import_date(left) == package_io.import_date(right)
    return left == right


def anticipated_translations(model,snapshot,baseline,environment,now=None):
    profile=snapshot.get('translation_verification')
    if profile is None:return []  # Legacy evidence never qualifies unknown new TL rows.
    now=now or dt.datetime.now(dt.timezone.utc)
    checks=preflight(copy.deepcopy(model),snapshot,environment,now=now)
    if checks['status']!='ready_for_design_review':raise ValueError('Destination translation preflight is blocked.')
    if not any(r['operation']=='create' for r in checks['resolved_rows']):return []
    if not isinstance(profile,dict):raise ValueError('Malformed translation verification profile.')
    captured=dt.datetime.fromisoformat(profile['captured_at'])
    languages=profile.get('installed_languages',[])
    policy=package_io.ROOT/'references/generated-translations.json'
    refs=profile.get('source_refs')
    endpoint='/api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage'
    valid_refs=(isinstance(refs,list) and bool(refs) and all(
        isinstance(ref,dict) and set(ref)=={'path','sha256','endpoint','method'}
        and isinstance(ref['path'],str) and Path(ref['path']).is_absolute()
        and '..' not in Path(ref['path']).parts
        and isinstance(ref['sha256'],str) and re.fullmatch('[0-9a-f]{64}',ref['sha256'])
        and ref['endpoint']==endpoint and ref['method']=='GET' for ref in refs))
    if (profile.get('schema_version')!='mis-generated-translations-v1' or profile.get('complete') is not True
            or profile.get('environment')!=environment or captured.tzinfo is None
            or not 0 <= (now-captured).total_seconds() <= 3600
            or profile.get('policy_sha256')!=digest(policy)
            or not isinstance(languages,list) or not languages or len(languages)!=len(set(languages))
            or any(not isinstance(v,str) or not v.strip() or v!=v.strip() or len(v)>4 for v in languages)
            or not valid_refs):
        raise ValueError('Generated translation verification needs fresh complete environment-bound installed-language evidence and the exact reviewed policy.')
    selected=expectations(model,snapshot,baseline,environment,now)
    before=index(CODE,baseline[CODE]);result=[]
    for parent in selected[CODE]:
        if identity(CODE,parent) in before:continue
        for language in sorted(languages):
            row={field:'' for field in CONTRACT['members'][TL]}
            row.update({'FUN_APP_GENERIC_LOOKUP.'+k:parent[k] for k in package_io.KEY})
            row.update({k:parent[k] for k in ('LookupType','LookupCode','ViewApplicationId','Meaning','Description')})
            row.update(Language=language,ChangeSinceLastRefresh='N',
                       SourceLang={'kind':'installed-uniform-source-language','allowed':sorted(languages)})
            result.append(row)
    before_tl=index(TL,baseline[TL])
    if any(identity(TL,row) in before_tl for row in result):
        raise ValueError('New parent has unexpected pre-existing translation identity; refresh or resolve baseline consistency.')
    return result


def create_module_projection(snapshot, key):
    """The exported VO projects taxonomy ModuleId through the existing type."""
    parents = [row for row in snapshot['types']
               if row.get('LookupType') == key[0]
               and str(row.get('ViewApplicationId')) == key[2]]
    if len(parents) != 1 or not isinstance(parents[0].get('ModuleId'), str) or not parents[0]['ModuleId'].strip():
        raise ValueError('CREATE export ModuleId requires one exact parent type with a nonblank ModuleId in the bound reference snapshot.')
    provenance = json.loads((package_io.ROOT / 'references/module-export-projection.json').read_text())
    return parents[0]['ModuleId'], dict(provenance,
        parent_identity={'LookupType':key[0], 'ViewApplicationId':key[2]},
        parent_value=parents[0]['ModuleId'], snapshot_sha256=object_digest(snapshot))


def reconcile(model, snapshot, template, baseline, candidate, exported, environment, validation):
    result = dict(schema_version='mis-export-comparison-v1', task_code=TASK,
                  environment=environment, evidence_level='offline_export_comparison',
                  live_import_verified=False, errors=[], requirements=[],
                  candidate_sha256=digest(candidate), export_sha256=digest(exported),
                  unqualified_related_rows=[], concurrent_unrelated_rows=[])
    try:
        moment = dt.datetime.fromisoformat(validation['validated_at'])
        if moment.tzinfo is None or moment > dt.datetime.now(dt.timezone.utc):
            raise ValueError('Invalid prior validation time.')
        checked = validate_candidate(model, snapshot, template, baseline, candidate, environment, moment)
        if checked['status'] != 'PASS' or checked != validation:
            raise ValueError('Validation receipt differs from independent source-bound revalidation.')
        _, original, release, _ = read(baseline, environment)
        _, current, actual_release, export_xml = read(exported, environment)
        if release != actual_release or digest(exported) in {digest(baseline), digest(candidate)}:
            raise ValueError('Require a distinct same-release post-import export, not a baseline or candidate replay.')
        if export_xml.findtext('.//ProcessType') != 'EXPORT' or export_xml.findtext('.//ProcessStatus') != 'COMPLETED':
            raise ValueError('Comparison input must be a completed native export.')
        selected_keys = {identity(CODE, r) for r in checked['expected_rows'][CODE]}
        validation_requirements = {r['id']:r for r in checked['requirements']}
        for member in CONTRACT['members']:
            before, after = index(member, original[member]), index(member, current[member])
            submitted = index(member, checked['expected_rows'][member])
            # All pre-existing rows remain protected. Concurrent unrelated
            # additions are reported without pretending to own their values.
            expected = dict(before)
            expected.update(submitted)
            automatic=index(member,checked.get('anticipated_persisted_rows',{}).get(member,[]))
            expected.update(automatic)
            for key, wanted in expected.items():
                persisted = after.get(key)
                if persisted is None:
                    result['errors'].append(issue('MISSING_PERSISTED_ROW', 'Expected persisted row is absent.',
                                                 member=member, identity=list(key)))
                for field in CONTRACT['members'][member]:
                    requirement_id = 'MIS-' + object_digest([member, key, field])[:24]
                    validation_requirement = validation_requirements.get(requirement_id, {})
                    value = persisted[field] if persisted is not None else None
                    expected_value, projection = wanted[field], None
                    if member == CODE and key in submitted and key not in before and field == 'ModuleId':
                        expected_value, projection = create_module_projection(snapshot, key)
                    system_owned = field in AUDIT or field == 'UpdateStartDate'
                    language_predicate=member==TL and key in automatic and field=='SourceLang'
                    if language_predicate:
                        group=[after.get(k,{}).get('SourceLang') for k in automatic if k[:-1]==key[:-1]]
                        passed=(persisted is not None and isinstance(value,str) and bool(value.strip()) and value==value.strip() and len(value)<=4
                                and value in expected_value['allowed'] and len(set(group))==1)
                    else:
                        passed = persisted is not None and (system_owned or equivalent(field, expected_value, value))
                    row = dict(
                        id=requirement_id,
                        member=member, identity=list(key), field=field,
                        requested=validation_requirement.get('requested'),
                        candidate=submitted[key][field] if key in submitted else None,
                        expected=expected_value, persisted=value,
                        comparison=('system-managed' if system_owned else 'installed-uniform-system-language' if language_predicate and passed
                                    else 'parent-type-export-projection' if projection and passed
                                    else 'exact' if expected_value == value
                                    else 'date-only-equivalence' if passed else 'mismatch'),
                        status='NOT_APPLICABLE' if system_owned and persisted is not None else 'PASS' if passed else 'FAIL')
                    if system_owned:
                        row['disposition_reason'] = 'System audit or source-declared transient field; serialization was validated separately.'
                    if projection:
                        row['projection_evidence'] = projection
                    if key in automatic:
                        row['generation_evidence']={'policy_sha256':snapshot['translation_verification']['policy_sha256'],
                            'snapshot_sha256':object_digest(snapshot),'source_refs':snapshot['translation_verification']['source_refs']}
                    result['requirements'].append(row)
                    if not passed and persisted is not None:
                        result['errors'].append(issue('PERSISTED_VALUE_MISMATCH',
                            'Requested or preserved business value differs after export.',
                            member=member, identity=list(key), field=field))
            for key in set(after) - set(expected):
                related = member == TL and tuple(after[key]['FUN_APP_GENERIC_LOOKUP.' + k]
                                                for k in package_io.KEY) in selected_keys
                item = dict(member=member, identity=list(key))
                if related:
                    result['unqualified_related_rows'].append(item)
                    result['errors'].append(issue('UNQUALIFIED_RELATED_ROW',
                        'Additional related translation requires source-qualified interpretation; no expected values are inferred.', **item))
                else:
                    result['concurrent_unrelated_rows'].append(item)
        result['notes'] = [
            'PASS compares supplied native export values only. The governing tester must separately prove successful import and fresh export acquisition.',
            'Audit columns and UpdateStartDate are system-managed/transient; business fields and retained DFF/translation values remain protected.',
            'CREATE ModuleId is compared exactly with its source-qualified parent-type export projection; other undeclared blank-to-value changes remain invalid.']
        if checked.get('anticipated_persisted_rows'):
            result['scope_disclosures']=['Generated SourceLang is checked for installed-language membership and parent-row consistency; equality to the unobserved import-session language is not asserted.']
    except (ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError, csv.Error) as exc:
        result['errors'].append(issue('RECONCILIATION_INPUT', str(exc)))
    result['status'] = 'FAIL' if result['errors'] else 'PASS'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('validate', 'reconcile'))
    for name in ('input', 'snapshot', 'template', 'baseline', 'candidate', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--export', dest='exported', type=Path)
    parser.add_argument('--validation-report', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite a verification report.')
    if args.command == 'reconcile' and (not args.exported or not args.validation_report):
        parser.error('Reconciliation requires --export and --validation-report.')
    model, snapshot = [json.loads(p.read_text()) for p in (args.input, args.snapshot)]
    values = (model, snapshot, args.template, args.baseline, args.candidate)
    if args.command == 'validate':
        report = validate_candidate(*values, args.environment)
    else:
        report = reconcile(*values, args.exported, args.environment,
                           json.loads(args.validation_report.read_text()))
    if not args.dry_run:
        publish_json(args.output, report)
    print(json.dumps(dict(status=report['status'], error_count=len(report['errors']), errors=report['errors'],
                          requirements=len(report['requirements']), execution_authorized=False)))
    return 0 if report['status'] == 'PASS' else 2


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError, csv.Error):
        print(json.dumps(dict(status='FAIL', failure_class='input_validation',
                              message='Unreadable or invalid verification inputs; correct the selected source files.',
                              execution_authorized=False)))
        raise SystemExit(2)
