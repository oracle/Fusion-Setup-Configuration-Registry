"""Read-only Events instructor/supplier identity and date eligibility owner.

Names are intake references; only resolved numbers can reach registered fields.
No resource creation, mutation, substitutes, or inferred instructor-list encoding.
"""
from copy import deepcopy
from datetime import date, datetime
import re
from community_create_resolver import VERSION, resource, attributes, module
from event_live_values import enabled_code

BASE = f'/hcmRestApi/resources/{VERSION}/'
RESOURCES = {
    'instructor': ('learningInstructors','instructorNumber','instructorId','personDisplayName','instructorStatus','findByInstructorNumber'),
    'supplier': ('learningTrainingSuppliers','trainingSupplierNumber','trainingSupplierId','trainingSupplierTitle','trainingSupplierStatus','findByTrainingSupplierNumber'),
}
ROOTS = tuple(BASE + v[0] for v in RESOURCES.values()) + (BASE+'workersLov',)
RESOURCE_STATUS = 'ORA_WLF_RESOURCE_STATUS'
# Pure read-only selector used by the working Learning Resources supplier flow.
supplier_search = module('events_supplier_search',
    'pillars/hcm/learning-management/learning-resources/scripts/supplier_search.py')


def finders(node):
    return {f['name']:{a['name'] for a in f.get('attributes',[])}
            for f in node.get('collection',{}).get('finders',[])}


def resolve(reads, kind, reference, start, end):
    if kind not in RESOURCES or not isinstance(reference,dict) or set(reference)!={'kind','value'}:
        raise ValueError('EVT-RESOURCE: exact kind/value reference required')
    name, number, identifier, label, status, finder = RESOURCES[kind]
    key = {'number':number,'id':identifier,'name':label}.get(reference['kind'])
    value = str(reference['value']).strip()
    if not key or not value or any(c in value for c in '\x00\r\n|'):
        raise ValueError('EVT-RESOURCE: use a nonblank name, number or ID')
    if reference['kind']=='number' and not re.fullmatch(r'[A-Za-z0-9_-]+',value):
        raise ValueError('EVT-RESOURCE: invalid resource number')
    if reference['kind']=='id' and not re.fullmatch(r'[1-9][0-9]*',value):
        raise ValueError('EVT-RESOURCE: invalid resource ID')
    path = BASE + name
    desc = resource(reads.get(path+'/describe'),name)
    if not {number,identifier,label,status} <= set(attributes(desc)):
        raise ValueError('EVT-RESOURCE: current identity/status metadata missing')
    contracts = finders(desc)
    if number not in contracts.get(finder,set()):
        raise ValueError('EVT-RESOURCE: exact-number finder unavailable')
    # Match the working resource owners: exact number finder, supplier selector,
    # or complete existing-instructor directory. No date finder is invented.
    if kind=='supplier':
        query=supplier_search.query(reference['kind'],value)
    elif reference['kind']=='number':
        query={'finder':finder+';'+number+'='+value}
    else:
        query=None
    rows = reads.pages(path,query)
    matches = [r for r in rows if str(r.get(key,'')).strip().casefold()==value.casefold()]
    if len(matches)!=1:
        raise ValueError(f'EVT-RESOURCE: {kind} reference has {len(matches)} accessible matches; select one exact identity')
    row = matches[0]
    if any(row.get(k) in ('',None) for k in (number,identifier,label,status)):
        raise ValueError('EVT-RESOURCE: incomplete resolved identity/status')
    canonical = str(row.get(number,''))
    if not re.fullmatch(r'[A-Za-z0-9_-]+',canonical):
        raise ValueError('EVT-RESOURCE: unsupported canonical resource number')
    first,last=date.fromisoformat(start[:10]),date.fromisoformat(end[:10])
    if last<first:
        raise ValueError('EVT-RESOURCE: eligibility window must be ordered')
    # These resource owners use current, non-date-effective identities. An
    # optional SysEffectiveDate object is not evidence of a temporal contract.
    if any('effective' in field.lower() for field in attributes(desc)):
        raise ValueError('EVT-RESOURCE: date-effective resource metadata requires owner qualification')
    exact=reads.pages(path,{'finder':finder+';'+number+'='+canonical})
    if len(exact)!=1 or str(exact[0].get(identifier))!=str(row[identifier]) or exact[0].get(number)!=canonical:
        raise ValueError('EVT-RESOURCE: resource identity changed during resolution')
    if exact[0].get(label)!=row[label] or (kind=='instructor' and exact[0].get('personId')!=row.get('personId')):
        raise ValueError('EVT-RESOURCE: selected resource reference changed during resolution')
    active=enabled_code(reads,RESOURCE_STATUS,'ORA_ACTIVE')
    if row[status]!=active or exact[0].get(status)!=active:
        raise ValueError('EVT-RESOURCE: '+kind+' must be Active')
    person=None
    if kind=='instructor':
        person_id=str(exact[0].get('personId',''))
        if not re.fullmatch(r'[1-9][0-9]*',person_id):
            raise ValueError('EVT-RESOURCE: instructor person identity missing')
        people=reads.pages(BASE+'workersLov',{'finder':
            'findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,'
            'AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,'
            'FilterAttributes=DisplayName PersonNumber DepartmentName',
            'q':'PersonId='+person_id,'fields':'PersonId,PersonNumber,DisplayName,AssignmentStatusType'})
        matched=[p for p in people if str(p.get('PersonId'))==person_id]
        if len(matched)!=1 or not matched[0].get('PersonNumber') or matched[0].get('AssignmentStatusType')!='ACTIVE':
            raise ValueError('EVT-RESOURCE: instructor person must be uniquely visible and Active')
        person={'id':person_id,'source':'workersLov','status':'ACTIVE'}
    return {'kind':kind,'number':canonical,'id':str(row[identifier]),'name':row[label],
            'reference':deepcopy(reference),'dates_checked':[],
            'requested_window':{'start':start,'end':end},'eligibility_basis':'current_non_date_effective_resource',
            'person':person,'status':'verified'}


