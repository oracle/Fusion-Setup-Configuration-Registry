"""LAP-05/06 business-rule validation. These labels are not native payload codes.

The host interprets business language into the structured rule groups below.
Current product timeline/nonoverlap validation, lookup-code mapping and readback
remain required; this module never assumes 30-day months or 365-day years.
"""
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
import calendar
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from profile_values import whole, integer

FIXED_DUE='Due on a specific date'
FIXED_START='Starts on a specific date'
RELATIVE='Due relative to most recent completion'
RELATIONSHIPS=frozenset({'After most recent completion date','After most recent completion due date','Before due date'})
LIMITS={'Days':9999,'Months':99,'Years':10}
NATIVE_PERIODS={FIXED_DUE:'ORA_ANNUAL_DUE_DATE',FIXED_START:'ORA_START_SPECIFIC_DATE',
                RELATIVE:'ORA_REL_TO_PRIOR_COMPLETION'}
NATIVE_UNITS={'Days':'ORA_DAYS','Months':'ORA_MONTHS','Years':'ORA_YEARS'}
NATIVE_TIMING={'After most recent completion date':'ORA_RENEW_AC',
               'After most recent completion due date':'ORA_RENEW_AD','Before due date':'ORA_RENEW_BF'}
NATIVE_MONTHS=tuple('ORA_'+m for m in ('JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'))


def interval_days(number, unit, *, validation_at, time_zone):
    """Mirror the inspected Redwood Date.setMonth/setFullYear comparison.

    This is UI validation, not assignment scheduling. JS calendar overflow is
    intentional (Jan 31 + one month can enter March). Future renewal calendars
    use the separate monthly last-day rule and must not reuse this calculation.
    """
    if (not isinstance(validation_at,datetime) or validation_at.utcoffset() is None
            or not isinstance(time_zone,str) or unit not in LIMITS
            or not whole(number,LIMITS[unit])):
        raise ValueError('Current aware validation time, IANA zone and bounded interval required')
    try:zone=ZoneInfo(time_zone)
    except (ZoneInfoNotFoundError,ValueError):raise ValueError('Known IANA validation zone required') from None
    number=integer(number,LIMITS[unit])
    if unit=='Days':return number
    local=validation_at.astimezone(zone)
    month_index=local.year*12+local.month-1+(number if unit=='Months' else number*12)
    year,month=divmod(month_index,12)
    # fold=0 follows JS compatible disambiguation; UTC round-trip advances a
    # nonexistent DST wall time by its gap and retains the earlier overlap.
    future=(datetime(year,month+1,1,local.hour,local.minute,local.second,local.microsecond)
            +timedelta(days=local.day-1)).replace(tzinfo=zone,fold=0)
    return math.ceil((future.astimezone(timezone.utc)-local.astimezone(timezone.utc)).total_seconds()/86400)


