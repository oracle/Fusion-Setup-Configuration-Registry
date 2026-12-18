#!/usr/bin/env python3
"""Run Task Level Export for COA/bank setup and retain UTC freshness observations.

Delegates all catalog/auth/create/poll/download mechanics to the shared skill.
The original Fusion ZIP is unchanged. Receipts are local workflow evidence,
not cryptographic attestations; collect them from an actual new export run.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
from xml.etree import ElementTree
import zipfile
import fsm_task_adapter as adapter

TASK_CODE = 'GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES'
TASK_SCHEMAS = {TASK_CODE: 'rcm-coa-export-observation-v1',
                'CE_MANAGE_BANK_ACCOUNTS': 'rcm-bank-export-observation-v1'}


def run_export(exporter):
    events = {}
    original = {key: getattr(exporter, key) for key in
                ('parse_args', 'create_export_process', 'wait_for_result', 'write_export_artifact')}
    def parse():
        args = original['parse_args']()
        if args.task_code not in TASK_SCHEMAS or args.template_only or args.task_name:
            raise ValueError('Use an exact supported COA or bank task code with --data.')
        events['taskCode'] = args.task_code
        args.properties = str(adapter.safe_local_path(Path(args.properties)))
        if args.output_dir:
            args.output_dir = adapter.safe_local_path(Path(args.output_dir))
        if os.name == 'nt' and args.output_dir:
            target = str(Path(args.output_dir).resolve())
            args.output_dir = Path(target if target.startswith('\\\\?\\') else '\\\\?\\' + target)
        return args
    def create(props, token, scope, **kwargs):
        events['startedAt'] = dt.datetime.now(dt.timezone.utc).isoformat()
        return original['create_export_process'](props, token, scope, **kwargs)
    def wait(props, token, scope, process_id, *args):
        result = original['wait_for_result'](props, token, scope, process_id, *args)
        if exporter.process_completed(result[0].get('ProcessCompletedFlag')):
            events['processId'] = str(process_id)
            events['completedAt'] = dt.datetime.now(dt.timezone.utc).isoformat()
        return result
    def write(props, scope, process_id, content, **kwargs):
        path = original['write_export_artifact'](props, scope, process_id, content, **kwargs)
        if os.name == 'nt' and not str(path).startswith('\\\\?\\'):
            path = Path('\\\\?\\' + str(Path(path).resolve()))
        if kwargs.get('is_log') or not events.get('completedAt'):
            return path
        with zipfile.ZipFile(path) as archive:
            xml = ElementTree.fromstring(archive.read('ASM_SETUP_CSV_METADATA.xml'))
        def field(name):
            values = [x.text or '' for x in xml.iter() if x.tag.rsplit('}', 1)[-1] == name]
            return values[0] if len(values) == 1 else ''
        if field('ObjectShortName') != events['taskCode'] or field('ProcessStatus') != 'COMPLETED' or field('ProcessType') != 'EXPORT':
            raise ValueError('Downloaded configuration ZIP is not a completed exact-task data export.')
        observation = {'schemaVersion': TASK_SCHEMAS[events['taskCode']],
            'source': 'shared.setup-export.task-level-export',
            'status': 'COMPLETED', 'processCompletedFlag': True,
            'environment': field('ProcessEnv'), 'release': field('ProcessRelease'),
            'artifactSha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            **events, 'observedAt': dt.datetime.now(dt.timezone.utc).isoformat()}
        receipt = adapter.safe_local_path(Path(path).with_name(Path(path).name+'.observation.json'))
        adapter.write_artifact_once(receipt, (json.dumps(observation, indent=2)+'\n').encode('utf-8'))
        print('Configuration export observation: '+str(receipt))
        return path
    for key, value in (('parse_args',parse),('create_export_process',create),
                       ('wait_for_result',wait),('write_export_artifact',write)):
        setattr(exporter,key,value)
    try:
        return exporter.main()
    finally:
        for key,value in original.items():
            setattr(exporter,key,value)


def main():
    path = adapter.trusted_repository_path('shared/setup-export/task-level-export/scripts/export_setup_task_csv.py')
    sys.path.insert(0,str(path.parent))
    spec = importlib.util.spec_from_file_location('rcm_coa_shared_export',path)
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)
    return run_export(exporter)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        print('Configuration export failed: '+str(exc),file=sys.stderr)
        raise SystemExit(1)
