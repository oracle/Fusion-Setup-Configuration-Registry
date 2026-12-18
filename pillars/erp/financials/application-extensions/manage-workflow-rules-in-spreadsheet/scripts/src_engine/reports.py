"""Derived coverage summaries; never turn declarations into native evidence."""
from .capabilities import ASSESSOR_VERSION

OPERATIONS = ('authoring', 'nativePreparation', 'nativeImport', 'savedWorkbookVerification', 'exportComparison', 'nativeExportComparison', 'deployment')


def summarize(assessments):
    rows = []
    for report in assessments:
        rows.append({'workflowCode': report['workflowCode'], 'templateSha256': report['templateSha256'],
                     'contractSha256': report['contractSha256'],
                     'requestedFeatures': report['requestedFeatures'],
                     'operations': {key: report['operations'][key]['status'] for key in OPERATIONS},
                     'diagnostics': report['diagnostics'], 'evidence': report['evidence']})
    if len({row['workflowCode'] for row in rows}) != len(rows):
        raise ValueError('Capability report requires one document per selected workflow')
    return {'schemaVersion': 1, 'assessorVersion': ASSESSOR_VERSION,
            'scope': 'requested documents and current local implementation coverage',
            'workflowCount': len(rows), 'workflows': rows,
            'nativeQualification': 'not_assessed', 'targetQualification': 'not_assessed'}


def markdown(report):
    lines = ['# SRC policy capability report', '', report['scope'] + '.', '',
             '| Workflow | Authoring | JSON preparation | Desktop import | Saved cells | Direct ZIP comparison | Native producer comparison | Deployment |',
             '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for row in report['workflows']:
        lines.append('| ' + row['workflowCode'] + ' | ' + ' | '.join(row['operations'][key] for key in OPERATIONS) + ' |')
    lines += ['', 'Eligibility is implementation coverage for the supplied document. Native Excel and target qualification are not assessed.']
    for row in report['workflows']:
        for diagnostic in row['diagnostics']:
            message = diagnostic['message'].replace('\n', ' ')
            lines += ['', '- ' + row['workflowCode'] + ' / ' + diagnostic['operation'] + ': ' + diagnostic['code'] + ' — ' + message]
    return '\n'.join(lines) + '\n'


def qualification_markdown(report):
    lines = ['# SRC recorded qualification report', '', report['scope'] + '.', '',
             '| Workflow | Platform | Recorded native result | Current saved cells | Verified packages |',
             '| --- | --- | --- | --- | --- |']
    for row in report['cases']:
        observation = row['nativeObservation']
        lines.append('| ' + ' | '.join([row['workflowCode'], observation['platform'], observation['status'],
                                       row['savedWorkbook']['status'], str(len(row['packages']))]) + ' |')
    for row in report['cases']:
        observation = row['nativeObservation']
        lines += ['', '## ' + row['workflowCode'], '', '- Features: ' + ', '.join(row['requestedFeatures']),
                  '- Execution implementation: `' + observation['executionImplementationSha256'] + '`.']
    lines += ['', 'Current verification implementation: `' + report['verificationImplementationSha256'] + '`.', '',
              'Target qualification: not assessed. Deployment readiness: false.']
    lines += ['', *['- ' + item for item in report['limitations']]]
    return '\n'.join(lines) + '\n'