def validate_renewal(model, *, assignment_type='Required', family='Course',
                     validation_at=None, time_zone=None):
    """Return field-specific errors plus pending execution qualifications.

    Due-on-date: {rule,cadence,calendar,start}; starts-on-date:
    {rule,cadence,calendar,due}; completion-relative: {rule,due,start}.
    Each duration is {number,unit}; start/due intervals additionally have when.
    Monthly fixed starts omit calendar.month. No fourth rule is accepted.
    """
    source=deepcopy(model);errors=[];warnings=[]
    def error(field,code):errors.append({'field':field,'code':code})
    if not isinstance(model,dict):return {'issues':[{'field':'renewal','code':'INVALID_RENEWAL'}]}
    rule=model.get('rule')
    if family not in ('Course','Learning Path','Self-Paced Learning'):error('family','UNSUPPORTED_RENEWAL_FAMILY')
    if assignment_type!='Required':error('renewal','VOLUNTARY_RENEWALS')
    if rule not in (FIXED_DUE,FIXED_START,RELATIVE):error('rule','RENEWAL_RULE_REQUIRED')
    expected={'rule','cadence','calendar','start'} if rule==FIXED_DUE else {'rule','cadence','calendar','due'} if rule==FIXED_START else {'rule','due','start'}
    for field in set(model)-expected:error(field,'OBSOLETE_RENEWAL_FIELD')
    for field in expected-set(model):error(field,'RENEWAL_FIELD_REQUIRED')
    def duration(field,units,when=None):
        group=model.get(field)
        if not isinstance(group,dict):error(field,'DURATION_REQUIRED');return
        expected_keys={'number','unit'}|({'when'} if when is not None else set())
        if set(group)!=expected_keys:error(field,'DURATION_GROUP')
        unit=group.get('unit')
        if unit not in units:error(field+'.unit','DURATION_UNIT')
        elif not whole(group.get('number'),LIMITS[unit]):error(field+'.number','DURATION_RANGE')
        if when is not None and group.get('when') not in when:error(field+'.when','TIMING_RELATIONSHIP')
    if rule==FIXED_DUE:
        duration('cadence',{'Years'});duration('start',set(LIMITS),RELATIONSHIPS)
    elif rule==FIXED_START:
        duration('cadence',{'Months','Years'})
        unit=model.get('cadence',{}).get('unit') if isinstance(model.get('cadence'),dict) else None
        duration('due',{'Days','Months'} if unit=='Months' else set(LIMITS),{'After start date'})
    elif rule==RELATIVE:
        duration('due',set(LIMITS),{'After most recent completion date'})
        duration('start',set(LIMITS),RELATIONSHIPS)
    if rule in (FIXED_DUE,FIXED_START):
        anchor=model.get('calendar')
        monthly=(rule==FIXED_START and isinstance(model.get('cadence'),dict) and model['cadence'].get('unit')=='Months')
        if not isinstance(anchor,dict):error('calendar','CALENDAR_REQUIRED')
        else:
            keys={'day'} if monthly else {'day','month'}
            if set(anchor)!=keys:error('calendar','CALENDAR_GROUP')
            if not whole(anchor.get('day'),31):error('calendar.day','CALENDAR_DAY')
            elif monthly:
                if integer(anchor['day'],31)>28:warnings.append('Monthly fixed start uses the last day when the selected day is absent.')
            elif not whole(anchor.get('month'),12):error('calendar.month','CALENDAR_MONTH')
            # The inspected Redwood annual-date picker uses a fixed 28-day
            # February. Do not accept a date that that UI rejects.
            elif integer(anchor['day'],31)>calendar.monthrange(2001,integer(anchor['month'],12))[1]:error('calendar','INVALID_CALENDAR_DATE')
    # Redwood requires a strictly shorter completion/start window than the
    # renewal cadence. Compare equal units exactly; cross-unit comparisons need
    # the aware current validation instant and the validating user's IANA zone.
    left=model.get('due') if rule==FIXED_START else model.get('start')
    right=model.get('due') if rule==RELATIVE else model.get('cadence')
    if not errors and left['unit']==right['unit'] and integer(left['number'])>=integer(right['number']):
        error('renewal','RENEWAL_WINDOWS_OVERLAP')
    timeline={'status':'Needs context','basis':'redwood_ui_calendar_validation'}
    if not errors and (validation_at is not None or time_zone is not None):
        try:
            left_days=interval_days(left['number'],left['unit'],validation_at=validation_at,time_zone=time_zone)
            right_days=interval_days(right['number'],right['unit'],validation_at=validation_at,time_zone=time_zone)
            if left_days>=right_days:error('renewal','RENEWAL_WINDOWS_OVERLAP')
            timeline.update(status='Invalid' if errors else 'Validated',
                validation_at=validation_at.isoformat(),time_zone=time_zone,
                window_days=left_days,cadence_days=right_days)
        except (ValueError,TypeError,OverflowError):
            error('renewal','RENEWAL_TIMELINE_CONTEXT_REQUIRED')
    native_candidate={}
    if not errors:
        begin=model['cadence'] if rule==FIXED_START else model['start']
        due=model['cadence'] if rule==FIXED_DUE else model['due']
        native_candidate={'enableRenewals':'Y','renewalPeriod':NATIVE_PERIODS[rule],
            'reassignNumber':integer(begin['number']),'reassignUOM':NATIVE_UNITS[begin['unit']],
            'dueInNumber':integer(due['number']),'dueInUOM':NATIVE_UNITS[due['unit']]}
        if rule==FIXED_DUE:
            native_candidate.update(dueOnDay=integer(model['calendar']['day'],31),
                dueMonth=NATIVE_MONTHS[integer(model['calendar']['month'],12)-1])
        if rule==FIXED_START:
            native_candidate['reassignOnDay']=integer(model['calendar']['day'],31)
            if begin['unit']=='Years':native_candidate['reassignOnMonth']=NATIVE_MONTHS[integer(model['calendar']['month'],12)-1]
        else:native_candidate['renewalOption']=NATIVE_TIMING[begin['when']]
    return {'source':source,'issues':errors,'warnings':warnings,
            'business_groups_valid':not errors,
            'native_candidate':native_candidate,
            'timeline':timeline,
            'execution_qualified':False,
            'pending_qualifications':['Current native schema/lookup translation','Product timeline and nonoverlap validation','Persisted configuration and fulfillment readback']}


