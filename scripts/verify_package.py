"""Verify packaged bytes before rebuilding (generated outputs may change later)."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'package-manifest.json').read_text())
issues=[]
for name,entry in manifest['files'].items():
    p=(ROOT/name).resolve()
    if p.is_absolute() and not p.is_relative_to(ROOT):issues.append('Outside root: '+name);continue
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=entry['sha256']:issues.append('Hash mismatch: '+name)
for folder in ['references/originals','references/text','.venv','build']:
    if (ROOT/folder).exists():issues.append('Expected pristine package; found '+folder)
print(json.dumps({'listed_files':len(manifest['files']),'issues':issues,'scope':'Packaged bytes; run before building or installing an environment'},indent=2))
if issues:raise SystemExit(1)
