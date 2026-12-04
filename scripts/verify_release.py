"""Check the current local first-draft release after builds, tests, and labs."""
from pathlib import Path
import json,re,hashlib
import pymupdf
ROOT=Path(__file__).resolve().parents[1]
checks={}
def check(name,ok):checks[name]=bool(ok)
student=pymupdf.open(ROOT/'output/pdf/llm-rag-agentic-ai.pdf')
solutions=pymupdf.open(ROOT/'output/pdf/companion-solutions.pdf')
check('student_pages_400_to_600',400<=len(student)<=600)
check('solution_supplement_present',len(solutions)>0)
order=(ROOT/'book/chapter-list.tex').read_text()
items=re.findall(r'book/(parts/part\d+|chapters/ch\d+/chapter)',order)
expected=['parts/part01']+[f'chapters/ch{c:02}/chapter' for c in range(1,7)]+['parts/part02']+[f'chapters/ch{c:02}/chapter' for c in range(7,12)]+['parts/part03']+[f'chapters/ch{c:02}/chapter' for c in range(12,16)]
check('three_parts_in_required_order',items==expected)
chapter_rows=[]
for c in range(1,16):
    body='\n'.join(p.read_text() for p in (ROOT/f'book/chapters/ch{c:02}').glob('*.tex'))
    answer=(ROOT/f'book/solutions/ch{c:02}.tex').read_text()
    ids=re.findall(r'\\label\{ex:ch\d+:e(\d+)\}',body)
    aid=re.findall(r'\\answer\{(\d+\.\d+)\}',answer)
    row={'chapter':c,'exercises':len(ids),'solutions':len(aid),'learning_goals':'\\begin{learning}' in body,
         'examples':'\\begin{example}' in body,'lab':bool(re.search(r'code/ch'+f'{c:02}'+r'_[a-z_]+\.py',body)) and bool(list((ROOT/'code').glob(f'ch{c:02}_*.py'))),
         'summary':'\\section{Summary}' in body,'reading_notes':'\\section{Reading notes}' in body}
    chapter_rows.append(row)
    check(f'chapter_{c}_complete',sorted(map(int,ids))==list(range(1,21)) and aid==[f'{c}.{i}' for i in range(1,21)] and all(row[k] for k in ['learning_goals','examples','lab','summary','reading_notes']))
selected=(ROOT/'book/appendices/selected-answers.tex').read_text()
sids=re.findall(r'\\answer\{\\ref\{([^}]+)\}',selected)
check('45_selected_answers',set(sids)=={f'ex:ch{c:02}:e{n:02}' for c in range(1,16) for n in [2,8,15]} and len(sids)==45)
refs=json.loads((ROOT/'references/manifest.json').read_text());valid=[]
for d in refs:
    p=ROOT/d['file'];ok=p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256']
    if ok and p.suffix=='.pdf':
        doc=pymupdf.open(p);ok=len(doc)>0
    ok=ok and (ROOT/f"references/notes/{d['id']}.md").is_file()
    valid.append(ok)
check('20_to_30_actual_verified_downloads',20<=len(refs)<=30 and all(valid))
struct=json.loads((ROOT/'audit/structural-check.json').read_text())
check('structural_and_citation_check',not struct['issues'] and struct['drafted_main_chapters']==15 and struct['appendices']==3)
for name,doc in [('student',student),('solutions',solutions)]:
    issues=[]
    for i,page in enumerate(doc):
        for x0,y0,x1,y1,*_ in page.get_text('blocks'):
            if x0< -1 or y0< -1 or x1>page.rect.width+1 or y1>page.rect.height+1:issues.append(i+1)
    check(name+'_physical_bounds',not issues)
for name in ['llm-rag-agentic-ai','solutions']:
    text=(ROOT/f'build/{name}.log').read_text()
    check(name+'_clean_latex_log',not re.search(r'Overfull|Warning|^!',text,re.M))
check('bibliography_log',(ROOT/'build/llm-rag-agentic-ai.blg').exists() and 'Warning' not in (ROOT/'build/llm-rag-agentic-ai.blg').read_text())
labs=json.loads((ROOT/'audit/lab-runs.json').read_text())
check('15_labs_pass',len(labs)==15 and all(x['returncode']==0 for x in labs))
project=json.loads((ROOT/'audit/ch15-project.json').read_text())
check('18_development_contracts',project['runs']['integrated']['passed']==project['runs']['integrated']['total']==18)
check('4_authored_model_replays',len(project['model_adapter_fixtures'])==4 and all(r['pass'] for r in project['model_adapter_fixtures']))
evaldata=json.loads((ROOT/'audit/release-regression.json').read_text())
check('8_reused_regression_contracts',evaldata['regression_manifest_verified'] and not evaldata['application_freeze_verified'] and evaldata['results']['passed']==evaldata['results']['total']==8)
protocol_path=ROOT/'data/evaluation/release/audit-regression.json'
protocol=json.loads(protocol_path.read_text())
check('regression_inputs_match',all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in protocol['files'].items())
      and hashlib.sha256((ROOT/'data/evaluation/release/cases.json').read_bytes()).hexdigest()==protocol['case_sha256']
      and evaldata['protocol_sha256']==hashlib.sha256(protocol_path.read_bytes()).hexdigest()
      and evaldata['case_sha256']==protocol['case_sha256'])
check('original_freeze_preserved',hashlib.sha256((ROOT/'data/evaluation/release/freeze.json').read_bytes()).hexdigest()==protocol['original_freeze_sha256'])
pytest=(ROOT/'tmp/final-check.log').read_text()
check('72_regression_tests',bool(re.search(r'72 passed in',pytest)) and 'ERROR' not in pytest)
report={'scope':'Local mechanical release gate; interpret with FINAL_REVIEW.md and clean archive verification. Not independent review.',
        'student_pages':len(student),'solution_pages':len(solutions),'reference_documents':len(refs),'chapters':chapter_rows,
        'checks':checks,'all_passed':all(checks.values()),'pdf_sha256':{n:hashlib.sha256((ROOT/'output/pdf'/n).read_bytes()).hexdigest() for n in ['llm-rag-agentic-ai.pdf','companion-solutions.pdf']}}
(ROOT/'audit/release-gate.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'student_pages':len(student),'solution_pages':len(solutions),'checks':len(checks),'failed':[k for k,v in checks.items() if not v]},indent=2))
if not all(checks.values()):raise SystemExit(1)
