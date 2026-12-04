from pathlib import Path
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
import sys,copy,json
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
from reservation_service import ReservationService,UserContext,ToolError,parse_proposal,validate_proposal
from ch12_agent_control import run_booking,FixtureTransport

def args(key='one',room='Alder',start='2026-12-04T10:00:00+07:00',end='2026-12-04T11:00:00+07:00'):
    return dict(room_id=room,start=start,end=end,group_size=6,accessible_required=True,idempotency_key=key)
def execute(s,u,a):
    return s.dispatch(u,'reserve_room',a,s.approve(u,'reserve_room',a))

def test_schema_and_trusted_identity_boundary():
    s=ReservationService();u=UserContext('student')
    for a in [dict(args(),group_size=True),dict(args(),owner='other'),dict(args(),accessible_required='true')]:
        with pytest.raises(ToolError):s.dispatch(u,'reserve_room',a)
    with pytest.raises(ToolError):parse_proposal('{"tool":"reserve_room","tool":"search_rooms","arguments":{}}')
    with pytest.raises(ToolError):validate_proposal({}, {})
    assert s.snapshot()['version']==0

def test_approval_scope_expiry_and_inactive_identity():
    s=ReservationService();u=UserContext('student');a=args()
    with pytest.raises(ToolError,match='Approval'):s.dispatch(u,'reserve_room',a)
    token=s.approve(u,'reserve_room',a)
    with pytest.raises(ToolError):s.dispatch(u,'reserve_room',dict(a,group_size=5),token)
    with pytest.raises(ToolError):s.dispatch(UserContext('other'),'reserve_room',a,token)
    s.now+=timedelta(minutes=15)
    with pytest.raises(ToolError):s.dispatch(u,'reserve_room',a,token)
    with pytest.raises(ToolError):s.approve(UserContext('inactive',active=False),'reserve_room',a)
    assert s.snapshot()['reservations']=={}

def test_interval_constraints_and_quota_are_checked_at_write():
    s=ReservationService();u=UserContext('student')
    execute(s,u,args())
    with pytest.raises(ToolError,match='available'):execute(s,UserContext('other'),args('two',start='2026-12-04T10:30:00+07:00',end='2026-12-04T11:30:00+07:00'))
    execute(s,u,args('adjacent',start='2026-12-04T11:00:00+07:00',end='2026-12-04T12:00:00+07:00'))
    with pytest.raises(ToolError,match='Two future'):execute(s,u,args('third',room='Cedar'))
    for a in [dict(args('big'),group_size=7),args('inaccessible',room='Birch'),
              args('long',end='2026-12-04T13:00:00+07:00'),args('far',start='2026-12-11T10:00:00+07:00',end='2026-12-11T11:00:00+07:00')]:
        with pytest.raises(ToolError):execute(s,UserContext('new'),a)
    assert len(s.reservations)==2

def test_idempotence_and_receipt_are_distinct_from_current_status():
    s=ReservationService();u=UserContext('student');a=args();first=execute(s,u,a)
    replay=s.dispatch(u,'reserve_room',a)
    assert replay['replayed'] and replay['receipt']==first['receipt'] and s.version==1
    with pytest.raises(ToolError,match='different operation'):s.dispatch(u,'reserve_room',dict(a,group_size=5))
    rid=first['receipt']['reservation_id'];cancel={'reservation_id':rid,'idempotency_key':'cancel-one'}
    s.dispatch(u,'cancel_reservation',cancel,s.approve(u,'cancel_reservation',cancel))
    assert s.dispatch(u,'reserve_room',a)['receipt']['outcome']=='reserved'
    assert s.dispatch(u,'get_reservation',{'reservation_id':rid})['reservation']['status']=='cancelled'
    assert s.version==2
    assert not s.dispatch(UserContext('other'),'get_operation',{'idempotency_key':'one'})['found']
    with pytest.raises(ToolError):s.dispatch(UserContext('other'),'get_reservation',{'reservation_id':rid})

def test_atomic_competing_writes_have_only_one_winner():
    s=ReservationService();users=[UserContext('u1','staff'),UserContext('u2','staff')]
    proposals=[args('one'),args('two')];grants=[s.approve(u,'reserve_room',a) for u,a in zip(users,proposals)]
    def call(i):
        try:s.dispatch(users[i],'reserve_room',proposals[i],grants[i]);return 'ok'
        except ToolError as e:return e.code
    with ThreadPoolExecutor(max_workers=2) as pool:out=list(pool.map(call,[0,1]))
    assert sorted(out)==['conflict','ok'] and len(s.reservations)==1

