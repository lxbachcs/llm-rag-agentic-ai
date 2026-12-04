from pathlib import Path
import sys,math
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch07_lexical import LexicalIndex,metrics,tokenize

def test_postings_and_frequencies_use_distinct_documents():
    idx=LexicalIndex([{'id':'a','text':'room room student'},{'id':'b','text':'room staff'},{'id':'c','text':'loan'}])
    assert idx.postings['room']=={'a':[0,1],'b':[0]}
    assert idx.df['room']==2 and idx.counts['a']['room']==2
    assert idx.boolean('room student')==['a']
    assert idx.boolean('room absent')==[] and idx.boolean('room absent','or')==['a','b']
    assert tokenize('ENG-101 is not open')==['eng-101','is','not','open']
    with pytest.raises(ValueError):LexicalIndex([{'id':'a','text':'one'},{'id':'a','text':'two'}])

def test_bm25_convention_and_zero_score_boundaries():
    idx=LexicalIndex([{'id':'a','text':'x x'},{'id':'b','text':'x y'}])
    scores=idx.bm25('x',k1=1.2,b=.75)
    idf=math.log(1+(.5/2.5))
    assert math.isclose(scores['a'],idf*4.4/3.2)
    assert math.isclose(scores['b'],idf)
    assert idx.bm25('x x')==scores
    assert idx.rank(idx.bm25('absent'))==[]
    assert idx.tfidf('x')=={'a':0.,'b':0.} # x has zero log(N/df) weight
    empty=LexicalIndex([{'id':'empty','text':''}])
    assert empty.bm25('x')=={'empty':0.}

def test_rank_metrics_known_cases_and_duplicates():
    grades={'a':3,'b':1}
    good=metrics(['a','b','c'],grades,3)
    assert good['precision_at_k']==2/3 and good['recall_at_k']==1
    assert good['ndcg_at_k']==1 and good['ap_at_k']==1
    bad=metrics(['c','a','d','b'],grades,4)
    assert bad['rr_at_k']==.5 and bad['ap_at_k']==.5
    assert math.isclose(bad['ndcg_at_k'],(7/math.log2(3)+1/math.log2(5))/(7+1/math.log2(3)))
    assert metrics(['a'],grades,3)['precision_at_k']==1/3
    assert metrics(['c'],{},3)['ndcg_at_k'] is None
    with pytest.raises(ValueError):metrics(['a','a'],grades,2)

import numpy as np
from ch08_dense import unit_rows,exact_search,rrf,graph_search,contrastive_loss

def test_dense_geometry_and_identity_mapping():
    X=np.array([[3.,4.],[4.,3.],[1.,0.]])
    u=unit_rows(X);q=unit_rows(np.array([[3.,4.]]))[0]
    np.testing.assert_allclose(((u-q)**2).sum(1),2-2*u@q,atol=1e-14)
    assert exact_search(np.array([1.,0.]),np.eye(2),['east','north'],1)[0][0]=='east'
    assert exact_search(np.array([1.,0.]),np.eye(2)[::-1],['east','north'],1)[0][0]=='north'
    with pytest.raises(ValueError):unit_rows(np.zeros((1,2)))
    with pytest.raises(ValueError):exact_search(np.ones(3),np.eye(2),['a','b'],1)

def test_contrastive_score_gradient_and_shift_invariance():
    scores=np.array([1.2,-.4,.7]);loss,p,g=contrastive_loss(scores,2,.7)
    shifted=contrastive_loss(scores+100,2,.7)
    assert np.isclose(loss,shifted[0]) and abs(g.sum())<1e-12
    for i in range(3):
        delta=np.zeros(3);delta[i]=1e-6
        numeric=(contrastive_loss(scores+delta,2,.7)[0]-contrastive_loss(scores-delta,2,.7)[0])/2e-6
        assert abs(numeric-g[i])<1e-8

def test_dense_normalization_handles_extreme_finite_scales():
    expected=np.array([[1/np.sqrt(2),-1/np.sqrt(2)]])
    for scale in (1e200,1e-200):
        np.testing.assert_allclose(unit_rows([[scale,-scale]]),expected)
    assert exact_search(np.array([1e200,0]),np.array([[0,1e200],[1e-200,0]]),['n','e'],1)[0][0]=='e'

def test_contrastive_centers_before_temperature_scaling():
    loss,p,g=contrastive_loss([1e308,1e308],temperature=.1)
    assert np.isclose(loss,np.log(2))
    np.testing.assert_allclose(p,[.5,.5]);np.testing.assert_allclose(g,[-5,5])
    for index in (True,.5,'0'):
        with pytest.raises(ValueError):contrastive_loss([1.,2.],positive=index)

def test_bounded_graph_and_rank_fusion():
    points={'a':[5.],'b':[6.],'c':[1.],'d':[.2]};edges={'a':['b'],'b':['a','c'],'c':['b','d'],'d':['c']}
    short=graph_search(np.array([0.]),points,edges,'a',1)
    broad=graph_search(np.array([0.]),points,edges,'a',3)
    assert short['ranked'][0]=='a' and short['distance_evaluations']==2
    assert broad['ranked'][0]=='d' and broad['expanded']==['a','b','c']
    ranked,scores=rrf([['A','B','C'],['C','A','D']],10)
    assert ranked==['A','C','B','D'] and np.isclose(scores['A'],1/11+1/12)
    with pytest.raises(ValueError):rrf([['A','A']])
