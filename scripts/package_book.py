"""Create an allowlisted editable book archive; never include research originals."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
TOP='LLM-RAG-Book'

def included():
    files=[]
    for name in ['README.md','LICENSE','LICENSE-TEXT','RELEASE.md','PLAN.md','PROGRESS.md','Makefile','requirements.txt','requirements-lock.txt','pytest.ini','.gitignore']:
        p=ROOT/name
        if p.exists():files.append(p)
    rules={'book':{'.tex','.bib','.pdf'},'code':{'.py','.md'},'data':{'.json','.md'},
           'tests':{'.py'},'scripts':{'.py'},'audit':{'.json','.md'}}
    for folder,suffixes in rules.items():
        files.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix in suffixes and '__pycache__' not in p.parts)
    files.extend(p for p in (ROOT/'references').glob('*') if p.is_file() and p.suffix in {'.json','.md'})
    files.extend((ROOT/'references/notes').glob('*.md'))
    files.extend((ROOT/'output/pdf').glob('*.pdf'))
    files.extend(p for p in (ROOT/'output/project').glob('*') if p.suffix in {'.json','.md'})
    return sorted(set(files))

def run():
    paths=included();entries={str(p.relative_to(ROOT)):p.read_bytes() for p in paths}
    forbidden={'.venv','__pycache__','build','tmp','originals','text','.git'}
    assert all(not (set(Path(n).parts)&forbidden) for n in entries)
    manifest={'format_version':1,'third_party_downloads':'intentionally excluded',
              'scope':'Editable first-draft textbook, original synthetic data/code, PDFs, source metadata, and validation records.',
              'files':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)} for n,b in entries.items()}}
    entries['package-manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    out=ROOT/'output/release';out.mkdir(parents=True,exist_ok=True)
    dest=out/'llm-rag-agentic-ai-source.zip'
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,blob in sorted(entries.items()):
            info=zipfile.ZipInfo(TOP+'/'+name,date_time=(2026,12,3,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16;z.writestr(info,blob)
    digest=hashlib.sha256(dest.read_bytes()).hexdigest()
    (out/'SHA256SUMS').write_text(digest+'  '+dest.name+'\n')
    print(json.dumps({'archive':str(dest.relative_to(ROOT)),'files':len(entries),'bytes':dest.stat().st_size,'sha256':digest},indent=2))
if __name__=='__main__':run()
