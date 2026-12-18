"""Recovery identities only; live owner metadata still determines writability."""
import re
from copy import deepcopy

CONTRACTS = {
    'goal-plan/goal-plans': ('GoalPlan', 'goalPlans'),
    'performance-library-goals/goal-library': ('ContentItem', 'libraryGoals'),
    'development-library-goals/goal-library': ('ContentItem', 'libraryGoals'),
    'review-period/review-periods': (None, 'reviewPeriods'),
}
TASK_CODES = {
    'goal-plan/goal-plans': 'HRG_MANAGE_GOAL_PLANS',
    'performance-library-goals/goal-library': 'HRG_MANAGE_GOAL_LIBRARY',
    'development-library-goals/goal-library': 'HRG_MANAGE_GOAL_LIBRARY',
    'review-period/review-periods': 'ORA_HRG_MANAGE_REVIEW_PERIODS',
}


def provider_identity(context, provider):
    owner = context.get('object')
    if owner not in CONTRACTS or provider not in ('native_hdl', 'fscr_hdl'):
        raise ValueError('Resolve the canonical owner and HDL provider')
    profile = context.get('packageProfile')
    if profile == 'goal_plan_template_goal':
        if (owner != 'goal-plan/goal-plans' or context.get('operation') != 'create'
                or set(context.get('requirements', {})) != {'Goal', 'GoalPlanGoal'}):
            raise ValueError('Template-goal packages require Goal and GoalPlanGoal create scope')
    elif profile not in (None, 'goal_plan') or (profile == 'goal_plan' and owner != 'goal-plan/goal-plans'):
        raise ValueError('Unsupported package profile for owner')
    name = CONTRACTS[owner][provider == 'fscr_hdl']
    if profile == 'goal_plan_template_goal' and provider == 'native_hdl':
        name = 'Goal'
    return name, 'ADF_VO' if provider == 'native_hdl' else 'ADF_REST'


def provider_schema_evidence(schema):
    """Capture stable Core schema facts without changing Core's reported type."""
    return dict(
        discriminator=schema.discriminator, objectType=schema.object_type,
        schemaSource=schema.schema_source,
        sections={s.discriminator: list(s.attribute_names) for s in schema.sections},
        components={name: dict(parent=c.get('ParentBusObjFileDiscriminator'),
                               supportedActions=deepcopy(c.get('SupportedActions')))
                    for name, c in schema.components.items()})


def validate_provider_metadata(context, provider, reported_type, schemas=None):
    """Validate provider-specific metadata; blank native types need schema proof.

    The returned family is an owning contract, never a replacement Core type.
    Explicit-type callers remain compatible; supplied schema evidence is always
    checked. A missing/failed metadata read is not an empty-type compatibility case.
    """
    expected, family = provider_identity(context, provider)
    if expected is None:
        raise ValueError('Provider is not applicable to this owner')
    if reported_type != family and not (provider == 'native_hdl' and reported_type == ''):
        raise ValueError('Selected provider has a mismatched object type')
    if schemas is None:
        if reported_type == '':
            raise ValueError('Blank native type requires current Core schema evidence')
        return family
    if not isinstance(schemas, list) or not schemas:
        raise ValueError('Complete provider schema evidence is required')
    if provider == 'native_hdl':
        from hdl_dat_validator import PROFILES
        owner = context['object']
        profile = ('goal_plan' if owner == 'goal-plan/goal-plans' else
                   'development_library_goal' if owner.startswith('development-') else
                   'performance_library_goal')
        allowed = PROFILES[profile]['components']
        if context.get('packageProfile') == 'goal_plan_template_goal':
            allowed = {'Goal.dat': allowed['Goal.dat']}
    else:
        allowed = {expected + '.dat': None}
    roots, sections = {}, {}
    for schema in schemas:
        if not isinstance(schema, dict):
            raise ValueError('Malformed provider schema evidence')
        root = schema.get('discriminator')
        permitted = allowed.get(str(root) + '.dat', ())
        if root in roots or str(root) + '.dat' not in allowed:
            raise ValueError('Unexpected or duplicate provider schema root')
        kind = schema.get('objectType')
        if kind != family and not (provider == 'native_hdl' and kind == ''):
            raise ValueError('Package member has a conflicting object type')
        if schema.get('schemaSource') != 'UCM_TEMPLATE':
            raise ValueError('Strict current UCM template evidence is required')
        columns, components = schema.get('sections'), schema.get('components')
        if (not isinstance(columns, dict) or root not in columns
                or not isinstance(components, dict) or root not in components
                or components[root].get('parent') not in (None, '')):
            raise ValueError('Provider root template/component identity is incomplete')
        roots[root] = schema
        for section, fields in columns.items():
            if not isinstance(fields, list) or not fields or len(set(fields)) != len(fields):
                raise ValueError('Provider template columns are incomplete')
            # Templates can advertise more sections than the owning package supports.
            # Such sections never acquire executable support from this evidence.
            if permitted is not None and section not in permitted:
                continue
            if section not in components:
                raise ValueError('Provider template section lacks component metadata')
            node, visited = section, set()
            while node != root:
                if node in visited or node not in components:
                    raise ValueError('Provider component hierarchy is invalid')
                visited.add(node)
                node = components[node].get('parent')
            sections.setdefault(section, []).append((fields, components[section]))
    if expected not in roots or roots[expected]['objectType'] != reported_type:
        raise ValueError('Reported provider identity differs from current schema')
    candidate = context.get('candidates', {}).get(provider, {})
    for component, fields in context.get('requirements', {}).items():
        for field in fields:
            mapped = candidate.get('fieldMappings', {}).get(component, {}).get(field)
            if not isinstance(mapped, dict):
                continue  # Existing capability selection reports missing mappings.
            matches = sections.get(mapped.get('section'), [])
            if not any(mapped.get('attribute') in columns and
                       context['operation'] in re.findall(r'create|update|delete',
                           str(meta.get('supportedActions')).lower())
                       for columns, meta in matches):
                raise ValueError('Requested field/component operation lacks current schema support')
    return family


def validate_target(owner, operation, target):
    """Bind direct CRUD to its exact resource/parent path; not an API capability grant."""
    from goal_object_references import CHILDREN as goal_children
    from library_goal_references import CHILDREN as library_children
    if owner not in CONTRACTS or operation not in ('create', 'update'):
        raise ValueError('Recovery requires an owning create/update contract')
    if (not isinstance(target, str) or not target.startswith('/')
            or re.search(r'[%?#\\\s]', target)
            or any(p in ('', '.', '..', 'action') for p in target[1:].split('/'))):
        raise ValueError('Recovery requires an exact safe resource path')
    parts = target[1:].split('/')
    roots = {CONTRACTS[owner][1]}
    if owner == 'goal-plan/goal-plans':
        roots.add('performanceGoalsV2')
    if parts[0] not in roots:
        raise ValueError('Recovery target belongs to another owner')
    children = goal_children if owner == 'goal-plan/goal-plans' else library_children if 'library-goals/' in owner else set()
    # collection[/id/child/collection ...][/id]
    index = 1
    while index + 2 < len(parts):
        if parts[index + 1] != 'child' or parts[index + 2] not in children:
            raise ValueError('Undeclared recovery child path')
        index += 3
    if len(parts) - index != (1 if operation == 'update' else 0):
        raise ValueError('Recovery target differs from create/update path shape')
    return target
