#!/usr/bin/env python3
"""Make research navigation and bibliography from the downloaded manifest."""
from pathlib import Path
import html,json,re,unicodedata
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'references'
docs=json.loads((R/'manifest.json').read_text())
NOTES={
'rope':('Primary rotary-position construction. Explain a two-dimensional rotation and its relative-position dot product, without claiming unlimited context extrapolation. The local toy calculation is independently specified.','Rotary Position|rotation|relative'),
'flashattention':('Primary IO-aware exact-attention algorithm. Distinguish avoiding the materialized quadratic attention matrix from changing the mathematical full-attention interaction pattern. Historical speedups are not claimed for the NumPy lab.','tiling|exact attention|IO complexity'),
'slp':('Textbook-level scaffolding for tokenization, language modeling, embeddings, training, and retrieval. The August 2026 contents explicitly identify incomplete areas; the agent chapter is a placeholder and must not be treated as a substantive agent reference.','Words and Tokens|Transformers and Pretraining|Retrieval-based Models'),
'mml':('Reference for linear algebra, vector calculus, probability, and optimization. Use to check assumptions and notation, while developing a shorter local mathematical bridge for the undergraduate reader. Do not import the book\'s entire prerequisite sequence.','Linear Algebra|Vector Calculus|Probability'),
'udl':('Neural-network foundations and transformer context, with a strong geometric teaching orientation. Consult the loss, training, and transformer material when checking derivations. All illustrations in the new book will be independently drawn.','Loss functions|Transformers|Gradient descent'),
'attention':('Primary source for scaled dot-product attention, multiple heads, and the original encoder-decoder Transformer. The new book centers decoder language modeling and must state which architecture choices are adaptations rather than features of every Transformer.','Scaled Dot-Product Attention|Multi-Head Attention|Positional Encoding'),
'gpt3':('Historical evidence for few-shot task specification through context at scale. Separate changing the input examples from changing model parameters. Published benchmark results concern this paper\'s models and evaluation setup, not a current model ranking.','in-context|few-shot|Limitations'),
'bert':('Primary masked-language-model and bidirectional encoder reference. Contrast contextual encoding with causal next-token generation. Bidirectional attention is useful for representation learning but cannot be used without masking in an autoregressive training example.','Masked LM|Pre-training BERT|Fine-tuning BERT'),
'chinchilla':('Study of compute allocation between model size and training tokens. Teach the distinction between a fitted empirical scaling relationship and a universal law, and distinguish training-optimal allocation from deployment cost.','compute budget|optimal|limitations'),
'instructgpt':('Primary description of demonstrations, preference comparisons, reward modeling, and policy optimization. The paper itself reports remaining mistakes; preference training should not be presented as a proof of truthfulness or safety.','Supervised fine-tuning|Reward modeling|Limitations'),
'lora':('Primary low-rank adaptation construction. Check the shapes of the two trainable factors and distinguish low-rank weight changes from a claim that the original pretrained matrix has low rank.','Low-Rank-Parametrized Update|rank|initialization'),
'dpo':('Primary preference-optimization objective. Introduce preference pairs, a reference policy, and log-probability ratios before the objective. Explain what assumptions connect preference modeling and regularized reward optimization.','Direct Preference Optimization|Bradley|reference'),
'dpr':('Dual-encoder passage retrieval and contrastive training with negative passages. Separate training relevance from indexing and top-k search; hard negatives can contain unlabeled relevant passages.','Dense Passage Retriever|negative|in-batch'),
'sbert':('Sentence representation construction for efficient similarity comparisons. Use to distinguish independent encoding from cross-encoding and to discuss pooling. Semantic similarity is task-dependent and does not establish entailment.','Pooling|Siamese|cosine'),
'rag':('Original latent-document RAG model combining a neural retriever and a sequence-to-sequence generator. The two marginalization formulations need separate explanations. General retrieve-then-prompt applications need not implement either training objective.','RAG-Sequence|RAG-Token|marginal'),
'fid':('Fusion-in-Decoder processes retrieved passages separately in an encoder before combining information in the decoder. Useful contrast with concatenating passages into a single prompt; generation architecture and passage count both affect cost.','decoder|passages|architecture'),
'ragsurvey':('Taxonomic orientation across retrieval, augmentation, and generation. Use as a source-discovery and coverage check, then cite original papers for specific methods. Its categories are a useful organization, not formal boundaries between systems.','Naive RAG|Advanced RAG|Modular RAG'),
'lostmiddle':('Controlled evidence that context position affected performance in the investigated models and tasks. Motivate position-sensitive tests; do not claim all later architectures share an identical response curve.','position|key-value|multi-document'),
'ragas':('Automated component-level RAG assessment and reference-free evaluation proxies. Inspect faithfulness and answer relevance definitions, and distinguish an evaluator\'s estimated judgment from ground-truth correctness. Library versions may differ from this paper.','Faithfulness|Answer relevance|context'),
'beir':('Heterogeneous evaluation of retrieval across domains and tasks. Motivates lexical baselines, per-domain reporting, and resistance to conclusions based on one dataset. Saved metadata and PDF differ in the spelling of Heterogeneous; the bibliography uses the PDF title.','BM25|nDCG|datasets'),
'hnsw':('Hierarchical graph method for approximate neighbor search. Explain search effort, storage, and recall tradeoffs rather than promising exact results or universal logarithmic worst-case complexity.','Algorithm 1|SEARCH-LAYER|complexity'),
'react':('Interleaves language-based reasoning and environment actions in the investigated tasks. The teaching controller will expose action proposals, tool observations, state, and stopping conditions; generated rationales do not certify valid execution.','reasoning and acting|action|observation'),
'toolformer':('Tool-use learning through sampled calls and filtering based on prediction loss. Distinguish this training method from simply giving an inference-time agent a tool schema. Tool outputs still need interface and permission checks.','Sampling API Calls|Filtering Calls|API'),
'reflexion':('Uses textual feedback and memory to modify later attempts. Explain the paper\'s use of verbal reinforcement learning without implying that each reflection updates neural weights. Feedback quality and evaluation isolation matter.','memory|reflection|feedback'),
'swebench':('Execution-based software-task evaluation grounded in repository issues and patches. Useful for discussing environment fidelity, test coverage, contamination, and task success. The original benchmark is not a current leaderboard.','test|environment|limitations'),
'injection':('Primary analysis of indirect prompt injection via externally supplied content. Ground the distinction between data and authority and the need for access controls and constrained tools. Classroom fixtures remain inert strings in an offline simulator.','indirect|Threat Model|Mitigations'),
'agentsurvey':('Broader taxonomy of agent components and evaluation. Use for coverage of planning, memory, action, and coordination; retain operational definitions in the textbook rather than assuming consensus on the word agent.','memory|planning|evaluation'),
'neuralir':('The downloaded arXiv document is titled Neural Models for Information Retrieval, not the later similarly named publication initially considered. It includes lexical retrieval, BM25 equations, representation and interaction models, and evaluation discussion. Cite the actual downloaded title.','BM25|TF-IDF|evaluation'),
'selfrag':('Learns retrieval and critique behavior using reflection tokens. Contrast trained critique/control with a generic prompt asking a model to reflect, and retain external checks of evidence support.','reflection tokens|retrieval|training'),
'effectiveagents':('Official engineering perspective published in December 2024. Separates predefined workflows from dynamically directed agents and discusses composable patterns. The current page notes later tooling changes; use it for dated design discussion rather than current SDK instructions.','What are agents|workflows|When'),
}
def tex(s):
 s=html.unescape(s)
 replacements={'Ł':r'{\L}','ł':r'{\l}','ı':'i','Ş':r'{\c S}','ş':r'{\c s}'}
 for a,b in replacements.items():s=s.replace(a,b)
 s=s.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
 return s
