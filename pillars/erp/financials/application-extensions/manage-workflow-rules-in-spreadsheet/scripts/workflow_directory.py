"""Versioned workflow registrations, without loading product packages."""
from pathlib import PurePosixPath
import re


FIELDS = {'workflowCode', 'name', 'allowedOriginatingTaskCodes', 'defaultOriginatingTaskCode',
          'aliases', 'profile', 'ownerTeam', 'reviewers', 'securityTask', 'preparation'}


def validate(data):
    if (not isinstance(data, dict) or set(data) != {'schemaVersion', 'workflows'}
            or type(data['schemaVersion']) is not int or data['schemaVersion'] != 1
            or not isinstance(data['workflows'], list) or not data['workflows']):
        raise ValueError('Workflow directory requires schemaVersion 1 and a nonempty workflows list')
    codes, profiles, phrases = set(), set(), {}
    for entry in data['workflows']:
        if not isinstance(entry, dict) or set(entry) != FIELDS:
            raise ValueError('Workflow registration has missing or unknown fields')
        for key in ('workflowCode', 'name', 'ownerTeam', 'defaultOriginatingTaskCode'):
            if not isinstance(entry[key], str) or not entry[key].strip():
                raise ValueError('Workflow registration requires ' + key)
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', entry['workflowCode']):
            raise ValueError('Workflow registration requires an exact workflow code')
        for key in ('allowedOriginatingTaskCodes', 'aliases', 'reviewers'):
            values = entry[key]
            if (not isinstance(values, list) or not values
                    or any(not isinstance(v, str) or not v.strip() for v in values)
                    or len(set(values)) != len(values)):
                raise ValueError('Workflow ' + key + ' must be a nonempty unique string list')
        if (any(not re.fullmatch(r'[A-Z][A-Z0-9_]+', c) for c in entry['allowedOriginatingTaskCodes'])
                or entry['defaultOriginatingTaskCode'] not in entry['allowedOriginatingTaskCodes']):
            raise ValueError('Workflow default must belong to its explicit FSM task allowlist')
        for key in ('profile', 'securityTask'):
            value = entry[key]
            if (not isinstance(value, str) or not value or '\\' in value
                    or PurePosixPath(value).is_absolute() or '..' in PurePosixPath(value).parts
                    or str(PurePosixPath(value)) != value):
                raise ValueError('Workflow ' + key + ' must be a normalized repository-relative path')
        if not entry['securityTask'].endswith('/references/security-requirements.json'):
            raise ValueError('Workflow securityTask must reference task security requirements')
        if entry['workflowCode'] in codes or entry['profile'] in profiles:
            raise ValueError('Workflow identity and profile require exactly one registration')
        codes.add(entry['workflowCode'])
        profiles.add(entry['profile'])
        for phrase in [entry['workflowCode'], entry['name'], *entry['aliases']]:
            phrase = phrase.casefold().strip()
            if phrase in phrases and phrases[phrase] != entry['workflowCode']:
                raise ValueError('Workflow selection phrase belongs to multiple registrations')
            phrases[phrase] = entry['workflowCode']
        preparation = entry['preparation']
        if (not isinstance(preparation, dict) or set(preparation) != {'assisted', 'limitations'}
                or preparation['assisted'] not in ('bounded', 'unsupported')
                or not isinstance(preparation['limitations'], str) or not preparation['limitations'].strip()):
            raise ValueError('Workflow preparation must declare adapter coverage and limitations')
    return data['workflows']


def main():
    """Check every registration and package independently of runtime selection."""
    import json
    import sys
    import workflow_selection as selection
    try:
        entries = selection.directory_entries()
        for entry in entries:
            folder = selection.ROOT / entry['profile']
            selection.basic_template(folder)
            for task in entry['allowedOriginatingTaskCodes']:
                selection.load_profile(folder, task)
        print(json.dumps({'status': 'passed', 'workflows': len(entries),
                          'scope': 'registrations, package navigation, templates and task security'}))
        return 0
    except (ValueError, OSError, KeyError) as error:
        print(json.dumps({'status': 'failed', 'failureClass': 'catalog_or_metadata_mismatch',
                          'message': str(error)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
