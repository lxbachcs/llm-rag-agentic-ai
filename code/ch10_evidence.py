"""Controlled evidence-selection examples; no learned rewriting or LLM answering."""
import json,math
from campus_rag import ROOT,load_corpus,eligible,chunk_document,evidence_block
from ch07_lexical import LexicalIndex,tokenize

# Authored development vocabulary, deliberately limited and visible.
EXPANSIONS={'postpone':['renewal','renewals','extends'],
            'borrowing':['library','loan','loans'],
            'step-free':['accessible','accessibility']}

def expand_query(query):
    additions=[]
    for term in tokenize(query):
        for extra in EXPANSIONS.get(term,[]):
            if extra not in additions:additions.append(extra)
    return query+(' '+' '.join(additions) if additions else '')

def jaccard(a,b):
    a=set(tokenize(a));b=set(tokenize(b));union=a|b
    return len(a&b)/len(union) if union else 0.

def choose_evidence(candidates,scores,budget=150,max_blocks=2,mode='rank',weight=.5):
    """Rank, parent cap, or MMR; same whole-block word budget in all modes."""
    if mode not in ['rank','parent_cap','mmr']:raise ValueError('Unknown selector')
    if type(budget) is not int or budget<0 or type(max_blocks) is not int or max_blocks<0:
        raise ValueError('Nonnegative integer budgets required')
    if not math.isfinite(weight) or not 0<=weight<=1:raise ValueError('Weight must be in [0,1]')
    if len({c['id'] for c in candidates})!=len(candidates):raise ValueError('Duplicate candidates')
    if any(c['id'] not in scores or not math.isfinite(scores[c['id']]) or scores[c['id']]<0 for c in candidates):
        raise ValueError('Nonnegative finite candidate scores required')
    remaining=list(candidates);selected=[];used=0;trace=[]
    scale=max([scores[c['id']] for c in candidates]+[0.]) or 1.
    while remaining and len(selected)<max_blocks:
        feasible=[c for c in remaining if used+len(evidence_block(c).split())<=budget
                  and (mode!='parent_cap' or all(c['document_id']!=s['document_id'] for s in selected))]
        if not feasible:break
        values={}
        for c in feasible:
            relevance=scores[c['id']]/scale
            redundancy=max([jaccard(c['text'],s['text']) for s in selected]+[0.])
            values[c['id']]=weight*relevance-(1-weight)*redundancy if mode=='mmr' else relevance
        winner=min(feasible,key=lambda c:(-values[c['id']],c['id']))
        trace.append({'selected_id':winner['id'],'selection_score':values[winner['id']],
                      'feasible_scores':values})
        selected.append(winner);used+=len(evidence_block(winner).split());remaining.remove(winner)
    return selected,used,trace

def retrieve_case(request,variant='baseline',k=8,budget=150,max_blocks=2):
    if variant not in ['baseline','expansion','expansion_mmr','expansion_parent_cap']:
        raise ValueError('Unknown variant')
    if type(k) is not int or k<1:raise ValueError('Positive candidate depth required')
    docs,digest=load_corpus()
    chunks=[c for d in docs if eligible(d,request['as_of'],request['groups']) for c in chunk_document(d)]
    by_id={c['id']:c for c in chunks}
    query=request['question'] if variant=='baseline' else expand_query(request['question'])
    if chunks:
        index=LexicalIndex([{'id':c['id'],'text':c['title']+' '+c['heading']+' '+c['text']} for c in chunks])
        scores=index.bm25(query);ranked=index.rank(scores)[:k]
    else:scores={};ranked=[]
    mode={'baseline':'rank','expansion':'rank','expansion_mmr':'mmr','expansion_parent_cap':'parent_cap'}[variant]
    selected,used,trace=choose_evidence([by_id[x] for x in ranked],scores,budget,max_blocks,mode)
    return {'request_id':request['id'],'variant':variant,'query':query,'corpus_hash':digest,
            'candidate_ids':ranked,'candidate_scores':{x:scores[x] for x in ranked},
            'selected':selected,'evidence_words':used,'selection_trace':trace,
            'configuration':{'candidate_depth':k,'budget_words':budget,'max_blocks':max_blocks,
                             'mmr_weight':.5,'redundancy':'body-token Jaccard'}}

def evidence_coverage(selected,required_sections):
    required={tuple(x) for x in required_sections}
    observed={(c['document_id'],c['section_index']) for c in selected}
    covered=required&observed
    return {'covered':len(covered),'required':len(required),
            'recall':len(covered)/len(required) if required else None,
            'complete':required<=observed if required else None}

def bounded_followups(queries,search,max_calls=3):
    """Execute an authored plan with strict call budget and duplicate-query suppression.

    No model decides these queries and no learned sufficiency score is used.
    """
    if type(max_calls) is not int or max_calls<0:raise ValueError('Nonnegative call budget required')
    seen=set();calls=[];union={};stop='plan_exhausted'
    for query in queries:
        key=' '.join(query.lower().split())
        if key in seen:continue
        if len(calls)==max_calls:stop='call_budget';break
        seen.add(key);hits=search(query)
        calls.append({'query':query,'hit_ids':[c['id'] for c in hits]})
        for chunk in hits:union.setdefault(chunk['id'],chunk)
    return {'calls':calls,'chunks':list(union.values()),'stop_reason':stop}

def run():
    cases=json.loads((ROOT/'data/campus/improvement_queries.json').read_text())
    variants=['baseline','expansion','expansion_mmr','expansion_parent_cap'];results=[]
    for case in cases:
        for variant in variants:
            # Gold sections enter only this evaluation step after retrieval.
            result=retrieve_case({k:v for k,v in case.items() if k!='required_sections'},variant)
            result['coverage']=evidence_coverage(result['selected'],case['required_sections'])
            results.append(result)
    summary={}
    for variant in variants:
        rows=[r for r in results if r['variant']==variant];scored=[r for r in rows if r['coverage']['required']]
        summary[variant]={'complete_evidence_cases':sum(r['coverage']['complete'] for r in scored),
                          'scored_cases':len(scored),'macro_required_section_recall':sum(r['coverage']['recall'] for r in scored)/len(scored),
                          'mean_evidence_words':sum(r['evidence_words'] for r in rows)/len(rows)}
    report={'setting':'eight authored development fixtures; evidence selection only, no model answering',
            'summary':summary,'results':results}
    plan=['Alder capacity step-free entrance',
          'Student study-room reservations duration active identity',
          '  ALDER capacity step-free entrance  ',
          'East Library 24 December 2026 closes',
          'personal printing balance']
    def search(query):
        return retrieve_case({'id':'followup-demo','question':query,'as_of':'2026-12-24',
                              'groups':['student']},max_blocks=1)['selected']
    report['bounded_plan']=bounded_followups(plan,search,max_calls=3)
    report['bounded_plan']['union_evidence_words']=sum(len(evidence_block(c).split()) for c in report['bounded_plan']['chunks'])
    (ROOT/'audit/ch10-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(summary,indent=2));return report
if __name__=='__main__':run()