def test_controller_faults_budgets_and_no_approval():
    request={k:v for k,v in args().items() if k!='room_id'};u=UserContext('student')
    for faults,calls in [({},3),({2:'after'},4),({2:'before'},5)]:
        s=ReservationService();r=run_booking(s,u,request,s.approve,5,FixtureTransport(s,faults))
        assert r['state']=='completed' and r['calls']==calls and len(s.reservations)==1
    s=ReservationService();r=run_booking(s,u,request,None)
    assert r['state']=='awaiting_approval' and not s.reservations
    s=ReservationService();r=run_booking(s,u,request,s.approve,2)
    assert r['state']=='uncertain' and r['calls']==2 and len(s.reservations)==1
    assert r['message']=='No verified completion is reported.'
    s=ReservationService();r=run_booking(s,u,request,s.approve,0)
    assert r['calls']==0 and not s.reservations
    s=ReservationService();r=run_booking(s,u,request,s.approve,1)
    assert r['state']=='stopped' and r['calls']==1 and not s.reservations

def test_accessibility_and_cancellation_cutoff_boundaries():
    s=ReservationService();u=UserContext('student')
    with pytest.raises(ToolError) as error:
        execute(s,u,dict(args(room='Birch'),group_size=4))
    assert error.value.code=='accessibility' and not s.reservations
    for minutes,allowed in [(60,True),(59,False)]:
        s=ReservationService();receipt=execute(s,u,args())['receipt']
        from reservation_service import parse_time
        s.now=parse_time(args()['start'])-timedelta(minutes=minutes)
        a={'reservation_id':receipt['reservation_id'],'idempotency_key':'cancel'}
        grant=s.approve(u,'cancel_reservation',a)
        if allowed:
            s.dispatch(u,'cancel_reservation',a,grant)
            assert s.reservations[receipt['reservation_id']]['status']=='cancelled' and s.version==2
        else:
            with pytest.raises(ToolError) as error:s.dispatch(u,'cancel_reservation',a,grant)
            assert error.value.code=='cancellation_window'
            assert s.reservations[receipt['reservation_id']]['status']=='active' and s.version==1

def test_controller_rejects_a_receipt_whose_record_is_now_cancelled():
    s=ReservationService();u=UserContext('student')
    class CancelAfterWrite(FixtureTransport):
        def call(self,ctx,name,a,approval=None):
            result=super().call(ctx,name,a,approval)
            if name=='reserve_room':
                cancel={'reservation_id':result['receipt']['reservation_id'],'idempotency_key':'later-cancellation'}
                s.dispatch(ctx,'cancel_reservation',cancel,s.approve(ctx,'cancel_reservation',cancel))
            return result
    request={k:v for k,v in args().items() if k!='room_id'}
    r=run_booking(s,u,request,s.approve,5,CancelAfterWrite(s))
    assert r['state']=='failed' and r['reason']=='verification_mismatch'
    assert r['receipt']['outcome']=='reserved' and r['message']=='No verified completion is reported.'

def test_time_normalization_rejects_overflow_without_an_unhandled_exception():
    from reservation_service import parse_time
    for stamp in ('0001-01-01T00:00:00+14:00','9999-12-31T23:00:00-12:00'):
        with pytest.raises(ToolError) as error:parse_time(stamp)
        assert error.value.code=='invalid_time'
    assert parse_time('2026-12-04T03:00:00+00:00')==parse_time(args()['start'])
    s=ReservationService();request={k:v for k,v in args().items() if k!='room_id'}
    request.update(start='0001-01-01T00:00:00+14:00',end='0001-01-01T01:00:00+14:00')
    r=run_booking(s,UserContext('student'),request,s.approve)
    assert r['state']=='failed' and r['reason']=='invalid_time' and not s.reservations

def test_controller_validates_full_proposal_before_approval_and_handles_denial_errors():
    request={k:v for k,v in args().items() if k!='room_id'};u=UserContext('student')
    for callback_enabled in (False,True):
        s=ReservationService()
        r=run_booking(s,u,dict(request,idempotency_key=True),s.approve if callback_enabled else None)
        assert r['state']=='failed' and r['reason']=='invalid_type'
        assert r['calls']==1 and not s.reservations and not s.approvals
    def unavailable(*_):raise ToolError('approval_unavailable','Approval interface unavailable')
    s=ReservationService();r=run_booking(s,u,request,unavailable)
    assert r['state']=='failed' and r['reason']=='approval_unavailable' and not s.reservations
