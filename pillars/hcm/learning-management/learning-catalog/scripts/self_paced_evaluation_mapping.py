"""Qualify an authored feedback mapping against confirmed publication and live metadata.

The public BO API omits MetadataOverride. This is an explicit source/publication
qualification, not a claim that persisted target URL/exclusion flags were read.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from catalog_access import fingerprint
from community_create_resolver import loader_fingerprint
from self_paced_workbook import section_contract


def read_file(project, path):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('SPL-EVALUATION-MAPPING: regular source file required')
    resolved = path.resolve(strict=True)
    resolved.relative_to(Path(project).resolve(strict=True))
    if resolved.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('SPL-EVALUATION-MAPPING: source exceeds bounded size')
    raw = resolved.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def qualify(project, source_dir, confirmation_path, request, schema, registration, describe, *, now=None):
    now = now or datetime.now(timezone.utc)
    directory = Path(source_dir)
    manifest, _ = read_file(project, directory / 'manifest.json')
    source, source_hash = read_file(project, directory / 'saved-preview.json')
    candidate, candidate_hash = read_file(project, directory / 'candidate.json')
    baseline, baseline_hash = read_file(project, directory / 'baseline.json')
    confirmation, confirmation_hash = read_file(project, confirmation_path)
    if (manifest.get('status') != 'source_staged_verified_unpublished' or manifest.get('apex_saved') is not True
            or manifest.get('saved_source_sha256') != source_hash
            or manifest.get('candidate_sha256') != candidate_hash
            or manifest.get('baseline_sha256') != baseline_hash
            or manifest.get('component') != 'learnerFeedback' or manifest.get('root') != 'learningSelfPacedItems'):
        raise ValueError('SPL-EVALUATION-MAPPING: complete verified source/candidate/backup hashes required')
    if (confirmation.get('source') != 'user_publication_confirmation'
            or confirmation.get('published_and_updated_attributes') is not True
            or not isinstance(confirmation.get('statement'), str) or not confirmation['statement'].strip()
            or confirmation.get('saved_source_sha256') != source_hash
            or confirmation.get('target') != {k: request[k] for k in ('environment', 'host', 'runbook_ref')}
            or datetime.fromisoformat(confirmation['recorded_at']) > now):
        raise ValueError('SPL-EVALUATION-MAPPING: exact-source target-bound user publication confirmation required')
    def normalize(document):
        value = json.loads(json.dumps(document))
        for rows in value['jsonPayload'].values():
            bo = rows[0]['hrc_dl_business_objects']
            meta = json.loads(bo['metadata_override'])
            for key in ('ExcludeInPayload', 'MandatoryOnCreate'):
                if isinstance(meta.get(key), str): meta[key] = sorted(meta[key].split(','))
            bo['metadata_override'] = meta
        return value
    if normalize(source) != normalize(candidate):
        raise ValueError('SPL-EVALUATION-MAPPING: saved source differs from approved complete candidate')
    records = source['jsonPayload']
    if (set(records) != set(baseline.get('jsonPayload', {}))
            or len(records) != manifest.get('component_count')):
        raise ValueError('SPL-EVALUATION-MAPPING: complete baseline/source hierarchy required')
    for name in records:
        if name != 'learnerFeedback' and records[name] != baseline['jsonPayload'][name]:
            raise ValueError('SPL-EVALUATION-MAPPING: unrelated source component changed')
    root = records['learningSelfPacedItems'][0]['hrc_dl_business_objects']
    child = records['learnerFeedback'][0]['hrc_dl_business_objects']
    if (str(root['business_object_id']) != str(schema.business_object_id)
            or str(root['business_object_id']) != str(registration.get('BusinessObjectId'))
            or str(child['business_object_id']) != str(manifest.get('component_id'))
            or str(child['parent_business_object_id']) != str(root['business_object_id'])
            or registration.get('ObjectType') != 'ADF_REST'
            or registration.get('BusObjTopDiscriminator') != 'learningSelfPacedItems'
            or registration.get('RestTopResource') != 'learningSelfPacedItems'):
        raise ValueError('SPL-EVALUATION-MAPPING: published source/target BO identities differ')
    published = datetime.fromisoformat(registration['LastUpdateDate'].replace('Z', '+00:00'))
    generated = datetime.fromisoformat(manifest['generation_timestamp'].replace('Z', '+00:00'))
    if not generated < published <= now:
        raise ValueError('SPL-EVALUATION-MAPPING: current target registration must postdate source staging')
    contract = section_contract(schema, describe)
    if set(records) != set(contract):
        raise ValueError('SPL-EVALUATION-MAPPING: current template hierarchy differs from source')
    for name, rows in records.items():
        bo = rows[0]['hrc_dl_business_objects']
        current = schema.components.get(name)
        if not current:
            if name == 'learningItemDFF' and contract[name]['actions'] == 'HEADER_ONLY': continue
            raise ValueError('SPL-EVALUATION-MAPPING: current component identity unavailable')
        if (str(current.get('BusinessObjectId')) != str(bo['business_object_id'])
                or (current.get('ParentBusObjFileDiscriminator') or None) != bo.get('parent_bus_obj_file_discriminator')):
            raise ValueError('SPL-EVALUATION-MAPPING: current component identity/parent differs')
    override = json.loads(child['metadata_override'])
    old = json.loads(baseline['jsonPayload']['learnerFeedback'][0]['hrc_dl_business_objects']['metadata_override'])
    if (override.get('SurrogateId') != 'feedbackId' or override.get('ParentId') != 'learningItemNumber'
            or any(old.get(k) != override.get(k) for k in old if k not in ('ObjectUserKeys', 'PatchUrl', 'ExcludeInPayload'))):
        raise ValueError('SPL-EVALUATION-MAPPING: source key or unrelated feedback mapping changed')
    for name, kind, reference in (('feedbackId', 'ORA_SURROGATE_KEY', 'LOCAL'),
                                  ('learningItemNumber', 'ORA_PARENT_SURROGATE_KEY', 'PARENT'),
                                  ('FeedbackRestKey', 'ORA_USER_KEY', None)):
        found = [a for a in schema.attributes['learnerFeedback'] if a.get('AttributeName') == name]
        if (len(found) != 1 or found[0].get('AttributeType') != kind
                or reference is not None and found[0].get('AttributeMapKeyReferenceType') != reference):
            raise ValueError('SPL-EVALUATION-MAPPING: published helper/key semantics differ')
    return {'override': override, 'basis': 'verified_full_source_user_publication_and_current_template',
            'saved_source_sha256': source_hash, 'confirmation_sha256': confirmation_hash,
            'registration_fingerprint': loader_fingerprint(schema, registration),
            'persisted_target_override_independently_observed': False,
            'runtime_acceptance': 'requires_single_approved_load_and_protected_readback'}
