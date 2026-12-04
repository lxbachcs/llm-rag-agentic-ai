from pathlib import Path
import sys,math
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch11_evaluation import wilson,paired_bootstrap,selective,calibration,confusion,citation_metrics

def test_wilson_boundaries_and_complement_symmetry():
    z=1.96;n=10
    assert wilson(0,n)==pytest.approx([0,z*z/(n+z*z)])
    low,high=wilson(3,n);other=wilson(7,n)
    assert other==pytest.approx([1-high,1-low])
    with pytest.raises(ValueError):wilson(0,0)
    with pytest.raises(ValueError):wilson(11,10)

def test_bootstrap_preserves_pairs_and_is_seeded():
    x=[1,0,1,0];r,s=paired_bootstrap(x,x,100,7)
    assert r['interval_95_percentile']==[0.,0.] and np.all(s==0)
    r,s=paired_bootstrap([0,0],[1,1],100,7)
    assert r['difference']==1 and r['interval_95_percentile']==[1.,1.]
    r,s=paired_bootstrap([1,0,0],[0,1,1],100,8)
    r2,s2=paired_bootstrap([1,0,0],[0,1,1],100,8)
    assert np.array_equal(s,s2)
    with pytest.raises(ValueError):paired_bootstrap([1],[1,0])

def test_selective_empty_set_and_calibration_bins():
    assert selective([.2,.8],[0,1],1)['answer_precision'] is None
    assert selective([.2,.8],[0,1],.8)['answer_precision']==1
    r=calibration([0,.5,1],[0,1,1],edges=[0,.5,1])
    assert [b['n'] for b in r['bins']]==[1,2]
    assert r['brier']==pytest.approx(1/12)
    with pytest.raises(ValueError):calibration([.2],[0],edges=[0,float('nan'),1])

def test_judge_and_citation_denominators_are_distinct():
    r=confusion([1,1,0,0],[1,0,1,0]);assert (r['tp'],r['fn'],r['fp'],r['tn'])==(1,1,1,1)
    assert confusion([0,0],[0,0])['precision'] is None
    claims=[{'context_supported':True,'links':[]},
            {'context_supported':True,'links':[{'supports':True},{'supports':False}]}]
    r=citation_metrics(claims)
    assert r['context_support_fraction']==1 and r['citation_precision']==.5 and r['citation_completeness']==.5
