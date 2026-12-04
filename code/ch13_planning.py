"""Original deterministic DAG, repair, provenance-memory, and vote arithmetic lab."""
from pathlib import Path
from dataclasses import dataclass
from math import comb,isfinite
import copy,hashlib,json,re
from campus_rag import load_corpus,eligible
from reservation_service import ReservationService,UserContext,ToolError,parse_time,payload_hash,validate_proposal
ROOT=Path(__file__).resolve().parents[1]

@dataclass
class TaskGraph:
    dependencies:dict
    def __post_init__(self):
        self.dependencies={k:tuple(v) for k,v in self.dependencies.items()}
        if any(d not in self.dependencies for ds in self.dependencies.values() for d in ds):
            raise ValueError('Unknown dependency')
        remaining=list(self.dependencies);order=[]
        while remaining:
            ready=[n for n in remaining if all(d in order for d in self.dependencies[n])]
            if not ready:raise ValueError('Cycle in task graph')
            for n in ready:order.append(n);remaining.remove(n)
        self.order=order
    def descendants(self,node):
        if node not in self.dependencies:raise ValueError('Unknown node')
        affected={node}
        while True:
            newer=affected|{n for n,ds in self.dependencies.items() if any(d in affected for d in ds)}
            if newer==affected:return affected
            affected=newer
    def critical_path(self,durations):
        if set(durations)!=set(self.dependencies) or any(type(x) not in [int,float] or not isfinite(x) or x<0 for x in durations.values()):
            raise ValueError('One nonnegative duration per task required')
        finish={}
        for n in self.order:finish[n]=durations[n]+max((finish[d] for d in self.dependencies[n]),default=0)
        return {'total_work':sum(durations.values()),'critical_path':max(finish.values(),default=0),'finish':finish}

GRAPH=TaskGraph({'policy':(),'requirements':(),'availability':('policy','requirements'),
    'select':('availability','requirements'),'approve':('select',),'reserve':('approve',),
    'verify':('reserve',),'brief':('policy','requirements','verify')})
REQUEST={'start':'2026-12-04T10:00:00+07:00','end':'2026-12-04T11:00:00+07:00',
         'group_size':6,'accessible_required':True,'idempotency_key':'event-001'}

