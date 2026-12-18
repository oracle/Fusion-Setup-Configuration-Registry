"""Review Period and Goal Plan reference preflight; Core owns HTTP and auth.

Bindings are trusted current owner metadata, never requirements-document input.
No persisted lookup cache. Each prepare call constructs a new GET-only reader.
"""
from copy import deepcopy
from datetime import datetime, timezone

from library_goal_references import ReferenceReader, ReferenceResolutionError, digest, _active, positive_id
from library_goal_reference_handoff import map_rows
from library_goal_references import validate_resolution

OBJECTS = {'review_period', 'goal_plan', 'plan_goal', 'included_worker', 'excluded_worker',
           'eligibility_profile', 'document_association', 'assignee', 'goal_task',
           'goal_measurement', 'goal_target_outcome', 'goal_dff'}
CHILDREN = {'performanceGoals':'plan_goal', 'perfGoalIncludedWorkers':'included_worker',
            'perfGoalExcludedWorkers':'excluded_worker', 'perfGoalEligibilityProfiles':'eligibility_profile',
            'associatedPerfDocumentTypes':'document_association', 'perfGoalMeasurements':'goal_measurement',
            'perfGoalTasks':'goal_task', 'perfGoalTargetOutcomes':'goal_target_outcome',
            'perfGoalsDFF':'goal_dff', 'goalPlanDFF':'goal_dff'}
REFERENCE_FIELDS = {'ReviewPeriodId', 'GoalPlanId', 'MassRequestId', 'ReferenceContentItemId',
    'PersonId', 'AssignmentId', 'AssignedByPersonId', 'ManagerAssignmentId', 'OrganizationId',
    'EligibilityProfileId', 'DocumentTypeId', 'GoalPlanDocumentTypeId', 'GoalId', 'GoalPlanGoalId',
    'GoalPlanAssignmentId', 'StatusCode', 'GoalPlanActiveCode', 'GoalAccessLevelCode', 'EvaluationType',
    'CanDelHRGoal', 'PriorityCode', 'CategoryCode', 'AllowDelGoalCode', 'TypeId', 'TypeItemId',
    'TaskTypeCode', 'UomCode', 'LevelCode', 'TargetTypeCode', 'TargetCriteriaCode', 'RelationshipCode',
    'Language', 'MeasurementTypeCode', 'ContentTypeId', 'ContentSupplierCode'}
ALIASES = {'ReviewPeriodName':'ReviewPeriodId', 'EligibilityProfileName':'EligibilityProfileId',
           'DocumentTypeName':'DocumentTypeId', 'SourceLibraryGoalName':'ReferenceContentItemId'}
LOCAL = {'CascadingLevel': {'0':'Self','1':'Direct reports','2':'Self and direct reports',
                          '999999':'All reports','1000000':'Self and all reports'}}


def needs_reference(field, object_name):
    if field in ALIASES and not (field == 'ReviewPeriodName' and object_name == 'review_period'): return True
    if field in {'GoalPlanExternalId','GoalExternalId','SourceSystemId'}: return False
    return field in REFERENCE_FIELDS or field in LOCAL or field.endswith(('Id', 'Code')) or object_name == 'goal_dff'


def required_locations(rows, objects):
    found = set()
    def walk(row, obj, prefix):
        for field, value in row.items():
            path = prefix + '.' + field
            if isinstance(value, list) and any(isinstance(x, dict) for x in value):
                if field not in CHILDREN:
                    raise ReferenceResolutionError('CHILD_REFERENCE_CONTRACT_REQUIRED: ' + path)
                if any(not isinstance(x, dict) for x in value):
                    raise ReferenceResolutionError('CHILD_ROWS_INVALID')
                for i, child in enumerate(value): walk(child, CHILDREN[field], path + f'[{i}]')
            elif needs_reference(field, obj): found.add(path)
    for i, (row, obj) in enumerate(zip(rows, objects)): walk(row, obj, str(i))
    return found


