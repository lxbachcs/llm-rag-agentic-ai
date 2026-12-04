from pathlib import Path
import sys,json
import numpy as np
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch06_decoding import distribution,parse_request,generate_search
from model_interface import FixtureModel,ModelResult

def test_probability_filters_and_order():
    z=np.log([.5,.25,.15,.1])
    np.testing.assert_allclose(distribution(z,.5),np.array([.25,.0625,.0225,.01])/.345)
    np.testing.assert_allclose(distribution(z,top_p=.75),[2/3,1/3,0,0])
    np.testing.assert_allclose(distribution(z,top_p=.8),[5/9,5/18,1/6,0])
    np.testing.assert_allclose(distribution(z,top_k=2,top_p=.6),[1,0,0,0])
    np.testing.assert_allclose(distribution([3,3,3],top_k=1),[1,0,0])
    for kwargs in [{'temperature':0},{'top_p':0},{'top_k':0}]:
        with pytest.raises(ValueError):distribution(z,**kwargs)

def test_schema_and_intent_are_separate():
    valid={'query':'study room','min_capacity':2,'accessible_only':True,'limit':3}
    assert parse_request(json.dumps(valid))==valid
    with pytest.raises(ValueError):parse_request(json.dumps(valid),required_capacity=6)
    for key,value in [('min_capacity',True),('limit',11),('accessible_only','true'),('query','   ')]:
        bad={**valid,key:value}
        with pytest.raises(ValueError):parse_request(json.dumps(bad))
    with pytest.raises(ValueError):parse_request('{"query":"one","query":"two"}')
    with pytest.raises(ValueError):parse_request('{"query":NaN}')

def test_retry_budget_and_finish_metadata():
    text=json.dumps({'query':'room','min_capacity':6,'accessible_only':False,'limit':3})
    valid=ModelResult(text,'stop','fixture-v1')
    truncated=ModelResult(text,'length','fixture-v1')
    invalid=ModelResult('{}','stop','fixture-v1')
    model=FixtureModel([valid])
    assert generate_search(model,'request',6)['status']=='accepted' and len(model.calls)==1
    model=FixtureModel([truncated,valid])
    outcome=generate_search(model,'request',6)
    assert outcome['status']=='accepted' and len(model.calls)==2
    assert outcome['attempts'][0]['error']=='Response did not complete normally'
    model=FixtureModel([invalid,invalid,valid])
    outcome=generate_search(model,'request',6)
    assert outcome['status']=='failed' and outcome['request'] is None
    assert len(model.calls)==2 and len(model.responses)==1


def test_parser_depth_failure_stays_inside_retry_budget(monkeypatch):
    import ch06_decoding
    # Actual deeply nested non-object input is invalid regardless of parser strategy.
    with pytest.raises(ValueError):
        parse_request('[' * 1999 + ']' * 1999)
    def depth_failure(*args, **kwargs):
        raise RecursionError('simulated parser depth limit')
    monkeypatch.setattr(ch06_decoding.json, 'loads', depth_failure)
    model = FixtureModel([ModelResult('{}', 'stop', 'fixture')] * 3)
    result = generate_search(model, 'request', 6)
    assert result['status'] == 'failed'
    assert len(model.calls) == 2 and len(model.responses) == 1
    assert all(row['error'] == 'JSON nesting exceeds parser capacity'
               for row in result['attempts'])