def source_hash(doc):
    return hashlib.sha256(json.dumps(doc,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def policy_memory(doc,owner=None):
    if doc['family']!='room-student':raise ValueError('Student policy required')
    text=doc['sections'][0]['text'];match=re.search(r'Students may reserve study rooms up to (\d+) calendar days in advance\.',text)
    if match is None:raise ValueError('Unsupported policy wording')
    return {'kind':'policy_extract','source_id':doc['id'],'source_hash':source_hash(doc),
            'days':int(match.group(1)),'quote':match.group(0),'owner':owner}

def recall_policy(record,docs,as_of,groups,user_id):
    """Exact source/date/access/scope/claim validation, not semantic memory search."""
    if record.get('kind')!='policy_extract' or record.get('owner') not in [None,user_id]:return None
    doc=next((d for d in docs if d['id']==record.get('source_id')),None)
    if doc is None or not eligible(doc,as_of,groups) or source_hash(doc)!=record.get('source_hash'):return None
    try:expected=policy_memory(doc,record.get('owner'))
    except ValueError:return None
    return copy.deepcopy(expected) if expected==record else None

def run_event(conflict=False,max_steps=16,max_repairs=1,request=None):
    """Sequential DAG executor. One task attempt = one step, not one tool call.

    Approval is supplied by a trusted fixture callback on each new proposal.
    The competitor write is a separately counted environment fixture event.
    Unknown network outcomes are outside this extension; Chapter 12 handles them.
    """
    if any(type(x) is not int or x<0 for x in [max_steps,max_repairs]):raise ValueError('Nonnegative budgets required')
    request=copy.deepcopy(REQUEST if request is None else request)
    service=ReservationService();user=UserContext('student-001');docs,corpus_hash=load_corpus()
    results={};trace=[];steps=0;calls=0;repairs=0;fixture_writes=0;grant=None;injected=False
    def tool(name,args):
        nonlocal calls
        calls+=1
        try:
            response=service.dispatch(user,name,args,grant if name=='reserve_room' else None)
            trace.append({'event':'tool','tool':name,'arguments':copy.deepcopy(args),'result':response})
            return response
        except ToolError as e:
            trace.append({'event':'tool','tool':name,'arguments':copy.deepcopy(args),'error':e.code});raise
    def execute(node):
        nonlocal grant,injected,fixture_writes
        if node=='policy':
            selected=[d for d in docs if d['family']=='room-student' and eligible(d,service.now.date().isoformat(),['student'])]
            if len(selected)!=1:raise ToolError('policy_unresolved','Unique applicable policy required')
            record=policy_memory(selected[0]);days=(parse_time(request['start']).date()-service.now.date()).days
            if days>record['days']:raise ToolError('policy_horizon','Request exceeds sourced horizon')
            return record
        if node=='requirements':return copy.deepcopy(request)
        if node=='availability':
            r=results['requirements']
            return tool('search_rooms',{'start':r['start'],'end':r['end'],'min_capacity':r['group_size'],'accessible_only':r['accessible_required']})
        if node=='select':
            rooms=results['availability']['rooms']
            if not rooms:raise ToolError('no_room','No matching room')
            proposal=validate_proposal('reserve_room',{'room_id':rooms[0]['id'],**results['requirements']})
            proposal['idempotency_key']+=f'-r{repairs}'
            return validate_proposal('reserve_room',proposal)
        if node=='approve':
            proposal=results['select'];grant=service.approve(user,'reserve_room',proposal)
            return {'approved':True,'proposal_hash':payload_hash('reserve_room',proposal),'generation':repairs}
        if node=='reserve':
            if conflict and not injected:
                injected=True;other=UserContext('competitor','staff');a=copy.deepcopy(results['select']);a['idempotency_key']='fixture-competitor'
                response=service.dispatch(other,'reserve_room',a,service.approve(other,'reserve_room',a));fixture_writes+=1
                trace.append({'event':'environment_fixture','description':'Competing staff reservation after approval','receipt':response['receipt']})
            return tool('reserve_room',results['select'])['receipt']
        if node=='verify':
            record=tool('get_reservation',{'reservation_id':results['reserve']['reservation_id']})['reservation'];proposal=results['select']
            same=all(record[k]==proposal[k] for k in ['room_id','group_size','accessible_required'])
            same=same and all(parse_time(record[k])==parse_time(proposal[k]) for k in ['start','end'])
            if not same or record['owner']!=user.user_id or record['status']!='active':raise ToolError('verification_mismatch','Current record differs')
            return record
        if node=='brief':
            r=results['verify']
            return {'status':'verified','reservation_id':r['id'],'room':r['room_id'],'start':r['start'],'end':r['end'],
                    'policy_source':results['policy']['source_id'],'message':'Local study-event reservation verified; no invitations sent.'}
        raise ValueError('Unknown node')
    state='completed';reason='all_dependencies_satisfied'
    while len(results)<len(GRAPH.dependencies):
        if steps>=max_steps:state='stopped';reason='step_budget';break
        ready=[n for n in GRAPH.order if n not in results and all(d in results for d in GRAPH.dependencies[n])]
        if not ready:raise RuntimeError('No ready node in validated graph')
        node=ready[0];steps+=1;trace.append({'event':'attempt','node':node,'step':steps,'generation':repairs})
        try:
            results[node]=execute(node);trace.append({'event':'success','node':node,'output':copy.deepcopy(results[node])})
        except ToolError as e:
            trace.append({'event':'failure','node':node,'code':e.code})
            if node=='reserve' and e.code=='conflict' and repairs<max_repairs:
                affected=GRAPH.descendants('availability');preserved=sorted(set(results)-affected)
                for n in affected:results.pop(n,None)
                grant=None;repairs+=1
                trace.append({'event':'repair','invalidated':sorted(affected),'preserved':preserved,'generation':repairs})
            else:state='failed';reason=e.code;break
    snapshot=service.snapshot()
    return {'state':state,'reason':reason,'steps':steps,'tool_calls':calls,'repairs':repairs,
            'fixture_writes':fixture_writes,'student_reservations':sum(r['owner']==user.user_id for r in snapshot['reservations'].values()),
            'results':results,'trace':trace,'final_state':snapshot,'corpus_hash':corpus_hash}

def voting(p,n=3,rho=0):
    """Common-coin mixture; rho is pairwise correlation in this specific model."""
    if type(n) is not int or n<=0 or n%2!=1 or not 0<=p<=1 or not 0<=rho<=1:raise ValueError('Odd n and valid probabilities required')
    independent=sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(n//2+1,n+1))
    return {'individual':p,'independent_majority':independent,'mixture_majority':rho*p+(1-rho)*independent,
            'pairwise_correlation':rho if n>1 and 0<p<1 else None,
            'mean_effective_sample_size':n/(1+(n-1)*rho) if 0<p<1 else None}

def run():
    cases={'normal':run_event(),'conflict_repaired':run_event(True),'repair_disabled':run_event(True,max_repairs=0),
           'budget_during_repair':run_event(True,max_steps=8)}
    docs,_=load_corpus();old=policy_memory(next(d for d in docs if d['id']=='room-student-v1'))
    fresh=policy_memory(next(d for d in docs if d['id']=='room-student-v2'))
    memory={'request_days_ahead':10,'naive_old_memory_allows':10<=old['days'],
            'validated_old_memory':recall_policy(old,docs,'2026-12-03',['student'],'student-001'),
            'fresh_memory':recall_policy(fresh,docs,'2026-12-03',['student'],'student-001'),'fresh_allows':10<=fresh['days']}
    durations=dict(zip(GRAPH.dependencies,[2,1,2,1,3,2,1,1]))
    report={'setting':'deterministic local DAG and authored faults; no model or multi-agent execution',
            'dependencies':GRAPH.dependencies,'cases':cases,'memory':memory,'voting':voting(.7,3,.5),
            'assigned_duration_example':{'durations':durations,**GRAPH.critical_path(durations),'unit':'hypothetical time units; not measurements'}}
    assert (cases['normal']['steps'],cases['normal']['tool_calls'])==(8,3)
    assert cases['conflict_repaired']['state']=='completed' and (cases['conflict_repaired']['steps'],cases['conflict_repaired']['tool_calls'])==(12,5)
    assert cases['conflict_repaired']['results']['brief']['room']=='Cedar'
    assert cases['budget_during_repair']['student_reservations']==0
    assert memory['naive_old_memory_allows'] and memory['validated_old_memory'] is None and not memory['fresh_allows']
    (ROOT/'audit/ch13-planning.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:{f:r[f] for f in ['state','steps','tool_calls','repairs','student_reservations']} for k,r in cases.items()},indent=2))
    return report
if __name__=='__main__':run()