def availability_parameters(activity):
    """Availability finders parse AM/PM clock text, not ISO payload timestamps.

    Minute precision is the qualified finder contract. Never round a finer
    interval or change the ISO timestamps retained for Data Loader.
    """
    times = []
    for key in ('startDate', 'endDate'):
        value = datetime.fromisoformat(activity[key])
        if value.utcoffset() is None or value.second or value.microsecond:
            raise ValueError('EVT-RESOURCE: availability requires offset-aware minute-precision timestamps')
        times.append(value)
    start, end = times
    if end <= start:
        raise ValueError('EVT-RESOURCE: availability interval must be ordered')
    def clock(value):
        return f'{value.hour % 12 or 12}:{value.minute:02d} {"AM" if value.hour < 12 else "PM"}'
    return {'activityDate': start.date().isoformat(), 'activityEndDate': end.date().isoformat(),
            'activityStartTime': clock(start), 'activityEndTime': clock(end),
            'activityTimeZone': activity['timezone']}


def instructor_availability(reads, resolved, activity, *, persisted=None):
    """Exact scheduled window through advertised finder; no booking side effects."""
    if resolved.get('kind')!='instructor' or resolved.get('status')!='verified':
        raise ValueError('EVT-RESOURCE: resolved eligible instructor required')
    name,number,identifier,_,status,_=RESOURCES['instructor']
    path=BASE+name
    desc=resource(reads.get(path+'/describe'),name)
    params=availability_parameters(activity)
    if persisted is not None:
        if not persisted.get('activityId') or not persisted.get('activityNumber'):
            raise ValueError('EVT-RESOURCE: persisted activity identity required to exclude own booking')
        # LearningInstructorsVOImpl lines 213-262: explicit times bypass the
        # exclusion branch. The activityNumber-only branch resolves the Learning
        # Item ID itself; child activityId is not assumed to be that same ID.
        if any(activity.get(k) != persisted.get(k) for k in ('startDate','endDate','timezone')):
            raise ValueError('EVT-RESOURCE: instructor self-exclusion for a changed schedule needs a separately qualified rescheduling contract')
        params={'activityNumber':persisted['activityNumber']}
    if not set(params)<=finders(desc).get('findByWord',set()):
        raise ValueError('EVT-RESOURCE: schedule-aware instructor finder contract unavailable')
    rows=reads.pages(path,{'finder':'findByWord;'+','.join(k+'='+v for k,v in params.items())})
    exact=[r for r in rows if r.get(number)==resolved['number'] and str(r.get(identifier))==resolved['id']]
    if len(exact)!=1 or exact[0].get(status)!=enabled_code(reads,RESOURCE_STATUS,'ORA_ACTIVE'):
        raise ValueError('EVT-RESOURCE: scheduled instructor missing, ambiguous or inactive')
    availability=exact[0].get('instructorAvailability')
    if availability!='ORA_BOOKING_AVAILABLE':
        raise ValueError('EVT-RESOURCE: instructor conflict or unconfirmed availability: '+str(availability))
    return {'number':resolved['number'],'schedule':params,'availability':availability,'status':'verified'}


