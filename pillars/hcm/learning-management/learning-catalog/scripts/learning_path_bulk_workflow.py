"""Five or more business paths share one Core creation load and one creation index.

Each private path retains independent audience identity/access/readback. Missing
business references stay pending correction without replaying successful parents.
"""
from copy import deepcopy
import json
from catalog_access import fingerprint
import learning_path_post_import as post
from learning_path_workflow_session import Workflow,AudienceOwner
from learning_path_bulk_session import aggregate,captured,signature,subset,validate_headers


class Audiences:
    def __init__(self,members):self.members=members
    def validate(self,event):
        expected={'learningItemAudiences':[r for owner in self.members for r in owner.proposal['rows']]}
        validate_headers(event,expected)
        if signature(captured(event))!=signature(expected):raise ValueError('LPT-AUDIENCE: changed, extra or missing batch association rows')
        validations=[owner.validate(subset(event,{'learningItemAudiences':owner.proposal['rows']})) for owner in self.members]
        results=deepcopy(validations[0]['ruleResults'])
        for i,row in enumerate(results):
            for validation in validations[1:]:row['issues'].extend(validation['ruleResults'][i]['issues'])
        return {'ruleResults':results}


class BatchWorkflow(Workflow):
    def check_target(self):
        # Post-write readback must never reuse pre-create/pre-association pages.
        self.reads.cache.clear()
        return super().check_target()

    def verify_parents(self):
        self.parents=[]
        for request,evidence in self.owner.members:
            self.reads.delegate.count=0
            parent=post.verify(request,evidence['foundations']['creation']['rows'],self.reads)
            self.parents.append(parent)
        self.parent=self.parents[0]
        self.save(stage='hierarchy',status='verified',parents=[{'learning_item_id':str(p['learningItemId']),'learning_item_number':p['learningItemNumber'],'status':'verified'} for p in self.parents],
            warnings=[w for p in self.parents for w in p.get('verificationWarnings',[])])

    def prepare_audiences(self):
        self.associations=[];self.pending=[];rows=[];schema=None
        for index,((request,evidence),parent) in enumerate(zip(self.owner.members,self.parents),1):
            if not request.get('audience_intent'):continue
            original=evidence['foundations'].get('learner_audience',{})
            if original.get('status')=='pending_correction':
                self.pending.append({'path_ordinal':index,'learning_item_number':parent['learningItemNumber'],'status':'pending_correction'});continue
            self.reads.delegate.count=0
            r,e,fact,proposal,current=post.audience_prepare(request,parent,self.reads,self.project)
            owner=AudienceOwner(r,e,fact,proposal,current,self.reads,self.project)
            self.associations.append((owner,parent));rows.extend(proposal['rows']);schema=current
        self.save(audiences_pending_correction=self.pending)
        if rows:
            self.audience_owner=Audiences([owner for owner,_ in self.associations if owner.proposal['rows']])
            # Core sources/rows are unchanged; each owner validates its own subset.
            return self.audience_session({'rows':rows},schema)
        return self.completion()

    def verify_audiences(self):
        for owner,parent in self.associations:
            self.reads.delegate.count=0
            current=post.audience.current_parent(self.reads,{'parent_number':parent['learningItemNumber']})
            observed=post.audience.readback(owner.request,owner.fact,self.reads,current)
            if observed['status']!='verified':raise ValueError('LPT-AUDIENCE: a requested path association is missing after processing; never replay')
        self.save(stage='audience',status='verified')

    def indexing(self):
        result=super().indexing()
        return result

    def search_parents(self):
        results=[]
        for parent in self.parents:
            self.reads.delegate.count=0
            try: observed=post.search(parent,self.reads)
            except Exception: observed={'status':'unverified','reason':'Specialist search unavailable after indexing'}
            results.append({'learningItemNumber':parent['learningItemNumber'],**observed})
        status='searchable' if all(r['status']=='searchable' for r in results) else 'unverified' if any(r['status']=='unverified' for r in results) else 'search_pending'
        return {'status':status,'paths':results}

    def completion(self,audience_status=None):
        result=super().completion(audience_status)
        result['paths']=[{'learningItemNumber':p['learningItemNumber'],'title':p['learningItemTitle'],'hierarchy':'verified'} for p in self.parents]
        result['audiences_pending_correction']=self.pending
        result['audiences']='pending_correction' if self.pending else 'verified' if self.associations else 'not_requested'
        return result
