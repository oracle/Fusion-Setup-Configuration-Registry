"""Thin ordinary native-create host integration; Core owns capture and approval.

In-memory only. The selected workflow supplies rule evaluators and Core readers;
these are trusted providers, not JSON success switches. No transport, approval,
mutation, session export, retry or new ESS submission is implemented here.
"""
import json
from copy import deepcopy
from datetime import timedelta

import recommendation_contract as C
import recommendation_dependencies as Dependencies
import recommendation_discovery as Discovery
import recommendation_proposal as Proposal
import recommendation_saved_audiences as Saved


def merge(source, *results):
    """AND applicable subchecks; preserve errors, warnings and earliest expiry."""
    C.require(results and all(isinstance(r, dict) and r.get('source') == source
              and r.get('status') in ('passed', 'blocked', 'not_applicable')
              and isinstance(r.get('issues'), list) and isinstance(r.get('changes'), list)
              for r in results), 'Missing or invalid native-flow rule result')
    issues = [deepcopy(i) for r in results for i in r['issues']]
    C.require(all(isinstance(i, dict) and isinstance(i.get('message'), str)
                  and i['message'].strip() and i.get('severity') in (None, 'info', 'warning', 'error')
                  for i in issues), 'Malformed rule issue')
    blocked = any(r['status'] == 'blocked' for r in results) or any(i.get('severity') == 'error' for i in issues)
    value = {'source': source, 'status': 'blocked' if blocked else 'passed',
             'issues': issues, 'changes': [deepcopy(c) for r in results for c in r['changes']]}
    expiry = [Discovery.stamp(r['validUntil']) for r in results if 'validUntil' in r]
    if expiry:
        value['validUntil'] = min(expiry).isoformat()
    return value


