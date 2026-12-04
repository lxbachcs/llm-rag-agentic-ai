"""Chapter 9: synthetic retrieve-and-extract trace; no language model is called."""
from pathlib import Path
import json
import numpy as np
from campus_rag import run as run_campus,answer_request,render_model_prompt,ROOT

def mixture_probabilities(weights,conditional_probabilities):
    """Fixed retrieved-set weights; rows=documents, columns=target positions.

    Each entry is a conditional target-token probability along the SAME target
    prefix. This is not an independence assumption about output tokens.
    """
    w=np.asarray(weights,dtype=float);p=np.asarray(conditional_probabilities,dtype=float)
    if w.ndim!=1 or p.ndim!=2 or p.shape[0]!=len(w) or p.shape[1]<1:
        raise ValueError('Incompatible document and token dimensions')
    if not np.all(np.isfinite(w)) or not np.all(np.isfinite(p)):
        raise ValueError('Finite values required')
    if np.any(w<0) or not np.isclose(w.sum(),1) or np.any(p<0) or np.any(p>1):
        raise ValueError('Normalized weights and probability entries required')
    return {'sequence':float(w@np.prod(p,axis=1)),
            'token':float(np.prod(w@p))}

def run():
    report=run_campus()
    cases=json.loads((ROOT/'data/campus/queries.json').read_text())
    request={k:v for k,v in cases[0].items() if not k.startswith('expected_')}
    normal=answer_request(request)
    empty=answer_request(request,max_evidence_words=0)
    assert normal==report['results'][0], 'Gold fields must not change answering'
    assert empty['candidate_ids']==normal['candidate_ids']
    assert empty['candidate_scores']==normal['candidate_scores']
    assert empty['answer']['status']=='abstained' and empty['evidence_words']==0
    report['zero_evidence_intervention']=empty
    report['normal_prompt_example']=render_model_prompt(request['question'],normal['selected_evidence'])
    report['model_called']=False
    report['mixture_example']=mixture_probabilities([.6,.4],[[.8,.5],[.3,.9]])
    report['mixture_exercise']=mixture_probabilities([.7,.3],[[.6,.4],[.2,.8]])
    assert np.isclose(report['mixture_example']['sequence'],.348)
    assert np.isclose(report['mixture_example']['token'],.396)
    (ROOT/'audit/ch09-rag.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'zero_evidence_status':empty['answer']['status'],
                      'mixture_example':report['mixture_example'],
                      'expected_answer_fields_used_by_pipeline':False},indent=2))
    return report

if __name__=='__main__':run()
