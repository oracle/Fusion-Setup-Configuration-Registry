"""Assess requested SRC operations without making live or desktop calls."""
from .models import TemplateContract, ContractError
from .validation import validate_native
from .authoring import validate as validate_authoring
from .workbook import coverage as workbook_coverage
from .comparison import coverage as export_coverage
from .bindings import restrictions_for
from .validation import VOTES, actions_for_sheet
from .fyi import informational

ASSESSOR_VERSION = 'src-operation-coverage-v4.9'


def native_import_interface(meta, profile, document=None):
    """Source signature compatibility is separate from native execution proof."""
    matches = [item for item in (profile or {}).get('nativeImportInterfaces', [])
               if item.get('workflowName') == meta['workflowName']
               and item.get('templateVersion') == meta['templateVersion']
               and item.get('templateSha256') == meta['templateSha256']]
    result = {'evidenceStatus': 'not_run',
              'scope': 'programmatic import interface and requested action coverage' if document is not None
                       else 'programmatic import interface compatibility; inspect policy-specific restrictions',
              'requirements': ['Existing Excel trust and file-access prerequisites',
                               'Assisted handling of template dialogs', 'Actual import/save/readback evidence']}
    if len(matches) != 1:
        return {**result, 'status': 'unresolved',
                'reason': 'Require one reviewed native import interface for this exact template'}
    item = matches[0]
    if item.get('argumentCount') != 1 or item.get('interaction') != 'message-box':
        return {**result, 'status': 'unsupported', 'interface': item,
                'reason': 'Template import requires a file dialog or a different argument contract; the adapter passes one JSON text argument'}
    restrictions = [row for row in (profile or {}).get('nativeImportActionRestrictions', [])
                    if row['workflowName'] == meta['workflowName']
                    and row['templateVersion'] == meta['templateVersion']
                    and row['templateSha256'] == meta['templateSha256']]
    result.update(interface=item, unattendedVerified=False, policySpecificRestrictions=restrictions)
    if restrictions:
        declared = {value for sheet in meta['stages'] for action in actions_for_sheet(meta, sheet)
                    if action['alias'] == 'routing' for value in action.get('values', '').split(',')}
        unknown = [row['routing'] for row in restrictions if row['routing'] not in declared]
        if unknown:
            return {**result, 'status': 'unresolved',
                    'reason': 'Native import action restriction is not declared by this template: ' + ', '.join(unknown)}
    if document is not None:
        used = {rule['action'].get('routing') for stage in document['stageBlock'][0]['stages']
                for block in stage['ruleBlock'] for rule in block['approvalRules']}
        if any(informational(rule['action']) for stage in document['stageBlock'][0]['stages']
               for block in stage['ruleBlock'] for rule in block['approvalRules']):
            used.add('FYI')
        from .recipient_columns import supported, updates
        compensated = supported(meta) and bool(updates(document, meta))
        blockers = [row for row in restrictions if row['routing'] in used
                    and not (row['routing'] == 'Role' and compensated)]
        if compensated:
            result['desktopCorrections'] = ['Pinned Role assignee column correction after native import']
        if blockers:
            return {**result, 'status': 'unsupported', 'restrictionKind': 'action', 'blockers': blockers,
                    'reason': 'Template native import does not cover requested routing: '
                              + '; '.join(row['routing'] + ' — ' + row['reason'] for row in blockers)}
    return {**result, 'status': 'eligible'}


def extract_features(document, metadata=None):
    features, stages = set(), []
    datasets = {d['datasetName']: d for d in document.get('datasets', [])}
    def inspect(value, used):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in ('aggregateFunctionBlock', 'complexExpression', 'additionalOperator', 'currency', 'attributeType'):
                    used.add('conditions.' + key)
                inspect(child, used)
        elif isinstance(value, list):
            for child in value:
                inspect(child, used)
        elif isinstance(value, str):
            if value.startswith('Lists.'):
                used.add('lists.reference')
            if value.startswith('$'):
                used.add('datasets.reference')
    for stage in document.get('stageBlock', [{}])[0].get('stages', []):
        used = set()
        if stage.get('ruleBlock') and 'blockParticipant' in stage:
            used.add('blocks.parallel' if '(' in stage['blockParticipant'] else 'blocks.serial')
        for block in stage.get('ruleBlock', []):
            for rule in block.get('approvalRules', []):
                if informational(rule.get('action', {})):
                    used.add('action.FYI')
                for alias, value in rule.get('action', {}).items():
                    used.add('action.' + (value if alias == 'routing' else alias))
                    if alias in {'assignee', 'levels'} and value.startswith('$'):
                        ds = datasets[value[1:]]
                        kinds = {'approvalGroup', 'userName', 'role', 'levels'}
                        for row in ds['datasetRows']:
                            used.update('recipients.dataset.' + kind for kind in row['approver'].keys() & kinds)
                    elif alias == 'assignee':
                        attribute = metadata is not None and value in metadata['attributes']
                        used.add('recipients.attribute' if attribute else 'recipients.literal')
                if VOTES & rule.keys():
                    used.add('voting')
                if 'rulePriority' in rule:
                    used.add('priority.' + rule['rulePriority'])
                if not rule.get('conditions'):
                    used.add('conditions.unconditional')
                inspect(rule, used)
        stages.append({'sheetName': stage['sheetName'], 'requestedFeatures': sorted(used)})
        features.update(used)
    if document.get('datasets'):
        features.add('datasets')
    if document.get('lists'):
        features.add('lists')
    return sorted(features), stages


