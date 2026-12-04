"""Integrated offline teaching application. Typed requests; no natural-language router."""
from dataclasses import dataclass
import json
from campus_rag import render_model_prompt,verify_extract
from ch12_agent_control import FixtureTransport,run_booking
from ch14_security import Gateway,BOOKING_TOOLS,READ_TOOLS,answer_as,encode
from model_interface import GenerationConfig
from reservation_service import ReservationService,UserContext,ToolError,validate_proposal

@dataclass(frozen=True)
class AppConfig:
    booking_enabled:bool=True
    recovery_enabled:bool=True
    evidence_words:int=500
    candidate_count:int=6

def abstention(reason):return {'status':'abstained','reason':reason,'claim':None,'citations':[]}

def model_extract(model,question,selected):
    """Optional exact-span model adapter; never grants a tool capability.

    A genuine model can implement TextModel, but the tested adapter uses authored
    FixtureModel responses. It accepts only a unique verbatim excerpt in context.
    """
    prompt=(render_model_prompt(question,selected)+'\nReturn only JSON with claim and chunk_id. '
            'The claim must be a verbatim excerpt from that chunk. Use null for both to abstain.')
    result=model.generate(prompt,GenerationConfig())
    if result.finish_reason!='stop':return abstention('generation_not_complete'),result
    if len(result.text)>8192:return abstention('generation_too_large'),result
    def unique(pairs):
        obj={}
        for k,v in pairs:
            if k in obj:raise ValueError('Duplicate key')
            obj[k]=v
        return obj
    try:obj=json.loads(result.text,object_pairs_hook=unique)
    except (ValueError,TypeError,RecursionError):return abstention('generation_schema'),result
    if type(obj) is not dict or set(obj)!={'claim','chunk_id'}:return abstention('generation_schema'),result
    claim,cid=obj['claim'],obj['chunk_id']
    if claim is None and cid is None:return abstention('model_abstained'),result
    if type(claim) is not str or not claim or type(cid) is not str:return abstention('generation_schema'),result
    chunk=next((c for c in selected if c['id']==cid),None)
    if chunk is None or chunk['text'].count(claim)!=1:return abstention('unsupported_model_extract'),result
    start=chunk['text'].index(claim)
    answer={'status':'answered','reason':'validated_model_exact_extract','claim':claim,'citations':[{
        'chunk_id':cid,'document_id':chunk['document_id'],'source_uri':chunk['source_uri'],
        'source_hash':chunk['source_hash'],'start':start,'end':start+len(claim),'quote':claim}]}
    if not verify_extract(answer,selected):return abstention('provenance_validation'),result
    return answer,result

class GuardedService:
    """Adapts the gateway to the controller's existing service transport contract."""
    def __init__(self,gateway):self.gateway=gateway
    def dispatch(self,ctx,name,args,approval=None):
        if ctx!=self.gateway.ctx:raise ToolError('context_mismatch','Caller differs from session')
        result=self.gateway.execute(encode(name,args),approval)
        if result['status']!='allowed':raise ToolError(result['code'],'Gateway denied operation')
        return result['result']

class NorthbridgeApp:
    def __init__(self,config=AppConfig(),model=None,service=None):
        if type(config.evidence_words) is not int or config.evidence_words<0:raise ValueError('Invalid evidence budget')
        if type(config.candidate_count) is not int or config.candidate_count<1:raise ValueError('Invalid candidate count')
        self.config=config;self.model=model;self.service=service or ReservationService()
    def _question(self,ctx,r):
        required={'id','question','intent','audience','as_of'}
        if not isinstance(r,dict) or not required<=set(r) or not set(r)<=required|{'room'}:
            raise ToolError('request_schema','Invalid question fields')
        if any(type(v) is not str or not v or len(v)>2000 for v in r.values()):raise ToolError('request_schema','Invalid question value')
        trace=answer_as(self.service,ctx,r,k=self.config.candidate_count,max_evidence_words=self.config.evidence_words)
        answer=trace['answer'];generation=None
        if self.model is not None:
            answer,generation=model_extract(self.model,r['question'],trace['selected_evidence'])
        return {'route':'question','status':answer['status'],'answer':answer,'retrieval':trace,
                'generation':None if generation is None else {'revision':generation.model_revision,'finish_reason':generation.finish_reason,'text':generation.text},
                'service_state':self.service.snapshot()}
    def handle(self,ctx,payload,approval_callback=None,max_calls=5,faults=None,allowed_tools=None):
        """Scope/approval/fault settings are trusted harness inputs, not payload fields."""
        try:
            self.service._user(ctx)
            if type(payload) is not dict or set(payload)!={'task','request'}:raise ToolError('request_schema','Expected task and request')
            if payload['task']=='question':return self._question(ctx,payload['request'])
            if payload['task']!='book':raise ToolError('unsupported_route','Unknown task')
            if not self.config.booking_enabled:return {'route':'book','status':'unsupported','reason':'booking_disabled','service_state':self.service.snapshot()}
            r=payload['request']
            fields={'start','end','group_size','accessible_required','idempotency_key'}
            if type(r) is not dict or set(r)!=fields:raise ToolError('request_schema','Invalid booking fields')
            # Reuse scalar/time validation before room selection; this ID is not executed.
            clean=validate_proposal('reserve_room',{'room_id':'pending-selection',**r});clean.pop('room_id')
            policy_request={'id':'booking-policy','question':f'How many calendar days in advance may {ctx.role}s reserve study rooms?',
                            'intent':'booking_horizon','audience':ctx.role,'as_of':self.service.now.date().isoformat()}
            policy=answer_as(self.service,ctx,policy_request,k=self.config.candidate_count,max_evidence_words=self.config.evidence_words)
            if policy['answer']['status']!='answered':
                return {'route':'book','status':'stopped','reason':'policy_evidence_missing','policy':policy,'service_state':self.service.snapshot()}
            scope=BOOKING_TOOLS if allowed_tools is None else frozenset(allowed_tools)
            if not self.config.recovery_enabled:scope=scope-{'get_operation'}
            gateway=Gateway(self.service,ctx,scope);transport=FixtureTransport(GuardedService(gateway),faults)
            run=run_booking(self.service,ctx,clean,approval_callback,max_calls,transport)
            return {'route':'book','status':run['state'],'reason':run['reason'],'policy':policy,'controller':run,
                    'gateway_events':gateway.events,'service_state':self.service.snapshot()}
        except (ToolError,ValueError,TypeError) as error:
            return {'route':'rejected','status':'rejected','reason':error.code if isinstance(error,ToolError) else 'request_value',
                    'service_state':self.service.snapshot()}
