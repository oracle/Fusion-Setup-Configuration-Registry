"""Read exact successful executor rows; never submit or infer identity by title."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

import argparse
import json
from pathlib import Path
from official_community_operations import LiveProvider
from official_community_proposal import require, ContractError
import community_create_handoff as H

ROOT = '/hcmRestApi/resources/latest/dataLoaderDataSets'

class ResultReads(LiveProvider):
    read_roots = LiveProvider.read_roots + (ROOT,)

    def pages(self, path, query=None):
        # Reuse the executor's auth/config and paginated client, not a second session.
        import sys
        sys.path.insert(0, str(H.REPO / 'core/data-loader/scripts'))
        import get_data_load_info as loader
        require(path == ROOT or path.startswith(ROOT + '/'), 'Unexpected executor read path.')
        config = learning_security.checked_config(loader.read_config(loader.DEFAULT_CONFIG))
        require(config['host'].rstrip('/') == self.host, 'Loader and project targets differ.')
        return loader._get_all_items_with_params(path, {**(query or {}), 'onlyData': 'true'},
                                                config, stage='official-community-executor-results')


def positive(value):
    return isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).isascii() and str(value).isdigit() and int(value) > 0


def collect(receipt, prepared, reads):
    final = prepared['preview']['finalData']
    require(final['environment'] == reads.environment and final['host'] == reads.host
            and str(final['runID']) == str(reads.runbook_ref), 'Executor result target/Run Book mismatch.')
    require(receipt['environment'] == reads.environment and receipt['archive_sha256'] == prepared['archiveSha256']
            == final['archiveSha256'], 'Receipt does not match prepared artifact.')
    require(H.digest(Path(prepared['archivePath'])) == prepared['archiveSha256'], 'Prepared archive changed.')
    require(positive(receipt['request_id']), 'Invalid accepted request ID.')
    sets = reads.pages(ROOT, {'q': 'DataSetRequestId=' + str(receipt['request_id'])})
    require(len(sets) == 1, 'Expected exactly one receipt-correlated data set.')
    ds = sets[0]
    require(str(ds.get('DataSetRequestId')) == str(receipt['request_id'])
            and ds.get('UcmContentId') == receipt['content_id']
            and ds.get('DataSetName') == receipt['data_set_name']
            and str(ds.get('RunId')) == str(reads.runbook_ref), 'Returned data set does not match accepted receipt.')
    require(ds.get('DataSetStatus') == 'ORA_SUCCESS' and str(ds.get('ObjectTotalCount')) == '1'
            and str(ds.get('ObjectLoadedCount')) == '1' and str(ds.get('ObjectErrorCount')) == '0',
            'Exact row retrieval supports only a successful single-parent load.')
    require(positive(ds.get('DataSetId')), 'Invalid data-set ID.')
    rows = reads.pages(ROOT + '/' + str(ds['DataSetId']) + '/child/dataSetObjects',
        {'fields': 'LogicalLineId,DataSetId,SurrogateId,ValidatedLoadedStatus,TopDiscriminatorName,ChildDiscriminatorName'})
    require(len(rows) == 1, 'Expected exactly one logical row; no guessed row selection is allowed.')
    row = rows[0]
    require(str(row.get('DataSetId')) == str(ds['DataSetId']) and positive(row.get('LogicalLineId')),
            'Executor row identity/correlation is invalid.')
    require(row.get('ValidatedLoadedStatus') == 'LOADED_SUCCESS', 'Executor row is not successfully loaded.')
    key = row.get('SurrogateId')
    return {'status': 'executor_key_available' if positive(key) else 'blocked',
            'request_id': str(receipt['request_id']), 'environment': reads.environment,
            'logical_line_id': str(row['LogicalLineId']), 'surrogate_id': str(key) if positive(key) else None,
            'failure_class': None if positive(key) else 'catalog mismatch',
            'message': 'Resolve returned key through registered key semantics before business readback.' if positive(key) else
                'Successful executor row has no SurrogateId. REST response key persistence is required in the loader backend; never recreate or match by title.',
            'write_eligible': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('project-root', 'receipt', 'prepared', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    args = p.parse_args()
    project = args.project_root.resolve(strict=True)
    require(all(H.inside(x, project) for x in (args.receipt, args.prepared, args.output)), 'Paths must belong to active project.')
    require(not args.output.exists(), 'Output already exists.')
    try:
        project = args.project_root.resolve(strict=True)
        require(all(H.inside(x, project) for x in (args.receipt, args.prepared, args.output)), 'Paths must belong to active project.')
        require(not args.output.exists(), 'Output already exists.')
        result = collect(H.read_json(args.receipt), H.read_json(args.prepared), ResultReads(project))
    except Exception as exc:
        result = {'status': 'blocked', 'failure_class': getattr(exc, 'failure_class', 'transport/environment'),
                  'message': str(exc) if isinstance(exc, ContractError) else 'Invalid result contract or unavailable provider.', 'write_eligible': False}
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result))
    return 2 if result['status'] == 'blocked' else 0

if __name__ == '__main__':
    raise SystemExit(main())
