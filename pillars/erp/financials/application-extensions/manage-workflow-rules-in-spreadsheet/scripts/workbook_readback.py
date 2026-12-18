"""Compatibility facade for independent contract-driven SRC workbook verification."""
import hashlib
import src_contract as contract
from src_engine.workbook import column, column_number
from src_engine.provenance import implementation_evidence

VALIDATION_POLICY = 'src-policy-readback-v1'


def verify(path, draft, original):
    """SRC content validation; macro binary equality is diagnostic, not a gate."""
    parts = contract.read_office(path)
    source = contract.read_office(original)
    for package in (parts, source):
        if not package.get('xl/vbaProject.bin'):
            raise ValueError('SRC workbook requires a nonempty VBA payload')
    template = contract.workbook(original)
    if (template['Workflow Configuration']['cells'].get('B2') != draft['workflowName']
            or template['SRCTemplateVersionDetails']['cells'].get('B1') != draft['templateVersion']):
        raise ValueError('Pinned template identity differs from candidate')
    result = verify_cells(path, draft, contract.metadata(original))
    return {**result, 'scope': 'SRC template identity and policy rule readback',
            'engineImplementationSha256': implementation_evidence()['sha256'],
            'validationPolicy': VALIDATION_POLICY, 'templateIdentityVerified': True,
            'vbaIntegrityVerified': False, 'macroPayloadPresent': True,
            'vbaBinaryComparison': {
                'status': 'matched' if parts['xl/vbaProject.bin'] == source['xl/vbaProject.bin'] else 'different',
                'enforcement': 'informational',
                'sourceSha256': hashlib.sha256(source['xl/vbaProject.bin']).hexdigest(),
                'savedSha256': hashlib.sha256(parts['xl/vbaProject.bin']).hexdigest()}}


def verify_cells(path, draft, original_metadata=None):
    from src_engine.workbook import verify_cells as verify_content
    sheets = contract.workbook(path)
    parts = contract.read_office(path)
    if sheets['SRCTemplateVersionDetails']['cells']['B1'] != draft['templateVersion']:
        raise ValueError('Saved template version mismatch')
    if sheets['Workflow Configuration']['cells']['B2'] != draft['workflowName']:
        raise ValueError('Saved workflow identity mismatch')
    return verify_content(path, draft, original_metadata or contract.metadata(path), sheets, parts)


def verify_flat_cells(path, draft, metadata, sheets, parts):
    from src_engine.workbook import verify_cells as verify_content
    return verify_content(path, draft, metadata, sheets, parts)
