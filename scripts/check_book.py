"""Structural and provenance checks; these do not replace technical review."""
from pathlib import Path
import hashlib, json, re, sys
ROOT = Path(__file__).resolve().parents[1]
issues=[]
local_verified=0
omitted=[]
package_file=ROOT/'package-manifest.json'
packaged=package_file.exists() and json.loads(package_file.read_text()).get('third_party_downloads')=='intentionally excluded'
# A public clone has no references/originals/ (gitignored); treat those downloads as excluded.
excluded=packaged or not (ROOT/'references/originals').is_dir()
manifest=json.loads((ROOT/'references/manifest.json').read_text())
for d in manifest:
    if d['status']!='verified_download':issues.append('Unverified source '+d['id']);continue
    p=ROOT/d['file']
    if not p.exists() and excluded:
        omitted.append(d['id'])
    elif not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=d['sha256']:
        issues.append('Source integrity '+d['id'])
    else:local_verified+=1
active=[]
def visit(path):
    if path in active:return
    if not path.exists():issues.append('Missing input '+str(path));return
    active.append(path)
    s=path.read_text()
    for name in re.findall(r'\\(?:input|include)\{([^}]+)\}',s):
        visit(ROOT/(name if name.endswith('.tex') else name+'.tex'))
visit(ROOT/'book/main.tex')
text='\n'.join(p.read_text() for p in active)
labels=re.findall(r'\\label\{([^}]+)\}',text)
for x in set(labels):
    if labels.count(x)>1:issues.append('Duplicate label '+x)
for x in re.findall(r'\\(?:ref|eqref|pageref)\{([^}]+)\}',text):
    if x not in labels:issues.append('Missing reference '+x)
bib='\n'.join(p.read_text() for p in sorted((ROOT/'book/bibliography').glob('*.bib')))
keys=set(re.findall(r'@\w+\{([^,]+),',bib))
for group in re.findall(r'\\cite\w*\{([^}]+)\}',text):
    for key in group.split(','):
        if key.strip() not in keys:issues.append('Missing citation '+key)
markers=re.findall(r'\b(?:TODO|TBD|FIXME|PLACEHOLDER)\b',text)
if markers:issues.append('Unfinished markers '+str(markers))
main_text='\n'.join(p.read_text() for p in active if ROOT/'book/chapters' in p.parents)
chapters=len(re.findall(r'\\chapter\{',main_text))
appendices=sum(len(re.findall(r'\\chapter\{',p.read_text())) for p in active if ROOT/'book/appendices' in p.parents)
exercises=len(re.findall(r'\\begin\{exercise\}',text))
report={'verified_documents':local_verified,'recorded_research_documents':len(manifest),
        'intentionally_omitted_downloads':omitted,
        'active_tex_files':len(active),'drafted_main_chapters':chapters,
        'appendices':appendices,'exercises':exercises,'issues':issues,'scope':'structural/provenance only; partial manuscript allowed'}
(ROOT/'audit/structural-check.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if issues:sys.exit(1)
