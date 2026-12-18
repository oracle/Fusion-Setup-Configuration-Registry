"""Thin active-host adapter to the existing Core ESS CLI; no HTTP/auth code.

Instantiate only after the task's target, privilege and workflow checks. Tokens
remain inside Core. Status subprocesses are cancellable local reads; submission
is called only by assignment_followup.submit_once after durable reservation.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import asyncio
import json
from pathlib import Path
import subprocess
import sys

import assignment_followup as F


class CoreESSAdapter:
    def __init__(self, context, properties, processing, plan=None, *, python=sys.executable,
                 core=None, run_sync=subprocess.run, launch=asyncio.create_subprocess_exec):
        self.context, self.processing, self.plan = context, processing, plan
        self.properties = Path(properties).resolve(strict=True)
        self.python, self.run_sync, self.launch = python, run_sync, launch
        self.core = core or F._module('assignment_core_ess',
                                     'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')
        self.preflight()

    def preflight(self):
        props = learning_security.checked_properties(self.core.read_properties(self.properties))
        if (props.get('environment') != self.context['environment']
                or props.get('restBaseUrl', '').rstrip('/') != self.context['host']
                or (self.plan is not None and self.plan['plan']['context'] != self.context)
                or self.processing['context_sha256'] != F.COMMON.digest(self.context)):
            raise ValueError('LAP-CORE: configured target or operation changed')
        if self.plan is not None:
            F.COMMON.validate(self.plan)

    def command(self):
        self.preflight()
        return [self.python, str(F.ROOT/'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py'),
                '--properties', str(self.properties), '--token-cache', 'auto', '--no-open-browser']

    @staticmethod
    def decode(output, returncode):
        # Core uses 4 for terminal unsuccessful jobs; it still supplies status.
        if returncode not in (0, 4):
            raise ValueError('LAP-CORE: status unavailable; retain existing receipt')
        result = json.loads(output)
        if not isinstance(result, dict) or 'execution_result' not in result:
            raise ValueError('LAP-CORE: structured result required')
        return result

    def submit(self, envelope):
        if self.plan is None:
            raise ValueError('LAP-CORE: qualified ingestion plan required')
        payload = self.plan['plan']['jobs'][0]['payload']
        if (envelope['request_payload'] != payload
                or envelope['approval'].get('explicit_submission_approval') is not True
                or envelope['approval'].get('approved_payload_sha256') != F.COMMON.digest(payload)
                or envelope['audit_context']['plan_sha256'] != self.plan['plan_sha256']):
            raise ValueError('LAP-CORE: exact approved payload required')
        result = self.run_sync(self.command() + ['--payload', json.dumps(payload), '--submit-only', '--timeout', '60'],
                               cwd=F.ROOT, capture_output=True, text=True, timeout=120)
        return self.decode(result.stdout, result.returncode)

    async def status(self, stage, request_id, remaining_seconds):
        if stage not in {'processing', 'ingestion'} or remaining_seconds <= 0:
            raise ValueError('LAP-CORE: live ESS monitor stage and budget required')
        if stage == 'ingestion' and self.plan is None:
            raise ValueError('LAP-CORE: qualified ingestion plan required')
        if stage == 'processing' and str(request_id) != self.processing['request_id']:
            raise ValueError('LAP-CORE: processing request differs')
        command = self.command() + ['--request-id', F._id(request_id), '--wait-seconds', '0',
                                    '--full-status', '--timeout', str(max(1, min(60, int(remaining_seconds))))]
        process = await self.launch(*command, cwd=F.ROOT, stdout=asyncio.subprocess.PIPE,
                                    stderr=asyncio.subprocess.PIPE)
        try:
            stdout, _ = await asyncio.wait_for(process.communicate(), timeout=remaining_seconds)
            result = self.decode(stdout, process.returncode)
        finally:
            if process.returncode is None:
                try:
                    process.terminate()
                except ProcessLookupError:
                    pass
                try:
                    await asyncio.wait_for(process.wait(), timeout=1)
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
        if stage == 'ingestion':
            return self.observe_ingestion(request_id, result)
        return F.ess_observation(result, context=self.context, request_id=request_id, job_definition=F.PROCESS_JOB)

    def observe_ingestion(self, request_id, result):
        return F.ingestion_observation(self.context, self.plan, self.processing, request_id, result)
