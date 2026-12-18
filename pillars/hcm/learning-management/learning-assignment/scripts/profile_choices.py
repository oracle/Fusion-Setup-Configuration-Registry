"""Resolve explicitly advertised Profiles choice lists through a Core GET callback.

No authentication or transport is implemented here. The active task must select
these metadata/LOV reads, and Core independently enforces target/token binding.
Choice rows are current observations, not UI effective defaults or approval.
"""
from datetime import date, datetime, timezone
from urllib.parse import urlsplit,parse_qs,urlunsplit,urlencode

CONTRACTS={
 'renewalPeriod':('renewalPeriodVA','ORA_WLF_ASSGN_RENEWAL_PERIOD'),
 'renewalOption':('renewalOptionVA','ORA_WLF_ASSGN_RENEWAL_OPTIONS'),
 'processingFrequency':('processingFrequencyLOVVA','ORA_WLF_LRN_ASSGN_PROCESS_FREQ'),
 'assignmentDueInUnits':('assignmentDueInUnitsVA','ORA_WLF_ASSGN_RULE_UOM'),
 'ongoingDueInUnits':('ongoingDueInUnitsVA','ORA_WLF_ASSGN_RULE_UOM'),
 'retakeInUnitOfMeasure':('retakeInUnitOfMeasureVA','ORA_WLF_ASSGN_RETAKE_UOM'),
 'existingCompletionValidityRule':('existingCompletionValidityRuleVA','ORA_WLF_ASSGN_CMPL_CONF_RULES'),
}
# These fields have no advertised attribute LOV in the inspected Describe.
# The exact types come from the version-qualified Profiles Redwood layout.
# Reuse only a current, validated commonLookupsLOV owner endpoint; never guess
# another resource, field or finder after a failed request.
SOURCE_LOOKUPS={
 'assignmentDueDateType':'ORA_WLF_ASSGN_DUE_DATE_RULE',
 'ongoingDueDateType':'ORA_WLF_ASSGN_DN_DUE_DATE_RULE',
 'retakeRule':'ORA_WLF_ASSGN_CONFLICT_RULES',
 'validityPeriodBeginRule':'ORA_WLF_ASSGN_VALIDITY_RULE',
 'validityPeriodExpiryFrom':'ORA_WLF_ASSGN_VALIDITY_RULE',
 'validityPeriodExpiryRule':'ORA_WLF_ASSGN_VALID_EXP_RULE',
 'validityPeriodExpiryMonth':'ORA_WLF_ASSGN_RULE_MONTH',
}


def lookup_type(attribute):
    return CONTRACTS[attribute][1] if attribute in CONTRACTS else SOURCE_LOOKUPS[attribute]


def advertised_lookup(describe, attribute, *, origin):
    if attribute in SOURCE_LOOKUPS:
        attrs=describe['Resources']['learningAssignmentProfiles']['attributes']
        matches=[a for a in attrs if a.get('name')==attribute]
        if len(matches)!=1 or matches[0].get('updatable') is not True or matches[0].get('lov'):
            raise ValueError('Current writable attribute is missing or ambiguous')
        owner=advertised_lookup(describe,'renewalPeriod',origin=origin)
        parts=urlsplit(owner['endpoint'])
        endpoint=urlunsplit((parts.scheme,parts.netloc,parts.path,
            urlencode({'finder':'LookupTypeFinder;LookupType='+SOURCE_LOOKUPS[attribute]}),''))
        return {'endpoint':endpoint,'lookup_type':SOURCE_LOOKUPS[attribute],
                'attribute':attribute,'mapping_basis':'inspected_profile_ui_source'}
    if attribute not in CONTRACTS:raise ValueError('Unselected Profiles choice contract')
    expected_ref,expected_type=CONTRACTS[attribute]
    root=describe['Resources']['learningAssignmentProfiles']
    attributes=[a for a in root['attributes'] if a.get('name')==attribute]
    if len(attributes)!=1:raise ValueError('Current attribute is missing or ambiguous')
    lov=attributes[0].get('lov',{})
    if (lov.get('childRef')!=expected_ref or
            {'source':'LookupCode','target':attribute} not in lov.get('attributeMap',[])):
        raise ValueError('Current advertised LOV mapping differs')
    links=[l for l in root['item']['links'] if l.get('rel')=='lov' and l.get('name')==expected_ref]
    if len(links)!=1:raise ValueError('Current advertised LOV link is missing or ambiguous')
    url=urlsplit(links[0]['href']);trusted=urlsplit(origin)
    if (url.scheme!='https' or trusted.scheme!='https' or url.username or url.password or url.fragment
            or (url.hostname,url.port or 443)!=(trusted.hostname,trusted.port or 443)
            or url.path!='/fscmRestApi/resources/11.13.18.05/commonLookupsLOV'):
        raise ValueError('Unqualified LOV target')
    query=parse_qs(url.query,keep_blank_values=True)
    if query!={'finder':['LookupTypeFinder;LookupType='+expected_type]}:
        raise ValueError('Unqualified LOV selection')
    return {'endpoint':links[0]['href'],'lookup_type':expected_type,'attribute':attribute}


