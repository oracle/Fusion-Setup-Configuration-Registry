"""Bounded, local SRC archive validation; never extracts or executes members."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile
import io

from src_contract import parse_json, decode_json_bytes, read_office, workbook

PLACEHOLDER_MARKER = b'FSCR_PLACEHOLDER_NOT_FOR_UPLOAD'
RECOVERY_MARKER_PREFIX = b'FSCR_NATIVE_OUTPUT_ZIP_RECOVERY_'
RECOVERY_MARKER = RECOVERY_MARKER_PREFIX + b'V1'
RECOVERY_SCOPE = 'native-output-zip-recovery-and-confirmed-deployment'
MAX_ZIP_BYTES = 100 * 1024 * 1024


def bounded_zip_digest(path, *, check_ancestors=False):
    """Reject unsafe/oversized inputs before reading, and bound reads if a file grows."""
    path = Path(path)
    if (path.is_symlink() or check_ancestors and any(p.is_symlink() for p in path.parents) or not path.is_file()
            or path.suffix.lower() != '.zip'):
        raise ValueError('Supply a regular local ZIP without symlink ancestors')
    if path.stat().st_size > MAX_ZIP_BYTES:
        raise ValueError('ZIP exceeds 100 MiB limit')
    digest, total = hashlib.sha256(), 0
    with path.open('rb') as stream:
        while chunk := stream.read(65536):
            total += len(chunk)
            if total > MAX_ZIP_BYTES:
                raise ValueError('ZIP exceeds 100 MiB limit')
            digest.update(chunk)
    return digest.hexdigest()


def inspect_prepared(path, environment, workflow_code, reviewer):
    """Derive the manual ZIP contract locally; no SOP or native-history dependency."""
    path = Path(path)
    initial_hash = bounded_zip_digest(path, check_ancestors=True)
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) != 2:
            raise ValueError('Prepared ZIP requires exactly one XLSM and one JSON')
        js = [item for item in entries if item.filename.lower().endswith('.json')]
        books = [item for item in entries if item.filename.lower().endswith('.xlsm')]
        if len(js) != 1 or len(books) != 1:
            raise ValueError('Prepared ZIP requires exactly one XLSM and one JSON')
        item = js[0]
        if item.file_size > 10_000_000 or item.file_size > max(1, item.compress_size) * 200 or item.flag_bits & 1:
            raise ValueError('Prepared rules JSON exceeds inspection limits or is encrypted')
        rules = parse_json(decode_json_bytes(archive.read(item)))
        if not isinstance(rules, dict) or not isinstance(rules.get('templateVersion'), str):
            raise ValueError('Prepared JSON requires workflow/template identity')
        reviewed = {'workflowCode': workflow_code, 'templateVersion': rules['templateVersion'],
                    'reviewed': True, 'xlsm_member': books[0].filename, 'json_member': item.filename}
    validation = validate(path, reviewed, environment, workflow_code, reviewer)
    if validation['zip_sha256'] != initial_hash:
        raise ValueError('ZIP changed during contract discovery')
    with zipfile.ZipFile(path) as archive:
        content = archive.read(reviewed['xlsm_member'])
    parts = read_office(io.BytesIO(content))
    if not parts.get('xl/vbaProject.bin'):
        raise ValueError('Prepared workbook requires its native macro payload')
    sheets = workbook(io.BytesIO(content))
    if (sheets.get('Workflow Configuration', {}).get('cells', {}).get('B2') != workflow_code
            or sheets.get('SRCTemplateVersionDetails', {}).get('cells', {}).get('B1') != rules['templateVersion']):
        raise ValueError('Prepared workbook and JSON workflow/template identity differ')
    if bounded_zip_digest(path) != initial_hash:
        raise ValueError('ZIP changed during workbook inspection')
    validation.update(workbookIdentityVerified=True,
                      checks=validation['checks'] + ', embedded workbook identity and macro presence')
    return {'templateContract': reviewed, 'uploadValidationEvidence': validation,
            'status': 'passed', 'entryMode': 'prepared-zip', 'zipSha256': initial_hash,
            'workflowCode': workflow_code, 'environment': environment,
            'semanticRoundTripVerified': False,
            'businessValidation': 'pending_ess'}


def validate(path, contract, environment, workflow_code, reviewer):
    path = Path(path)
    before = bounded_zip_digest(path)
    if (not isinstance(workflow_code, str) or not workflow_code.strip()
            or contract.get("workflowCode") != workflow_code
            or not isinstance(contract.get("templateVersion"), str) or not contract['templateVersion'].strip()
            or not reviewer or contract.get("reviewed") is not True):
        raise ValueError("Require reviewed template contract, matching workflow and reviewer")
    expected = [contract.get("xlsm_member"), contract.get("json_member")]
    if (not all(isinstance(x, str) and x for x in expected)
            or not expected[0].lower().endswith(".xlsm")
            or not expected[1].lower().endswith(".json")):
        raise ValueError("Template contract must name XLSM and JSON members")
    exception = contract.get("placeholderTestException")
    recovery = contract.get('packagingRecoveryAuthorization')
    try:
        with zipfile.ZipFile(path) as archive:
            prepared_packaging = archive.comment == b'FSCR-reviewed-workbook-prepared-json-v1'
            if archive.comment.startswith(PLACEHOLDER_MARKER):
                if not exception:
                    raise ValueError('Placeholder package is preview-only; replace it with a verified native workbook/JSON ZIP before upload')
                if (not isinstance(exception, dict)
                        or exception.get('zip_sha256') != before
                        or exception.get('environment') != environment
                        or exception.get('workflowCode') != workflow_code
                        or exception.get('scope') != 'upload_and_attach_only'
                        or any(not isinstance(exception.get(k), str) or not exception[k].strip()
                               for k in ('runId', 'authorizedBy', 'userAuthorization', 'reason'))):
                    raise ValueError('Placeholder exception must bind explicit user authorization, run, environment, workflow and exact ZIP; upload/attachment only')
            elif exception is not None:
                raise ValueError('Placeholder exception supplied for an unmarked archive')
            if archive.comment.startswith(RECOVERY_MARKER_PREFIX):
                if archive.comment != RECOVERY_MARKER:
                    raise ValueError('Unsupported recovery archive marker version')
                if (not isinstance(recovery, dict) or exception is not None
                        or recovery.get('scope') != RECOVERY_SCOPE
                        or recovery.get('targetKind') != 'test'
                        or recovery.get('zip_sha256') != before
                        or recovery.get('environment') != environment
                        or recovery.get('workflowCode') != workflow_code
                        or any(not isinstance(recovery.get(key), str) or not recovery[key].strip()
                               for key in ('recoveryPlanSha256', 'authorizedBy', 'userAuthorization'))):
                    raise ValueError('Recovery package requires explicit authorization of the additional packaging route')
            elif recovery is not None:
                raise ValueError('Recovery authorization supplied for an unmarked archive')
            entries = archive.infolist()
            if not entries or len(entries) > 100:
                raise ValueError("Require 1–100 archive members")
            names, total = set(), 0
            for entry in entries:
                name = entry.filename
                parts = PurePosixPath(name).parts
                if (name in names or "\\" in name or ":" in name or name.startswith("/")
                        or ".." in parts or "\x00" in name or entry.flag_bits & 1
                        or stat.S_ISLNK(entry.external_attr >> 16)):
                    raise ValueError("Unsafe, duplicate or encrypted ZIP member")
                names.add(name)
                if (entry.file_size > 50 * 1024 * 1024
                        or entry.file_size > max(1, entry.compress_size) * 200):
                    raise ValueError("Member exceeds size or compression ratio limit")
                with archive.open(entry) as stream:
                    data = bytearray()
                    count = 0
                    while chunk := stream.read(65536):
                        count += len(chunk)
                        total += len(chunk)
                        if count > 50 * 1024 * 1024 or total > 100 * 1024 * 1024:
                            raise ValueError("Expanded ZIP exceeds limits")
                        if name == expected[1]:
                            data.extend(chunk)
                    if name in expected and count == 0:
                        raise ValueError("Required member is empty")
                    if name == expected[1]:
                        encoding = 'utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
                        rules = parse_json(data.decode(encoding))
                        if (not isinstance(rules, dict)
                                or rules.get('workflowName') != workflow_code
                                or rules.get('templateVersion') != contract['templateVersion']):
                            raise ValueError('Embedded SRC JSON workflow/template identity does not match the reviewed contract')
            if not set(expected).issubset(names):
                raise ValueError("Missing template XLSM or JSON member")
    except (zipfile.BadZipFile, RuntimeError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid ZIP, CRC or JSON content") from exc
    if bounded_zip_digest(path) != before:
        raise ValueError("ZIP changed during validation")
    result = {"status": "validated", "environment": environment, "workflowCode": workflow_code,
            "zip_sha256": before, "size": path.stat().st_size,
            "templateVersion": contract["templateVersion"], "reviewer": reviewer,
            "embeddedIdentityVerified": True,
            "checks": "bounded structure, CRC, expected members, unique JSON keys and embedded workflow/template identity",
            "business_validation": "pending_ess"}
    if prepared_packaging:
        result.update(packagingMethod='reviewed-workbook-prepared-json', nativeGeneratorCompleted=False)
    if exception:
        result.update(placeholderTestException=exception, nativeWorkbookVerified=False,
                      essSubmissionAllowed=False, business_validation='not_performed_test_upload_only')
    if recovery:
        result.update(packagingMethod='fscr-native-output-recovery', nativeGeneratorCompleted=False,
                      packagingRecoveryAuthorized=True, recoveryPlanSha256=recovery['recoveryPlanSha256'])
    return result
