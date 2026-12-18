"""Live SPL completion adapter. All Fusion transport/authentication stays in Core."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import time
from types import SimpleNamespace
import uuid

from catalog_access import fingerprint, binding
from catalog_foundations import FoundationReads
from catalog_identity import collect as identity
from community_create_handoff import shared
from community_create_resolver import REPO
from course_parent_readback import timestamp
from self_paced_evidence import EvidenceStore
import self_paced_readback as readback
import self_paced_state as state
import self_paced_load_result as load_result
import self_paced_post_import as post
import self_paced_batch as batch
import self_paced_completion as completion


def schema_check(value, schema):
    """Validate the finite repository ESS schema without an optional dependency."""
    supported = {'$schema', '$id', 'title', 'description', 'type', 'additionalProperties',
                 'required', 'properties', 'minProperties', 'const', 'enum', 'minLength',
                 'pattern', 'minimum', 'allOf'}
    if set(schema) - supported:
        raise ValueError('SPL-COMPLETION-BINDING: unsupported ESS schema keyword')
    if 'const' in schema and value != schema['const'] or 'enum' in schema and value not in schema['enum']:
        raise ValueError('SPL-COMPLETION-BINDING: ESS schema value differs')
    typ = schema.get('type', 'object' if 'properties' in schema or 'required' in schema else None)
    if typ == 'object':
        if not isinstance(value, dict) or not set(schema.get('required', [])) <= value.keys() or len(value) < schema.get('minProperties', 0):
            raise ValueError('SPL-COMPLETION-BINDING: ESS schema object incomplete')
        props = schema.get('properties', {})
        if schema.get('additionalProperties') is False and value.keys() - props.keys():
            raise ValueError('SPL-COMPLETION-BINDING: unexpected ESS field')
        for k in value.keys() & props.keys():
            schema_check(value[k], props[k])
    elif typ == 'string' and (not isinstance(value, str) or len(value) < schema.get('minLength', 0)
            or 'pattern' in schema and not re.search(schema['pattern'], value)):
        raise ValueError('SPL-COMPLETION-BINDING: ESS schema string invalid')
    elif typ == 'integer' and (type(value) is not int or value < schema.get('minimum', 0)):
        raise ValueError('SPL-COMPLETION-BINDING: ESS schema integer invalid')
    elif typ == 'boolean' and type(value) is not bool:
        raise ValueError('SPL-COMPLETION-BINDING: ESS schema boolean invalid')
    for clause in schema.get('allOf', []):
        if 'if' in clause:
            try:
                schema_check(value, clause['if'])
            except ValueError:
                continue
            schema_check(value, clause['then'])
        else:
            schema_check(value, clause)


def instant(value):
    if isinstance(value, (int, float)) or isinstance(value, str) and value.isdecimal():
        number = float(value)
        return datetime.fromtimestamp(number / 1000 if number > 10**11 else number, timezone.utc)
    return timestamp(value)


class Owner:
    def __init__(self, project, checkpoint, saved, *, emit=None, sleep=time.sleep, monotonic=time.monotonic, transient=False):
        self.project = Path(project).resolve(strict=True)
        self.checkpoint = checkpoint; self.saved = saved
        self.store = EvidenceStore(project)
        self.output = self.project / 'artifacts/pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning/completion' / uuid.uuid4().hex
        self.transient = transient
        if not transient:
            self.output.mkdir(parents=True)
        self.emit = emit or (lambda event: print(json.dumps(event), flush=True))
        self.sleep, self.monotonic = sleep, monotonic
        self.observations = {}; self.current_registration = {}; self.authorizations = {}
        self.audience_plans = {}
        self.login_renewal_attempted = False

    def retain(self, label, value):
        if self.transient:
            return 'in-memory:' + label
        path = self.output / (label + '-' + uuid.uuid4().hex + '.json')
        self.store.save(path, value)
        return str(path.relative_to(self.project))

    def audience_handoff(self, member, submission, load, observed):
        from self_paced_audience import plan, read_loader_schema
        request = member['request']
        reads, envelope = self.reads(request)
        schema = read_loader_schema(reads)
        prepared = plan(request, member['evidence']['foundations'], submission, load, observed,
                        envelope, reads, schema=schema)
        self.audience_plans[request['row_id']] = prepared
        return {'status': 'approval_required' if prepared['rows'] else 'verified',
                'route': 'core.data-loader', 'association_count': len(prepared['rows'])}

    def audience_batch_handoff(self):
        plans = list(self.audience_plans.values())
        count = sum(len(p['rows']) for p in plans)
        result = {'route': 'core.data-loader', 'business_object': 'learningItemAudiences',
                  'item_count': len(plans), 'association_count': count,
                  'status': 'approval_required' if count else 'verified'}
        self.emit({'state': 'audience_approval_required' if count else 'audience_verified', **result,
                   'next_action': 'Continue self_paced_audience_load.py with the original parent checkpoint and inputs. It prepares one audience-only Core load and its approval; never replay the parent.'})
        return result

    def reads(self, request):
        reads = FoundationReads(self.project, 'manage-self-paced-learning')
        if any(str(getattr(reads, k)) != request[k] for k in ('environment', 'host', 'runbook_ref')):
            raise completion.CompletionBlocked('SPL-COMPLETION-BINDING: configured environment changed')
        from catalog_identity import IdentityError
        try:
            _, evidence = identity(request)
        except IdentityError as error:
            # Only a missing/expired cached session can trigger a login. Identity,
            # target and privilege failures must not become an automatic retry.
            if (str(error) != 'Existing session unavailable; resume through core authentication'
                    or getattr(self, 'login_renewal_attempted', False)):
                raise
            self.login_renewal_attempted = True
            self.emit({'state': 'renewing_login', 'environment': request['environment'],
                       'message': 'Complete Fusion sign-in in the browser. The existing receipt and job IDs will be retained.'})
            self.renew_login(request)
            _, evidence = identity(request)  # Verify the original principal again.
            self.emit({'state': 'login_renewed', 'environment': request['environment']})
        return reads, evidence

    def renew_login(self, request):
        """Use Core's enrolled trust, PKCE flow and external cache once."""
        import fusion_auth as auth
        from catalog_identity import IdentityError
        props = auth.oauth_service_properties(learning_security.checked_properties(auth.read_properties(REPO / 'core/auth/fusionEnv.properties')), 'standard')
        if (props['restBaseUrl'].rstrip('/') != request['host'].rstrip('/')
                or props['environment'] != request['environment']):
            raise completion.CompletionBlocked('SPL-COMPLETION-BINDING: login target changed')
        try:
            auth.get_access_token(props, token_cache='auto', force_login=True,
                                  open_browser=True, callback_timeout=300)
        except Exception:
            raise IdentityError('Existing session unavailable; resume through core authentication') from None

    def publish_report(self, result):
        from self_paced_customer_results import write_report
        return write_report(self.project, self.output, completion.summary(result))

    def loads(self, members, accepted):
        self.members = members
        self.emit({'state': 'reading_original_load', 'request_id': accepted['receipt']['RequestId']})
        reads, _ = self.reads(members[0]['request'])
        core = shared('spl_completion_load', 'core/data-loader/scripts/get_data_load_info.py')
        raw = core.get_data_load_info(accepted['receipt']['RequestId'], auth_options={'open_browser': False})
        target = {k: str(getattr(reads, k)) for k in ('host', 'environment', 'runbook_ref')}
        result = []
        for m, sub in zip(members, accepted['submissions']):
            r = m['request']
            load = load_result.observe(r, accepted['receipt'], raw, datetime.now(timezone.utc).isoformat(),
                reader_target=target, submission=sub,
                registration_evidence=m['evidence'].get('read_observations', {}).get('loader_registration'))
            if not (load_result.completed(r, accepted['receipt'], load, sub['accepted_at'], submission=sub)
                    or load_result.reconciliation_candidate(r, accepted['receipt'], load, sub['accepted_at'], submission=sub)):
                raise completion.CompletionBlocked('SPL-COMPLETION-LOAD: original load is not terminal and reconcilable')
            result.append(load)
        self.retain('loads', result)
        return result

    def observe(self, member, submission, load, *, upload_only, poll_deactivation=True):
        r = member['request']; facts = member['evidence']['foundations']
        self.emit({'state': 'verifying_item', 'title': r['inputs'].get('learningItemTitle', r.get('object_key')), 'upload_only': upload_only})
        reads, evidence = self.reads(r)
        from self_paced_registration_audit import observe_deployed, observe_ordinary, inventory
        schema, registration = reads.loader(); describe = reads.get(state.PATH + '/describe')
        if state.create_linkage.generated(r):
            review = observe_deployed(r, evidence, schema, registration, describe)
            evidence['foundations'] = {'registration_qualification': review}
        else:
            if r.get('operation') in ('update', 'activate', 'deactivate'):
                from self_paced_date_transport import collect as collect_date
                evidence['foundations'] = {'date_transport': collect_date(r, evidence,
                    inventory(schema, registration, describe), registration, reads)}
            review = observe_ordinary(r, evidence, schema, registration, describe)
            evidence.setdefault('foundations', {})['registration_qualification'] = review
        mapping = state.collect_mapping(r, evidence, schema, registration, describe, verify_content=False)
        current = mapping['registration_contract']
        self.retain('registration-check', {
            'expected_fingerprint': submission['registration_fingerprint'],
            'current_contract': current,
            'current_audit': inventory(schema, registration, describe),
        })
        if current['fingerprint'] != submission['registration_fingerprint']:
            raise completion.CompletionBlocked('SPL-COMPLETION-REGISTRATION: independent readback registration differs')
        if state.create_linkage.generated(r):
            import self_paced_generated_identity as generated
            controls = r.get('generated_identity_controls') or [v['number'] for v in facts['generated_identity_qualification']['positive_controls']]
            evidence['foundations'].update(generated_identity_registration=current,
                generated_identity_qualification=generated.qualify(r, evidence, reads, current, review, controls))
        # Refresh enabled content values for the current completion check.
        import self_paced_content_contract as content
        if content.binary_applies(r):
            # Recovery compares the accepted source identity with server bytes;
            # it must not depend on the old temporary staging file.
            selected = facts['child_eligibility']['selected']
            child = describe['Resources'][state.ROOT]['children']['content']
            path, query = content.lookup_route(child, reads.host)
            matches = [v for v in reads.pages(path, query) if v.get('LookupCode') == selected['content_type']]
            if len(matches) != 1:
                raise completion.CompletionBlocked('SPL-COMPLETION-EVIDENCE: current file type unavailable')
            lookup_type = query['finder'].split('=', 1)[1]
            setup = reads.pages('/fscmRestApi/resources/11.13.18.05/commonLookups/' + lookup_type + '/child/lookupCodes')
            exact = [v for v in setup if v.get('LookupCode') == selected['content_type']]
            content.resolve_lookup(exact, expected=selected['content_type'])
        elif r['operation'] == 'create':
            eligibility = content.collect_observation(evidence, schema, registration, describe, reads, r)
            if content.assess(r, eligibility)['status'] != 'satisfied':
                raise completion.CompletionBlocked('SPL-COMPLETION-EVIDENCE: current content contract unresolved')
        observed = readback.collect(r, facts, submission, load, evidence, reads, upload_only=upload_only)
        if observed.get('errors'):
            from self_paced_diagnostics import VerificationMismatch, MESSAGES
            details = observed.get('readback_diagnostics', [])
            if details:
                detail = details[0]; mismatch = detail.get('mismatch')
                if mismatch:
                    raise VerificationMismatch(detail['code'], mismatch['field'],
                                               mismatch.get('expected'), mismatch.get('actual'))
                if detail.get('code') in MESSAGES:
                    raise completion.CompletionBlocked(detail['code'] + ': declared read failed')
            raise completion.CompletionBlocked('SPL-COMPLETION-READBACK: independent reads incomplete')
        self.current_registration[r['row_id']] = current['fingerprint']
        self.observations[r['row_id']] = observed
        self.authorizations[r['row_id']] = (reads, evidence)
        self.retain('read-authorization', evidence); self.retain('observation', observed)
        if r.get('operation') == 'deactivate' and not upload_only and poll_deactivation:
            from self_paced_deactivation import wait_for_processing
            progress, observed = wait_for_processing(r, submission, observed,
                lambda: self.observe(member, submission, load, upload_only=False, poll_deactivation=False),
                emit=self.emit, sleep=self.sleep, clock=self.monotonic, before=facts['self_paced_snapshot'])
            self.retain('deactivation-processing', progress)
            if progress['status'] == 'timeout':
                raise completion.CompletionBlocked('SPL-DEACTIVATION-TIMEOUT: resume the same receipt; processing evidence retained')
            if progress['status'] in ('blocked', 'failed'):
                raise completion.CompletionBlocked('SPL-DEACTIVATION-PENDING: processing failed or is incomplete; evidence retained')
        return observed

    def processing(self, member, submission, load, observed, progress, *, qualified_effects=None):
        r = member['request']; media = None
        if state.content.binary_applies(r):
            from self_paced_binary_contract import FORMATS
            payload = post.process_payload(FORMATS[r['inputs']['content_format_intent']][4])
            media = next((v for v in progress['jobs'].values() if v.get('envelope', {}).get('request_payload') == payload), None)
        proof = completion.finding(r, member['evidence']['foundations'], submission, load, observed,
            current_registration=self.current_registration[r['row_id']], media=media, qualified_effects=qualified_effects)
        if qualified_effects is not None:
            self.retain('derived-finding', qualified_effects)
        self.retain('processing-finding', proof)
        return proof

    def course_handoff(self, member, submission, load, observed, proof, *, qualified_effects=None):
        from self_paced_course_handoff import prepare
        selection = self.saved.get('course_selections', {}).get(member['request']['row_id'])
        result = prepare(member, submission, load, observed, proof, self.project, selection=selection, qualified_effects=qualified_effects)
        self.retain('course-handoff', result)
        return result

    def settle(self, member, submission, load, observed, proof, *, qualified_effects=None):
        from self_paced_session_runner import settle_attempt
        index = self.saved['accepted']['submissions'].index(submission)
        settle_attempt(self.project, Path(self.saved['item_checkpoints'][index]), member['request'],
                       member['evidence']['foundations'], submission, load, observed, proof, qualified_effects=qualified_effects)

    def ess(self, request):
        core = shared('spl_completion_ess', 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')
        props = learning_security.checked_properties(core.read_properties(REPO / 'core/auth/fusionEnv.properties'))
        if props['restBaseUrl'].rstrip('/') != request['host'] or props['environment'] != request['environment']:
            raise completion.CompletionBlocked('SPL-COMPLETION-BINDING: ESS target changed')
        args = SimpleNamespace(access_token=None, redirect_url=None, auth_code=None, open_browser=False,
            callback_timeout=1, token_cache='auto', force_login=False)
        return core, props, self.core_call(core.get_token, props, args)

    @staticmethod
    def core_call(method, *args, **kwargs):
        """Classify Core errors without disclosing remote bodies or retrying writes."""
        try:
            return method(*args, **kwargs)
        except Exception as exc:
            status = getattr(exc, 'status_code', None)
            kind = ('AUTH' if status in (401, 403) else 'API' if status is not None
                    else 'TRANSPORT')
            raise completion.CompletionBlocked('SPL-COMPLETION-' + kind + ': Core call failed; reconcile the retained receipt') from None

    def job(self, job, members, accepted, plan, *, uploads, verifications, completed):
        """Consume original consent, reserve before the only possible POST, track by ID."""
        request = members[0]['request']; self.reads(request)
        if completion.approved_plan(members, accepted, self.project.name) != plan:
            raise completion.CompletionBlocked('SPL-COMPLETION-BINDING: current job plan differs from consent')
        owner = post.followup_owner(); ctx = plan['context']
        record = accepted['ess_followup_authorization']
        key = owner.digest({'plan': record['preview']['plan_sha256'], 'receipt': accepted['receipt'], 'job': job['id']})
        directory = self.project / 'state/manage-self-paced-learning/ess-followups'
        directory.resolve().relative_to(self.project)
        directory.mkdir(parents=True, exist_ok=True)
        journal = directory / (key + '.json'); core, props, token = self.ess(request)
        if journal.is_symlink():
            raise completion.CompletionBlocked('SPL-COMPLETION-JOURNAL: unsafe journal path')
        if job['payload'] == post.ingest_payload():
            if len(verifications) != len(members) or any(v['outcome'] != 'VERIFIED' for v in verifications.values()):
                raise completion.CompletionBlocked('SPL-COMPLETION-STATE: every index member must verify')
        else:
            from self_paced_binary_contract import FORMATS
            from self_paced_binary_readback import verify_attachment, qualified_draft_upload
            for m, sub in zip(members, accepted['submissions']):
                r = m['request']
                if not state.content.binary_applies(r) or post.process_payload(FORMATS[r['inputs']['content_format_intent']][4]) != job['payload']:
                    continue
                upload = uploads[r['row_id']]
                verify_attachment(upload['observed'], m['evidence']['foundations']['child_eligibility']['selected'],
                                  upload['observed']['binary_identity'], allow_pending_zip=True,
                                  qualified_draft=qualified_draft_upload(r, m['evidence']['foundations'], sub['validated_at']))
        if journal.exists():
            saved = json.loads(journal.read_text()); envelope = saved['envelope']
            schema_check(envelope, json.loads((REPO / 'schemas/ess-delegation-contract.schema.json').read_text()))
            if (envelope['request_payload'] != job['payload'] or envelope['audit_context']['setup_receipt'] != accepted['receipt']
                    or envelope['audit_context']['plan_sha256'] != record['preview']['plan_sha256']
                    or envelope['fusion_environment_context'] != {'environment':request['environment'],'restBaseUrl':request['host']}
                    or envelope['audit_context']['context'] != ctx
                    or envelope['approval']['approved_payload_sha256'] != owner.digest(job['payload'])):
                raise completion.CompletionBlocked('SPL-COMPLETION-JOURNAL: retained job binding differs')
            if not saved.get('request_id'):
                raise completion.CompletionBlocked('SPL-COMPLETION-JOURNAL: reserved job has uncertain submission')
        else:
            from learning_ess_recent import recent_requests
            recent = self.core_call(recent_requests, core, props, token, job_definition=job['payload']['jobDefinitionId'],
                since_minutes=1440, fields='requestId,state,cause,errorType,errorWarningMessage,requestParameters,submissionTime,completedTime,jobDefinitionId')
            rows = recent['execution_result']['recent_requests']; self.retain('duplicate-check', recent)
            after = max([instant(s['accepted_at']) for s in accepted['submissions']] +
                [instant(completed[k]['terminal_observed_at']) for k in job['after'] if k in completed])
            applicable = []
            expected_params = {p['name']: str(p['value']) for p in job['payload']['requestParameters']}
            for row in rows:
                params = row.get('requestParameters')
                if not isinstance(params, list):
                    if completion.job_outcome(row) == 'pending':
                        raise completion.CompletionBlocked('SPL-COMPLETION-DUPLICATE: active job parameters unknown')
                    continue
                values = {p.get('name'): str(p.get('value')) for p in params}
                if any(values.get(k) != v for k, v in expected_params.items()):
                    continue
                try:
                    eligible = instant(row['submissionTime']) >= after
                except (KeyError, TypeError, ValueError):
                    eligible = False
                if completion.job_outcome(row) == 'pending' and not eligible:
                    raise completion.CompletionBlocked('SPL-COMPLETION-DUPLICATE: active job predates required predecessors')
                if eligible and completion.job_outcome(row) != 'failed':
                    applicable.append(row)
            prerequisites = {'setup_outcome': 'verified', 'job_ready': True,
                'duplicate_check': 'clear', 'evidence_ref': str(self.output.relative_to(self.project))}
            handoff = owner.handoff(record, ctx, accepted['receipt'], plan['jobs'], job['id'], prerequisites,
                                    completed=list(completed))
            if handoff['status'] != 'ready_for_core_submission':
                raise completion.CompletionBlocked('SPL-COMPLETION-EVIDENCE: exact approved handoff unresolved')
            envelope = handoff['ess_delegation_contract']
            schema_check(envelope, json.loads((REPO / 'schemas/ess-delegation-contract.schema.json').read_text()))
            core.validate_request_payload(envelope['request_payload'])
            journal = owner.reserve(directory, envelope)
            saved = json.loads(journal.read_text())
            if applicable:
                chosen = max(applicable, key=lambda r: instant(r['submissionTime']))
                rid = str(chosen['requestId']); saved['reused_existing'] = True
            else:
                self.emit({'state': 'submitting_followup', 'job': job['id']})
                # Direct Core primitive: no CLI automatic 401 write retry.
                response = self.core_call(core.submit_job_request, props, token, envelope['request_payload'])
                rid = str(core.extract_request_id(response.body, response.headers))
            saved.update(status='accepted', request_id=rid, accepted_at=datetime.now(timezone.utc).isoformat())
            self.write(journal, saved)
        rid = saved['request_id']; end = self.monotonic() + plan['execution_options']['wait_seconds']
        self.emit({'state': 'monitoring_followup', 'job': job['id'], 'request_id': rid,
                   'poll_seconds': 30, 'stop': 'Interrupt to stop checks and remaining jobs'})
        while self.monotonic() < end:
            status = self.core_call(core.get_job_request, props, token, rid).body
            outcome = completion.job_outcome(status)
            saved.update(last_status=status, core_success=core.is_success_status(status),
                         last_observed_at=datetime.now(timezone.utc).isoformat())
            if outcome != 'pending':
                saved.update(status='terminal', terminal_state=status.get('state'))
                saved.setdefault('terminal_observed_at', saved['last_observed_at'])
                self.write(journal, saved)
                if outcome == 'failed':
                    raise completion.CompletionBlocked('SPL-COMPLETION-JOB: approved ESS job failed')
                return {**saved, 'evidence_ref': str(journal.relative_to(self.project))}
            self.write(journal, saved)
            self.emit({'state': 'followup_pending', 'job': job['id'], 'request_id': rid})
            wait_end = min(end, self.monotonic() + 30)
            while self.monotonic() < wait_end:
                self.sleep(min(1, wait_end - self.monotonic()))
        raise completion.CompletionBlocked('SPL-COMPLETION-TIMEOUT: retain request ID and resume checks')

    def write(self, path, value):
        from self_paced_session_runner import checkpoint
        checkpoint(path, value)

    def search(self, member):
        """Observe exact index identities without using the broken public title filter."""
        import self_paced_search as search
        r = member['request']; observed = self.observations[r['row_id']]
        reads, evidence = self.reads(r)
        # Probe is a read-only diagnostic, not general discovery/absence authority.
        # Exact positive index identity is sufficient to attest this item's
        # visibility; an empty/partial probe never proves absence or uniqueness.
        found = search.collect(r, evidence, reads, observed['parent']['learningItemTitle'], probe=True)
        match = (found.get('complete') is True and any(
            str(v.get('learningItemId')) == str(observed['parent']['learningItemId'])
            and v.get('learningItemNumber') == observed['parent']['learningItemNumber']
            for v in found.get('candidates', [])))
        result = {'status': 'visible' if match else 'unverified', 'route': search.ENDPOINT,
            'binding': binding(r), 'checked_at': datetime.now(timezone.utc).isoformat(),
            'learningItemId': str(observed['parent']['learningItemId']),
            'learningItemNumber': observed['parent']['learningItemNumber'],
            'complete': found.get('complete', False), 'exact_positive_identity': bool(match),
            'absence_proven': False, 'observation_ref': self.retain('specialist-search', found)}
        return result