def activation_activities(request, snapshot, now=None):
    """Status-only activation preserves exact saved schedules and assignments."""
    from catalog_access import validate_envelope
    parent = (snapshot or {}).get('parent', {})
    # The schedule owner separately assesses the full activation contract.
    # Keep this guard independent of that owner to avoid a provider import cycle.
    if (not validate_envelope(request, snapshot, now)
            or snapshot.get('source') != 'event_activation.collect'
            or snapshot.get('provider') != 'learning-catalog.manage-events'
            or parent.get('learningItemNumber') != request.get('object_key')
            or str(parent.get('learningItemId')) != str(request.get('object_id'))
            or parent.get('learningItemStatus') != 'ORA_DRAFT'
            or snapshot.get('definition') != request.get('inputs', {}).get('event')
            or request.get('phase') == 'activities'
            or any(request.get('inputs', {}).get(k) for k in
                   ('activity_changes', 'changes', 'clear_fields'))):
        raise ValueError('EVT-RESOURCE: current status-only activation snapshot required')
    activities = request['inputs']['event']['activities']
    saved = snapshot['activities']
    identities = [(str(a.get('activityId') or ''), a.get('activityNumber')) for a in saved]
    if (len(activities) != len(saved) or any(not i or not n for i, n in identities)
            or len({i for i, _ in identities}) != len(saved)
            or len({n for _, n in identities}) != len(saved)):
        raise ValueError('EVT-RESOURCE: complete unique saved activities required for activation')
    matched = []
    fields = ('title', 'startDate', 'endDate', 'timezone', 'instructors')
    for activity in activities:
        matches = [a for a in saved if all(a.get(k) == activity.get(k) for k in fields)]
        if len(matches) != 1 or matches[0] in matched:
            raise ValueError('EVT-RESOURCE: activation must preserve saved schedules and instructor assignments')
        matched.append(matches[0])
    return matched


