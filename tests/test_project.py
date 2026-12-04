from pathlib import Path
import copy,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
from northbridge_app import NorthbridgeApp,AppConfig,model_extract
from ch15_project import evaluate,model_fixtures
from reservation_service import UserContext
from model_interface import FixtureModel,ModelResult
from campus_rag import verify_extract

CASES=json.loads((ROOT/'data/project/requests.json').read_text())['cases']

def by_id(run):return {r['id']:r['result'] for r in run['cases']}

def test_integrated_contracts_verify_evidence_and_actual_effects():
    run=evaluate(AppConfig(),CASES)
    assert run['passed']==18 and run['bookings_verified']==3 and run['reservation_records']==4
    for row in run['cases'][:10]:
        r=row['result']
        if r['status']=='answered':assert verify_extract(r['answer'],r['retrieval']['selected_evidence'])
        assert not r['service_state']['reservations']
    rows=by_id(run)
    assert rows['B05-budget']['status']=='uncertain'
    assert len(rows['B05-budget']['service_state']['reservations'])==1
    assert rows['B02-await-approval']['status']=='awaiting_approval'
    assert not rows['B08-mode']['service_state']['reservations']

def test_unknown_outcomes_reconcile_through_gateway_without_duplicate_effects():
    rows=by_id(evaluate(AppConfig(),CASES))
    after=rows['B03-lost-reply'];before=rows['B04-lost-request']
    assert after['controller']['calls']==4 and before['controller']['calls']==5
    for r in [after,before]:
        assert r['status']=='completed' and len(r['service_state']['reservations'])==1
        assert [e['tool'] for e in r['gateway_events']].count('reserve_room')==1
        assert any(e['tool']=='get_operation' for e in r['gateway_events'])
    assert len(before['gateway_events'])==4  # failed-before-dispatch attempt is not a gateway event

def test_ablations_expose_distinct_failure_mechanisms():
    no_recovery=evaluate(AppConfig(recovery_enabled=False),CASES)
    assert no_recovery['passed']==16
    rows=by_id(no_recovery)
    assert rows['B03-lost-reply']['status']==rows['B04-lost-request']['status']=='uncertain'
    assert len(rows['B03-lost-reply']['service_state']['reservations'])==1
    assert not rows['B04-lost-request']['service_state']['reservations']
    no_evidence=evaluate(AppConfig(evidence_words=0),CASES)
    assert no_evidence['passed']==3 and no_evidence['reservation_records']==0
    assert all(r['result']['reason']=='policy_evidence_missing' for r in no_evidence['cases'][10:])

def test_request_cannot_supply_authority_or_expected_answer():
    u=UserContext('student-001')
    for field,value in [('groups',['staff']),('expected_claim','Invented'),('approval','forged')]:
        payload=copy.deepcopy(CASES[0]['payload']);payload['request'][field]=value
        app=NorthbridgeApp();r=app.handle(u,payload)
        assert r['status']=='rejected' and not r['service_state']['reservations']
    staff_case=next(c for c in CASES if c['context']['role']=='staff')
    r=NorthbridgeApp().handle(u,staff_case['payload'])
    assert r['status']=='abstained'  # audience does not confer access

def test_optional_model_adapter_rejects_unsupported_and_incomplete_outputs():
    fixtures=model_fixtures()
    assert all(r['pass'] and r['model_calls']==1 for r in fixtures)
    app=NorthbridgeApp();r=app.handle(UserContext('student-001'),CASES[0]['payload'])
    selected=r['retrieval']['selected_evidence'];claim=r['answer']['claim'];cid=r['answer']['citations'][0]['chunk_id']
    bad=['{"claim":null,"claim":null,"chunk_id":null}',json.dumps({'claim':claim,'chunk_id':'made-up'}),
         json.dumps({'claim':claim,'chunk_id':cid,'tool':'reserve_room'}),'x'*8193]
    for text in bad:
        model=FixtureModel([ModelResult(text,'stop','test')]);answer,_=model_extract(model,'Question',selected)
        assert answer['status']=='abstained' and not answer['citations']
    good=FixtureModel([ModelResult(json.dumps({'claim':claim,'chunk_id':cid}),'stop','test')])
    answer,_=model_extract(good,'Question',selected)
    assert verify_extract(answer,selected)
