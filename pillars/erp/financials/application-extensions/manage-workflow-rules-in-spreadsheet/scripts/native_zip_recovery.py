"""Verify recorded approvals for historical native ZIP recoveries."""
from pathlib import Path
import rule_zip

SCOPE = rule_zip.RECOVERY_SCOPE
METHOD = 'fscr-native-output-recovery'


def project_path(path, project, area, native):
    path = Path(path).absolute()
    if '..' in path.parts or not path.is_relative_to(project / area):
        raise ValueError('Recovery paths must stay in the selected project area')
    return native.regular(path)


def authorize(proposal, approval, native):
    if (approval.get('decision') != 'approved' or not approval.get('approvedBy')
            or not approval.get('userAuthorization')
            or approval.get('authorizationScope') != SCOPE
            or approval.get('planSha256') != native.digest(proposal)
            or approval.get('environment') != proposal['environment']
            or approval.get('targetOrigin') != proposal['targetOrigin']):
        raise PermissionError('Explicit approval of this exact additional packaging recovery route is required')


def authorization_record(proposal, approval, native):
    return {'scope': SCOPE, 'targetKind': 'test', 'environment': proposal['environment'],
            'workflowCode': proposal['workflowCode'], 'zip_sha256': proposal['zipSha256'],
            'recoveryPlanSha256': native.digest(proposal), 'authorizedBy': approval['approvedBy'],
            'userAuthorization': approval['userAuthorization']}


def verify_handoff(ready, zip_path, candidate, template, environment, workflow):
    native = workflow.load_module('recovery_native', workflow.NATIVE)
    result_path = native.regular(ready['packagingRecoveryResult'])
    result = workflow.contract.read_json(result_path)
    proposal = workflow.contract.read_json(native.regular(result['planPath']))
    approval_path = native.regular(result['approvalPath'])
    approval = workflow.contract.read_json(approval_path)
    authorize(proposal, approval, native)
    project = Path(proposal['projectRoot'])
    project_path(result_path, project, 'exports', native)
    project_path(result['planPath'], project, 'artifacts', native)
    project_path(approval_path, project, 'artifacts', native)
    if (result.get('status') != 'verified_packaging_recovery'
            or result.get('packagingMethod') != METHOD
            or result.get('nativeGeneratorCompleted') is not False
            or result.get('planSha256') != native.digest(proposal)
            or result.get('approvalSha256') != native.sha(approval_path)
            or result.get('environment') != environment
            or result.get('zipPath') != str(Path(zip_path).absolute())
            or result.get('zipSha256') != workflow.contract.sha(zip_path)
            or result.get('zipSha256') != proposal['zipSha256']
            or result.get('candidateSha256') != workflow.contract.sha(candidate)
            or result.get('templateSha256') != workflow.contract.sha(template)
            or ready.get('targetOrigin') != proposal['targetOrigin']):
        raise ValueError('Recovery handoff must bind verified ZIP, unchanged rules and explicit route authorization')
    return {'packagingMethod': METHOD, 'nativeGeneratorCompleted': False,
            'recoveryResultSha256': native.sha(result_path), 'recoveryPlanSha256': native.digest(proposal),
            'packagingRecoveryAuthorization': authorization_record(proposal, approval, native)}