def prepare(rows, *, objects, get, environment, run_id, provider, bindings=None,
            mappings=None, writable_fields=None, hcm_root='/hcmRestApi/resources/latest'):
    """Resolve explicit rows; existing owner builders still apply business defaults.

    `bindings` keys are object.field or exact row paths. kind=lookup/lov/enum
    uses ReferenceReader. kind=record reads one trusted current item path and
    extracts valueField; expected values bind it to its parent/person/variant.
    Fields without a grounded binding block; no inferred lookup type names.
    """
    if not rows or len(rows) != len(objects) or set(objects) - OBJECTS or any(not isinstance(r, dict) for r in rows):
        raise ReferenceResolutionError('OBJECT_REFERENCE_ROWS_INVALID')
    reader = ReferenceReader(get, environment=environment, run_id=run_id, hcm_root=hcm_root)
    bindings = deepcopy(bindings or {})
    evidence = {}
    selected_records = {}
    parent_contexts = {}
    def resolve(field, value, obj, path):
        binding = bindings.get(path, bindings.get(obj + '.' + field))
        if obj == 'plan_goal' and field in {'GoalSourceCode','GoalVersionTypeCode'}:
            binding = {'kind':'enum','values': {('HR' if field == 'GoalSourceCode' else 'MASS_REQ'): ('HR' if field == 'GoalSourceCode' else 'MASS_REQ')}}
        if field == 'ReviewPeriodId' and value is None and obj == 'goal_plan':
            return None, reader.proof(field, None, 'Primary Goal Plan contract', requested=None)
        if field == 'ReferenceContentItemId' and value is None and obj == 'plan_goal':
            return None, reader.proof(field, None, 'Non-library goal contract', requested=None)
        if field in {'PersonId','AssignmentId','AssignedByPersonId','ManagerAssignmentId','DocumentTypeId','ReviewPeriodId','MassRequestId','ReferenceContentItemId','GoalPlanGoalId','GoalPlanDocumentTypeId','GoalPlanAssignmentId'} and binding and binding.get('kind') not in {'record','caller'}:
            raise ReferenceResolutionError('IDENTITY_RECORD_BINDING_REQUIRED')
        if field.endswith('Id') and binding and binding.get('kind') in {'lookup','enum'}:
            raise ReferenceResolutionError('IDENTITY_RECORD_OR_LOV_REQUIRED')
        if field in LOCAL:
            binding = {'kind':'enum','values':LOCAL[field]}
        if field == 'StatusCode' and obj == 'review_period':
            return reader.code(field, value, 'ACTIVE_INACTIVE')
        if field == 'PriorityCode' and obj == 'plan_goal':
            return reader.code(field, value, 'HRG_PRIORITY')
        if field == 'EligibilityProfileId' and obj == 'eligibility_profile':
            from importlib.util import spec_from_file_location, module_from_spec
            from library_goal_references import AREA
            spec = spec_from_file_location('gm_reference_runtime', AREA/'goal-plan/goal-plans/scripts/goal_plan_runtime.py')
            runtime = module_from_spec(spec); spec.loader.exec_module(runtime)
            resource, metadata = reader.describe('eligibilityProfilesLOV')
            candidates = reader.pages(resource)
            if str(value).isdigit():
                candidates = [r for r in candidates if str(r.get('EligyPrflId')) == str(value)]
                if len(candidates) != 1: raise ReferenceResolutionError('ELIGIBILITY_PROFILE_ID_UNRESOLVED')
                name = candidates[0].get('Name')
            else: name = value
            selected = runtime.resolve_goal_eligibility_profile(candidates, pagination_complete=True, exact_name=name)
            # Runtime helper returns a result envelope, not necessarily a selected row.
            if selected.get('Outcome') != 'RESOLVED': raise ReferenceResolutionError('ELIGIBILITY_PROFILE_UNRESOLVED')
            item = selected['Profile']
            resolved = positive_id(item['EligibilityProfileId'])
            return resolved, reader.proof(field, resolved, resource, requested=value, selected=item)
        if not binding and field in {'ReviewPeriodId','OrganizationId'}:
            resources = {
                'ReviewPeriodId':('reviewPeriodsLOV',['ReviewPeriodId'],['ReviewPeriodName','Name']),
                'DocumentTypeId':('talentPerformanceDocumentTypes',['DocumentTypeId'],['DocumentTypeName','Name']),
                'OrganizationId':('departmentsLov',['OrganizationId','DepartmentId'],['Name','DepartmentName'])}
            resource, ids, names = resources[field]
            resolved, proof = reader.lov(field,value,dict(resource=resource,idFields=ids,nameFields=names,requested=value))
            if field == 'ReviewPeriodId':
                root, _ = reader.describe('reviewPeriods')
                detail = reader.read(root + '/' + str(resolved) + '?fields=*')
                if str(detail.get('ReviewPeriodId')) != str(resolved) or detail.get('StatusCode') != 'A':
                    raise ReferenceResolutionError('REVIEW_PERIOD_NOT_ACTIVE')
                selected_records[path] = detail
                proof = reader.proof(field,resolved,root,requested=value,selected=detail)
            return resolved, proof
        if not binding: raise ReferenceResolutionError('OBJECT_REFERENCE_BINDING_REQUIRED: ' + path)
        if binding.get('kind') == 'caller':
            if obj not in {'plan_goal','goal_plan'}:
                raise ReferenceResolutionError('CALLER_CANNOT_SELECT_WORKER_POPULATION')
            if field not in {'PersonId','AssignmentId','AssignedByPersonId'}:
                raise ReferenceResolutionError('CALLER_REFERENCE_FIELD_INVALID')
            from importlib.util import spec_from_file_location, module_from_spec
            from library_goal_references import AREA
            spec = spec_from_file_location('gm_caller_runtime', AREA/'goal-plan/goal-plans/scripts/goal_plan_runtime.py')
            runtime = module_from_spec(spec); spec.loader.exec_module(runtime)
            root, metadata = reader.describe('workerAssignmentsLOV')
            if not any(f.get('name') == 'findMyAssignments' for f in metadata.get('collection',{}).get('finders',[])):
                raise ReferenceResolutionError('CALLER_FINDER_REQUIRED')
            candidates = reader.pages(root, {'finder':'findMyAssignments'})
            caller = runtime.resolve_active_primary_admin({'items':[r for r in candidates if _active(r,reader.today)],'hasMore':False})
            resolved = positive_id(caller['PersonId' if field == 'AssignedByPersonId' else field])
            if str(value) != str(resolved) and value != 'current user':
                raise ReferenceResolutionError('CALLER_IDENTITY_MISMATCH')
            selected_records[path] = dict(caller,AssignmentStatusType='ACTIVE')
            return resolved, reader.proof(field,resolved,root+'?finder=findMyAssignments',requested=value,selected=caller)
        if binding.get('kind') == 'record':
            record = reader.read(binding['path'])
            expected = binding.get('expected')
            if not isinstance(expected, dict) or not expected:
                raise ReferenceResolutionError('REFERENCE_RECORD_SCOPE_REQUIRED')
            if 'items' in record:
                from urllib.parse import urlsplit, parse_qsl
                parsed = urlsplit(binding['path'])
                candidates = reader.pages(parsed.path, dict(parse_qsl(parsed.query)))
                matches = [row for row in candidates if all(str(row.get(k)) == str(v) for k,v in expected.items())]
                if len(matches) != 1: raise ReferenceResolutionError('REFERENCE_RECORD_EXACT_MATCH_REQUIRED')
                record = matches[0]
            if any(str(record.get(k)) != str(v) for k,v in expected.items()):
                raise ReferenceResolutionError('REFERENCE_RECORD_SCOPE_MISMATCH')
            if field in {'AssignmentId','ManagerAssignmentId'} and str(record.get('AssignmentStatusType',record.get('AssignmentStatusTypeCode',''))).upper() not in {'A','ACTIVE','ACTIVE_PROCESS'}:
                raise ReferenceResolutionError('ASSIGNMENT_ACTIVE_EVIDENCE_REQUIRED')
            if field == 'MassRequestId' and (not record.get('GoalPlanId') or record.get('PrimaryGoalPlanFlag') is not False or not record.get('ReviewPeriodId')):
                raise ReferenceResolutionError('MASS_REQUEST_REGULAR_PLAN_REQUIRED')
            if field == 'ReviewPeriodId' and record.get('StatusCode') != 'A':
                raise ReferenceResolutionError('REVIEW_PERIOD_NOT_ACTIVE')
            if field == 'DocumentTypeId':
                bounds = binding.get('coverage')
                if not isinstance(bounds,dict) or record.get('Status') not in {'A','ACTIVE','Active'}:
                    raise ReferenceResolutionError('DOCUMENT_ACTIVE_COVERAGE_REQUIRED')
                from datetime import date
                try:
                    if not date.fromisoformat(record['DateFrom']) <= date.fromisoformat(bounds['StartDate']) <= date.fromisoformat(bounds['EndDate']) <= date.fromisoformat(record['DateTo']): raise ValueError()
                except (KeyError,ValueError,TypeError) as exc:
                    raise ReferenceResolutionError('DOCUMENT_DATE_COVERAGE_INVALID') from exc
            if not _active({**record, **({'Status':'A'} if field == 'DocumentTypeId' else {})}, reader.today): raise ReferenceResolutionError('REFERENCE_RECORD_INACTIVE')
            if field == 'ReferenceContentItemId' and (record.get('TypeCode') != 'PERFORMANCE' or record.get('StatusCode') != 'A'):
                raise ReferenceResolutionError('LIBRARY_SOURCE_NOT_ACTIVE_PERFORMANCE')
            resolved = record.get(binding.get('valueField', field))
            if field.endswith('Id'): resolved = positive_id(resolved)
            if str(value) != str(resolved):
                name_field = binding.get('nameField')
                if not name_field or str(record.get(name_field, '')).strip().casefold() != str(value).strip().casefold():
                    raise ReferenceResolutionError('REFERENCE_RECORD_SELECTOR_MISMATCH')
            selected_records[path] = record
            proof = reader.proof(field, resolved, binding['path'], requested=value, selected=record)
            if record.get('GoalPlanId') is not None: proof['parentGoalPlanId'] = positive_id(record['GoalPlanId'])
            return resolved, proof
        # Use metadata-supplied bindings, with no Library Goal default semantics.
        if binding.get('kind') == 'lookup': return reader.code(field,value,binding['lookupType'])
        if binding.get('kind') == 'lov': return reader.lov(field,value,dict(binding,requested=value))
        if binding.get('kind') != 'enum': raise ReferenceResolutionError('REFERENCE_CONTRACT_INVALID')
        from library_goal_references import _select
        code, selected = _select([{'code':k,'meaning':v} for k,v in binding.get('values',{}).items()], value, 'code','meaning',today=reader.today)
        return code, reader.proof(field,code,'current owner metadata',requested=value,selected=selected)
    def walk(row, obj, prefix, parent=None):
        result = {}
        parent_binding = bindings.get(prefix + '.__parent')
        if parent_binding:
            parent_row = reader.read(parent_binding['path'])
            parent_id = positive_id(parent_row.get('GoalPlanId'))
            if parent_id != positive_id(parent_binding.get('GoalPlanId')) or parent is not None and parent_id != parent:
                raise ReferenceResolutionError('CHILD_PARENT_BINDING_MISMATCH')
            parent = parent_id
            evidence[prefix + '.__parent'] = reader.proof('ParentGoalPlanId',parent,parent_binding['path'],requested=parent,selected=parent_row)
        # Resolve a supplied parent before walking children, regardless of input order.
        if 'GoalPlanId' in row:
            value, proof = resolve('GoalPlanId',row['GoalPlanId'],obj,prefix+'.GoalPlanId')
            if parent is not None and value != parent: raise ReferenceResolutionError('CHILD_PARENT_BINDING_MISMATCH')
            parent = value
            result['GoalPlanId'] = value
            evidence[prefix+'.GoalPlanId'] = proof
        if parent is not None: parent_contexts[prefix] = parent

        for supplied,value in row.items():
            if supplied == 'GoalPlanId': continue
            field = ALIASES.get(supplied, supplied) if not (supplied == 'ReviewPeriodName' and obj == 'review_period') else supplied
            if field in result or field != supplied and field in row: raise ReferenceResolutionError('REFERENCE_DUPLICATE_SELECTOR')
            path = prefix + '.' + field
            if field in CHILDREN:
                if not isinstance(value,list) or any(not isinstance(x,dict) for x in value): raise ReferenceResolutionError('CHILD_ROWS_INVALID')
                result[field] = [walk(child, CHILDREN[field], path+f'[{i}]', parent) for i,child in enumerate(value)]
            elif needs_reference(field,obj): result[field],evidence[path] = resolve(field,value,obj,path)
            else: result[field] = deepcopy(value)
        if obj in {'included_worker','excluded_worker','plan_goal'} and 'AssignmentId' in result:
            record = selected_records.get(prefix + '.AssignmentId')
            if not record or str(record.get('PersonId')) != str(result.get('PersonId')) or str(record.get('AssignmentId')) != str(result['AssignmentId']):
                raise ReferenceResolutionError('PERSON_ASSIGNMENT_BINDING_REQUIRED')
            if str(record.get('AssignmentStatusType', record.get('AssignmentStatusTypeCode',''))).upper() not in {'A','ACTIVE','ACTIVE_PROCESS'}:
                raise ReferenceResolutionError('ASSIGNMENT_ACTIVE_EVIDENCE_REQUIRED')
        if 'MassRequestId' in result:
            record = selected_records.get(prefix + '.MassRequestId',{})
            if parent is None or str(record.get('GoalPlanId')) != str(parent):
                raise ReferenceResolutionError('MASS_REQUEST_PARENT_MISMATCH')
        for identity in ('GoalPlanGoalId','GoalPlanDocumentTypeId','GoalPlanAssignmentId'):
            if identity in result:
                record = selected_records.get(prefix + '.' + identity)
                if not record or parent is None or str(record.get('GoalPlanId')) != str(parent):
                    raise ReferenceResolutionError('CHILD_PARENT_BINDING_REQUIRED')
        # CascadingLevel saves a selector. ESS resolves its report population.
        if obj == 'plan_goal' and 'AssignedByPersonId' in result and str(result['AssignedByPersonId']) != str(result.get('PersonId')):
            raise ReferenceResolutionError('ADMIN_ASSIGNED_BY_MISMATCH')
        if obj == 'plan_goal' and 'AssignmentId' in result:
            record = selected_records[prefix + '.AssignmentId']
            if record.get('AssignmentIsActivePrimary') is not True and record.get('AssignmentPrimaryFlag') not in {'Y', True}:
                raise ReferenceResolutionError('ADMIN_PRIMARY_ASSIGNMENT_REQUIRED')
        if obj == 'goal_plan' and result.get('ReviewPeriodId') is not None:
            period = selected_records.get(prefix + '.ReviewPeriodId')
            if period and 'StartDate' in result and 'EndDate' in result:
                from datetime import date
                try:
                    if not date.fromisoformat(period['StartDate']) <= date.fromisoformat(result['StartDate']) <= date.fromisoformat(result['EndDate']) <= date.fromisoformat(period['EndDate']):
                        raise ValueError()
                except (KeyError,TypeError,ValueError) as exc:
                    raise ReferenceResolutionError('REVIEW_PERIOD_DATE_ENVELOPE_INVALID') from exc
        if obj == 'goal_plan' and result.get('ReviewPeriodId', 1) is None and result.get('PrimaryGoalPlanFlag') is not True:
            raise ReferenceResolutionError('NULL_REVIEW_PERIOD_REQUIRES_PRIMARY_PLAN')
        return result
    canonical = [walk(row,obj,str(i)) for i,(row,obj) in enumerate(zip(rows,objects))]
    required_locations(canonical, objects)
    resolution = {'version':1,'environment':environment,'runId':run_id,'variant':'GOAL_OBJECTS',
        'rows':canonical,'rowDigest':digest(canonical),'evidence':evidence,
        'referenceLocations':sorted(evidence),'verifiedAt':datetime.now(timezone.utc).isoformat()}
    return {'provider':provider,'objects':list(objects),'resolution':resolution,'canonicalRows':canonical,
            'parentContexts':parent_contexts, 'mappings':deepcopy(mappings or {}),
            'capturedRows':map_rows(canonical,provider=provider,mappings=mappings,writable_fields=writable_fields)}


