"""Create the selected VILT account with its nested meeting template, as in UI."""
import copy
from instructor_vilt_contract import CHILD, require, normalize
import instructor_skill_vilt_batch as batch
import instructor_skill_vilt_templates as meeting
import instructor_skill_vilt_user_validation as validation
import instructor_skill_template_save as save
import instructor_vilt_association as associations
import instructor_maintenance as instructors


def normalize_request(value):
    require(isinstance(value, dict) and {'vilt', 'templateSelection'} <= set(value)
            and not set(value) - {'vilt', 'templateSelection', 'providerTemplateStatus'},
            'Provide the retained VILT add request and selected meeting template')
    value = copy.deepcopy(value)
    value['vilt'] = normalize(value['vilt'])
    require(value['vilt']['operation'] == 'add', 'Combined create requires a new VILT association; never recreate an existing account')
    value['providerTemplateStatus'] = value.get('providerTemplateStatus', meeting.ACTIVE)
    require(value['providerTemplateStatus'] == value['vilt']['instructorProviderAccountStatus'] == meeting.ACTIVE,
            'Combined create supports Active account and template status only')
    return value


def prepare(services, value):
    value = normalize_request(value); request = value['vilt']
    validation_plan = validation.prepare(services, request)
    chosen = meeting.select(value['templateSelection'], validation_plan)
    parent, before = services.associations(request['target'])
    provider, account = services.resolve_account(request)
    metadata = services.metadata().get('children', {}).get(CHILD, {})
    require(('create', 'POST') in {(a.get('name'), a.get('method')) for a in metadata.get('collection', {}).get('actions', [])},
            'VILT account creation is not advertised')
    save.check_rest(metadata.get('children', {}).get(meeting.TEMPLATES, {}))
    attrs = {a['name']: a for a in metadata.get('attributes', [])}
    require(all(attrs.get(k, {}).get('updatable') is True and attrs[k].get('allowChanges') != 'never'
                for k in ('providerAccountId', 'instructorProviderUserName', 'instructorProviderAccountStatus')),
            'Nested account write fields are unavailable')
    values = associations.expected_values(request, parent, before, provider, account,
                                         contract='selected_provider_parent_context')
    require(parent['instructorNumber'] == validation_plan['body']['payload']['instructorNumber'], 'Instructor changed')
    snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    # Existing template lists on all other VILT accounts must be preserved too.
    old_templates = {}
    for row in before:
        key = str(row['instructorProviderAccountId'])
        observed = services.template_rows(request['target'], key)
        require(observed[:2] == (parent, before), 'Existing instructor accounts changed during preparation')
        old_templates[key] = observed[3]
    return {'context': dict(services.context), 'method': 'POST', 'path': batch.PATH,
            'body': batch.create(parent['instructorNumber'], values['providerAccountId'],
                                 values['instructorProviderUserName'], values['instructorProviderAccountStatus'], chosen),
            'expected': {'templateId': chosen['templateId'], 'providerTemplateType': chosen['providerTemplateType'],
                         'providerTemplateStatus': meeting.ACTIVE},
            'expectedAssociation': {k: values[k] for k in ('instructorNumber', 'providerAccountId',
                                      'instructorProviderUserName', 'instructorProviderAccountStatus')},
            'instructorNumber': parent['instructorNumber'], 'associationNumber': None,
            'createAssociation': True, 'validationBinding': meeting.binding(validation_plan),
            'preserve': {'root': {k: v for k, v in snapshot['values'].items() if k in instructors.PRESERVE},
                         'dff': snapshot['dff'], 'associations': before, 'templatesByAssociation': old_templates}}


def readback(services, request, plan):
    parent, rows = services.associations(request['vilt']['target'])
    matches = [row for row in rows if all(str(row.get(k)) == v for k, v in plan['expectedAssociation'].items())]
    require(len(matches) == 1, 'Combined account readback is missing or ambiguous; reconcile without replay')
    association = matches[0]; key = str(association['instructorProviderAccountId'])
    observed = services.template_rows(request['vilt']['target'], key)
    require(observed[:3] == (parent, rows, association), 'Account changed during combined readback')
    require(len(observed[3]) == 1, 'New account must contain exactly its selected meeting template')
    template = meeting.verify_readback({**plan['expected'],
        'instructorProviderAccountNumber': association['instructorProviderAccountNumber']}, [], observed[3])
    snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    ordered = lambda items: sorted(items, key=lambda row: str(row['instructorProviderAccountId']))
    require(all(snapshot['values'].get(k) == v for k, v in plan['preserve']['root'].items())
            and snapshot['dff'] == plan['preserve']['dff']
            and ordered([row for row in rows if str(row['instructorProviderAccountId']) != key])
                == ordered(plan['preserve']['associations']), 'Existing instructor/DFF/accounts changed')
    for old_id, old_templates in plan['preserve']['templatesByAssociation'].items():
        current = services.template_rows(request['vilt']['target'], old_id)
        require(current[:2] == (parent, rows) and current[3] == old_templates, 'Existing account templates changed')
    return {'verified': True, 'associationSaved': True, 'association': association, 'template': template,
            'preservationVerified': True, 'schedulingReadinessVerified': False}


def run_session(services, value, directory, **options):
    return save.run_session(services, value, directory, normalizer=normalize_request, preparer=prepare,
                            verifier=readback, **options)
