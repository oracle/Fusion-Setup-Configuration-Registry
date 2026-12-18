"""Events date applicability, explicit enrollment mode and precision checks.

Read-only source binding: LearningEventsVO.xml 118-124/3680-3712;
LEPatchAttributeSyncRule.java 93 -> DigitalLearningValidationUtil.java 978-1036.
Feature wrappers: LearningEventsVORowImpl.java 5923-5966, date-backed fields.
Never normalize a supplied timestamp or change enrollment mode automatically.
"""
from copy import deepcopy
from datetime import datetime
from community_create_resolver import resource, attributes
from event_live_values import policy_choices

SOURCE='event_dates.collect'
MODE='learningItemEnrollCondition'
LOOKUP='ORA_WLF_DL_ENROLL_CONDITION'
PUBLISH=('learningItemPublishStartDate','learningItemPublishEndDate')
ENROLL=('learningItemEnrollmentStartDate','learningItemEnrollmentEndDate')
FEATURE=('learningItemFeatureStartDate','learningItemFeatureEndDate')
GROUP={MODE,*PUBLISH,*ENROLL}
FIELDS={*GROUP,*FEATURE}


def applies(delta):return bool(FIELDS & delta.keys())


def instant(value):
    parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
    if parsed.tzinfo is None:raise ValueError('EVT-DATES: Explicit offset required')
    return parsed


def plan(parent,delta):
    merged={**parent,**delta}
    for field in set(FEATURE)&delta.keys():
        value=instant(delta[field])
        if value.utcoffset().total_seconds()!=0 or any((value.hour,value.minute,value.second,value.microsecond)):
            raise ValueError('EVT-DATES: Feature dates are calendar dates. Supply an explicitly approved UTC-midnight date; time/offset precision cannot be preserved. Values were not rounded or changed.')
    mode=None
    if GROUP & delta.keys():
        if any(k not in parent and k not in delta for k in GROUP):
            raise ValueError('EVT-DATES: Complete current enrollment mode, enrollment and publication date baseline required')
        mode=merged.get(MODE)
        if mode not in ('ORA_WHEN_VISIBLE','ORA_DATE_RANGE'):
            raise ValueError('EVT-DATES: Resolve the current supported enrollment mode')
        if mode=='ORA_WHEN_VISIBLE':
            # Fusion copies dates at JVM-local midnight. Never assume a server
            # timezone or silently permit replacement of explicit dates.
            raise ValueError('EVT-DATES: When visible synchronizes enrollment dates from visibility at server-local midnight. Independent dates require an explicit Specific date range selection. When-visible changes require separately qualified timezone and derived-change approval; no mode or date is changed automatically.')
        if merged.get(PUBLISH[0]) is None or merged.get(ENROLL[0]) is None:
            raise ValueError('EVT-DATES: Specific date range requires publication and enrollment start dates')
    return {'mode':mode,'feature_precision':'UTC-midnight calendar dates',
            'explicit_fields':sorted(FIELDS & delta.keys()),'derived_changes':[]}


def mode_metadata(metadata):
    field=metadata.get(MODE,{})
    lov=field.get('lov',{})
    if (field.get('updatable') is not True or field.get('allowChanges')!='always'
            or lov.get('childRef')!='LearningItemEnrollConditionLOVVA'
            or {'source':'LookupCode','target':MODE} not in lov.get('attributeMap',[])):
        raise ValueError('EVT-DATES: Current writable enrollment condition and consuming LOV binding required')


def mode_choices(reads):
    choices=policy_choices(reads,LOOKUP)
    meanings=[row.get('Meaning') for row in choices]
    if any(not isinstance(v,str) or not v.strip() for v in meanings) or len(set(meanings))!=len(meanings):
        raise ValueError('EVT-DATES: Enrollment choices have missing or ambiguous configured meanings')
    return choices


def collect(parent,delta,metadata,headers,reads):
    expected=plan(parent,delta)
    choices=[]
    if expected['mode']:
        if list(headers).count(MODE)!=1:raise ValueError('EVT-DATES: Registered enrollment-condition column required')
        mode_metadata(metadata)
        choices=mode_choices(reads)
        if len([r for r in choices if r.get('LookupCode')==expected['mode']])!=1:
            raise ValueError('EVT-DATES: Selected enrollment mode is not currently enabled/effective')
    return {'source':SOURCE,**expected,'choices':deepcopy(choices)}


def consistent(parent,delta,fact):
    if not applies(delta):return fact is None
    if not isinstance(fact,dict) or fact.get('source')!=SOURCE:return False
    expected=plan(parent,delta)
    if any(fact.get(k)!=v for k,v in expected.items()):return False
    return not expected['mode'] or len([r for r in fact.get('choices',[]) if r.get('LookupCode')==expected['mode']])==1


def revalidate(reads,parent,delta,fact):
    if not consistent(parent,delta,fact):raise ValueError('EVT-DATES: Current date-contract evidence required')
    if not fact.get('mode'):return
    root='/hcmRestApi/resources/11.13.18.05/learningEvents'
    mode_metadata(attributes(resource(reads.get(root+'/describe'),'learningEvents')))
    choices=mode_choices(reads)
    if len([r for r in choices if r.get('LookupCode')==fact['mode']])!=1:
        raise ValueError('EVT-DATES: Enrollment mode changed or became disabled after preview')
    fields=('LookupCode','Meaning','EnabledFlag','StartDateActive','EndDateActive')
    selected=lambda rows:[{key:row.get(key) for key in fields}
                          for row in rows if row.get('LookupCode')==fact['mode']]
    if selected(choices)!=selected(fact['choices']):
        raise ValueError('EVT-DATES: Selected enrollment meaning or validity changed after preview; refresh validation and approval')
