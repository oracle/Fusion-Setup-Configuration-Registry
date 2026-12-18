"""Resume an accepted Learning Path receipt without replaying its parent load.

Re-read the business workbook for current intent, verify the existing result,
then retain normal Core approvals for remaining audience/index operations.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace

from community_create_handoff import REPO, shared
from catalog_foundations import collect
from catalog_preflight import assess
import learning_path_creation as creation
import learning_path_post_import as post
import learning_path_workbook_session as workbook
import learning_path_workflow_session as workflow
import learning_path_bulk_session as bulk
import learning_path_bulk_workbook as customer
from learning_path_bulk_workflow import BatchWorkflow


def restore(result, args, source, members):
    """Restore only receipt-bound continuation evidence, never Core approvals."""
    checkpoint = getattr(args, 'checkpoint', None)
    if checkpoint is None: return
    path = Path(checkpoint).resolve(strict=True)
    if path.parent != (result.project/'state/manage-learning-paths/workflows').resolve():
        raise ValueError('LPT-RESUME: checkpoint must belong to the selected project')
    saved = json.loads(path.read_text())
    if (saved.get('receipts', {}).get('parent') != result.parent_receipt
            or any(str(saved.get(k)) != str(getattr(result.reads, k)) for k in ('environment', 'host', 'runbook_ref'))
            or saved.get('parent_accepted_at', saved.get('accepted_at')) != args.accepted_at):
        raise ValueError('LPT-RESUME: checkpoint receipt, target or accepted time differs')
    for receipt in saved['receipts'].values(): post.validate_receipt(receipt)
    if saved.get('parents') and len(saved['parents']) != len(members):
        raise ValueError('LPT-RESUME: workbook scope differs from the verified parent batch')
    # An interrupted audience dispatch without a receipt is not permission to
    # prepare another association load, even when its links are not visible yet.
    if (saved.get('stage') == 'audience' and not saved['receipts'].get('audience')
            and saved.get('status') not in ('awaiting_approval', 'verified', 'pending_correction')):
        raise ValueError('LPT-RESUME: reconcile the uncertain audience submission; never replay')
    consent = saved.get('ess_followup_authorization')
    if consent is not None:
        # Reconstruct the deterministic Core capture's fingerprint in memory.
        # This is not a parent Member/Load, a saved payload, or a load approval.
        planned = bulk.aggregate([e['foundations']['creation']['rows'] for _, e in members])
        sections = []
        for name, values in planned.items():
            headers = list(dict.fromkeys(k for row in values for k in row))
            sections.append({'discriminator': name, 'headers': headers,
                'rows': [[str(row.get(k, '')) for k in headers] for row in values]})
        capture = workflow.fingerprint([{'source': source.name, 'setCommands': [], 'sections': sections}])
        followup = post.index_plan(result.owner.request, result.project, capture)
        owner = post.index_owner()
        owner.validate(consent['preview'])
        expected = owner.bind(consent, result.parent_receipt, followup['plan']['context'])
        if consent != expected or consent['preview'] != followup:
            raise ValueError('LPT-RESUME: receipt-bound ESS consent differs; a new exact preview is required')
        result.consent, result.followup = deepcopy(consent), followup
    result.path, result.checkpoint = path, deepcopy(saved)
    result.accepted = deepcopy(saved['receipts'])
    result.history = list(deepcopy(saved['receipts']).values())


class ReceiptContinuation:
    def save(self, **values):
        # Re-reading titles must not replace already verified receipt identities.
        if values.get('stage') == 'hierarchy':
            previous = self.checkpoint.get('parents', [])
            current = values.get('parents', [])
            if self.checkpoint.get('learning_item_id'):
                previous = [self.checkpoint]
                current = [values]
            identity = lambda rows: [(str(r.get('learning_item_id')), r.get('learning_item_number')) for r in rows]
            if previous and identity(previous) != identity(current):
                raise ValueError('LPT-RESUME: verified parent identities differ; reconcile without recreating')
        return super().save(**values)

    def event(self):
        if self.checkpoint['status'] != 'resuming': raise ValueError('LPT-RESUME: receipt already advanced')
        return self.advance(self.parent_receipt)

    def creation_index_stage(self):
        # Reconcile an accepted association load before planning missing links.
        # A pending or failed receipt must never cause another audience write.
        accepted = self.accepted.get('audience')
        if accepted:
            load = self.monitor_load(accepted)
            if not load.get('successful'):
                self.final_state = 'cancelled' if self.stopped() else 'failure'
                return {'state': self.final_state, 'phase': 'audience', 'receipt': accepted, 'result': load,
                    'message': 'Reconcile the accepted audience load; never replay it.'}
        return super().creation_index_stage()

    def audience_session(self, proposal, schema):
        if self.accepted.get('audience'):
            raise ValueError('LPT-RESUME: accepted audience load has missing links; reconcile readback, never replay')
        return super().audience_session(proposal, schema)


class Resumed(ReceiptContinuation, workflow.Workflow): pass
class ResumedBatch(ReceiptContinuation, BatchWorkflow): pass


def create(args, *, core, reader_factory=None):
    accepted = {'RequestId': args.request_id, 'ContentId': args.content_id, 'dataSetName': args.dataset_name}
    post.validate_receipt(accepted)
    from course_parent_readback import timestamp
    from datetime import datetime, timezone
    if timestamp(args.accepted_at) > datetime.now(timezone.utc): raise ValueError('LPT-RESUME: accepted time cannot be in the future')
    source = core.SourceSnapshot.capture(args.source)
    business = customer.read(core, source)
    rich = business is not None
    if not rich: business = workbook.tables(core, source)
    if business is None: raise ValueError('LPT-RESUME: a supported Learning Path business workbook is required')
    ignore_numbers = getattr(args, 'ignore_path_numbers', False)
    if ignore_numbers:
        creation.require(rich, 'Ignoring supplied numbers requires the customer Learning paths number column')
        business = customer.without_path_numbers(business)
    project = workbook.project_root(args.task_context)
    config = learning_security.checked_config(core.loader.read_config(args.properties, **core.metadata.oauth_kwargs(args)))
    run_id = core.metadata.read_run_id(args.run_config)
    import learning_core
    hook = learning_core.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    if (str(run_id) != binding['workerJourneyId']
            or hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/')):
        raise ValueError('LPT-RESUME: selected target/Run Book differs')
    plan = hook.data_load(args.task_context, 'Manage Learning Paths', args.sequence, False)['taskValidation']
    if plan.get('taskCode') != 'CUSTOM_LEARNING_PATHS' or plan.get('taskValidationStatus') != 'ready':
        raise ValueError('LPT-RESUME: current ready Learning Path task required')
    factory = reader_factory or workbook.FoundationReads
    is_batch = rich or len(business['Path']) > 1
    reads = (bulk.Reads if is_batch else workbook.CachedReads)(factory(project, 'manage-learning-paths', properties=args.properties, token_cache=args.token_cache))
    creation.require(reads.host.rstrip('/') == config['host'].rstrip('/') and str(reads.runbook_ref) == str(run_id), 'Resume target/Run Book mismatch')
    base = {'environment': reads.environment, 'host': reads.host, 'runbook_ref': reads.runbook_ref,
            'source_binding': sha256(source.content).hexdigest(), 'scope': {}, 'inputs': {}}
    # Collect the create mapping for READBACK only. Existing title is expected;
    # no parent Load/Member is created or submitted in this route.
    if is_batch:
        originals = bulk.requests(base, business, rich)
        creation.require(1 <= len(originals) <= 100, 'Use 1–100 paths per live workbook session')
        members = [bulk.collect_member(r, project, reads, readback_only=True) for r in originals]
        request, evidence = members[0]
    else:
        request = creation.normalize_business(base, business['Path'], business['Sections'], business['Activities'])
        request, evidence = collect(request, project, reader_factory=lambda *a, **k: reads,
                                properties=args.properties, token_cache=args.token_cache)
        report = assess(request, evidence, stage='early')
        blockers = [v for v in report['blockers'] if v['requirement'] not in ('duplicate_title', 'final_artifact')]
        if blockers: raise ValueError('LPT-RESUME: unresolved access, mapping or references: '+', '.join(v['requirement'] for v in blockers))
        decision = creation.assess(request, evidence['foundations'].get('creation'))
        if decision['status'] != 'satisfied': raise ValueError('LPT-RESUME: current readback mapping unqualified')
        members = [(request, evidence)]
    accepted = {'RequestId': args.request_id, 'ContentId': args.content_id, 'dataSetName': args.dataset_name}
    post.validate_receipt(accepted)
    # The empty Core session supplies the existing protocol/binding only. Its
    # approval handler cannot be reached: event() advances the accepted receipt.
    active = core.LoadSession((source,), (), config, run_id, plan, binding, hook=hook,
        supports_task_code=core.loader._initiate_action_supports_run_book_task_code(config, getter=core.metadata.get_json), schemas=())
    active.learning_path_owner = SimpleNamespace(request=request, bound_request=request, evidence=evidence,
        project=project, reads=reads, members=members, is_batch=is_batch)
    output = sys.__stdout__
    def progress(value): output.write(json.dumps(value)+'\n'); output.flush()
    result = (ResumedBatch if is_batch else Resumed)(active, args, core, progress=progress)
    result.parent_receipt = deepcopy(accepted)
    result.checkpoint['receipts']['parent'] = accepted
    result.accepted['parent'] = accepted
    result.history = [deepcopy(accepted)]
    result.final_write_at = args.accepted_at
    restore(result, args, source, members)
    result.save(status='resuming', parent_accepted_at=args.accepted_at,
                accepted_at=result.checkpoint.get('accepted_at', args.accepted_at))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('source', 'task-context', 'properties', 'run-config'):
        parser.add_argument('--'+field, type=Path, required=True)
    for field in ('request-id', 'content-id', 'dataset-name', 'accepted-at'):
        parser.add_argument('--'+field, required=True)
    parser.add_argument('--sequence', type=int, required=True)
    parser.add_argument('--checkpoint', type=Path)
    parser.add_argument('--ignore-path-numbers', action='store_true')
    parser.add_argument('--token-cache', default='auto')
    parser.add_argument('--no-open-browser', dest='open_browser', action='store_false', default=False)
    parser.set_defaults(access_token=None, auth_code=None, redirect_url=None, callback_timeout=1, force_login=False)
    args = parser.parse_args(argv)
    if args.sequence < 1: parser.error('Positive task sequence required')
    from course_parent_readback import timestamp
    timestamp(args.accepted_at)
    # Existing Core parser/session/transport; Learning adds only continuation.
    core = shared('learning_path_resume_core', 'core/data-loader/scripts/load_session.py')
    return core.run_session(args, factory=lambda value: create(value, core=core))


if __name__ == '__main__': raise SystemExit(main())
