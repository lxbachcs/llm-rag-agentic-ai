#!/usr/bin/env python3
"""Collect an explicitly enumerated, public author/repository reference library."""
from pathlib import Path
import concurrent.futures, datetime, hashlib, json, re, subprocess, urllib.parse
import requests
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'references'
PAPERS=[
('attention','1706.03762','Attention Is All You Need',[4]),
('gpt3','2005.14165','Language Models are Few-Shot Learners',[1,5,6]),
('bert','1810.04805','BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',[3,4,5]),
('chinchilla','2203.15556','Training Compute-Optimal Large Language Models',[5]),
('instructgpt','2203.02155','Training language models to follow instructions with human feedback',[5,6,14]),
('lora','2106.09685','LoRA: Low-Rank Adaptation of Large Language Models',[5]),
('dpo','2305.18290','Direct Preference Optimization: Your Language Model is Secretly a Reward Model',[5]),
('dpr','2004.04906','Dense Passage Retrieval for Open-Domain Question Answering',[8]),
('sbert','1908.10084','Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks',[3,8]),
('rag','2005.11401','Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks',[1,9]),
('fid','2007.01282','Leveraging Passage Retrieval with Generative Models for Open Domain Question Answering',[9,10]),
('ragsurvey','2312.10997','Retrieval-Augmented Generation for Large Language Models: A Survey',[9,10]),
('lostmiddle','2307.03172','Lost in the Middle: How Language Models Use Long Contexts',[6,9,10]),
('ragas','2309.15217','RAGAS: Automated Evaluation of Retrieval Augmented Generation',[11]),
('beir','2104.08663','BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models',[7,8,11]),
('hnsw','1603.09320','Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs',[8]),
('react','2210.03629','ReAct: Synergizing Reasoning and Acting in Language Models',[12]),
('toolformer','2302.04761','Toolformer: Language Models Can Teach Themselves to Use Tools',[12]),
('reflexion','2303.11366','Reflexion: Language Agents with Verbal Reinforcement Learning',[13]),
('swebench','2310.06770','SWE-bench: Can Language Models Resolve Real-World GitHub Issues?',[13,15]),
('injection','2302.12173','Not what you have signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection',[14]),
('agentsurvey','2308.11432','A Survey on Large Language Model based Autonomous Agents',[12,13]),
('neuralir','1705.01509','An Introduction to Neural Information Retrieval',[7,8]),
('selfrag','2310.11511','Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection',[10,13]),
]
BOOKS=[
 dict(key='slp',title='Speech and Language Processing',authors=['Daniel Jurafsky','James H. Martin'],year=2026,kind='book',landing='https://web.stanford.edu/~jurafsky/slp3/',url='https://web.stanford.edu/~jurafsky/slp3/ed3book_aug26.pdf',chapters=list(range(1,12)),note='Third-edition draft, August 19, 2026; author-hosted public manuscript; all rights reserved.'),
 dict(key='mml',title='Mathematics for Machine Learning',authors=['Marc Peter Deisenroth','A. Aldo Faisal','Cheng Soon Ong'],year=2020,kind='book',landing='https://mml-book.github.io/',url='https://mml-book.github.io/book/mml-book.pdf',chapters=[2,3,4,5,11],note='Author-hosted public PDF; Cambridge University Press; preserve copyright notices.'),
 dict(key='udl',title='Understanding Deep Learning',authors=['Simon J. D. Prince'],year=2023,kind='book',landing='https://udlbook.github.io/udlbook/',url='https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf',chapters=[2,3,4,5],note='Author-hosted public manuscript; consult embedded copyright and license notices before reuse.'),
]
def meta(html,name):
 return re.findall(r'<meta\s+name=[\"\']'+re.escape(name)+r'[\"\']\s+content=[\"\'](.*?)[\"\']\s*/?>',html,re.I)
def get(url):
 r=requests.get(url,timeout=(15,90),headers={'User-Agent':'Academic textbook reference collector (local research)'})
 r.raise_for_status()
 return r