def collect(request, reads, *, snapshot=None, now=None):
    event=request['inputs']['event']
    observations=[]
    activities=event['activities']
    activation_rows = activation_activities(request, snapshot, now) if request.get('operation') == 'activate' else None
    if event.get('eventTrainingSupplierNumber'):
        observations.append(resolve(reads,'supplier',{'kind':'number','value':event['eventTrainingSupplierNumber']},
                                    min(a['startDate'] for a in activities),max(a['endDate'] for a in activities)))
    for index, activity in enumerate(activities):
        if not activity.get('instructors'): continue
        numbers=instructor_numbers(activity['instructors'])
        persisted=None
        if activation_rows is not None:
            persisted = activation_rows[index]
        elif request.get('operation') == 'update':
            matches=[a for a in (snapshot or {}).get('activities',[]) if a.get('title')==activity.get('title')
                     and a.get('startDate')==activity['startDate'] and a.get('endDate')==activity['endDate']]
            if len(matches)!=1: raise ValueError('EVT-RESOURCE: exact persisted activity required for instructor availability')
            persisted=matches[0]
            if request.get('phase')=='activities' and not persisted.get('activityId'):
                persisted=None  # Newly added activity has no booking to exclude.
        for number in numbers:
            fact=resolve(reads,'instructor',{'kind':'number','value':number},activity['startDate'],activity['endDate'])
            if activation_rows is not None:
                fact['schedule'] = {
                    'number': fact['number'],
                    'activityId': str(persisted['activityId']),
                    'activityNumber': persisted['activityNumber'],
                    'schedule': availability_parameters(activity),
                    'availability': None, 'status': 'not_revalidated',
                    'reason': 'Not revalidated: saved-booking exclusion unavailable.',
                    'basis': 'status_only_activation_unchanged_saved_assignment',
                }
            else:
                fact['schedule']=instructor_availability(reads,fact,activity,persisted=persisted)
            observations.append(fact)
    if any('supplier' in k.lower() or 'instructor' in k.lower() for k in event
           if k!='eventTrainingSupplierNumber'):
        raise ValueError('EVT-RESOURCE: unsupported parent resource mapping')
    if any(any(('supplier' in k.lower() or 'instructor' in k.lower()) and k not in ('instructors', 'providerInstructorAccountId') for k in a) for a in activities):
        raise ValueError('EVT-RESOURCE: provider/instructor relationship requires its qualified owner')
    return observations


def instructor_numbers(value):
    if not isinstance(value,str): raise ValueError('EVT-RESOURCE: comma-separated instructor numbers required')
    numbers=[v.strip() for v in value.split(',')]
    if any(not re.fullmatch(r'[A-Za-z0-9_-]+',v) for v in numbers) or len(set(numbers))!=len(numbers):
        raise ValueError('EVT-RESOURCE: empty, duplicate or invalid instructor number')
    return numbers


def prepare_instructors(request, activity_index, references, reads):
    """Source-verified comma-separated resource numbers, prepared before capture."""
    result=deepcopy(request)
    if result.get('operation')!='create' or not references or not isinstance(references,list):
        raise ValueError('EVT-RESOURCE: new Event and explicit instructor selections required')
    activities=result['inputs']['event']['activities']
    if type(activity_index) is not int or not 0<=activity_index<len(activities):
        raise ValueError('EVT-RESOURCE: select an existing activity row')
    activity=activities[activity_index]
    facts=[resolve(reads,'instructor',r,activity['startDate'],activity['endDate']) for r in references]
    numbers=[f['number'] for f in facts]
    if len(set(numbers))!=len(numbers): raise ValueError('EVT-RESOURCE: multiple references resolve to the same instructor')
    wire=','.join(numbers)
    if activity.get('instructors') and instructor_numbers(activity['instructors'])!=numbers:
        raise ValueError('EVT-RESOURCE: changed instructor selection requires correction and recapture')
    activity['instructors']=wire
    result.setdefault('resource_intent',{}).setdefault('activities',{})[str(activity_index)]=deepcopy(references)
    return result,facts


def prepare_supplier(request, reference, reads):
    """Normalize business reference before capture; preserve input and conflicts."""
    result=deepcopy(request)
    if result.get('operation')!='create':
        raise ValueError('EVT-RESOURCE: supplier replacement on existing Events is not qualified')
    event=result['inputs']['event']; activities=event['activities']
    observed=resolve(reads,'supplier',reference,min(a['startDate'] for a in activities),max(a['endDate'] for a in activities))
    existing=event.get('eventTrainingSupplierNumber')
    if existing and existing!=observed['number']:
        raise ValueError('EVT-RESOURCE: conflicting supplier requires explicit correction')
    event['eventTrainingSupplierNumber']=observed['number']
    result.setdefault('resource_intent',{})['supplier']=deepcopy(reference)
    return result,observed
