import sys,copy
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
from ch13_planning import TaskGraph,GRAPH,run_event,policy_memory,recall_policy,voting
from campus_rag import load_corpus

def test_dependency_validation_closure_and_critical_path():
    with pytest.raises(ValueError):TaskGraph({'a':('missing',)})
    with pytest.raises(ValueError):TaskGraph({'a':('b',),'b':('a',)})
    assert GRAPH.descendants('availability')=={'availability','select','approve','reserve','verify','brief'}
    d=dict(zip(GRAPH.dependencies,[2,1,2,1,3,2,1,1]));r=GRAPH.critical_path(d)
    assert r['total_work']==13 and r['critical_path']==12
    with pytest.raises(ValueError):GRAPH.critical_path(dict(d,policy=float('nan')))
    assert all(GRAPH.order.index(d)<GRAPH.order.index(n) for n,ds in GRAPH.dependencies.items() for d in ds)

def test_repair_preserves_independent_work_but_refreshes_approval():
    r=run_event(True)
    assert r['state']=='completed' and r['steps']==12 and r['tool_calls']==5
    assert r['results']['brief']['room']=='Cedar' and r['student_reservations']==1
    repairs=[t for t in r['trace'] if t['event']=='repair']
    assert repairs[0]['preserved']==['policy','requirements']
    approvals=[t['output'] for t in r['trace'] if t['event']=='success' and t['node']=='approve']
    assert len(approvals)==2 and approvals[0]['proposal_hash']!=approvals[1]['proposal_hash']
    attempts=[t['node'] for t in r['trace'] if t['event']=='attempt']
    assert attempts.count('policy')==attempts.count('requirements')==1
    assert len(r['final_state']['reservations'])==2 and r['fixture_writes']==1

def test_stopping_and_failed_repair_do_not_claim_completion():
    for r in [run_event(True,max_repairs=0),run_event(True,max_steps=8)]:
        assert r['state']!='completed' and 'brief' not in r['results'] and r['student_reservations']==0
        assert r['fixture_writes']==1
    r=run_event(max_steps=0);assert r['steps']==0 and r['tool_calls']==0 and not r['results']
    r=run_event(max_steps=6)
    assert r['state']=='stopped' and r['student_reservations']==1 and 'verify' not in r['results']

def test_memory_revalidates_date_source_claim_and_owner():
    docs,_=load_corpus();old=policy_memory(next(d for d in docs if d['id']=='room-student-v1'))
    new=policy_memory(next(d for d in docs if d['id']=='room-student-v2'),owner='alice')
    assert recall_policy(old,docs,'2026-07-31',[],'alice')['days']==14
    assert recall_policy(old,docs,'2026-08-01',[],'alice') is None
    assert recall_policy(new,docs,'2026-08-01',[],'alice')['days']==7
    assert recall_policy(new,docs,'2026-12-03',[],'bob') is None
    wrong=copy.deepcopy(new);wrong['days']=14
    assert recall_policy(wrong,docs,'2026-12-03',[],'alice') is None
    changed=copy.deepcopy(docs);next(d for d in changed if d['id']=='room-student-v2')['title']+=' updated'
    assert recall_policy(new,changed,'2026-12-03',[],'alice') is None

def test_vote_arithmetic_and_correlation_boundaries():
    assert voting(.7)['independent_majority']==pytest.approx(.784)
    assert voting(.7,rho=.5)['mixture_majority']==pytest.approx(.742)
    assert voting(.7,rho=1)['mixture_majority']==pytest.approx(.7)
    assert voting(.7,rho=.5)['mean_effective_sample_size']==1.5
    assert voting(.2,n=1,rho=.8)['mixture_majority']==pytest.approx(.2)
    assert voting(0,rho=.5)['pairwise_correlation'] is None
    assert voting(1,rho=.5)['mixture_majority']==1
    with pytest.raises(ValueError):voting(.7,n=2)

def test_planning_approval_digest_uses_normalized_operation():
    from ch13_planning import REQUEST
    from reservation_service import payload_hash,validate_proposal
    request=dict(REQUEST,start='2026-12-04T03:00:00+00:00',end='2026-12-04T04:00:00+00:00')
    r=run_event(request=request);p=r['results']['select']
    assert r['state']=='completed' and p['start']==REQUEST['start']
    assert r['results']['approve']['proposal_hash']==payload_hash('reserve_room',validate_proposal('reserve_room',p))
    r=run_event(request=dict(REQUEST,idempotency_key=True))
    assert r['state']=='failed' and r['reason']=='invalid_type' and r['student_reservations']==0
