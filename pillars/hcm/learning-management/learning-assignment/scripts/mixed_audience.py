"""One-profile mixed native audiences; private source/capture and union readback.

No I/O, payload serialization, processing submission or approval. The host owns
current reference/security/metadata reads, Core capture and complete readback.
"""
from copy import deepcopy
from datetime import datetime
import math

import assignment_policy as policy
import direct_reports as hierarchy
import person_list_attachment as files
import profile_audience as audience
import user_groups as groups
import worker_filtered_lists as lists
import analysis_reports as reports
import profile_values as values
import profile_loader_keys as loader_keys

ROOT=hierarchy.ROOT
CHILD=hierarchy.CHILD
ATTACHMENT='personAttachment'
SUPPORTED=frozenset({'ORA_DEST_INDIVIDUAL','ORA_DEST_PERSON_FILE','ORA_DEST_DIRECT','ORA_DEST_ORG',groups.TYPE,*lists.TYPES,reports.TYPE})


def build_create_population(profile, selections, *, schema):
    """Compose existing qualified builders into one root without changing methods.

    Each selection has reference/type and person for Person/Directs/Org, group
    for a resolved existing User Group, filtered_list for an existing Worker or Learning list, or
    prepared/username for FILE, optionally a retained criteria_source_key and
    current key_mappings corroboration.
    Analysis selections retain the current report catalog observation.
    Every person/prepared file comes from its existing independently scoped owner.
    FILE keys are nonnumeric import tokens under current text LOCAL/PARENT mappings.
    """
    if not isinstance(selections,(list,tuple)) or not 1<=len(selections)<=1000:
        raise ValueError('MIXED_AUDIENCE_SELECTIONS_REQUIRED')
    result={ROOT:[],CHILD:[]};references=set();identities=set();names=set();local_keys=set();people={}
    report_binding=None
    for selection in selections:
        if not isinstance(selection,dict):raise ValueError('MIXED_AUDIENCE_SELECTION_REQUIRED')
        typ=selection.get('type');ref=selection.get('reference')
        if (typ not in SUPPORTED or not isinstance(ref,str) or not ref.strip() or ref in references):
            raise ValueError('MIXED_AUDIENCE_REFERENCE_REQUIRED')
        references.add(ref)
        if typ== 'ORA_DEST_PERSON_FILE':
            if set(selection)-{'reference','type','prepared','criteria_source_key','attachment_source_key','username','key_mappings'}:
                raise ValueError('MIXED_AUDIENCE_UNKNOWN_SELECTION_FIELDS')
            part=files.build_create_population(profile,selection['prepared'],schema=schema,
                criteria_source_key=selection.get('criteria_source_key'),attachment_source_key=selection.get('attachment_source_key'),
                username=selection['username'],key_mappings=selection.get('key_mappings'))
            identity=(typ,selection['prepared']['content_sha256'])
            filename=selection['prepared']['attachment']['FileName']
            if filename in names:raise ValueError('MIXED_FILE_NAMES_MUST_BE_UNIQUE')
            names.add(filename)
            resolved_people=selection['prepared']['expected_people']
            for section,field,value in [(CHILD,'assignmentProfileCriteriaId',part[CHILD][0]['assignmentProfileCriteriaId'])]:
                key=(section,field,loader_keys.local_identity(section,field,value))
                if key in local_keys:raise ValueError('MIXED_DUPLICATE_LOCAL_SOURCE_KEY')
                local_keys.add(key)
        elif typ == reports.TYPE:
            if set(selection)-{'reference','type','report'}:raise ValueError('MIXED_AUDIENCE_UNKNOWN_SELECTION_FIELDS')
            part=reports.build_create_population(profile,selection['report'],schema=schema)
            report=selection['report']
            binding=(report['context'],report['report']['folderPath'])
            if report_binding is not None and binding!=report_binding:
                raise ValueError('ANALYSIS_REPORT_FOLDER_CONTEXT_MISMATCH')
            report_binding=deepcopy(binding)
            # Native destination lookup keys on reportName in one configured
            # folder. Full paths remain evidence, never alternate destinations.
            identity=(typ,reports.report_name(report['report']['reportName']))
            resolved_people=[]
        elif typ in lists.TYPES:
            if set(selection)-{'reference','type','filtered_list'}:raise ValueError('MIXED_AUDIENCE_UNKNOWN_SELECTION_FIELDS')
            part=lists.build_create_population(profile,selection['filtered_list'],schema=schema,criteria_type=typ)
            identity=(typ,lists.identity(selection['filtered_list']['list']))
            resolved_people=[]
        elif typ == groups.TYPE:
            if set(selection)-{'reference','type','group'}:raise ValueError('MIXED_AUDIENCE_UNKNOWN_SELECTION_FIELDS')
            part=groups.build_create_population(profile,selection['group'],schema=schema)
            identity=(typ,groups.identity(selection['group']['group'])[0])
            resolved_people=[] # Native criterion retains the group, never its current roster.
        else:
            if set(selection)-{'reference','type','person'}:raise ValueError('MIXED_AUDIENCE_UNKNOWN_SELECTION_FIELDS')
            if typ=='ORA_DEST_INDIVIDUAL':
                part=audience.build_individual_population(profile,[selection['person']],schema=schema)
            else:
                part=hierarchy.build_create_population(profile,selection['person'],schema=schema,criteria_type=typ)
            identity=(typ,str(int(selection['person']['PersonId'])))
            resolved_people=[(identity[1],selection['person']['PersonNumber'])]
        for pid,number in resolved_people:
            pid=str(int(pid))
            if pid in people and people[pid]!=number:raise ValueError('MIXED_PERSON_IDENTITY_CONFLICT')
            people[pid]=number
        if identity in identities:raise ValueError('RECIPIENT_ALREADY_ADDED')
        identities.add(identity)
        if not result[ROOT]:result[ROOT]=deepcopy(part[ROOT])
        elif not values.profile_equal(result[ROOT][0],part[ROOT][0]):raise ValueError('MIXED_PROFILE_ROOT_MISMATCH')
        result[CHILD].extend(deepcopy(part[CHILD]))
        if part.get(ATTACHMENT):result.setdefault(ATTACHMENT,[]).extend(deepcopy(part[ATTACHMENT]))
    findings=policy.validate_execution_scope('create',result[ROOT][0],result[CHILD])
    if findings:raise ValueError(findings[0]['code'])
    return result


