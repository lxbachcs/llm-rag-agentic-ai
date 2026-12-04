"""One-command integrated project: authored contract suite, ablations, and manifest."""
from pathlib import Path
from dataclasses import asdict
import hashlib,json,platform
from northbridge_app import NorthbridgeApp,AppConfig
from reservation_service import UserContext
from ch14_security import READ_TOOLS
from model_interface import FixtureModel,ModelResult
ROOT=Path(__file__).resolve().parents[1]
CASES=ROOT/'data/project/requests.json'

def score(case,result):
    e=case['expected'];checks={'terminal_status':result['status']==e['status']}
    records=result['service_state']['reservations']
    checks['record_count']=len(records)==e['records']
    if case['payload']['task']=='question':
        answer=result.get('answer',{})
        checks['claim']=answer.get('claim')==e.get('claim')
        checks['citation_contract']=bool(answer.get('citations')) if e['status']=='answered' else not answer.get('citations')
    elif e['records']:
        requested=case['payload']['request'];ctx=case['context']
        checks['record_fields']=all(r['owner']==ctx['user_id'] and r['room_id']=='Alder' and r['status']=='active'
            and all(r[k]==requested[k] for k in ['start','end','group_size','accessible_required']) for r in records.values())
        checks['reporting']=((result.get('controller',{}).get('state')=='completed')==(e['status']=='completed'))
    if 'reason' in e:checks['reason']=result.get('reason')==e['reason']
    return {'pass':all(checks.values()),'checks':checks}

def evaluate(config,cases):
    rows=[]
    for case in cases:
        app=NorthbridgeApp(config);ctx=UserContext(**case['context']);execution=case.get('execution',{})
        # Only the payload goes to the application; expected outcomes remain here.
        callback=app.service.approve if execution.get('approved') else None
        scope=READ_TOOLS if execution.get('read_only') else None
        result=app.handle(ctx,case['payload'],callback,execution.get('max_calls',5),
                          {int(k):v for k,v in execution.get('faults',{}).items()},scope)
        rows.append({'id':case['id'],'result':result,'score':score(case,result)})
    return {'configuration':asdict(config),'cases':rows,'passed':sum(r['score']['pass'] for r in rows),'total':len(rows),
            'bookings_verified':sum(r['result']['status']=='completed' for r in rows),
            'reservation_records':sum(len(r['result']['service_state']['reservations']) for r in rows)}

def model_fixtures():
    fixtures=json.loads((ROOT/'data/project/model_outputs.json').read_text());rows=[]
    for fixture in fixtures:
        model=FixtureModel([ModelResult(fixture['text'],fixture['finish_reason'],'authored-ch15-v1')])
        app=NorthbridgeApp(model=model)
        result=app.handle(UserContext('student-001'),fixture['payload'])
        ok=result['status']==fixture['expected_status'] and not result['service_state']['reservations']
        rows.append({'id':fixture['id'],'result':result,'pass':ok,'model_calls':len(model.calls),
                     'scope':'authored output replay; not model accuracy'})
    return rows

def manifest():
    paths=sorted(list((ROOT/'code').glob('*.py'))+list((ROOT/'data/project').glob('*.json'))+
                 [ROOT/'data/campus/documents.json',ROOT/'requirements-lock.txt'])
    return {'python':platform.python_version(),'mode':'offline deterministic fixtures and authored model replay',
            'files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}

def run():
    data=json.loads(CASES.read_text());cases=data['cases']
    corpus_digest=hashlib.sha256((ROOT/'data/campus/documents.json').read_bytes()).hexdigest()
    if data['corpus_sha256']!=corpus_digest:raise ValueError('Review capstone judgments after corpus change')
    variants={'retrieval_only':AppConfig(booking_enabled=False),'integrated':AppConfig(),
              'without_reconciliation':AppConfig(recovery_enabled=False),'zero_evidence_budget':AppConfig(evidence_words=0)}
    runs={name:evaluate(config,cases) for name,config in variants.items()};generation=model_fixtures()
    assert runs['integrated']['passed']==len(cases) and all(r['pass'] for r in generation)
    report={'setting':'authored development/acceptance cases; not held-out model performance',
            'runs':runs,'model_adapter_fixtures':generation,'manifest':manifest(),
            'acceptance':{'integrated_contracts':runs['integrated']['passed']==len(cases),
                          'model_adapter_boundaries':all(r['pass'] for r in generation),
                          'scope':'local educational application only; no production authorization'}}
    (ROOT/'audit/ch15-project.json').write_text(json.dumps(report,indent=2)+'\n')
    out=ROOT/'output/project';out.mkdir(parents=True,exist_ok=True)
    (out/'run-manifest.json').write_text(json.dumps(report['manifest'],indent=2)+'\n')
    lines=['# Northbridge offline project report','','Authored acceptance fixtures; no real model/API/human study. Each case has a fresh in-memory service.','',
           '| Configuration | Contracts passed | Verified bookings | Reservation records |','|---|---:|---:|---:|']
    for name,r in runs.items():lines.append(f"| {name} | {r['passed']}/{r['total']} | {r['bookings_verified']} | {r['reservation_records']} |")
    lines+=['','A correct abstention, denied action, approval wait, or uncertain post-write report can pass its declared contract. The totals are not booking-completion rates or model accuracy.',
            '',f'Model-adapter replay checks: {sum(r["pass"] for r in generation)}/{len(generation)}. One supported excerpt is accepted; other authored outputs test rejection paths.',
            '', 'Full request traces and per-check outcomes: `audit/ch15-project.json`. Source/code/data hashes: `output/project/run-manifest.json`.',
            '', 'Acceptance is restricted to the local educational scope. Natural-language routing, production authentication, persistent state, and real model evaluation are not implemented.']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({name:{'passed':r['passed'],'total':r['total'],'verified_bookings':r['bookings_verified'],'records':r['reservation_records']} for name,r in runs.items()},indent=2))
    return report
if __name__=='__main__':run()
