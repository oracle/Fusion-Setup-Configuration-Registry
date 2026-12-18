"""Current exact-owner/PTP evidence binding for COTO. No network or mutation."""
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys


def sibling(name):
    key='_coto_'+name
    if key not in sys.modules:
        spec=importlib.util.spec_from_file_location(key,Path(__file__).with_name(name+'.py'))
        module=importlib.util.module_from_spec(spec);sys.modules[key]=module;spec.loader.exec_module(module)
    return sys.modules[key]


def verify(selection,expected,now=None):
    """Derive the PTP ID from independently captured identity and all-type lookup."""
    common=sibling('provider_prerequisites');owner=sibling('validate_owner_reference')
    now=now or datetime.now(timezone.utc)
    try:
        raw=common.artifact(selection);receipt=json.loads(raw)
        common.require(receipt.get('schemaVersion')=='coto-owner-evidence-v1','Missing owner evidence receipt')
        common.fresh(receipt['capturedAt'],now)
        target=expected['targetKey'];kind=target['PartyTypeCode'];name=target['PartyName'];selected_origin=expected['environmentOrigin']
        common.require(kind in ('OU','FIRST_PARTY'),'Unsupported COTO owner type')
        common.require(receipt.get('ownerName')==name and receipt.get('ownerType')==kind,'Owner selection/name/type mismatch')
        common.require(common.origin(receipt['environmentOrigin'])==common.origin(selected_origin),'Owner receipt environment mismatch')
        common.require(common.origin(selected_origin)[1].split('.')[0]==expected['environment'].casefold(),'Selected owner environment/origin mismatch')
        identity_source=receipt['sources']['identity']
        field='BusinessUnitName' if kind=='OU' else 'Name'
        endpoint='/fscmRestApi/resources/11.13.18.05/'+('finBusinessUnitsLOV' if kind=='OU' else 'legalEntitiesLOV')
        identity=common.complete(common.rest(identity_source,selected_origin,endpoint,now),'Owner identity')
        query=field+"='"+name.replace("'","''")+"'"
        common.require(identity_source.get('query')=={'q':query} and identity.get(field)==name,'Exact complete owner-name lookup required')
        if kind=='OU':
            common.require(identity.get('ActiveFlag') is True,'Inactive owner BU')
            party_id=str(identity.get('BusinessUnitId',''))
        else:
            # A LegalEntityId is not an underlying PartyId. Never substitute it.
            common.require(identity.get('LegalEntityIdentifier'),'LE identifying registration is unresolved')
            common.require(identity.get('ActiveFlag') is not False,'Inactive owner LE')
            party_id=str(identity.get('PartyId',''))
            required_identifier=expected.get('legalEntityIdentifier')
            if required_identifier:
                common.require(identity.get('LegalEntityIdentifier')==required_identifier,'Selected LE identifier mismatch')
        profile_source=receipt['sources']['profiles']
        profiles=common.rest(profile_source,selected_origin,owner.ENDPOINT,now)
        envelope={'environmentOrigin':selected_origin.rstrip('/'),'sourceKind':'REST','endpoint':owner.ENDPOINT,
                  'httpStatus':200,'capturedAt':profile_source['capturedAt'],
                  'context':{'partyId':party_id,'partyTypeCode':kind},
                  'query':profile_source.get('query'),'response':profiles}
        checked=owner.validate(envelope,selected_origin,party_id,kind,now)
        common.require(checked['status']=='PASS','; '.join(checked['errors']))
        return {'receiptSha256':common.digest(raw),'contextSha256':common.digest(common.canonical(expected)),
                'sourceSha256':{k:v['artifact']['sha256'] for k,v in receipt['sources'].items()},
                'partyId':party_id,'partyTaxProfileId':checked['partyTaxProfileId'],
                'firstPtyOrgId':checked['firstPtyOrgId'],'partyTypeCode':kind,'partyName':name}
    except (common.ProviderEvidenceError,KeyError,ValueError,TypeError,OSError,AttributeError) as exc:
        raise ValueError('COTO_OWNER_PREREQUISITE: '+str(exc)) from exc