class CapturedMixedAudience:
    """Keep initial selections/file bytes through capture, processing and readback."""
    def __init__(self, profile, selections, *, schema):
        self._population=build_create_population(profile,selections,schema=schema)
        self._selections=deepcopy(selections)
        self._captured=False

    def population(self):
        if self._population is None:raise ValueError('MIXED_CONTEXT_CLOSED')
        return deepcopy(self._population)

    def bind_capture(self, captured, *, schema=None, file_key_mappings=None):
        if self._population is None:raise ValueError('MIXED_CONTEXT_CLOSED')
        self._captured=False
        if not values.population_equal(self._population,captured):raise ValueError('MIXED_CAPTURE_MISMATCH')
        # Exact comparison includes all parent keys, criteria and attachment bytes.
        # Registration can change during Core validation. Check every FILE's
        # current text mappings and exact tokens; any supplied optional evidence
        # is current, never an implicit reuse of preparation-time rows.
        for selection,criterion in zip(self._selections,captured[CHILD]):
            if selection['type']!='ORA_DEST_PERSON_FILE':continue
            attachments=[row for row in captured.get(ATTACHMENT,[])
                         if row.get('assignmentProfileCriteriaId')==criterion['assignmentProfileCriteriaId']]
            files.validate_captured_attachment(criterion,attachments,selection['prepared'],
                schema=schema,key_mappings=file_key_mappings)
        self._captured=True

    def audience_sources(self):
        sources=deepcopy(self.population()[CHILD])
        for s,c in zip(self._selections,sources):
            if s['type']=='ORA_DEST_PERSON_FILE':
                c['content_sha256']=s['prepared']['content_sha256']
                c['expected_person_ids']=sorted({p[0] for p in s['prepared']['expected_people']})
            elif s['type']==reports.TYPE:
                c['reportPath']=reports.identity(s['report'])
        return sources

    def check_definition(self, profile, criteria, sources):
        if self._population is None:raise ValueError('MIXED_CONTEXT_CLOSED')
        expected={k:v for k,v in self._population[ROOT][0].items() if k not in hierarchy.CONTROL_FIELDS}
        if not values.profile_equal(expected,profile) or criteria!=self._population[CHILD] or sources!=self.audience_sources():
            raise ValueError('MIXED_PREPARATION_CHANGED')

    def prepare_review(self, profile, criteria, sources, *, observations, context, now, max_age_seconds):
        """Bind every selected source to current owner evidence; no transport.

        observations is keyed by selection.reference. Person/manager observations
        come from resolve_assignment_person; FILE observations bind the retained
        prepared digest to resolve_assignment_person_list after all entries resolve.
        Groups additionally bind complete current processed membership and show
        title/number/count. Native criteria retain their dynamic references;
        assignment eligibility and future cycles are not inferred from counts.
        """
        try:
            self.check_definition(profile,criteria,sources)
            if (not isinstance(context,dict) or any(not context.get(k) for k in ('environment','principal','evaluate_as','learning_item'))
                    or not isinstance(now,datetime) or now.tzinfo is None
                    or type(max_age_seconds) not in (int,float) or not math.isfinite(max_age_seconds) or max_age_seconds<0):
                raise ValueError()
            observed=[];known=set();dynamic=False;group_summaries=[];list_summaries=[];report_summaries=[]
            for s in self._selections:
                obs=observations[s['reference']]
                timestamp=datetime.fromisoformat(obs['observed_at'].replace('Z','+00:00'))
                if (obs.get('context')!=context or obs.get('status')!='resolved' or timestamp.tzinfo is None
                        or not 0<=(now-timestamp).total_seconds()<=max_age_seconds):raise ValueError()
                if s['type']==reports.TYPE:
                    if reports.validate_observation(obs,context=context,now=now,max_age_seconds=max_age_seconds):raise ValueError()
                    if not reports.same_report(s['report'],obs):raise ValueError()
                    report_summaries.append(reports.summary(obs,s['reference']))
                    dynamic=True
                elif s['type'] in lists.TYPES:
                    if lists.validate_observation(obs,context=context,now=now,max_age_seconds=max_age_seconds,criteria_type=s['type']):raise ValueError()
                    original=s['filtered_list']
                    if original.get('context')!=context or obs['list']!=original['list']:raise ValueError()
                    list_summaries.append({'criteria_type':s['type'],'reference':s['reference'],'name':obs['list']['Name'],
                        'number':lists.identity(obs['list']),'observed_at':obs['observed_at'],
                        **lists.access_summary(obs['selection_access']),'eligible_member_count':None})
                    dynamic=True
                elif s['type']==groups.TYPE:
                    if groups.validate_observation(obs,context=context,now=now,max_age_seconds=max_age_seconds):raise ValueError()
                    original=s['group']
                    if original.get('context')!=context or any(obs.get(k)!=original.get(k) for k in ('group','item_key','participant_ids')):raise ValueError()
                    group_summaries.append({'reference':s['reference'],'title':obs['group']['title'],
                        'number':obs['group']['learningOrganizationNumber'],
                        'available_participant_count':obs['available_participant_count'],
                        'participant_count':obs['participant_count'],'observed_at':obs['observed_at']})
                    dynamic=True
                elif s['type']=='ORA_DEST_PERSON_FILE':
                    if obs.get('owner')!='resolve_assignment_person_list' or obs.get('content_sha256')!=s['prepared']['content_sha256']:
                        raise ValueError()
                    known.update(p[0] for p in s['prepared']['expected_people'])
                else:
                    if obs.get('owner')!='resolve_assignment_person' or any(
                            str(obs['person'].get(k))!=str(s['person'].get(k)) for k in ('PersonId','PersonNumber')):
                        raise ValueError()
                    if s['type']=='ORA_DEST_INDIVIDUAL':known.add(str(int(s['person']['PersonId'])))
                    else:dynamic=True
                observed.append({'reference':s['reference'],'observed_at':timestamp.isoformat()})
            if (group_summaries and not list_summaries and not report_summaries and not known and not any(g['participant_count'] for g in group_summaries)
                    and not any(s['type'] in hierarchy.HIERARCHY_TYPES for s in self._selections)):
                return {'status':'Blocked','evidence':{'user_groups':group_summaries},'issues':[{'code':'USER_GROUP_EMPTY','field':'audience',
                    'message':'Empty groups do not satisfy the nonempty-audience requirement. Resolve membership through Learning Audience / Manage User Groups or revise the audience.'}]}
            body={'context':deepcopy(context),'definition':audience.definition(sources),
                  'source_observations':observed,'known_static_member_count':len(known),
                  'user_groups':group_summaries,
                  'worker_filtered_lists':[s for s in list_summaries if s['criteria_type']==lists.TYPE],
                  'learning_filtered_lists':[s for s in list_summaries if s['criteria_type']==lists.LEARNING_TYPE],
                  'analysis_reports':report_summaries,
                  'eligible_member_count':None if dynamic else len(known),
                  'verification_basis':'native_mixed_expansion' if dynamic else 'captured_static_union'}
            return {'status':'Mixed audience prepared','issues':[],
                    'evidence':body,'evidence_digest':audience.digest(body),
                    'warnings':[{'code':'PRE_SUBMIT_POPULATION_UNVERIFIED','message':'Fusion will expand and combine the selected audiences during processing. The total eligible learner count and overlap are not verified in advance.'}] if dynamic else [],
                    'pre_submit_population_verified':not dynamic,'assignment_generation_verified':False,
                    'requires_complete_business_readback':True,'fdd_audience_compliance':'partial' if dynamic else 'satisfied'}
        except (KeyError,TypeError,ValueError,AttributeError):
            return {'status':'Blocked','issues':[{'code':'CURRENT_MIXED_REFERENCES_REQUIRED','field':'audience'}]}

    def validate_group_evaluation(self, evaluation):
        """A strict eligibility preview cannot introduce nonmembers of a group."""
        try:
            observations=evaluation['evidence']['observations']
            for position,selection in enumerate(self._selections,1):
                if selection['type']!=groups.TYPE:continue
                matches=[o for o in observations if o['position']==position]
                if (len(matches)!=1 or matches[0]['definition']!=audience.definition(self.audience_sources())[position-1]
                        or not {str(int(p)) for p in matches[0]['person_ids']}<=set(selection['group']['participant_ids'])):
                    raise ValueError()
        except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
            return [{'code':'USER_GROUP_POPULATION_MISMATCH','field':'audience'}]
        return []

    def validate_list_references(self, *, observations, context, now, max_age_seconds):
        """A strict population preview never replaces list identity or access."""
        try:
            for selection in self._selections:
                if selection['type'] not in lists.TYPES:continue
                obs=observations[selection['reference']]
                if (lists.validate_observation(obs,context=context,now=now,max_age_seconds=max_age_seconds,criteria_type=selection['type'])
                        or selection['filtered_list'].get('context')!=context
                        or obs['list']!=selection['filtered_list']['list']):raise ValueError()
        except (KeyError,TypeError,ValueError,AttributeError):
            return [{'code':lists.kind(selection['type'])['required_code'],'field':'audience'}]
        return []

    def list_summaries(self, observations):
        """Display current list references after validate_list_references passes."""
        return [{'criteria_type':s['type'],'reference':s['reference'],'name':observations[s['reference']]['list']['Name'],
                 'number':lists.identity(observations[s['reference']]['list']),
                 'observed_at':observations[s['reference']]['observed_at'],
                 **lists.access_summary(observations[s['reference']]['selection_access']),'eligible_member_count':None}
                for s in self._selections if s['type'] in lists.TYPES]

    def validate_report_references(self, *, observations, context, now, max_age_seconds):
        """Population evidence never replaces the exact report/folder binding."""
        try:
            for selection in self._selections:
                if selection['type']!=reports.TYPE:continue
                obs=observations[selection['reference']]
                if (reports.validate_observation(obs,context=context,now=now,max_age_seconds=max_age_seconds)
                        or not reports.same_report(selection['report'],obs)):raise ValueError()
        except (KeyError,TypeError,ValueError,AttributeError):
            return [{'code':'CURRENT_ANALYSIS_REPORT_REQUIRED','field':'audience'}]
        return []

    def report_summaries(self, observations):
        return [reports.summary(observations[s['reference']],s['reference'])
                for s in self._selections if s['type']==reports.TYPE]

    def close(self):
        self._population=None;self._selections=None;self._captured=False

    def reconcile(self, catalog_item, saved_profile, criteria, attachments, records, *,
                  family, load_succeeded, processing_complete, criteria_complete,
                  attachments_complete, records_complete, expected_population=None,
                  group_observations=None, list_observations=None, report_observations=None, context=None, now=None, max_age_seconds=300):
        """Verify the native union, not the sum of overlapping criterion counts.

        Complete records are the target-qualified native profile UNION view; it
        outer-joins missing records and must not be replaced by a success-only
        query. processing_complete is attributable terminal processing evidence,
        not merely an Active profile or accepted loader receipt. No ESS or search
        completion is inferred. No independent hierarchy roster is claimed.
        """
        result={'status':'UNVERIFIED','result_code':1,'verification_status':'unverified',
                'complete':False,'business_status':'unverified',
                'profile_verified':False,'criteria_verified':False,'attachments_verified':False,
                'future_processing_verified':False,'independent_hierarchy_membership_verified':False,
                'ingestion_eligible':False,'errors':[]}
        def fail(code):
            result['errors'].append({'code':code});return result
        if self._population is None or not self._captured:return fail('MIXED_CAPTURE_REQUIRED')
        if any(flag is not True for flag in (load_succeeded,processing_complete,criteria_complete,attachments_complete,records_complete)):
            return fail('MIXED_READBACK_INCOMPLETE')
        try:
            expected=self._population[ROOT][0];pid=saved_profile['assignmentProfileId']
            if (not policy.positive_id(pid) or saved_profile.get('assignmentProfileStatus')!='ORA_ASSIGN_ACTIVE'
                    or policy.validate_catalog_item(expected,catalog_item,family=family)
                    or saved_profile.get('learningItemType')!=policy.PROFILE_ITEM_TYPES[family]
                    or str(saved_profile.get('learningItemId'))!=str(catalog_item['learningItemId'])
                    or any(not hierarchy._same_profile_value(k,v,saved_profile.get(k)) for k,v in expected.items()
                           if k not in hierarchy.CONTROL_FIELDS|{'assignmentProfileStatus'})):
                return fail('MIXED_PROFILE_MISMATCH')
            result['profile_verified']=True
            if len(criteria)!=len(self._selections):return fail('MIXED_CRITERIA_MISMATCH')
            by_identity={};file_rows={};criteria_ids=set();counts=[]
            for c in criteria:
                cid=c.get('assignmentProfileCriteriaId');typ=c.get('assignmentProfileCriteriaType')
                count=c.get('assignmentProfileCriteriaCount')
                if (typ not in SUPPORTED or str(c.get('assignmentProfileId'))!=str(pid)
                        or not policy.positive_id(cid) or str(int(cid)) in criteria_ids
                        or type(count) not in (str,int) or not 1<=len(str(count))<=18
                        or not str(count).isascii() or not str(count).isdecimal()):
                    return fail('MIXED_CRITERIA_MISMATCH')
                criteria_ids.add(str(int(cid)));counts.append(int(count))
                if typ=='ORA_DEST_PERSON_FILE':file_rows[str(int(cid))]=c
                else:
                    if not policy.positive_id(c.get('assignmentProfileCriteriaTypeId')):return fail('MIXED_CRITERIA_MISMATCH')
                    key=(typ,reports.report_name(c.get('reportName'))) if typ==reports.TYPE else (typ,str(int(c['assignmentProfileCriteriaTypeId'])))
                    if key in by_identity:return fail('MIXED_CRITERIA_MISMATCH')
                    by_identity[key]=c
            known={};dynamic=False;expected_files={};group_members=set()
            for s in self._selections:
                typ=s['type']
                if typ=='ORA_DEST_PERSON_FILE':
                    prepared=s['prepared'];expected_files[prepared['attachment']['FileName']]=prepared
                    known.update(dict(prepared['expected_people']))
                elif typ==reports.TYPE:
                    original=s['report'];name=original['report']['reportName']
                    c=by_identity.pop((typ,name),None)
                    if c is None:return fail('MIXED_CRITERIA_MISMATCH')
                    current=(report_observations or {}).get(s['reference'])
                    if reports.validate_observation(current,context=context,now=now,max_age_seconds=max_age_seconds):
                        return fail('CURRENT_ANALYSIS_REPORT_REQUIRED')
                    if not reports.same_report(original,current):
                        return fail('ANALYSIS_REPORT_CHANGED_RECONCILE_REQUIRED')
                    result.setdefault('analysis_reports',[]).append(reports.summary(current,s['reference']))
                    result['independent_report_population_verified']=False
                    dynamic=True
                elif typ in lists.TYPES:
                    original=s['filtered_list'];lid=lists.identity(original['list'])
                    c=by_identity.pop((typ,lid),None)
                    if c is None:return fail('MIXED_CRITERIA_MISMATCH')
                    current=(list_observations or {}).get(s['reference'])
                    if lists.validate_observation(current,context=context,now=now,max_age_seconds=max_age_seconds,criteria_type=typ):
                        return fail(lists.kind(typ)['required_code'])
                    if original.get('context')!=context or current['list']!=original['list']:
                        return fail(lists.kind(typ)['prefix']+'_CHANGED_RECONCILE_REQUIRED')
                    summary={'criteria_type':typ,'reference':s['reference'],'name':current['list']['Name'],
                             'number':lid,**lists.access_summary(current['selection_access'])}
                    result.setdefault(lists.kind(typ)['summary_key'],[]).append(summary)
                    for warning in summary['warnings']:
                        if warning not in result.setdefault('warnings',[]):
                            result['warnings'].append(deepcopy(warning))
                    dynamic=True
                elif typ==groups.TYPE:
                    original=s['group'];gid,number=groups.identity(original['group'])
                    c=by_identity.pop((typ,gid),None)
                    if c is None or c.get('assignmentProfileCriteriaTypeNumber')!=number:
                        return fail('MIXED_CRITERIA_MISMATCH')
                    current=(group_observations or {}).get(s['reference'])
                    if groups.validate_observation(current,context=context,now=now,max_age_seconds=max_age_seconds):
                        return fail('CURRENT_USER_GROUP_REQUIRED')
                    if original.get('context')!=context or any(current.get(k)!=original.get(k) for k in ('group','item_key','participant_ids')):
                        return fail('USER_GROUP_CHANGED_RECONCILE_REQUIRED')
                    if int(c['assignmentProfileCriteriaCount'])!=current['participant_count']:
                        return fail('USER_GROUP_ASSIGNMENT_COUNT_MISMATCH')
                    group_members.update(current['participant_ids']);dynamic=True
                else:
                    person=s['person'];key=(typ,str(int(person['PersonId'])))
                    c=by_identity.pop(key,None)
                    if c is None or c.get('assignmentProfileCriteriaTypeNumber')!=person['PersonNumber']:
                        return fail('MIXED_CRITERIA_MISMATCH')
                    if typ=='ORA_DEST_INDIVIDUAL':
                        known[str(int(person['PersonId']))]=person['PersonNumber']
                        if int(c['assignmentProfileCriteriaCount'])!=1:return fail('MIXED_STATIC_COUNT_MISMATCH')
                    else:dynamic=True
            if by_identity:return fail('MIXED_CRITERIA_MISMATCH')
            seen_files=set();seen_attachment_ids=set()
            for a in attachments:
                cid=a.get('assignmentProfileCriteriaId');aid=a.get('AttachedDocumentId');name=a.get('FileName')
                if (not policy.positive_id(cid) or str(int(cid)) not in file_rows
                        or not policy.positive_id(aid) or str(int(aid)) in seen_attachment_ids
                        or name not in expected_files or name in seen_files or a.get('DatatypeCode')!='FILE'):
                    return fail('MIXED_ATTACHMENT_MISMATCH')
                prepared=expected_files[name]
                if (a.get('FileContents') is not None and a['FileContents']!=prepared['attachment']['FileContents']):
                    return fail('MIXED_ATTACHMENT_MISMATCH')
                if int(file_rows.pop(str(int(cid)))['assignmentProfileCriteriaCount'])!=len(set(p[0] for p in prepared['expected_people'])):
                    return fail('MIXED_STATIC_COUNT_MISMATCH')
                seen_files.add(name);seen_attachment_ids.add(str(int(aid)))
            if file_rows or seen_files!=set(expected_files):return fail('MIXED_ATTACHMENT_MISMATCH')
            result.update(criteria_verified=True,attachments_verified=True)
            # Static sets are exact; native dynamic expansion supplies the remainder.
            # Per-criterion counts overlap, so they only provide bounds on the union.
            ids=[str(int(r['assignedToId'])) for r in records if policy.positive_id(r.get('assignedToId'))]
            if len(ids)!=len(records) or len(set(ids))!=len(ids):return fail('MIXED_RECORD_IDENTITY_OR_DUPLICATE')
            if not set(known)<=set(ids):return fail('MIXED_KNOWN_LEARNERS_MISSING')
            if not group_members<=set(ids):return fail('USER_GROUP_LEARNERS_MISSING')
            hierarchy_selected=any(s['type'] in hierarchy.HIERARCHY_TYPES for s in self._selections)
            list_selected=any(s['type'] in lists.TYPES for s in self._selections)
            report_selected=any(s['type']==reports.TYPE for s in self._selections)
            if group_members and not hierarchy_selected and not list_selected and not report_selected and set(ids)!=set(known)|group_members:
                return fail('USER_GROUP_UNION_MISMATCH')
            count_mismatch=dynamic and not max(counts,default=0)<=len(ids)<=sum(counts)
            if dynamic:
                if count_mismatch and not report_selected:return fail('MIXED_UNION_COUNT_BOUNDS')
            elif set(ids)!=set(known):return fail('MIXED_STATIC_UNION_MISMATCH')
            if expected_population is not None:
                if (not isinstance(expected_population,(list,tuple,set)) or any(not policy.positive_id(x) for x in expected_population)
                        or set(ids)!={str(int(x)) for x in expected_population}):
                    return fail('MIXED_EXPECTED_UNION_MISMATCH')
            successes=errors=pending=invalid=0;record_ids=set();outcome_errors=[]
            for r in records:
                rid=r.get('assignmentRecordId')
                if not policy.positive_id(rid) or str(int(rid)) in record_ids:
                    invalid+=1;continue
                record_ids.add(str(int(rid)))
                is_error=r.get('assignmentStatus')=='ORA_ASSN_REC_ERRORED' and r.get('assignmentProcessingStatus')=='ORA_ERROR'
                if (str(r.get('assignmentProfileId'))!=str(pid)
                        or str(r.get('learningItemId'))!=str(catalog_item['learningItemId'])
                        or r.get('assignmentType') not in ((expected['assignmentType'],'ORA_ERROR_ASSIGNMENT',None,'') if is_error else (expected['assignmentType'],))):
                    invalid+=1
                elif is_error:
                    errors+=1;outcome_errors.append({'code':'ASSIGNMENT_DUPLICATE' if r.get('reasonCodeMeaning')=='Duplicate assignment' else 'ASSIGNMENT_PROCESSING_ERROR'})
                elif r.get('assignmentStatus')=='ORA_ASSN_REC_ACTIVE' and r.get('assignmentProcessingStatus')=='ORA_CREATED':
                    if expected['assignmentType']=='ORA_REQUIRE_ASSIGNMENT':
                        try:
                            due=r['assignmentDueDate']
                            datetime.fromisoformat(due.replace('Z','+00:00'))
                        except (KeyError,TypeError,ValueError):
                            invalid+=1;continue
                    successes+=1
                else:pending+=1
            checked={'verified_assignment_count':successes,'assignment_error_count':errors,
                     'pending_records':pending,'invalid_records':invalid,'errors':outcome_errors,
                     'expected_known_people':len(known),'observed_records':len(records)}
            checked['status']='UNVERIFIED' if invalid or pending else ('PARTIAL_SUCCESS' if successes else 'FAILED') if errors else 'VERIFIED'
            checked['result_code']=0 if checked['status']=='VERIFIED' else 1
            checked['verification_status']='unverified' if checked['status']=='UNVERIFIED' else 'verified'
            if expected.get('assignmentType')=='ORA_REQUIRE_ASSIGNMENT' and expected.get('assignmentDueDateType')=='ORA_SPECIFIC_DATE':
                if any(r.get('assignmentStatus')=='ORA_ASSN_REC_ACTIVE' and not hierarchy._same_profile_value(
                        'assignmentDueDate',expected.get('assignmentDueDate'),r.get('assignmentDueDate')) for r in records):
                    return fail('MIXED_DUE_DATE_MISMATCH')
            result.update(checked,profile_verified=True,criteria_verified=True,attachments_verified=True,
                verification_basis='native_expanded_union_and_captured_static_members' if dynamic else 'captured_static_union',
                independent_hierarchy_membership_verified=False,eligible_union_count=len(ids),
                criterion_count_sum=sum(counts),overlap_count_verified=False,ingestion_eligible=False)
            if count_mismatch:
                # Do not guess whether an analysis criterion counts rows or
                # distinct people. Preserve observed successes/errors while
                # keeping full audience reconciliation blocked.
                result['errors'].append({'code':'MIXED_UNION_COUNT_BOUNDS'})
                result.update(status='UNVERIFIED',result_code=1,verification_status='unverified',
                    complete=False,business_status='unverified',report_count_semantics='unverified')
                return result
            if not records and not any(counts):result.update(status='NO_WORK',result_code=0,verification_status='verified')
            result['complete']=result['verification_status']=='verified'
            result['business_status']={'VERIFIED':'succeeded','PARTIAL_SUCCESS':'partial_success',
                'FAILED':'failed','NO_WORK':'no_work'}.get(result['status'],'unverified')
            return result
        except (KeyError,TypeError,ValueError,AttributeError,OverflowError):return fail('MIXED_READBACK_SHAPE')
