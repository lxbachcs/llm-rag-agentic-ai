"""Preserve the original freeze; explicitly separate later regression reuse."""
from pathlib import Path
import sys,json,hashlib,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
from ch15_project import evaluate
from northbridge_app import AppConfig

def run(regression=False):
    protocol_path=ROOT/('data/evaluation/release/audit-regression.json' if regression else 'data/evaluation/release/freeze.json')
    protocol=json.loads(protocol_path.read_text())
    changed=[p for p,h in protocol['files'].items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
    if changed:raise ValueError('Recorded application changed; this protocol no longer applies: '+str(changed))
    source=ROOT/'data/evaluation/release/cases.json';data=json.loads(source.read_text())
    case_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    if regression and case_hash!=protocol['case_sha256']:raise ValueError('Regression cases changed')
    result=evaluate(AppConfig(),data['cases'])
    report={'scope':protocol['scope'],'partition':'reused_post_audit_regression' if regression else data['partition'],
            'application_freeze_verified':not regression,'regression_manifest_verified':regression,
            'protocol_sha256':hashlib.sha256(protocol_path.read_bytes()).hexdigest(),
            'case_sha256':case_hash,'results':result}
    (ROOT/'audit').mkdir(exist_ok=True)
    output='audit/release-regression.json' if regression else 'audit/release-evaluation.json'
    (ROOT/output).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['passed','total','bookings_verified','reservation_records']},indent=2))
    for row in result['cases']:
        if not row['score']['pass']:print(row['id'],row['result']['status'],row['result'].get('reason'),row['score'])
    if result['passed']!=result['total']:raise SystemExit('Contract regression failed')
    return report
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--regression',action='store_true',help='Use explicit post-audit regression protocol, not original freeze')
    run(parser.parse_args().regression)