def validate_capture(capture, *, rows, environment, run_id, providers, objects=None):
    if not isinstance(capture,dict) or capture.get('provider') not in providers:
        raise ReferenceResolutionError('OBJECT_REFERENCE_CAPTURE_REQUIRED')
    canonical = capture.get('canonicalRows')
    declared = capture.get('objects')
    if not isinstance(canonical,list) or not canonical or not isinstance(declared,list) or len(canonical)!=len(declared) or set(declared)-OBJECTS:
        raise ReferenceResolutionError('OBJECT_REFERENCE_CAPTURE_INVALID')
    if objects is not None and declared != objects: raise ReferenceResolutionError('REFERENCE_OBJECT_MISMATCH')
    proof = capture.get('resolution',{})
    required = required_locations(canonical, declared)
    if not required <= set(proof.get('evidence',{})): raise ReferenceResolutionError('OBJECT_REFERENCE_EVIDENCE_REQUIRED')
    def check_values(row, obj, prefix, parent=None):
        parent_proof = proof.get('evidence',{}).get(prefix+'.__parent')
        if parent_proof:
            selected_parent = positive_id(parent_proof.get('values',{}).get('ParentGoalPlanId'))
            if parent is not None and parent != selected_parent: raise ReferenceResolutionError('CHILD_PARENT_BINDING_MISMATCH')
            parent = selected_parent
        if 'GoalPlanId' in row:
            if parent is not None and parent != row['GoalPlanId']: raise ReferenceResolutionError('CHILD_PARENT_BINDING_MISMATCH')
            parent = row['GoalPlanId']
        if capture.get('parentContexts',{}).get(prefix) != parent:
            raise ReferenceResolutionError('CHILD_PARENT_CONTEXT_CHANGED')
        if 'MassRequestId' in row:
            mass_request = proof.get('evidence',{}).get(prefix+'.MassRequestId',{})
            if parent is None or mass_request.get('parentGoalPlanId') != parent:
                raise ReferenceResolutionError('MASS_REQUEST_PARENT_MISMATCH')
        for identity in ('GoalPlanGoalId','GoalPlanDocumentTypeId','GoalPlanAssignmentId'):
            if identity in row and (parent is None or proof.get('evidence',{}).get(prefix+'.'+identity,{}).get('parentGoalPlanId') != parent):
                raise ReferenceResolutionError('CHILD_PARENT_BINDING_MISMATCH')
        if obj == 'included_worker' and 'CascadingLevel' in row:
            if not isinstance(row['CascadingLevel'], str) or row['CascadingLevel'] not in LOCAL['CascadingLevel']:
                raise ReferenceResolutionError('CASCADING_LEVEL_INVALID')
        for field,value in row.items():
            location = prefix + '.' + field
            if field in CHILDREN:
                for i,child in enumerate(value): check_values(child,CHILDREN[field],location+f'[{i}]',parent)
            elif needs_reference(field,obj):
                values = proof.get('evidence',{}).get(location,{}).get('values',{})
                if field not in values or values[field] != value:
                    raise ReferenceResolutionError('OBJECT_REFERENCE_VALUE_MISMATCH: ' + location)
    for i,(row,obj) in enumerate(zip(canonical,declared)): check_values(row,obj,str(i))
    stable = validate_resolution(proof, rows=canonical, environment=environment, run_id=run_id, variant='GOAL_OBJECTS')
    expected = map_rows(canonical,provider=capture['provider'],mappings=capture.get('mappings'))
    if expected != rows or expected != capture.get('capturedRows'): raise ReferenceResolutionError('REFERENCE_TRANSPORT_CAPTURE_CHANGED')
    return {**deepcopy(capture),'resolution':stable}