def validate_validity_and_prior(model, *, assignment_type, renewals, product_date):
    """Validate independent expiry and prior-completion applicability in business terms.

    model: validity {mode,anchor?,number?,unit?,date?}, prior {rule,date?,number?,unit?},
    expire_current (optional). Product-supported native translation is separate.
    """
    if type(product_date) is not date or type(renewals) is not bool:
        raise ValueError('Supply current product date and explicit effective renewal state')
    errors=[]
    def error(field,code):errors.append({'field':field,'code':code})
    if not isinstance(model,dict):return [{'field':'validity','code':'INVALID_VALIDITY_INPUT'}]
    for field in set(model)-{'validity','prior','expire_current','begin'}:error(field,'UNKNOWN_COMPLETION_POLICY_FIELD')
    if assignment_type not in ('Required','Voluntary'):error('assignment_type','ASSIGNMENT_TYPE')
    if assignment_type=='Voluntary' and renewals:error('renewals','VOLUNTARY_RENEWALS')
    validity=model.get('validity')
    if not isinstance(validity,dict):error('validity','VALIDITY_REQUIRED')
    else:
        mode=validity.get('mode')
        keys=({'mode'} if mode in ('Never','Derived from renewals') else
              {'mode','anchor','number','unit'} if mode=='Relative date' else
              {'mode','number','unit','day','month'} if mode=='Calendar date' else {'mode','date'})
        if mode not in ('Never','Relative date','Specific date','Calendar date','Derived from renewals') or set(validity)!=keys:error('validity','VALIDITY_GROUP')
        if renewals and mode!='Derived from renewals':error('validity','RENEWAL_INDEPENDENT_VALIDITY_CONFLICT')
        if not renewals and mode=='Derived from renewals':error('validity','RENEWAL_EXPIRY_REQUIRED')
        if mode=='Relative date':
            if validity.get('anchor') not in ('Completion date','Due date'):error('validity.anchor','VALIDITY_ANCHOR')
            if assignment_type=='Voluntary' and validity.get('anchor')=='Due date':error('validity.anchor','VOLUNTARY_DUE_ANCHOR')
            unit=validity.get('unit')
            if unit not in LIMITS or not whole(validity.get('number'),LIMITS.get(unit)):error('validity','VALIDITY_DURATION')
        if mode=='Specific date':
            try:
                if not isinstance(validity.get('date'),str) or len(validity['date'])!=10:raise ValueError()
                date.fromisoformat(validity['date'])
            except ValueError:error('validity.date','INVALID_VALIDITY_DATE')
            error('validity.date','SPECIFIC_EXPIRY_INTERPRETATION_REQUIRED')
        if mode=='Calendar date':
            if validity.get('unit')!='Calendar Years' or not whole(validity.get('number'),10):
                error('validity','VALIDITY_DURATION')
            if not whole(validity.get('month'),12) or not whole(validity.get('day'),31):
                error('validity','INVALID_CALENDAR_DATE')
            elif integer(validity['day'],31)>calendar.monthrange(2001,integer(validity['month'],12))[1]:
                error('validity','INVALID_CALENDAR_DATE')
    prior=model.get('prior')
    if not isinstance(prior,dict):error('prior','PRIOR_RULE_REQUIRED')
    else:
        rule=prior.get('rule')
        keys={'rule','date'} if rule=='Before date' else {'rule','number','unit'} if rule=='Older than duration' else {'rule'}
        if rule not in ('Reassign regardless','Before date','Older than duration',"Don't reassign") or set(prior)!=keys:error('prior','PRIOR_RULE_GROUP')
        if renewals and rule!='Reassign regardless':error('prior.rule','RENEWAL_PRIOR_COMPLETION_LOCK')
        if rule=='Before date':
            try:
                if not isinstance(prior.get('date'),str) or len(prior['date'])!=10:raise ValueError()
                if date.fromisoformat(prior['date'])>product_date:error('prior.date','FUTURE_PRIOR_CUTOFF')
            except ValueError:error('prior.date','INVALID_PRIOR_DATE')
        if rule=='Older than duration':
            unit=prior.get('unit')
            if unit not in LIMITS or not whole(prior.get('number'),LIMITS.get(unit)):error('prior','PRIOR_DURATION')
    expiry=model.get('expire_current')
    if expiry is not None:
        if expiry not in ('After learner completes new assignment','On new assignment due date','On new assignment start date','Calculate from renewal values'):error('expire_current','EXPIRY_RULE')
        if assignment_type=='Voluntary' and expiry=='On new assignment due date':error('expire_current','VOLUNTARY_EXPIRY_DUE')
        if not renewals and expiry=='Calculate from renewal values':error('expire_current','RENEWAL_EXPIRY_REQUIRED')
    return errors
