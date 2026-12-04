"""Bounded deterministic booking controller; policies and timeouts are fixtures."""
from pathlib import Path
import copy,json
from reservation_service import ReservationService,UserContext,ToolError,validate_proposal
ROOT=Path(__file__).resolve().parents[1]

class UncertainResponse(Exception):pass

class FixtureTransport:
    """A timeout before or after one service call. Local fault injection only."""
    def __init__(self,service,faults=None):self.service=service;self.faults=faults or {};self.calls=0
    def call(self,ctx,name,args,approval=None):
        self.calls+=1;fault=self.faults.get(self.calls)
        if fault=='before':raise UncertainResponse('response unavailable; outcome unknown to caller')
        result=self.service.dispatch(ctx,name,args,approval)
        if fault=='after':raise UncertainResponse('response unavailable; outcome unknown to caller')
        return result

def run_booking(service,ctx,request,approval_callback=None,max_calls=5,transport=None):
    """Explicit workflow: search, scoped approval, write, reconcile if needed, verify.

    Trusted request is a structured UI intent; not unrestricted natural-language
    parsing. The deterministic policy chooses the smallest matching room.
    """
    if type(max_calls) is not int or max_calls<0:raise ValueError('Nonnegative call budget required')
    if set(request)!={'start','end','group_size','accessible_required','idempotency_key'}:
        raise ValueError('Unexpected request fields')
    transport=transport or FixtureTransport(service);trace=[];used=0;state='search';receipt=None;proposal=None;grant=None;attempts=0
    def call(name,args):
        nonlocal used
        if used>=max_calls:return None,'budget'
        used+=1
        try:
            result=transport.call(ctx,name,args,grant if name=='reserve_room' else None)
            trace.append({'step':used,'state':state,'tool':name,'arguments':copy.deepcopy(args),'result':result})
            return result,None
        except UncertainResponse:
            trace.append({'step':used,'state':state,'tool':name,'arguments':copy.deepcopy(args),'error':'unknown_outcome'})
            return None,'unknown'
        except ToolError as e:
            trace.append({'step':used,'state':state,'tool':name,'arguments':copy.deepcopy(args),'error':e.code})
            return None,e.code
    while True:
        if state=='search':
            args={'start':request['start'],'end':request['end'],'min_capacity':request['group_size'],'accessible_only':request['accessible_required']}
            result,error=call('search_rooms',args)
            if error:state='stopped' if error in ['budget','unknown'] else 'failed';reason=error;break
            if not result['rooms']:state='failed';reason='no_matching_room';break
            proposal={'room_id':result['rooms'][0]['id'],**request}
            try:proposal=validate_proposal('reserve_room',proposal)
            except ToolError as e:
                trace.append({'state':'proposal_validation','error':e.code})
                state='failed';reason=e.code;break
            trace.append({'state':'awaiting_approval','proposal':copy.deepcopy(proposal)})
            if approval_callback is None:state='awaiting_approval';reason='approval_not_supplied';break
            try:grant=approval_callback(ctx,'reserve_room',copy.deepcopy(proposal))
            except ToolError as e:
                trace.append({'state':'awaiting_approval','error':e.code})
                state='failed';reason=e.code;break
            if grant is None:state='stopped';reason='approval_declined';break
            state='write'
        elif state=='write':
            result,error=call('reserve_room',proposal)
            if error=='budget':state='stopped';reason='budget';break
            attempts+=1
            if error=='unknown':state='reconcile';continue
            if error:state='failed';reason=error;break
            receipt=result['receipt'];state='verify'
        elif state=='reconcile':
            result,error=call('get_operation',{'idempotency_key':request['idempotency_key']})
            if error:state='uncertain';reason=error;break
            if result['found']:receipt=result['receipt'];state='verify'
            elif attempts<2:state='write'
            else:state='uncertain';reason='unresolved_after_retry';break
        elif state=='verify':
            result,error=call('get_reservation',{'reservation_id':receipt['reservation_id']})
            if error:state='uncertain';reason=error;break
            r=result['reservation']
            expected={k:proposal[k] for k in ['room_id','group_size','accessible_required']}
            from reservation_service import parse_time
            matches=(r['owner']==ctx.user_id and r['status']=='active' and all(r[k]==v for k,v in expected.items())
                     and parse_time(r['start'])==parse_time(proposal['start']) and parse_time(r['end'])==parse_time(proposal['end']))
            state='completed' if matches else 'failed';reason='verified_active_reservation' if matches else 'verification_mismatch';break
    return {'state':state,'reason':reason,'calls':used,'write_attempts':attempts,'receipt':receipt,
            'trace':trace,'final_state':service.snapshot(),
            'message':f"Reservation {receipt['reservation_id']} verified." if state=='completed' else 'No verified completion is reported.'}

def run():
    request={'start':'2026-12-04T10:00:00+07:00','end':'2026-12-04T11:00:00+07:00',
             'group_size':6,'accessible_required':True,'idempotency_key':'study-001'}
    cases={}
    for name,faults,budget,approved in [('success',{},5,True),('no_approval',{},5,False),
             ('lost_after_commit',{2:'after'},5,True),('lost_before_commit',{2:'before'},5,True),
             ('budget_after_write',{},2,True)]:
        service=ReservationService();ctx=UserContext('student-001');transport=FixtureTransport(service,faults)
        cases[name]=run_booking(service,ctx,request,service.approve if approved else None,budget,transport)
    assert cases['success']['state']=='completed' and cases['success']['calls']==3
    assert cases['no_approval']['final_state']['reservations']=={}
    assert cases['lost_after_commit']['state']=='completed' and cases['lost_after_commit']['calls']==4
    assert cases['lost_before_commit']['state']=='completed' and cases['lost_before_commit']['calls']==5
    assert cases['budget_after_write']['state']=='uncertain' and cases['budget_after_write']['final_state']['version']==1
    report={'setting':'in-memory fictional service and deterministic workflow; no LLM or external side effects',
            'request':request,'cases':cases}
    (ROOT/'audit/ch12-agent-control.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({name:{'state':r['state'],'calls':r['calls'],'reservations':len(r['final_state']['reservations'])} for name,r in cases.items()},indent=2))
    return report
if __name__=='__main__':run()