def read_choices(describe, attribute, *, origin, core_get, product_date, max_pages=20):
    """Fully page selected current choices; no fallback after an owner error.

    core_get(endpoint,query) uses the declared Core REST client, Framework 9,
    bounded timeout and standard target/scope. Caller owns overall time budget.
    Missing eligibility fields are disclosed, never invented. Active-date checks
    use the current product date and omit known disabled/ineffective choices.
    """
    if type(product_date) is not date:raise ValueError('Current product date is required')
    if type(max_pages) is not int or not 1<=max_pages<=20:raise ValueError('Choice page bound must be from 1 to 20')
    contract=advertised_lookup(describe,attribute,origin=origin)
    choices=[];seen=set();offset=0;eligibility_exposed=True
    for _ in range(max_pages):
        response=core_get(contract['endpoint'],{'limit':'100','offset':str(offset),'onlyData':'true'})
        rows=response.get('items')
        if (not isinstance(rows,list) or len(rows)>100 or type(response.get('hasMore')) is not bool
                or response.get('offset',offset)!=offset):raise ValueError('Incomplete choice pagination')
        for row in rows:
            code=row.get('LookupCode');meaning=row.get('Meaning')
            if (row.get('LookupType')!=contract['lookup_type'] or not isinstance(code,str) or not code
                    or not isinstance(meaning,str) or not meaning or code in seen):raise ValueError('Invalid or repeated choice identity')
            seen.add(code)
            if not all(k in row for k in ('EnabledFlag','StartDateActive','EndDateActive')):eligibility_exposed=False
            if row.get('EnabledFlag') not in (None,'Y','N'):raise ValueError('Unknown choice eligibility')
            if row.get('EnabledFlag')=='N':continue
            applicable=True
            for key,is_start in [('StartDateActive',True),('EndDateActive',False)]:
                value=row.get(key)
                if value:
                    boundary=date.fromisoformat(value[:10])
                    if (is_start and product_date<boundary) or (not is_start and product_date>boundary):applicable=False
            if applicable:choices.append({'code':code,'meaning':meaning})
        if response['hasMore'] is False:
            return {'attribute':attribute,'lookup_type':contract['lookup_type'],'complete':True,
                    'choices':choices,'eligibility_fields_exposed':eligibility_exposed,
                    'origin':origin,'product_date':product_date.isoformat(),
                    'observed_at':datetime.now(timezone.utc).isoformat()}
        if not rows:raise ValueError('Empty nonterminal choice page')
        offset+=len(rows)
    raise ValueError('Choice page limit exceeded')


def code_for_meaning(observation, meaning, *, attribute, origin, product_date):
    """Match an exact current displayed meaning; ambiguity never picks the first.

    These are advertised LOV observations, not UI defaults, timeline validation,
    authorization or complete renewal-payload mapping.
    """
    if (attribute not in CONTRACTS and attribute not in SOURCE_LOOKUPS or observation.get('attribute')!=attribute
            or observation.get('lookup_type')!=lookup_type(attribute)
            or observation.get('complete') is not True or observation.get('origin')!=origin
            or observation.get('product_date')!=product_date.isoformat()):
        raise ValueError('Current target-bound choice observation required')
    matches=[row['code'] for row in observation['choices'] if row.get('meaning')==meaning]
    if len(matches)!=1:raise ValueError('Select one exact current choice meaning')
    return matches[0]
