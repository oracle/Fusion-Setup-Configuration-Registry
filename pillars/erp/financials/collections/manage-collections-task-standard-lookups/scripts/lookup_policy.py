"""Task-owned lookup semantics; no authentication, network or Fusion writes."""
from datetime import date
import re

CODE='FUN_APP_GENERIC_LOOKUP'
FIELDS=frozenset({'Meaning','Description','EnabledFlag','StartDateActive','EndDateActive','DisplaySequence','Tag'})
KEYS=('LookupType','LookupCode','ViewApplicationId','SetCode')
class LookupPolicyError(ValueError):pass

def calendar(value,exported=False):
    if value in ('',None):return None
    if not isinstance(value,str):raise LookupPolicyError('INVALID_DATE')
    if exported and re.fullmatch(r'\d{4}/\d{2}/\d{2}',value):value=value.replace('/','-')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):raise LookupPolicyError('INVALID_DATE: YYYY-MM-DD required')
    try:return date.fromisoformat(value)
    except ValueError:raise LookupPolicyError('INVALID_DATE: Gregorian date required') from None

def validate(contract,blueprint,baseline=None,validated_overrides=None):
    """Check an entire design before any candidate is constructed.

    Receipts are reviewed source references, never credentials or live approval.
    Runtime authorization and fresh routed evidence remain separate hard gates.
    """
    seen=set()
    for op in blueprint.get('operations',[]):
        if op.get('entity')!=CODE:raise LookupPolicyError('ENTITY_OPERATION_UNQUALIFIED')
        if op.get('action') not in {'create','update'}:raise LookupPolicyError('UNSUPPORTED_OPERATION')
        key=op.get('targetKey',{})
        if set(key)!=set(KEYS) or any(not isinstance(key.get(k),(str,int)) or isinstance(key.get(k),bool) or not str(key[k]).strip() for k in KEYS):raise LookupPolicyError('EXACT_IDENTITY_REQUIRED')
        identity=tuple(str(key[k]) for k in KEYS)
        if identity in seen:raise LookupPolicyError('CONFLICTING_OPERATIONS')
        seen.add(identity)
        if op.get('preserveOtherValues',True) is not True or op.get('preserveUnspecifiedRows',True) is not True:raise LookupPolicyError('PRESERVATION_REQUIRED')
        values=op.get('values',{})
        # Only the task-local caller may pass the map already validated by the
        # unchanged Builder common contract. Hard context/privilege gates below
        # still apply; an override never turns unresolved behavior into support.
        extra={'ChangeSinceLastRefresh'} if op['action']=='create' else set()
        if 'ChangeSinceLastRefresh' in values and (op['action']!='create' or values['ChangeSinceLastRefresh']!='N'):
            raise LookupPolicyError('REFRESH_FLAG_CREATE_ONLY_N')
        if not isinstance(values,dict) or not values or set(values)-(FIELDS|extra):raise LookupPolicyError('FIELD_OPERATION_UNQUALIFIED')
        if any(v is None or v=='' for v in values.values()):raise LookupPolicyError('EXPLICIT_CLEAR_UNQUALIFIED')
        if op['action']=='create' and not str(values.get('Meaning','')).strip():raise LookupPolicyError('MEANING_REQUIRED')
        if op['action']=='create' and 'EnabledFlag' not in values:raise LookupPolicyError('ENABLED_FLAG_REQUIRED')
        for f,n in [('Meaning',80),('Description',240),('Tag',150)]:
            if f in values and (not isinstance(values[f],str) or len(values[f])>n or (f=='Meaning' and not values[f].strip())):raise LookupPolicyError('INVALID_TEXT: '+f)
        if 'EnabledFlag' in values and values['EnabledFlag'] not in {'Y','N'}:raise LookupPolicyError('INVALID_ENABLED_FLAG')
        if 'DisplaySequence' in values:
            v=values['DisplaySequence']
            if isinstance(v,bool) or not re.fullmatch(r'-?\d+',str(v)) or len(str(v).lstrip('-'))>18:raise LookupPolicyError('INVALID_DISPLAY_SEQUENCE')
        for f in ['StartDateActive','EndDateActive']:
            if f in values:calendar(values[f])
        if baseline is None:continue
        matches=[p.get('evidence') for p in blueprint.get('prerequisites',[]) if isinstance(p,dict) and p.get('resolver')=='TSL_TARGET' and p.get('entity')==CODE and p.get('status')=='satisfied' and isinstance(p.get('evidence'),dict) and p['evidence'].get('targetKey')==key]
        if len(matches)!=1:raise LookupPolicyError('TARGET_EVIDENCE_REQUIRED')
        e=matches[0];parent=e.get('parent',{})
        if (e.get('reviewed') is not True or e.get('baselineSha256')!=baseline.archive_sha256 or str(e.get('environment','')).casefold()!=str(baseline.metadata['ProcessEnv']).casefold() or e.get('release')!=baseline.metadata['ProcessRelease'] or not e.get('sourceRef') or not e.get('actor')):raise LookupPolicyError('STALE_TARGET_EVIDENCE')
        if (str(parent.get('LookupType'))!=identity[0] or str(parent.get('ViewApplicationId'))!=identity[2] or parent.get('ApplicationShortName')!='IEX' or e.get('SetCode')!=identity[3] or e.get('setVerified') is not True):raise LookupPolicyError('PARENT_SET_MISMATCH')
        if e.get('consumerVerified') is not True or not e.get('intendedConsumer'):raise LookupPolicyError('CONSUMER_UNVERIFIED')
        if e.get('permissionStatus')!='confirmed' or not e.get('privilegeSourceRef'):raise LookupPolicyError('WRITE_PRIVILEGE_UNVERIFIED')
        level=parent.get('CustomizationLevel')
        if level not in {'U','E'}:raise LookupPolicyError('SYSTEM_OR_UNKNOWN_LEVEL')
        if level=='E' and 'Tag' in values:raise LookupPolicyError('EXTENSIBLE_TAG_PROTECTED')
        if level=='E' and op['action']=='update' and e.get('predefined') is not False and set(values)-{'Meaning','Description'}:raise LookupPolicyError('EXTENSIBLE_PREDEFINED_FIELD_PROTECTED')
        if type(e.get('codeExists')) is not bool:raise LookupPolicyError('CODE_EXISTENCE_UNVERIFIED')
        if op['action']=='create' and e['codeExists']:raise LookupPolicyError('DUPLICATE_CODE')
        if op['action']=='update' and not e['codeExists']:raise LookupPolicyError('MISSING_UPDATE_TARGET')
        if level=='E' and op['action']=='update' and (not e.get('codeCreatedBy') or e['codeCreatedBy'] in {'SEED','SEED_DATA_FROM_APPLICATION'}):raise LookupPolicyError('SEEDED_EXTENSIBLE_CODE')
        before=next((r for r in baseline.rows.get(CODE,[]) if tuple(str(r.get(k,'')) for k in KEYS)==identity),{})
        if op['action']=='update' and not before:raise LookupPolicyError('UPDATE_BASELINE_MISSING')
        merged={**before,**values};start=calendar(merged.get('StartDateActive'),True);end=calendar(merged.get('EndDateActive'),True)
        if start and end and start>end:raise LookupPolicyError('REVERSED_DATES')
        if op['action']=='update' and all(str(before.get(k,''))==str(v) for k,v in values.items()):raise LookupPolicyError('NO_OP_UPDATE')
        for row in baseline.rows.get(CODE,[]):
            if (str(row.get('LookupType'))==identity[0] and str(row.get('ViewApplicationId'))==identity[2] and row.get('SetCode')==identity[3] and row.get('LookupCode')!=identity[1] and row.get('Meaning')==merged.get('Meaning')):raise LookupPolicyError('DUPLICATE_MEANING')
