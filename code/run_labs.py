"""Run every currently implemented offline chapter lab."""
from pathlib import Path
import json, subprocess, sys
ROOT = Path(__file__).resolve().parents[1]
reports = []
for path in sorted((ROOT / 'code').glob('ch[0-9][0-9]_*.py')):
    result = subprocess.run([sys.executable, str(path)], cwd=ROOT,
                            capture_output=True, text=True)
    reports.append({'lab': str(path.relative_to(ROOT)),
                    'returncode': result.returncode,
                    'stdout': result.stdout, 'stderr': result.stderr})
    print(path.name, 'PASS' if result.returncode == 0 else 'FAIL')
(ROOT / 'audit/lab-runs.json').write_text(json.dumps(reports, indent=2) + '\n')
if any(r['returncode'] for r in reports):
    raise SystemExit(1)