def collect(d):
 d=dict(d)
 try:
  if d['kind']=='paper':
   landing=get(d['landing'])
   (R/'originals'/f"{d['id']}-{d['key']}-metadata.html").write_text(landing.text)
   titles=meta(landing.text,'citation_title')
   if titles:d['title']=titles[0]
   d['authors']=meta(landing.text,'citation_author')
   dates=meta(landing.text,'citation_date')
   if dates:d['year']=int(dates[0][:4])
   pdfs=meta(landing.text,'citation_pdf_url')
   if pdfs:d['url']=pdfs[0]
   versions=re.findall(r'last revised.*?\(this version, (v\d+)\)',landing.text,re.S)
   d['version']=versions[0] if versions else 'See saved metadata and checksum'
  response=get(d['url'])
  suffix='html' if d['kind']=='documentation' else 'pdf'
  path=R/'originals'/f"{d['id']}-{d['key']}.{suffix}"
  if suffix=='pdf' and not response.content.startswith(b'%PDF'):raise ValueError('Response is not a PDF')
  path.write_bytes(response.content)
  d.update(file=str(path.relative_to(ROOT)),resolved_url=response.url,bytes=len(response.content),sha256=hashlib.sha256(response.content).hexdigest(),retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat())
  if suffix=='pdf':
   info=subprocess.check_output(['pdfinfo',str(path)],text=True)
   d['pages']=int(re.search(r'Pages:\s+(\d+)',info).group(1))
   subprocess.run(['pdftotext','-layout',str(path),str(R/'text'/f"{d['id']}-{d['key']}.txt")],check=True,capture_output=True)
   text=(R/'text'/f"{d['id']}-{d['key']}.txt").read_text(errors='replace')
   d['extracted_characters']=len(text)
  else:
   from bs4 import BeautifulSoup
   soup=BeautifulSoup(response.text,'html.parser')
   for tag in soup(['script','style','nav','footer','header']):tag.decompose()
   text=soup.get_text('\n',strip=True)
   (R/'text'/f"{d['id']}-{d['key']}.txt").write_text(text)
  d['status']='verified_download'
  print(d['id'],d['key'],d.get('pages','HTML'),d['bytes'],flush=True)
 except Exception as e:
  d['status']='failed';d['error']=str(e)
  print(d['id'],d['key'],'FAILED',str(e)[:160],flush=True)
 return d

def main():
 docs=list(BOOKS)
 for key,arxiv,title,chapters in PAPERS:
  docs.append(dict(key=key,arxiv=arxiv,title=title,kind='paper',landing=f'https://arxiv.org/abs/{arxiv}',url=f'https://arxiv.org/pdf/{arxiv}',chapters=chapters,note='Author-deposited arXiv manuscript; public reading access. Individual reuse license is recorded on the saved landing page. No redistribution permission assumed.'))
 docs.append(dict(key='effectiveagents',title='Building effective agents',authors=['Anthropic'],year=2024,kind='documentation',landing='https://www.anthropic.com/research/building-effective-agents',url='https://www.anthropic.com/research/building-effective-agents',chapters=[12,13,15],note='Official engineering article, December 19, 2024. Snapshot may include later navigation and update notices; patterns are historical advice, not a current SDK specification.'))
 for key,arxiv,title in [('rope','2104.09864','RoFormer: Enhanced Transformer with Rotary Position Embedding'),('flashattention','2205.14135','FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness')]:
  docs.append(dict(key=key,arxiv=arxiv,title=title,kind='paper',landing=f'https://arxiv.org/abs/{arxiv}',url=f'https://arxiv.org/pdf/{arxiv}',chapters=[4,6],note='Author-deposited arXiv manuscript; public reading access. Added for the positional-representation and attention-efficiency sections; no redistribution permission assumed.'))
 for i,d in enumerate(docs,1):d['id']=f'R{i:02}'
 existing=json.loads((R/'manifest.json').read_text()) if (R/'manifest.json').exists() else []
 cache={d['key']:d for d in existing if d['status']=='verified_download' and (ROOT/d['file']).exists()}
 pending=[d for d in docs if d['key'] not in cache]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for d in pool.map(collect,pending):cache[d['key']]=d
 results=[cache[d['key']] for d in docs]
 (R/'manifest.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
 print('VERIFIED',sum(d['status']=='verified_download' for d in results),'OF',len(results))
if __name__=='__main__':main()