def request_rows(request, owner):
    """Determine the object per REST part from the selected route, not user labels."""
    from urllib.parse import urlsplit
    root_object = 'review_period' if owner.startswith('review-period/') else 'goal_plan'
    body = request.get('body')
    if request.get('method') == 'DELETE' or body is None: return [], []
    parts = body.get('parts') if isinstance(body,dict) else None
    entries = parts if isinstance(parts,list) else [{'path':urlsplit(request['url']).path,'payload':body}]
    rows, objects = [], []
    for part in entries:
        if part.get('operation') == 'delete': continue
        path = part.get('path','')
        obj = root_object
        segments = path.split('/')
        if 'performanceGoalsV2' in segments: obj='plan_goal'
        if 'goalPlanAssignees' in segments: obj='assignee'
        for i,segment in enumerate(segments):
            if segment == 'child':
                name = segments[i+1] if i+1<len(segments) else ''
                if name not in CHILDREN: raise ReferenceResolutionError('CHILD_REFERENCE_CONTRACT_REQUIRED: ' + name)
                obj = CHILDREN[name]
        row = part.get('payload')
        if not isinstance(row,dict): raise ReferenceResolutionError('OBJECT_REFERENCE_ROWS_INVALID')
        rows.append(row); objects.append(obj)
    return rows, objects


def guard_if_required(capture, *, rows, objects, environment, run_id, providers):
    required = required_locations(rows, objects)
    if not required and capture is None: return None
    return validate_capture(capture,rows=rows,objects=objects,environment=environment,run_id=run_id,providers=providers)


def validate_request_parents(capture, request):
    """Bind standalone child evidence to the actual selected goalPlans route."""
    from urllib.parse import urlsplit
    body=request.get('body') or {}
    parts=body.get('parts') or [{'path':urlsplit(request['url']).path,'payload':body}]
    index=0
    for part in parts:
        if part.get('operation')=='delete': continue
        segments=part.get('path','').split('/')
        if 'goalPlans' in segments and 'child' in segments:
            pos=segments.index('goalPlans')
            parent_path='/'.join(segments[pos:pos+2])
            proofs=capture['resolution']['evidence']
            parent=proofs.get(str(index)+'.__parent',proofs.get(str(index)+'.GoalPlanId',{}))
            source=urlsplit(parent.get('source','')).path.split('/')
            if 'goalPlans' not in source or '/'.join(source[source.index('goalPlans'):source.index('goalPlans')+2]) != parent_path:
                raise ReferenceResolutionError('REQUEST_PARENT_EVIDENCE_REQUIRED')
        index+=1
