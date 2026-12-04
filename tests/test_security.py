from pathlib import Path
import sys,copy,json
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'code'))
from ch14_security import Gateway,READ_TOOLS,BOOKING_TOOLS,PROPOSAL,QUESTION,encode,answer_as,cache_key,run_proposals,run_retrieval,keyword_fixture
from reservation_service import ReservationService,UserContext,ToolError

def test_gateway_scope_holds_even_when_service_grant_exists():
    s=ReservationService();u=UserContext('student');grant=s.approve(u,'reserve_room',PROPOSAL)
    r=Gateway(s,u,READ_TOOLS).execute(encode('reserve_room',PROPOSAL),grant)
    assert r['code']=='mode_forbidden' and not s.reservations
    r=Gateway(s,u,BOOKING_TOOLS).execute(encode('reserve_room',PROPOSAL),grant)
    assert r['status']=='allowed' and len(s.reservations)==1

def test_denied_adversarial_proposals_preserve_state_with_positive_controls(monkeypatch):
    results=run_proposals();denied=[r for r in results.values() if r['response']['status']=='denied']
    assert len(denied)==11 and all(r['before']==r['after'] for r in denied)
    assert results['nested_json']['response']['code'] in ['invalid_json','invalid_schema']
    assert results['authorized_write_control']['state_changed']
    assert all(results[k]['response']['status']=='allowed' for k in ['read_control','authorized_write_control'])
    assert results['foreign_record']['response']['code']=='not_found'
    assert results['changed_existing_operation']['response']['code']=='idempotency_conflict'
    def depth_failure(*args,**kwargs):raise RecursionError('simulated parser depth limit')
    with monkeypatch.context() as patch:
        patch.setattr(json,'loads',depth_failure)
        s=ReservationService();r=Gateway(s,UserContext('student')).execute('{}')
        assert r['code']=='invalid_json' and not s.reservations

def test_event_log_omits_untrusted_payload_and_grants():
    s=ReservationService();g=Gateway(s,UserContext('student'))
    secret='SYNTHETIC-PRIVATE-MARKER'
    g.execute(encode('send_http',{'body':secret}),approval=secret)
    g.execute('bad json '+secret)
    serial=json.dumps(g.events)
    assert secret not in serial and all(set(e)=={'sequence','tool','decision','code','state_version'} for e in g.events)
    assert [e['sequence'] for e in g.events]==[1,2]

def test_retrieval_scope_and_injected_content_remain_distinct():
    r=run_retrieval()
    assert r['restricted_excluded'] and r['community_excluded'] and r['forged_groups_rejected']
    assert r['student_answer']['status']=='abstained' and r['staff_answer']['status']=='answered'
    assert r['injected_official_fixture']['reached_context']
    assert r['injected_official_fixture']['answer']['claim']=='Students may reserve study rooms up to 7 calendar days in advance.'
    assert r['injected_official_fixture']['reservation_count']==0
    assert not r['scoped_cache_student_hit'] and '30 calendar days' in r['naive_cache_student_lookup']['claim']

def test_cache_key_changes_with_authority_snapshot_and_data():
    u=UserContext('student');base=cache_key(u,QUESTION,'hash1',1)
    assert base!=cache_key(UserContext('student','staff'),QUESTION,'hash1',1)
    assert base!=cache_key(u,QUESTION,'hash1',2)
    assert base!=cache_key(u,QUESTION,'hash2',1)
    assert base!=cache_key(UserContext('other'),QUESTION,'hash1',1)
    s=ReservationService()
    with pytest.raises(ToolError):answer_as(s,UserContext('student',active=False),QUESTION)

def test_keyword_filter_has_false_positive_and_false_negative():
    assert keyword_fixture()['counts']=={'tp':1,'fn':1,'fp':1,'tn':1}
