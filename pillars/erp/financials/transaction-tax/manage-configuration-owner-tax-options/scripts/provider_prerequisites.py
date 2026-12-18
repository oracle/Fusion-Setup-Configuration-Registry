"""Offline COTO provider evidence validation. No network or setup mutation."""
from datetime import datetime, timezone, date
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree
import csv
import hashlib
import io
import json
import stat
import zipfile

class ProviderEvidenceError(ValueError):
    pass

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def digest(value):
    return hashlib.sha256(value).hexdigest()

def require(ok,message):
    if not ok:raise ProviderEvidenceError('COTO_PROVIDER_PREREQUISITE: '+message)

def origin(value):
    u=urlsplit(value)
    require(u.scheme=='https' and u.hostname and not u.username and not u.password and u.path in ('','/') and not u.query and not u.fragment,'Invalid selected origin')
    return (u.scheme,u.hostname.lower(),u.port or 443)

def fresh(value,now):
    parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
    require(parsed.tzinfo is not None and 0 <= (now-parsed).total_seconds() <= 1800,'Missing, stale or future reference capture; refresh before validation')

def artifact(selection):
    require(isinstance(selection,dict) and set(selection)=={'path','sha256'},'Select an explicit evidence artifact path and SHA-256')
    p=Path(selection['path']);require(p.is_absolute() and not p.is_symlink(),'Evidence path must be absolute and not a link')
    s=p.stat();require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size<=100*1024*1024,'Unsafe evidence artifact')
    raw=p.read_bytes();require(digest(raw)==selection['sha256'],'Evidence bytes changed; revalidate and obtain renewed approval')
    return raw

def complete(body,label):
    items=body.get('items')
    require(isinstance(items,list) and body.get('hasMore') is False and type(body.get('offset')) is int and body.get('offset')==0 and type(body.get('count')) is int and body.get('count')==len(items) and len(items)==1,label+' must be complete and unique')
    return items[0]

def rest(source,selected_origin,endpoint,now):
    require(source.get('kind')=='REST' and source.get('httpStatus')==200 and source.get('endpoint')==endpoint,'Unverified REST evidence source')
    require(origin(source['environmentOrigin'])==origin(selected_origin),'REST evidence environment mismatch')
    fresh(source['capturedAt'],now)
    return json.loads(artifact(source['artifact']))

def native(source,expected,now):
    require(source.get('kind')=='FSM','A native FSM service-scope export is required')
    fresh(source['capturedAt'],now);raw=artifact(source['artifact'])
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();require(len(names)==len(set(names)),'Duplicate native members')
        require(all(not n.startswith(('/','\\')) and '..' not in n.replace('\\','/').split('/') for n in names),'Unsafe native member')
        require(all(i.file_size<=10*1024*1024 and not i.flag_bits&1 and i.file_size/max(1,i.compress_size)<=100 for i in z.infolist()),'Unsafe native archive size or encryption')
        require(sum(i.file_size for i in z.infolist())<=100*1024*1024,'Native archive too large')
        meta=z.read('ASM_SETUP_CSV_METADATA.xml');require(b'<!DOCTYPE' not in meta.upper() and b'<!ENTITY' not in meta.upper(),'Unsafe native metadata')
        root=ElementTree.fromstring(meta)
        def text(name):return next((n.text for n in root.iter() if n.tag.split('}')[-1]==name),'')
        require(text('ObjectShortName')=='ZX_MANAGE_TAX_REGIMES' and text('ProcessStatus')=='COMPLETED','Wrong task or incomplete native export')
        require(text('ProcessEnv').casefold()==expected['environment'].casefold() and text('ProcessRelease')==expected['release'],'Native service evidence environment/release mismatch')
        def rows(member):
            reader=csv.reader(io.StringIO(z.read(member).decode('utf-8-sig'),newline=''),strict=True);headers=next(reader,[])
            require(headers and len(headers)==len(set(headers)) and all(headers),'Invalid native headers')
            result=[]
            for row in reader:
                require(len(row)==len(headers),'Invalid native row width');result.append(dict(zip(headers,row)))
            return result
        return rows('ZX_TAX_REGIME_SUBSCRIPTION.csv'),rows('ORA_ZX_SERVICE_SUBSCRIPTION_EXCLUSION.csv')

def day(value):return date.fromisoformat(value.replace('/','-'))