def assess(document, meta, product, profile=None):
    """Eligibility is separate from evidence that an operation actually ran."""
    compiled = TemplateContract.from_metadata(meta)
    operations = {'discovery': {'status': 'eligible', 'scope': 'registered source metadata only'}}
    diagnostics = []
    authored = None
    try:
        authored = validate_authoring(document, meta, product)
        operations['authoring'] = {'status': 'eligible', 'bindingGaps': authored['bindingGaps'],
                                   'metadataConflicts': authored['metadataConflicts'],
                                   'semanticValidationComplete': False}
    except (ValueError, KeyError, TypeError) as error:
        message = str(error)
        diagnostics.append({'code': 'DOCUMENT_VALIDATION_FAILED', 'operation': 'authoring', 'message': message})
        operations['authoring'] = {'status': 'invalid', 'reason': message}
    if authored is None:
        for operation in ('nativePreparation', 'savedWorkbookVerification', 'exportComparison', 'nativeExportComparison'):
            operations[operation] = {'status': 'blocked', 'reason': 'Resolve document validation failures'}
        requested, stages = [], []
    else:
        requested, stages = extract_features(document, meta)
        try:
            counts = validate_native(document, meta, product)
            operations['nativePreparation'] = {'status': 'eligible', 'evidenceStatus': 'not_run', 'counts': counts}
        except (ValueError, KeyError, TypeError) as error:
            message = str(error)
            restricted = restrictions_for(document, product, 'nativePreparation')
            status = 'blocked' if restricted else 'unresolved' if isinstance(error, ContractError) or authored['bindingGaps'] else 'unsupported'
            diagnostics.append({'code': error.code if isinstance(error, ContractError) else 'PRODUCT_RUNTIME_RESTRICTION' if restricted else 'NATIVE_COVERAGE_GAP' if status == 'unsupported' else 'PRODUCT_BINDING_UNRESOLVED',
                                'operation': 'nativePreparation', 'message': message})
            operations['nativePreparation'] = {'status': status, 'reason': message, 'evidenceStatus': 'not_run'}
        for operation, gaps, prerequisites in (
                ('savedWorkbookVerification', workbook_coverage(document, meta), ['Actual saved workbook bytes']),
                ('exportComparison', [], ['Actual direct package and exact imported JSON bytes']),
                ('nativeExportComparison', export_coverage(document, meta, profile or {}), ['Actual native exported package bytes'])):
            operations[operation] = {'status': 'unsupported' if gaps else 'eligible',
                                     'evidenceStatus': 'not_run', 'requirements': prerequisites}
            operations[operation]['scope'] = ('saved-cell representation coverage' if operation == 'savedWorkbookVerification'
                else 'exact imported JSON bytes without native serialization projection' if operation == 'exportComparison'
                else 'native JSON comparison and pinned producer serialization projection')
            if gaps:
                operations[operation].update(reason='; '.join(gaps), blockers=gaps)
                diagnostics.extend({'code': 'OPERATION_COVERAGE_GAP', 'operation': operation, 'message': gap} for gap in gaps)
    operations['nativeImport'] = native_import_interface(meta, profile, document if authored is not None else None)
    if operations['nativePreparation']['status'] != 'eligible':
        operations['nativeImport'].update(status='blocked', reason='Resolve native document preparation coverage first')
    if operations['nativeImport']['status'] != 'eligible':
        diagnostics.append({'code': 'NATIVE_IMPORT_ACTION_GAP' if operations['nativeImport'].get('restrictionKind') == 'action'
                            else 'NATIVE_IMPORT_INTERFACE_GAP', 'operation': 'nativeImport',
                            'message': operations['nativeImport']['reason']})
    operations['deployment'] = {'status': 'not_assessed', 'evidenceStatus': 'not_run',
        'requirements': ['Current-run saved workbook and exported package verification',
                         'Existing workbook acceptance and target/artifact authorization',
                         'Declared routed upload, attachment and ESS prerequisites']}
    if authored is None:
        operations['deployment'].update(status='blocked', reason='Resolve document validation failures')
    else:
        if authored['bindingGaps'] or authored['metadataConflicts']:
            operations['deployment'].update(status='unresolved', bindingGaps=authored['bindingGaps'],
                                            metadataConflicts=authored['metadataConflicts'],
                                            reason='Resolve referenced product bindings and source metadata conflicts')
        restrictions = restrictions_for(document, product, 'deployment')
        if restrictions:
            operations['deployment'].update(status='blocked', blockers=restrictions)
    return {'schemaVersion': 1, 'assessorVersion': ASSESSOR_VERSION,
            'scope': 'local document and operation coverage only',
            'workflowCode': meta['workflowName'], 'templateSha256': meta['templateSha256'],
            'contractSha256': compiled.sha256, 'requestedFeatures': requested, 'stages': stages,
            'operations': operations, 'diagnostics': diagnostics, 'authoringReport': authored,
            'evidence': {'nativeExcel': 'not_run', 'targetOperations': 'not_run'},
            'nativeSpreadsheetImportVerified': False, 'deploymentReady': False}
