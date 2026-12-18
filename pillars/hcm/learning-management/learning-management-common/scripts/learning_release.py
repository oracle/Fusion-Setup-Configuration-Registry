#!/usr/bin/env python3
"""Derive Learning routing and delivery coverage from the REST/release map."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

LEARNING = Path(__file__).resolve().parents[2]
ROOT = LEARNING.parents[2]
POLICY = LEARNING / 'learning-management-common/references/rest-release-map.json'
ENVIRONMENT_SCRIPT = Path(__file__).with_name('learning_environment_version.py')


def release_number(value):
    """Compare application releases numerically, never REST path versions."""
    if not isinstance(value, str):
        raise ValueError('A numeric FA application release version is required.')
    short = re.fullmatch(r'(\d{2})\.(01|04|07|10)', value.strip())
    full = re.fullmatch(r'\d+\.\d+\.(\d{2})\.(01|04|07|10)\.\d+(?:\.\d+)*', value.strip())
    match = full or short
    if not match:
        raise ValueError('Unrecognized FA application release version; do not use a REST path version.')
    return tuple(map(int, match.groups()))


def pod_release(details):
    if not isinstance(details, dict):
        raise ValueError('Pod release has not been verified.')
    version = release_number(details.get('releaseVersion'))
    name = details.get('releaseName')
    if name is not None:
        label = re.fullmatch(r'(\d{2})([A-D])', name.strip()) if isinstance(name, str) else None
        if not label or (int(label[1]), 1 + 3 * ('ABCD'.index(label[2]))) != version:
            raise ValueError('Pod release name and version are invalid or inconsistent; refresh Environment Information.')
    return version


def load_policy():
    data = json.loads(POLICY.read_text(encoding='utf-8'))
    release_number(data['default_minimum_release'])
    for value in data['rest_minimum_releases'].values():
        release_number(value)
    ids = [entry['skill_id'] for entry in data['skills']]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Learning REST/release map has missing or duplicate skill identities.')
    for entry in data['skills']:
        path = (LEARNING / entry['manifest']).resolve()
        if not path.is_relative_to(LEARNING) or path.name != 'SKILL.md' or not path.is_file():
            raise ValueError('Learning REST/release map has an invalid skill route.')
    return data


def minimum_release(entry, policy):
    values = [policy['default_minimum_release']]
    values.extend(policy['rest_minimum_releases'].get(resource, policy['default_minimum_release'])
                  for resource in entry['rest_resources'])
    return max(values, key=release_number)


def delivery_map(details=None, *, skill_ids=None, rest_resources=None, policy=None):
    """Eligibility only; each owning workflow still verifies the operation."""
    policy = policy or load_policy()
    entries = policy['skills'] + policy.get('additional_capabilities', [])
    if skill_ids:
        known = {entry['skill_id'] for entry in policy['skills']}
        if set(skill_ids) - known:
            raise ValueError('Selected skill is not registered in the Learning REST/release map.')
        entries = [entry for entry in entries if entry['skill_id'] in skill_ids]
    if rest_resources:
        if any(not isinstance(r, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', r) for r in rest_resources):
            raise ValueError('Use exact REST collection names, without paths or query parameters.')
        # Selected resources are additional checks, not a way to lower a skill's floor.
        if not skill_ids:
            entries = [entry for entry in entries
                       if set(entry['rest_resources']) & set(rest_resources)]
        covered = {resource for entry in entries for resource in entry['rest_resources']}
        entries += [{'name': resource, 'skill_id': None, 'manifest': None,
                     'rest_resources': [resource]} for resource in dict.fromkeys(rest_resources)
                    if resource not in covered]
    reason = None
    try:
        current = pod_release(details)
    except ValueError as error:
        current, reason = None, str(error)
    rows = []
    for entry in entries:
        minimum = minimum_release(entry, policy)
        status = ('unverified' if current is None else
                  'eligible' if current >= release_number(minimum) else 'unsupported')
        route = entry.get('manifest')
        rows.append({'name': entry['name'], 'skillId': entry['skill_id'],
            'skillManifest': route, 'restResources': entry['rest_resources'],
            'minimumPodRelease': minimum, 'releaseStatus': status,
            'nextAction': (reason if status == 'unverified' else
                f'Requires FA pod {minimum} or newer; continue independent compatible work.' if status == 'unsupported' else
                'Continue through the owning skill and its operation-specific readiness checks.' if route else
                'REST release requirement is met; resolve an owning operation contract before execution.'),
            'executionAuthorized': False})
    return {'source': 'rest-release-map.json', 'environment_version_details': details or {},
            'normalizedPodRelease': f'{current[0]:02}.{current[1]:02}' if current else None,
            'releaseVerification': 'comparable' if current else 'unverified',
            'verificationMessage': reason, 'deliveryMap': rows,
            'externalMutation': False}


def environment_provider():
    name = '_learning_environment_version'
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ENVIRONMENT_SCRIPT)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def current_delivery_map(properties=None, *, skill_ids=None, rest_resources=None,
                         timeout=30, open_browser=True, provider=None):
    """Select the Environment Information skill; fetch once for this decision."""
    provider = provider or environment_provider()
    # Validate selected routes before authentication or any external call.
    delivery_map(skill_ids=skill_ids, rest_resources=rest_resources)
    import learning_security
    core = learning_security.CorePropertiesGuard(provider.core_provider())
    evidence = provider.read_environment_version(
        properties or provider.DEFAULT_PROPERTIES, timeout=timeout, open_browser=open_browser, core=core)
    result = delivery_map(evidence['environment_version_details'],
                          skill_ids=skill_ids, rest_resources=rest_resources)
    result.update({key: evidence[key] for key in ('environmentOrigin', 'observedAt', 'sourceSkill')})
    if result['releaseVerification'] == 'comparable':
        result['releaseVerification'] = 'verified'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--live', action='store_true', help='Read current pod version via Environment Information.')
    mode.add_argument('--release-version', help='Offline/supplied application version; performs no lookup.')
    mode.add_argument('--dry-run', action='store_true', help='Plan the version lookup without authentication.')
    parser.add_argument('--release-name', help='Optional supplied release name, checked against the numeric version.')
    parser.add_argument('--properties', type=Path)
    parser.add_argument('--skill', action='append', dest='skill_ids')
    parser.add_argument('--rest-resource', action='append', dest='rest_resources')
    parser.add_argument('--timeout', type=int, default=30)
    parser.add_argument('--no-open-browser', action='store_true')
    args = parser.parse_args(argv)
    if args.release_name and not args.release_version:
        parser.error('--release-name requires --release-version; live release names come from the API.')
    try:
        if args.live:
            result = current_delivery_map(args.properties, skill_ids=args.skill_ids,
                rest_resources=args.rest_resources, timeout=args.timeout,
                open_browser=not args.no_open_browser)
            result['evidenceMode'] = 'live'
        else:
            details = {'releaseVersion': args.release_version} if args.release_version else None
            if args.release_name:
                details['releaseName'] = args.release_name
            result = delivery_map(details, skill_ids=args.skill_ids, rest_resources=args.rest_resources)
            result['evidenceMode'] = 'supplied_not_live_verified' if details else 'not_observed'
            if args.dry_run:
                provider = environment_provider()
                result['requestPlan'] = provider.request_plan(args.properties or provider.DEFAULT_PROPERTIES)
        print(json.dumps(result, indent=2))
        return 2 if (args.skill_ids or args.rest_resources) and any(
            row['releaseStatus'] != 'eligible' for row in result['deliveryMap']) else 0
    except Exception as error:
        print(json.dumps({'status': 'unverified',
            'failureClass': getattr(error, 'failure_class', 'input_validation'),
            'message': str(error) if isinstance(error, ValueError) else 'Pod release could not be verified.',
            'externalMutation': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
