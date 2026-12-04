from pathlib import Path
import sys,json
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch10_evidence import choose_evidence,evidence_coverage,bounded_followups,expand_query,retrieve_case
from campus_rag import load_corpus,chunk_document,evidence_block

def test_mmr_can_trade_redundancy_for_a_distinct_fact():
    docs,_=load_corpus();chunks=chunk_document(docs[0])
    a=dict(chunks[0],id='A',document_id='one',text='shared shared word')
    b=dict(chunks[0],id='B',document_id='one',text='shared word')
    c=dict(chunks[0],id='C',document_id='two',text='different evidence')
    scores={'A':1.,'B':.9,'C':.7}
    selected,_,_=choose_evidence([a,b,c],scores,1000,2,'mmr',.5)
    assert [x['id'] for x in selected]==['A','C']
    selected,_,_=choose_evidence([a,b,c],scores,1000,2,'mmr',1.)
    assert [x['id'] for x in selected]==['A','B']
    budget=len(evidence_block(a).split())
    selected,used,_=choose_evidence([a,b,c],scores,budget,2,'mmr')
    assert selected==[a] and used==budget
    with pytest.raises(ValueError):choose_evidence([a,a],scores)

def test_parent_cap_can_destroy_required_section_coverage():
    cases=json.loads((ROOT/'data/campus/improvement_queries.json').read_text())
    case=next(c for c in cases if c['id']=='I03-same-document')
    base=retrieve_case(case,'baseline');capped=retrieve_case(case,'expansion_parent_cap')
    assert evidence_coverage(base['selected'],case['required_sections'])['complete']
    assert evidence_coverage(capped['selected'],case['required_sections'])['recall']==.5
    assert evidence_coverage(base['selected'],[])['recall'] is None
    case['groups']=['student'];case['question']='staff study-room booking reservations'
    assert all('staff' not in c['document_id'] for c in retrieve_case(case,'expansion_mmr')['selected'])

def test_followup_budget_and_duplicate_suppression_precede_search():
    calls=[]
    def search(q):calls.append(q);return [{'id':'same'}]
    result=bounded_followups(['alpha',' ALPHA ','beta','gamma'],search,2)
    assert calls==['alpha','beta'] and result['stop_reason']=='call_budget'
    assert result['chunks']==[{'id':'same'}]
    calls.clear();assert bounded_followups(['alpha'],search,0)['stop_reason']=='call_budget'
    assert calls==[]
    assert bounded_followups([],search,0)['stop_reason']=='plan_exhausted'
    assert expand_query('ENG-101 step-free')=='ENG-101 step-free accessible accessibility'