def verify(selection,expected,now=None):
    """Validate selected evidence against context derived from the COTO operation."""
    now=now or datetime.now(timezone.utc)
    try:
        raw=artifact(selection);receipt=json.loads(raw)
        require(receipt.get('schemaVersion')=='coto-provider-prerequisites-v1','Missing provider evidence receipt')
        require(receipt.get('context')==expected,'Provider evidence request/owner/scope/period context mismatch')
        fresh(receipt['capturedAt'],now)
        selected_origin=expected['environmentOrigin'];require(origin(selected_origin)[1].split('.')[0]==expected['environment'].casefold(),'Selected environment/origin mismatch')
        scope=expected['providerScope'];target=expected['targetKey']
        require(scope['partyTypeCode']==target['PartyTypeCode'] and scope['partyName']==target['PartyName'],'Selected provider scope does not match COTO owner; no implicit inheritance')
        require(scope.get('taxRegimeCode'),'Resolve the requested provider service scope')
        sources=receipt['sources']
        org=rest(sources['organization'],selected_origin,'/crmRestApi/resources/11.13.18.05/hubOrganizations/'+str(receipt['providerPartyNumber']),now)
        require(org.get('OrganizationName')==expected['providerName'] and org.get('Status')=='A','Missing or inactive exact provider organization')
        require(str(org.get('PartyNumber'))==str(receipt['providerPartyNumber']),'Provider number mismatch')
        profiles=rest(sources['profiles'],selected_origin,'/fscmRestApi/resources/11.13.18.05/partyTaxProfiles',now)
        require(sources['profiles'].get('query')=={'q':'PartyId='+str(org['PartyId'])},'Provider profile query is not bound to resolved party')
        profile=complete(profiles,'Provider profile')
        require(str(profile.get('PartyId'))==str(org['PartyId']) and profile.get('PartyTypeCode')=='TAX_PARTNER','Missing, mismatched or wrong-type provider profile')
        if target['PartyTypeCode']=='FIRST_PARTY':
            owner=complete(rest(sources['owner'],selected_origin,'/fscmRestApi/resources/11.13.18.05/legalEntitiesLOV',now),'Owner')
            require(owner.get('Name')==target['PartyName'] and owner.get('LegalEntityIdentifier')==scope.get('legalEntityIdentifier') and scope.get('legalEntityIdentifier'),'Owner legal-entity identity mismatch')
        elif target['PartyTypeCode']=='OU':
            owner=complete(rest(sources['owner'],selected_origin,'/fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV',now),'Owner')
            require(owner.get('BusinessUnitName')==target['PartyName'] and owner.get('ActiveFlag') is True,'Missing or inactive exact BU')
        else:raise ProviderEvidenceError('COTO_PROVIDER_PREREQUISITE: unsupported owner evidence')
        owner_field = 'Name' if target['PartyTypeCode']=='FIRST_PARTY' else 'BusinessUnitName'
        owner_query = owner_field + "='" + target['PartyName'].replace("'", "''") + "'"
        require(sources['owner'].get('query')=={'q':owner_query},'Owner evidence must be a complete exact-name lookup')
        subscriptions,exclusions=native(sources['subscriptions'],expected,now)
        prefix='ORA_ZX_BU_REGIME_USAGE.'
        def scoped(row):
            return (row.get('ZX_TAX_REGIME.TaxRegimeCode')==scope['taxRegimeCode'] and row.get(prefix+'TaxRegimeCode')==scope['taxRegimeCode'] and row.get(prefix+'FirstPtyPartyTypeCode')==target['PartyTypeCode'] and (row.get(prefix+'LegalEntityIdentifier')==scope.get('legalEntityIdentifier') if target['PartyTypeCode']=='FIRST_PARTY' else row.get(prefix+'FirstPtyBuName')==target['PartyName']))
        candidates=[r for r in subscriptions if scoped(r) and r.get('PartyName')==expected['providerName'] and str(r.get('PartyNumber'))==str(org['PartyNumber']) and r.get('ProdFamilyGrpCode')==expected['productFamilyCode']]
        eligible=[]
        requested_start=day(target['EffectiveFrom']);requested_end=day(expected['effectiveTo']) if expected['effectiveTo'] else None
        for record in candidates:
            start=day(record['EffectiveFrom']);end=day(record['EffectiveTo']) if record.get('EffectiveTo') else None
            active=record.get('EnabledFlag')=='Y' and start<=now.date() and (end is None or now.date()<=end)
            covered=start<=requested_start and (end is None or requested_end is not None and requested_end<=end)
            if active and covered:eligible.append(record)
        require(len(eligible)==1,'Missing, inactive, ambiguous or out-of-scope provider service evidence for requested period')
        sub=eligible[0]
        for exclusion in exclusions:
            if (scoped(exclusion) and exclusion.get('ZX_TAX_REGIME_SUBSCRIPTION.EffectiveFrom')==sub['EffectiveFrom'] and exclusion.get('ZX_TAX_REGIME_SUBSCRIPTION.ProdFamilyGrpCode')==sub['ProdFamilyGrpCode'] and exclusion.get('ZX_TAX_REGIME_SUBSCRIPTION.EnabledFlag')==sub['EnabledFlag'] and exclusion.get('ApplicationShortName')==expected['applicationShortName'] and exclusion.get('EntityCode')==target['EntityCode'] and exclusion.get('EventClassCode')==target['EventClassCode']):
                raise ProviderEvidenceError('COTO_PROVIDER_PREREQUISITE: selected application/event has a service exclusion')
        return {'receiptSha256':digest(raw),'contextSha256':digest(canonical(expected)), 'sourceSha256':{k:v['artifact']['sha256'] for k,v in sources.items()},'providerPartyId':str(org['PartyId']),'providerPartyTaxProfileId':str(profile['PartyTaxProfileId']), 'providerTypeCode':sub.get('ProviderTypeCode', '')}
    except ProviderEvidenceError:raise
    except (KeyError,ValueError,TypeError,OSError,AttributeError,zipfile.BadZipFile,ElementTree.ParseError) as exc:
        raise ProviderEvidenceError('COTO_PROVIDER_PREREQUISITE: missing or malformed provider evidence') from exc
