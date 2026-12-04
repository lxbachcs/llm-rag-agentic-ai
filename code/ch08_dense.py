"""Dense geometry, bounded graph traversal, and rank fusion using authored fixtures."""
from pathlib import Path
import json,math,heapq
import numpy as np
from ch07_lexical import LexicalIndex
ROOT=Path(__file__).resolve().parents[1]

def unit_rows(X):
    X=np.asarray(X,dtype=float)
    if X.ndim!=2 or not np.isfinite(X).all():raise ValueError('Require a finite matrix')
    if X.shape[1]==0:raise ValueError('Require at least one coordinate')
    scale=np.max(np.abs(X),axis=1,keepdims=True)
    if (scale==0).any():raise ValueError('Cannot normalize a zero vector')
    scaled=X/scale
    return scaled/np.linalg.norm(scaled,axis=1,keepdims=True)

def exact_search(query,vectors,ids,k):
    q=np.asarray(query,dtype=float)
    if q.ndim!=1 or vectors.ndim!=2 or vectors.shape[1]!=len(q):raise ValueError('Dimension mismatch')
    if len(ids)!=len(vectors) or len(ids)!=len(set(ids)):raise ValueError('Unique ID per vector required')
    if type(k) is not int or not 1<=k<=len(ids):raise ValueError('Invalid k')
    scores=unit_rows(vectors)@unit_rows(q[None,:])[0]
    order=sorted(range(len(ids)),key=lambda i:(-scores[i],ids[i]))[:k]
    return [(ids[i],float(scores[i])) for i in order]

def rrf(rankings,c=60.):
    if not math.isfinite(c) or c<0:raise ValueError('Require finite nonnegative rank constant')
    scores={}
    for ranking in rankings:
        if len(ranking)!=len(set(ranking)):raise ValueError('Duplicate within one ranking')
        for rank,doc_id in enumerate(ranking,1):scores[doc_id]=scores.get(doc_id,0)+1/(c+rank)
    return sorted(scores,key=lambda d:(-scores[d],d)),scores

def graph_search(query,points,edges,start,budget):
    """Best-first expansion with a count budget; illustrative, NOT an HNSW implementation."""
    if type(budget) is not int or budget<0:raise ValueError('Invalid expansion budget')
    distance=lambda node:float(np.linalg.norm(np.asarray(points[node])-query))
    seen={start:distance(start)};frontier=[(seen[start],start)];expanded=[]
    while frontier and len(expanded)<budget:
        _,node=heapq.heappop(frontier);expanded.append(node)
        for neighbor in edges[node]:
            if neighbor not in seen:
                seen[neighbor]=distance(neighbor);heapq.heappush(frontier,(seen[neighbor],neighbor))
    ranked=sorted(seen,key=lambda node:(seen[node],node))
    return {'ranked':ranked,'distances':seen,'expanded':expanded,'distance_evaluations':len(seen)}

def contrastive_loss(scores,positive=0,temperature=1.):
    scores=np.asarray(scores,dtype=float)
    if (scores.ndim!=1 or not np.isfinite(scores).all()
        or not isinstance(positive,(int,np.integer)) or isinstance(positive,(bool,np.bool_))
        or not 0<=positive<len(scores)):raise ValueError('Invalid scores or positive index')
    if not math.isfinite(temperature) or temperature<=0:raise ValueError('Invalid temperature')
    # Shift before division so a large common offset cannot overflow at low temperature.
    # An unrepresentably negative gap becomes -inf, whose exponential is zero.
    with np.errstate(over='ignore'):
        z=(scores-scores.max())/temperature
    p=np.exp(z);p/=p.sum()
    loss=float(np.log(np.exp(z).sum())-z[positive])
    gradient=p.copy();gradient[positive]-=1;gradient/=temperature
    return loss,p,gradient

def run():
    data=json.loads((ROOT/'data/ch08_vectors.json').read_text());docs=data['documents']
    ids=[d['id'] for d in docs];vectors=np.array([d['vector'] for d in docs],dtype=float)
    q=np.array(data['query_vector'],dtype=float)
    exact=exact_search(q,vectors,ids,len(ids));dense=[d for d,_ in exact[:3]]
    lexical_index=LexicalIndex(docs);lexical=lexical_index.rank(lexical_index.bm25(data['query']))[:3]
    fused,scores=rrf([lexical,dense],c=10)
    points={'A':[5.],'B':[6.],'C':[1.],'D':[.2]}
    edges={'A':['B'],'B':['A','C'],'C':['B','D'],'D':['C']}
    one=graph_search(np.array([0.]),points,edges,'A',1)
    three=graph_search(np.array([0.]),points,edges,'A',3)
    exact_graph=sorted(points,key=lambda node:(abs(points[node][0]),node))
    loss,p,gradient=contrastive_loss([2,1,0])
    norms=unit_rows(vectors);qu=unit_rows(q[None,:])[0]
    identity_error=float(np.max(np.abs(((norms-qu)**2).sum(axis=1)-(2-2*norms@qu))))
    assert identity_error<1e-12 and dense==['V1','V2','V6']
    assert one['ranked'][0]=='A' and three['ranked'][0]==exact_graph[0]=='D'
    example_order,example_scores=rrf([['A','C','B'],['B','A','D']],c=10)
    report={'setting':data['description'],'exact_cosine_ranking':exact,'lexical_top3':lexical,
            'dense_top3':dense,'hybrid_order_c10':fused,'hybrid_scores':scores,
            'rank_fusion_example':{'order':example_order,'scores':example_scores},
            'normalized_distance_identity_max_error':identity_error,
            'contrastive_loss':loss,'contrastive_probabilities':p.tolist(),'score_gradients':gradient.tolist(),
            'graph_note':'A hand-authored connected graph; bounded traversal, not HNSW',
            'graph_exact_order':exact_graph,'graph_budget1':one,'graph_budget3':three,
            'graph_ann_recall_at_1_budget1':int(one['ranked'][0]==exact_graph[0]),
            'graph_ann_recall_at_1_budget3':int(three['ranked'][0]==exact_graph[0]),
            'raw_vector_bytes_one_million_768_float32':10**6*768*4}
    (ROOT/'audit/ch08-dense.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
