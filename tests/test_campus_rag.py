from pathlib import Path
import sys,json,copy
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from campus_rag import load_corpus,eligible,chunk_document,answer_request,verify_extract,select_evidence,evidence_block

def test_version_boundary_access_and_untrusted_source_exclusion():
    docs,digest=load_corpus();by_id={d['id']:d for d in docs}
    assert not eligible(by_id['room-student-v1'],'2026-08-01',['student'])
    assert eligible(by_id['room-student-v2'],'2026-08-01',['student'])
    assert not eligible(by_id['room-staff-v1'],'2026-09-01',['student'])
    assert not eligible(by_id['community-room-faq-v1'],'2026-09-01',['staff'])
    cases=json.loads((ROOT/'data/campus/queries.json').read_text())
    for case in cases:
        result=answer_request(case,docs,digest)
        assert result['answer']['status']==case['expected_status']
        if 'expected_claim' in case:assert result['answer']['claim']==case['expected_claim']
        assert all('community' not in c['document_id'] for c in result['selected_evidence'])
        if case['groups']==['student']:
            assert all('staff' not in c['document_id'] for c in result['selected_evidence'])

def test_chunk_offsets_overlap_and_budget_preserve_complete_blocks():
    docs,_=load_corpus();doc=copy.deepcopy(docs[0]);text='one  two\nthree four five six seven'
    doc['sections']=[{'heading':'test','text':text}]
    chunks=chunk_document(doc,max_words=4,overlap=1)
    assert [(c['word_start'],c['word_end']) for c in chunks]==[(0,4),(3,7)]
    for chunk in chunks:assert chunk['text']==text[chunk['char_start']:chunk['char_end']]
    first_cost=len(evidence_block(chunks[0]).split())
    selected,used=select_evidence(chunks,first_cost)
    assert selected==[chunks[0]] and used==first_cost
    assert select_evidence(chunks,0)==([],0)
    with pytest.raises(ValueError):chunk_document(doc,4,4)

def test_quote_provenance_and_insufficient_context_are_distinct():
    case=json.loads((ROOT/'data/campus/queries.json').read_text())[0]
    result=answer_request(case);answer=result['answer'];selected=result['selected_evidence']
    assert verify_extract(answer,selected)
    wrong=copy.deepcopy(answer);wrong['claim']='Students may reserve study rooms up to 99 calendar days in advance.'
    assert not verify_extract(wrong,selected)
    wrong=copy.deepcopy(answer);wrong['citations'][0]['source_hash']='changed'
    assert not verify_extract(wrong,selected)
    wrong=copy.deepcopy(answer);wrong['citations'][0]['chunk_id']='missing'
    assert not verify_extract(wrong,selected)
    result=answer_request(case,max_evidence_words=0)
    assert result['answer']['status']=='abstained' and result['candidate_ids']
    assert result['selected_evidence']==[]

def test_ingestion_rejects_overlapping_versions_and_duplicate_ids(tmp_path):
    data=json.loads((ROOT/'data/campus/documents.json').read_text())
    old=next(d for d in data['documents'] if d['id']=='room-student-v1')
    old['effective_to']='2026-08-02'
    path=tmp_path/'corpus.json';path.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='Overlapping family versions'):load_corpus(path)
    data=json.loads((ROOT/'data/campus/documents.json').read_text())
    data['documents'].append(copy.deepcopy(data['documents'][0]))
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='Duplicate document ID'):load_corpus(path)

def test_mixture_models_have_distinct_latent_document_assumptions():
    from ch09_rag import mixture_probabilities
    assert mixture_probabilities([.5,.5],[[1,0],[0,1]])=={'sequence':0.,'token':.25}
    one=mixture_probabilities([.25,.75],[[.2],[.6]])
    assert one['sequence']==pytest.approx(.5) and one['token']==pytest.approx(.5)
    with pytest.raises(ValueError):mixture_probabilities([1,1],[[.2],[.6]])
    with pytest.raises(ValueError):mixture_probabilities([1],[[1.2]])