catalog=['# Research library','', str(len(docs))+' selected documents. See the status column for verified downloads. Full texts are local research copies; do not redistribute them with the original textbook. Retrieval dates and SHA-256 checksums are in `manifest.json`.','', '| ID | Document | Type | Pages | Status | Chapters |','|---|---|---|---:|---|---|']
bib=[]
for d in docs:
 d['title']=html.unescape(d['title'])
 if d['key']=='beir':d['title']=d['title'].replace('Heterogenous','Heterogeneous')
 if d['key']=='udl' and 'v5.0.3' not in d['note']:d['note']+=' Downloaded author release v5.0.3 dated 9 February 2026.'
 textpath=R/'text'/f"{d['id']}-{d['key']}.txt"
 content=textpath.read_text(errors='replace') if textpath.exists() else ''
 v=re.search(r'arXiv:\s*'+re.escape(d.get('arxiv','IMPOSSIBLE'))+r'(v\d+)',content)
 if v:d['version']=v.group(1)
 description,pattern=NOTES[d['key']]
 locations=[]
 for i,page in enumerate(content.split('\f'),1):
  hits=[s for s in pattern.split('|') if re.search(s,page,re.I)]
  if hits:locations.append(f"- Physical PDF page {i}: {', '.join(hits)}." if d['kind']!='documentation' else '- HTML text snapshot contains: '+', '.join(hits)+'.')
  if len(locations)==5:break
 note=f"# {d['id']}: {d['title']}\n\nSource: {d['landing']}\n\n## Role and cautions\n\n{description}\n\n## Consultation scope\n\nPlanning-stage review: metadata, opening/abstract or contents, and selected topic locations. This is not a full technical audit. Search locations below are machine-generated navigation aids; verify the visible PDF when checking an equation. Chapter drafting extends the selected reading as needed.\n\n## Topic locations\n\n"+'\n'.join(locations)+f"\n\n## Access and provenance\n\n{d['note']}\n\nStatus: {d['status']}. Exact download evidence is in `../manifest.json`.\n"
 note_path=R/'notes'/f"{d['id']}.md"
 if note_path.exists():
  previous=note_path.read_text()
  marker=previous.find('\n## Chapter')
  if marker>=0:note+=previous[marker:]
 note_path.write_text(note)
 catalog.append(f"| [{d['id']}](notes/{d['id']}.md) | [{d['title']}]({d['landing']}) | {d['kind']} | {d.get('pages','HTML')} | {d['status']} | {', '.join(map(str,d['chapters']))} |")
 authors=d.get('authors',[])
 if not authors:raise ValueError('Missing authors: '+d['key'])
 author=' and '.join(tex(a) for a in authors)
 typ='book' if d['kind']=='book' and d['key']!='slp' else 'misc'
 if d['kind']=='documentation':author='{Anthropic}'
 fields=[f'  author = {{{author}}}',f"  title = {{{{{tex(d['title'])}}}}}",f"  year = {{{d['year']}}}",f"  url = {{{d['landing']}}}"]
 if d['kind']=='paper':
  fields += [f"  eprint = {{{d['arxiv']}}}",'  archivePrefix = {arXiv}',f"  note = {{arXiv {d['arxiv']}{d.get('version','')}; downloaded December 2026}}"]
 elif d['key']=='slp':fields+=['  note = {Third-edition draft, August 19, 2026}']
 elif d['key']=='mml':fields+=['  publisher = {Cambridge University Press}']
 elif d['key']=='udl':fields+=['  publisher = {MIT Press}','  note = {Author PDF release v5.0.3, February 9, 2026}']
 else:fields+=['  note = {Published December 19, 2024; accessed December 2026}']
 bib.append('@'+typ+'{'+d['key']+',\n'+',\n'.join(fields)+'\n}')
(R/'manifest.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2)+'\n')
(R/'CATALOG.md').write_text('\n'.join(catalog)+'\n')
(ROOT/'book/bibliography/references.bib').write_text('\n\n'.join(bib)+'\n')
coverage=['# Chapter-to-source coverage','', '| Chapter | Research documents |','|---:|---|']
for i in range(1,16):coverage.append(f"| {i} | "+', '.join(f"[{d['id']}](notes/{d['id']}.md)" for d in docs if i in d['chapters'])+' |')
(R/'COVERAGE.md').write_text('\n'.join(coverage)+'\n')
print('Catalogued',len(docs),'documents;',sum(d['status']=='verified_download' for d in docs),'verified')
