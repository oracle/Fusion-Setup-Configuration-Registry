"""Customer results from independent reads; never use these as execution evidence."""
from datetime import datetime, timezone
import json
from pathlib import Path

from self_paced_state import page_items


def item_result(member, observed=None, report=None):
    request = member['request']; inputs = request['inputs']
    observed = observed or {}; report = report or {}
    parent = observed.get('parent') or {}
    content = page_items(observed['collections']['content']) if observed.get('collections', {}).get('content') else []
    child = content[0] if len(content) == 1 else {}
    proof = observed.get('binary_identity') or {}
    selected = member['evidence']['foundations'].get('child_eligibility', {}).get('selected', {})
    fmt = inputs.get('content_format_intent') or {'ORA_WEBLINK': 'Web URL', 'ORA_HACP': 'AICC URL'}.get(child.get('type'))
    checks = ({'MP4': ['Playback'], 'PPTX': ['Slide rendering'], 'PPSX': ['Slide rendering'],
               'SCORM 1.2': ['Learner launch', 'Progress tracking', 'Completion tracking'],
               'SCORM 2004': ['Learner launch', 'Progress tracking', 'Completion tracking'],
               'CMI5': ['Learner launch', 'xAPI progress and completion', 'MoveOn completion rollup']}.get(fmt)
              or ['Learner launch and content rendering'])
    result = {'title': inputs.get('learningItemTitle') or parent.get('learningItemTitle'), 'format': fmt,
        'number': parent.get('learningItemNumber'), 'item_id': str(parent['learningItemId']) if parent.get('learningItemId') else None,
        'language': parent.get('learningItemSupportedLanguages'),
        'requested_language': inputs.get('learningItemSupportedLanguages'),
        'publication': {k: parent.get(k) for k in ('learningItemStatus', 'learningItemDraftExists', 'learningItemPublishedExists')},
        'content': {k: child.get(k) for k in ('contentId', 'type', 'status', 'sourceSupportedLanguages')},
        'source_file': {k: selected.get(k) for k in ('filename', 'mime', 'length', 'sha256')} if selected.get('filename') else None,
        'attachment': {k: proof.get(k) for k in ('attachment_id', 'filename', 'mime', 'length', 'sha256')} if proof else None,
        'checks': {k: report.get(k, 'not_checked') for k in ('load', 'identity', 'lifecycle', 'content', 'changed_fields', 'preserved_fields', 'processing')},
        'upload_reconciliation': report.get('upload_reconciliation', {}).get('status', 'not_checked'),
        'outcome': report.get('outcome', 'not_checked'),
        'learner_validation': {'status': 'not_performed', 'checks': checks},
        'related_materials': 'not_tested_by_main_content_creation'}
    if 'evaluation' in inputs:
        choice = inputs['evaluation']
        result['evaluation'] = {'questionnaire': choice['questionnaire_selection'],
            'required': choice['requireFeedback'], 'available_when': choice['condition'],
            'verification': report.get('evaluation', 'not_checked')}
        result['learner_validation']['checks'].append('Evaluation launch and submission')
    if request.get('url_publication') is not None:
        result['publication']['required_final_status'] = 'ORA_ACTIVE'
        result['publication']['phase'] = 'Draft creation; activation remains required'
    return result


def markdown(result):
    def cell(value):
        # Keep untrusted business text inside its table cell; never render HTML.
        text = str(value) if value is not None else 'Not verified'
        return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '&#124;').replace('\r', ' ').replace('\n', ' ')
    lines = ['# Self-paced learning results', '', 'Completion: '+cell(result.get('status')), '',
             'This report describes server checks. Learner playback, rendering and tracking are separate tests.', '',
             '| Title | SPL number | Format | Language | Server result | Search |',
             '|---|---|---|---|---|---|']
    for row, item in result.get('items', {}).items():
        search = result.get('rows', {}).get(row, {}).get('search', 'not_checked')
        lines.append('| '+' | '.join(cell(v) for v in (item['title'], item['number'], item['format'], item['language'], item['outcome'], search))+' |')
    for row, item in result.get('items', {}).items():
        if item.get('evaluation'):
            evaluation = item['evaluation']
            choice = evaluation['questionnaire']
            lines += ['', 'Evaluation: ' + cell(choice.get('questionnaire_name', choice.get('questionnaire_number')))
                      + '; Required: ' + cell(evaluation['required']) + '; Available when: ' + cell(evaluation['available_when'])
                      + '; Verification: ' + cell(evaluation['verification'])]
        def attachment_value(key):
            return cell((item.get('attachment') or {}).get(key)) if item.get('source_file') else 'Not applicable (URL content)'
        lines += ['', '## '+cell(item['title']), '',
                  '- Source file: '+(cell(item['source_file'].get('filename')) if item.get('source_file') else 'Not applicable (URL content)'),
                  '- Attachment ID: '+attachment_value('attachment_id'),
                  '- Content type: '+cell(item['content'].get('type')),
                  '- Content status: '+cell(item['content'].get('status')),
                  '- Learning item status: '+cell(item['publication'].get('learningItemStatus')),
                  '- Published: '+cell(item['publication'].get('learningItemPublishedExists')),
                  '- Attachment length: '+attachment_value('length'),
                  '- Attachment SHA-256: '+attachment_value('sha256'),
                  '- Upload reconciliation: '+cell(item['upload_reconciliation']),
                  '- Server checks: '+', '.join(cell(k)+'='+cell(v) for k,v in item['checks'].items())+'.',
                  '- Learner checks not performed: '+', '.join(item['learner_validation']['checks'])+'.',
                  '- Related materials: not tested by main-content creation.', '']
        for error in result.get('errors', []):
            if error.get('row_id') == row:
                lines += [cell(error['diagnostic']['message']), cell(error['diagnostic']['next_action']), '']
        if item['publication'].get('required_final_status'):
            lines += ['Required final state: Active/published. Draft creation alone is incomplete.', '']
    lines += ['', 'Load request: '+cell(result.get('receipt', {}).get('RequestId')),
              'UCM content: '+cell(result.get('receipt', {}).get('ContentId')), '',
              '| Job | Request ID | State |', '|---|---|---|']
    for name, job in result.get('jobs', {}).items():
        lines.append('| '+' | '.join(cell(v) for v in (name, job.get('request_id'), job.get('state')))+' |')
    if result.get('diagnostic'):
        lines += ['', cell(result['diagnostic']['message']), cell(result['diagnostic']['next_action'])]
    return '\n'.join(lines)+'\n'


def write_report(project, directory, public):
    """Write only the public projection under the owner's unique run folder."""
    project = Path(project).resolve(strict=True)
    root = project / 'artifacts/pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning/completion'
    root = root.resolve(strict=True)
    root.relative_to(project)
    directory = Path(directory)
    if directory.is_symlink():
        raise ValueError('SPL-REPORT: regular project output directory required')
    directory = directory.resolve(strict=True)
    directory.relative_to(root)
    document = {**public, 'recorded_at': datetime.now(timezone.utc).isoformat()}
    outputs = [(directory / ('customer-results.'+extension), data) for extension, data in
               (('json', json.dumps(document, indent=2)), ('md', markdown(document)))]
    for path, _ in outputs:
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
    created = []
    try:
        for path, data in outputs:
            with path.open('x', encoding='utf-8', newline='\n') as stream:
                created.append(path)
                stream.write(data)
    except BaseException:
        for path in created:
            path.unlink()
        raise
    paths = [str(path.relative_to(project)) for path, _ in outputs]
    return {'json': paths[0], 'markdown': paths[1]}
