"""Current owner reads for customer workbook languages, activities and audiences."""
from copy import deepcopy
import re
import time
from learning_path_creation import require
from community_create_resolver import VERSION,resource,attributes
import learning_path_activity_resolver as activities
import learning_path_audience as audience


def typographic(value):
    return ' '.join(value.replace('—','-').replace('–','-').replace('‑','-').split()).casefold()


def resolve(request,reads,*,existing_parent=False):
    result=deepcopy(request)
    if result.get('language_names'):
        import self_paced_references as languages
        options=languages.collect_options(result,reads,kinds=('languages',))
        selected=languages.resolve_languages(result['language_names'],options['languages'])
        result['inputs']['learning_path']['learningItemSupportedLanguages']=','.join(r['LanguageCode'] for r in selected)
    number=result['inputs']['learning_path'].get('learningItemNumber')
    # Receipt continuation never creates a parent. Its full hierarchy readback
    # compares this supplied number with the independently resolved parent.
    if number and not existing_parent:
        root=resource(reads.get(audience.PATH+'/describe'),'learningPaths')
        require(any(f.get('name')=='findByLearningItemNumber' for f in root.get('collection',{}).get('finders',[])),'Path exact-number finder is unavailable')
        existing=reads.pages(audience.PATH,{'finder':'findByLearningItemNumber;learningItemNumber='+number})
        require(not existing,'Supplied Learning item number already exists: '+number+'; reconcile instead of recreating')
    for item in result['inputs']['activities']:
        number=item.get('number')
        if not number:continue
        require(bool(re.fullmatch(r'[A-Za-z0-9_.-]+',number)),'Unsafe existing item number')
        if item['type'] == 'ORA_COURSE':
            root=resource(reads.get(activities.COURSES+'/describe'),'learningCourses')
            require(any(f.get('name')=='findByLearningItemNumber' for f in root.get('collection',{}).get('finders',[])),'Course exact-number finder unavailable')
            rows=reads.pages(activities.COURSES,{'finder':'findByLearningItemNumber;learningItemNumber='+number})
        else:
            pages=[];offset=0;started=time.monotonic();complete=False
            for _ in range(activities.MAX_PAGES):
                remaining=activities.MAX_SECONDS-(time.monotonic()-started)
                require(remaining>0,'Numbered activity selector time budget exhausted')
                page=reads.learning_path_selector(activities.search_request(number,offset),remaining)
                pages.append(page)
                candidates,complete=activities.validate_pages(pages)
                if complete:break
                offset=page['offset']+page['count']
            require(complete,'Complete numbered activity selector response required')
            rows=[r for r in candidates if r['learningItemNumber']==number]
        require(len(rows)==1 and rows[0].get('learningItemNumber')==number,'Existing activity number not uniquely resolved: '+number)
        current=rows[0];actual_type=activities.selection_type(current)
        require(actual_type in activities.TYPES and item['type'] in ('AUTO',actual_type),'Activity owner/type mismatch')
        supplied=item['title'];actual=current['learningItemTitle']
        require(supplied==number or typographic(supplied)==typographic(actual),'Supplied activity title contradicts its number: '+number)
        if supplied!=actual:
            result.setdefault('reference_warnings',[]).append('Activity '+number+' resolved by its supplied number; current owner title is used for selector verification.')
        item['title']=actual;item['type']=actual_type
    choices=[]
    for choice in result.pop('customer_audiences',[]):
        value=deepcopy(choice)
        if value['type']=='User Group' and value['reference']['kind']=='auto':
            ref=value['reference']['value'];path=audience.shared.GROUPS
            attrs=attributes(resource(reads.get(path+'/describe'),'learningOrganizations'))
            matches=[]
            for kind,field in [('number','learningOrganizationNumber'),('name','title')]:
                require(attrs.get(field,{}).get('queryable') is True,'Exact group name/number lookup unavailable')
                rows=reads.pages(path,{'q':field+'='+audience.shared.literal(ref)})
                matches += [(str(r['learningOrganizationId']),kind) for r in rows if r.get(field)==ref]
            if len({m[0] for m in matches})!=1:
                result.setdefault('audience_resolution_errors',[]).append('A group title/number is absent or ambiguous; correct it before linking.')
                value['reference']['kind']='name'
            else:value['reference']['kind']=matches[0][1]
        choices.append(value)
    if choices:result=audience.normalize(result,choices)
    return result


def assess_cap(request,evidence,rule,now=None):
    """Consume exact CAP owner observations, not caller-supplied pass flags."""
    from catalog_access import result,validate_envelope,assess_access,assess_scope
    from catalog_cap_intake import owner_response,default_profile
    from course_cap_replacement import usability
    def answer(status,message):return result(rule['id'],status,rule['route'],message)
    try:
        fact=evidence.get('read_observations',{}).get('cap_readiness',{})
        require(validate_envelope(request,evidence,now) and validate_envelope(request,fact,now),'Current request-bound CAP observation required')
        response=fact.get('response');owner_response(response,request,'matched')
        rows=response.get('matches',[]);require(len(rows)==1,'One exact CAP required')
        row=rows[0];number=request.get('cap_number')
        require(row.get('learningCatalogProfileNumber')==number==request['inputs']['learning_path'].get('learningItemCatalogProfileNumber'),'Resolved CAP differs from selected parent field')
        require(request.get('cap_intent')!='system_default' or default_profile(row),'Selected CAP is not the requested system default')
        access=assess_access(request,evidence,now)
        require(access['status']=='satisfied' and assess_scope(request,access,evidence.get('cap'),evidence.get('object_access'),now)['status']=='satisfied','Independent path create authority and CAP scope required')
        basis=usability(row,draft_create=True)
        return answer('satisfied','Exact active CAP owner result and independent scope qualified for Draft creation: '+str(basis))
    except (ValueError,KeyError,TypeError,AttributeError) as error:return answer('unverified',str(error))
