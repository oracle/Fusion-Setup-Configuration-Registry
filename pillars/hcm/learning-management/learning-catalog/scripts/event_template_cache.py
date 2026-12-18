"""Blank Events template cache. Owners refresh/qualify; Learning renders intake workbooks.

Callbacks are trusted workflow adapters, not values supplied in a workbook.
Never caches filled inputs, API credentials, or load approvals.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from catalog_access import binding, fingerprint, validate_envelope
from community_create_handoff import REPO

SOURCES = ('registration', 'ucm_template', 'describe', 'lookups', 'business_rules')
RULE_FILES = (
    'pillars/hcm/learning-management/learning-catalog/scripts/artifact_intake_template.cjs',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_contract.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_reference_metadata.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/existing-event-updates.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_fields.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_plan.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_capabilities.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_operation_qualification.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_qualification_collect.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_acceptance.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_maintenance_journal.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_update_handoff.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_runtime.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_read_client.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_activation.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/read-performance.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_related_materials.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_material_client.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_extra_settings.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/related-materials-and-notifications.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_detail_references.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_detail_readiness.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_reference_choices.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_media.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_media_client.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_media_reads.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/scripts/event_rest_client.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/event-details-and-media.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_generation.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_generation_client.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/generate-descriptive-text.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_detail_fields.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/catalog_audience_reads.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_intake_rows.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_template_renderer.py',
    'pillars/hcm/learning-management/learning-resources/scripts/supplier_search.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_activity_policies.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_audience.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_resources.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_policy_mappings.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_live_values.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_intake.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_guided_intake.py',
    'pillars/hcm/learning-management/learning-catalog/scripts/event_workbook.py',
    'pillars/hcm/learning-management/learning-catalog/manage-events/SKILL.md',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/guided-creation-intake.md',
    'pillars/hcm/learning-management/learning-catalog/manage-events/references/resources-and-activity-policies.md',
    'pillars/hcm/learning-management/learning-catalog/scripts/artifact_intake_template.cjs',
)


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def observe(request, refresh, *, now=None):
    """Always invoke fresh owner reads, including on a potential cache hit."""
    evidence = refresh(request)
    if not validate_envelope(request, evidence, now):
        raise ValueError('EVT-TEMPLATE-CACHE: missing, expired or mismatched live evidence')
    sources = evidence.get('sources', {})
    if any(not isinstance(sources.get(k), dict) or sources[k].get('status') != 'verified'
           or not sources[k].get('fingerprint') for k in SOURCES):
        raise ValueError('EVT-TEMPLATE-CACHE: complete registration/template/Describe/LOV/rule checks required')
    return evidence, {**{k:sources[k]['fingerprint'] for k in SOURCES},
                      'local_rules': fingerprint({p:file_hash(REPO/p) for p in RULE_FILES})}


def blank_workbook(path, spec):
    """Re-read exported XLSX; a populated example must never enter this cache."""
    from community_create_handoff import shared
    reader = shared('event_cache_xlsx_reader', 'core/data-loader/scripts/xlsx_sample_workbook.py')
    book = reader._read_workbook(Path(path))
    if set(book.sheetnames) != {s['title'] for s in spec['sheets']} | {'Instructions'}:
        raise ValueError('EVT-TEMPLATE-CACHE: unexpected workbook sheets')
    for sheet in spec['sheets']:
        rows = book.sheet(sheet['title']).rows
        if tuple(rows[0]) != tuple(f['name'] for f in sheet['fields']):
            raise ValueError('EVT-TEMPLATE-CACHE: exported headers differ')
        if any(v not in ('', None) for row in rows[3:] for v in row):
            raise ValueError('EVT-TEMPLATE-CACHE: only blank intake workbooks may be cached')


def prepare(request, project, output, *, refresh, qualify, rows=100, render=None,
            verify=blank_workbook, now=None):
    """Return a clean copy, or regenerate after a qualified contract change.

    refresh(request) returns current bound owner fingerprints. qualify(request,
    evidence, rows) returns the supported spec after metadata/rule reconciliation;
    it must raise for unsupported mappings. Neither is an approval mechanism.
    """
    if type(rows) is not int or not 1 <= rows <= 5000:
        raise ValueError('EVT-TEMPLATE-CACHE: invalid row count')
    project, output = Path(project).resolve(strict=True), Path(output).resolve()
    project.relative_to((REPO/'project').resolve())
    evidence, fingerprints = observe(request, refresh, now=now)
    target = {k:request[k] for k in ('environment','host','task','operation')}
    # Scope/visibility/provider choices may alter the applicable contract.
    target['request_fingerprint'] = binding(request)['request_fingerprint']
    revision = fingerprint({'target':target,'fingerprints':fingerprints,'rows':rows,'cache_version':1})
    directory = project/'artifacts/shared/event-template-cache'/fingerprint(target)/revision
    cached, manifest = directory/'blank.xlsx', directory/'manifest.json'
    if output.exists() or output.with_suffix(output.suffix+'.provenance.json').exists():
        raise ValueError('EVT-TEMPLATE-CACHE: choose a new deliverable path; preserve existing user files')
    reused = False
    if manifest.exists() and cached.exists():
        saved = json.loads(manifest.read_text(encoding='utf-8'))
        if (saved.get('fingerprints') != fingerprints or saved.get('target') != target
                or saved.get('workbook_sha256') != file_hash(cached)):
            raise ValueError('EVT-TEMPLATE-CACHE: cache integrity failure; reconcile without stale fallback')
        verify(cached, saved['spec'])
        reused = True
    else:
        spec = qualify(request, evidence, rows)
        if not isinstance(spec, dict) or spec.get('rows') != rows:
            raise ValueError('EVT-TEMPLATE-CACHE: current qualified template spec required')
        if render is None:
            from event_template_renderer import write_spec
            render = write_spec
        directory.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=directory.parent) as temporary:
            staged = Path(temporary)/'blank.xlsx'
            render(spec, staged)
            verify(staged, spec)
            saved = {'target':target,'fingerprints':fingerprints,'spec':spec,
                     'workbook_sha256':file_hash(staged),'created_at':datetime.now(timezone.utc).isoformat()}
            (Path(temporary)/'manifest.json').write_text(json.dumps(saved,indent=2),encoding='utf-8')
            # Exclusive directory creation prevents competing writers replacing a revision.
            directory.mkdir(exist_ok=False)
            shutil.copyfile(staged, cached)
            shutil.copyfile(Path(temporary)/'manifest.json',manifest)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('xb') as dest, cached.open('rb') as source:
        shutil.copyfileobj(source,dest)
    result = {'status':'reused' if reused else 'generated','target':target,'fingerprints':fingerprints,
              'checked_at':evidence['checked_at'],'revision':revision,'workbook_sha256':file_hash(output),
              'cache_manifest':str(manifest),'output':str(output)}
    output.with_suffix(output.suffix+'.provenance.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def check_returned(request, provenance, refresh, *, now=None):
    """Never modify a filled workbook. Drift requires reconciliation before load."""
    _, current = observe(request, refresh, now=now)
    target = {k:request[k] for k in ('environment','host','task','operation')}
    original = provenance.get('target', {})
    changed = [k for k in SOURCES + ('local_rules',) if current[k] != provenance.get('fingerprints',{}).get(k)]
    if any(original.get(k) != v for k,v in target.items()):
        changed.append('target')
    return {'status':'reconciliation_required' if changed else 'current','changed':changed,
            'write_authorized':False,'preserve_user_input':True}