class NativeCreation:
    """One profile, one Core capture; callers keep Core's exact approval UI.

    Construct after REC-LOOKUPS capture_native has produced current selection
    evidence. prepare_preview replays the ordered task checks, combines rather
    than replaces other lookups, qualifies discovery and checks Core's rows.
    evaluate_rule must perform all non-native checks of the given task resource
    using the selected workflow. It must never return a canned all-pass set.
    """
    def __init__(self, proposal, scope, *, now=Discovery.clock):
        Proposal.validate(proposal)
        C.require(len(proposal['units']) == 1, 'Native host requires one selected create')
        self.proposal = deepcopy(proposal)
        self.unit = self.proposal['units'][0]
        C.require(self.unit.get('nativeCreationContract') is not None, 'New ordinary native creation contract required')
        self.file_creation = self.unit['nativeCreationContract'].get('scope') == 'native_file_configuration_creation'
        self.native_schema = None
        self.native_key_mappings = None
        self.scope = deepcopy(scope)
        target = proposal['target']
        C.require(target == {'environment': scope.get('environment'), 'origin': scope.get('host'),
                             'principal': scope.get('principal')}, 'Native host target changed')
        Discovery.binding(self.unit['request'], scope)
        self.now = now
        self.state = 'prepared'
        self.submission = None

    def prepare_preview(self, session, *, evaluate_rule, reads, controls,
                        native_schema=None, native_key_mappings=None):
        C.require(self.state == 'prepared', 'Preview already attempted; reconcile without replay')
        # Fail closed after even a lost callback response; no automatic reuse.
        self.state = 'preparing'
        C.require(session.config.get('host') == self.scope['host']
                  and session.config.get('environment') == self.scope['environment']
                  and str(session.run_id) == self.scope['runbook'], 'Core session target or Run Book changed')
        # Match Core's JSON-lines boundary without changing its retained tuples.
        event = json.loads(json.dumps(session.event(), allow_nan=False))
        plan = event.get('taskValidation', {})
        C.require(event.get('state') == 'awaiting_task_rules' and plan.get('taskCode') == self.scope['task']
                  and plan.get('taskValidationStatus') == 'ready' and plan.get('executionRoute') == 'data-loader'
                  and len(event.get('records', [])) == 1, 'Wrong Core task or capture')
        C.require(reads.host == self.scope['host'] and reads.principal == self.scope['principal'], 'Reader context changed')
        self.record = deepcopy(event['records'][0])
        if self.file_creation:
            C.require(native_schema is not None, 'Native file preview requires current schema')
            self.native_schema = deepcopy(native_schema)
            self.native_key_mappings = deepcopy(native_key_mappings)
        Discovery.captured_matches(self.unit['request'], self.record,
                                  native_schema=self.native_schema, native_key_mappings=self.native_key_mappings)
        expected = ['ora_input_validation.md', 'ora_dependency_readiness.md', 'ora_reference_lookups.md',
                    'ora_design_enforcement.md', 'ora_error_handling.md']
        sources = [r['file'] for r in plan.get('ruleResources', [])]
        C.require(sources == expected, 'Task graph changed; qualify native host before preview')
        node_ids = ['REC-INPUT', 'REC-DEPENDENCIES', 'REC-LOOKUPS', 'REC-DESIGN', 'REC-GATE']
        for index, resource in enumerate(plan['ruleResources']):
            nodes = resource.get('nodes', [])
            C.require(len(nodes) == 1 and nodes[0].get('id') == node_ids[index]
                      and nodes[0].get('prerequisites') == ([] if index == 0 else [node_ids[index - 1]]),
                      'Task prerequisites changed; requalify native integration')
        results = []
        for resource in plan['ruleResources']:
            source = resource['file']
            base = evaluate_rule(deepcopy(resource))
            C.require(isinstance(base, dict) and base.get('status') == 'passed',
                      'Required workflow subcheck failed or missing: ' + source)
            base = merge(source, base)
            C.require(base['status'] == 'passed' and ('validUntil' not in base
                      or self.now() < Discovery.stamp(base['validUntil'])),
                      'Required workflow subcheck failed or expired: ' + source)
            parts = [base]
            if source == Dependencies.SOURCE:
                parts.append(Dependencies.evaluate(self.unit['request'], self.unit['savedListPolicy'],
                             creation=self.unit['nativeCreationContract']))
            if source == 'ora_reference_lookups.md':
                parts.append(Saved.access_rule(self.unit['request'], self.unit['audienceOrigins'],
                             self.proposal['target'], self.unit['unitFingerprint'], now=self.now().isoformat()))
                # Known missing/denied selection stops before discovery reads.
                C.require(parts[-1]['status'] == ('not_applicable' if self.file_creation else 'passed'),
                          'Native selection access failed')
                self.qualification = Discovery.qualify(self.unit['request'], self.scope, reads, controls, self.now())
                self.before = Discovery.baseline(self.unit['request'], self.scope, reads, self.qualification, self.now())
                parts.append({'source': source, 'status': 'passed', 'issues': [], 'changes': [],
                              'validUntil': (min(Discovery.stamp(self.before['checkedAt']), Discovery.stamp(self.qualification['checkedAt'])) + timedelta(seconds=Discovery.TTL)).isoformat()})
            if source == 'ora_error_handling.md':
                Proposal.validate(self.proposal)
                access = Saved.access_rule(self.unit['request'], self.unit['audienceOrigins'],
                         self.proposal['target'], self.unit['unitFingerprint'], now=self.now().isoformat())
                parts.append(dict(access, source=source))
                Discovery.validate_qualification(self.unit['request'], self.scope, self.qualification, self.now())
            result = merge(source, *parts)
            C.require(result['status'] == 'passed' and ('validUntil' not in result
                      or self.now() < Discovery.stamp(result['validUntil'])), 'Required rule failed or expired: ' + source)
            results.append(result)
        # Freshness is checked locally through preview preparation. The existing
        # Core session owns approval/submission expiry and accepts only its public
        # rule fields; it does not enforce the pillar's absolute evidence deadline.
        deadlines = [Discovery.stamp(r['validUntil']) for r in results if 'validUntil' in r]
        deadline = min(deadlines) if deadlines else None
        C.require(deadline is None or self.now() < deadline, 'Required evidence expired before Core rules')
        core_results = [{key: deepcopy(result[key]) for key in ('source', 'status', 'issues', 'changes')}
                        for result in results]
        core_results[-1]['issues'].append({'severity': 'warning', 'message':
            'Evidence freshness was checked before preview. Existing Core session expiry applies '
            'during approval and submission; no absolute evidence-expiry enforcement is claimed.'})
        response = session.handle({'command': 'rules', 'ruleResults': core_results})
        C.require(response.get('rulesAccepted') is True, 'Core rejected task findings')
        C.require(deadline is None or self.now() < deadline, 'Required evidence expired before Core preview')
        preview = session.handle({'command': 'preview'})
        C.require(preview.get('state') == 'awaiting_approval', 'Core did not produce an approval preview')
        self.state = 'awaiting_core_approval'
        return preview

    def record_submission(self, receipt):
        """Only after Core returns its accepted receipt; no approval reconstruction."""
        C.require(self.state == 'awaiting_core_approval', 'No pending preview or submission already recorded')
        self.state = 'submission_uncertain'
        self.submission = Discovery.bind_submission(self.unit['request'], self.scope, self.before,
                                                    self.record, receipt, self.now(),
                                                    native_schema=self.native_schema,
                                                    native_key_mappings=self.native_key_mappings)
        self.state = 'accepted'
        return deepcopy(self.submission)

    def recover_configuration(self, reads, load, qualification):
        C.require(self.submission is not None, 'Recover original Core receipt; never recreate')
        result = Discovery.recover(self.unit['request'], self.scope, reads, self.submission, load,
                                   qualification, self.now())
        return {'configuration': result, 'processing': 'unverified', 'boundedOutcomes': 'unverified',
                'completeAudience': 'unverified', 'profileLineage': 'unverified',
                'automaticRetry': False, 'endToEndVerified': False}
