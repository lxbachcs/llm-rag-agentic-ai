"""Inspectable lexical retrieval on an explicitly artificial six-document corpus."""
from pathlib import Path
from collections import Counter,defaultdict
import json,math,re
ROOT=Path(__file__).resolve().parents[1]

def tokenize(text):
    # Deliberately limited English teaching analyzer; retain hyphenated identifiers.
    return re.findall(r'[a-z0-9]+(?:-[a-z0-9]+)*',text.lower())

class LexicalIndex:
    def __init__(self,documents):
        if not documents:raise ValueError('Require at least one document')
        self.docs={};self.counts={};self.postings=defaultdict(dict)
        for record in documents:
            doc_id=record['id']
            if doc_id in self.docs:raise ValueError('Duplicate document identifier')
            self.docs[doc_id]=record['text'];tokens=tokenize(record['text'])
            self.counts[doc_id]=Counter(tokens)
            for position,term in enumerate(tokens):
                self.postings[term].setdefault(doc_id,[]).append(position)
        self.N=len(self.docs);self.lengths={d:sum(c.values()) for d,c in self.counts.items()}
        self.avg_length=sum(self.lengths.values())/self.N
        self.df={t:len(posting) for t,posting in self.postings.items()}
    def boolean(self,query,mode='and'):
        terms=set(tokenize(query))
        if mode not in ['and','or']:raise ValueError('Unknown Boolean mode')
        if not terms:return []
        sets=[set(self.postings.get(t,{})) for t in terms]
        result=set.intersection(*sets) if mode=='and' else set.union(*sets)
        return sorted(result)
    def tfidf_vector(self,counts):
        return {t:(1+math.log(f))*math.log(self.N/self.df[t])
                for t,f in counts.items() if t in self.df and f>0}
    def tfidf(self,query):
        q=self.tfidf_vector(Counter(tokenize(query)));qn=math.sqrt(sum(v*v for v in q.values()))
        result={}
        for doc_id,counts in self.counts.items():
            d=self.tfidf_vector(counts);dn=math.sqrt(sum(v*v for v in d.values()))
            result[doc_id]=sum(v*d.get(t,0) for t,v in q.items())/(qn*dn) if qn*dn else 0.
        return result
    def bm25(self,query,k1=1.2,b=.75):
        if not math.isfinite(k1) or k1<0 or not math.isfinite(b) or not 0<=b<=1:
            raise ValueError('Require k1>=0 and 0<=b<=1')
        scores={d:0. for d in self.docs}
        if self.avg_length==0:return scores
        for term in sorted(set(tokenize(query))):
            df=self.df.get(term,0)
            if not df:continue
            idf=math.log(1+(self.N-df+.5)/(df+.5))
            for doc_id in self.postings[term]:
                f=self.counts[doc_id][term]
                norm=k1*(1-b+b*self.lengths[doc_id]/self.avg_length)
                scores[doc_id]+=idf*f*(k1+1)/(f+norm)
        return scores
    @staticmethod
    def rank(scores):
        return [d for d in sorted(scores,key=lambda d:(-scores[d],d)) if scores[d]>0]

def metrics(ranked,grades,k):
    if type(k) is not int or k<=0:raise ValueError('k must be a positive integer')
    if len(ranked)!=len(set(ranked)):raise ValueError('Ranked list must not duplicate documents')
    if any(type(g) is not int or g<0 for g in grades.values()):raise ValueError('Nonnegative integer grades required')
    top=ranked[:k];relevant={d for d,g in grades.items() if g>0};hits=0;ap_sum=0.;rr=0.
    for rank,d in enumerate(top,1):
        if d in relevant:
            hits+=1;ap_sum+=hits/rank
            if rr==0:rr=1/rank
    dcg=sum((2**grades.get(d,0)-1)/math.log2(i+2) for i,d in enumerate(top))
    ideal=sorted(grades.values(),reverse=True)[:k]
    idcg=sum((2**g-1)/math.log2(i+2) for i,g in enumerate(ideal))
    return {'precision_at_k':hits/k,'recall_at_k':hits/len(relevant) if relevant else None,
            'rr_at_k':rr if relevant else None,'ap_at_k':ap_sum/len(relevant) if relevant else None,
            'ndcg_at_k':dcg/idcg if idcg else None}

def bm25_factor(f,length_ratio=1.,k1=1.2,b=.75):
    """Frequency-and-length factor multiplying IDF in the chapter's BM25 variant."""
    return f*(k1+1)/(f+k1*(1-b+b*length_ratio))

def plot_bm25(index):
    """Saturation in term frequency and the length adjustment, for the default settings."""
    import numpy as np
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.apply()
    fig,axes=plt.subplots(1,2,figsize=(fs.TEXT_WIDTH,2.55))
    ax=axes[0];f=np.linspace(0,10,400)
    for k1,color,ls in [(0.5,fs.BLUE_RAMP[0],'-'),(1.2,fs.BLUE,'-'),(2.0,fs.BLUE_RAMP[2],(0,(5,2)))]:
        ax.plot(f,bm25_factor(f,k1=k1),color=color,ls=ls,label=f'$k_1={k1}$',lw=2.2 if k1==1.2 else 1.4)
        ax.axhline(k1+1,color=color,lw=.6,ls=':')
    pts=np.array([1,2,4]);vals=bm25_factor(pts)
    ax.plot(pts,vals,'o',color=fs.OCHRE,ms=4.5,mec='white',mew=.8,zorder=4)
    for x,v in zip(pts,vals):
        if x==4:  # below the k1=0.5 curve, with a leader, to keep clear of k1=1.2
            ax.annotate(f'{v:.3f}',(x,v),xytext=(4.6,.78),fontsize=7.2,color=fs.OCHRE,
                        arrowprops=dict(arrowstyle='-',color=fs.OCHRE,lw=.6,shrinkA=1,shrinkB=3))
        else:
            ax.annotate(f'{v:.3f}' if x>1 else '1',(x,v),xytext=(4,-11),textcoords='offset points',fontsize=7.2,color=fs.OCHRE)
    ax.text(9.8,.25,'dotted lines: limits $k_1+1$',ha='right',va='bottom',fontsize=7,color=fs.MUTED)
    ax.set(xlabel='Term frequency $f(t,d)$',ylabel='Factor multiplying IDF',xlim=(0,10),ylim=(0,4.0))
    ax.set_title('Saturation at average length',loc='left')
    ax.legend(loc='upper left',ncol=3,columnspacing=1.0,handlelength=1.3)
    ax=axes[1];r=np.linspace(0.2,3,300)
    for b,color,ls in [(0,fs.GRAY,'-'),(.5,fs.TEAL_LIGHT,'-'),(.75,fs.TEAL,'-'),(1,'#2B5A51',(0,(5,2)))]:
        ax.plot(r,bm25_factor(1,r,b=b),color='#9CC5BC' if b==.5 else color,ls=ls,lw=2.2 if b==.75 else 1.4,label=f'$b={b:g}$')
    ratio=index.lengths['D1']/index.avg_length
    ax.axvline(1,color=fs.MUTED,lw=.6,ls=':')
    ax.axvline(ratio,color=fs.OCHRE,lw=.8,ls=(0,(3,2)))
    ax.text(ratio+.05,1.66,f'D1: $|d|/\\overline{{L}}={ratio:.2f}$',fontsize=7.2,color=fs.OCHRE)
    ax.text(.96,1.69,'average\nlength',fontsize=7,color=fs.MUTED,va='top',ha='right')
    ax.set(xlabel='Length ratio $|d|/\\overline{L}$',ylabel='Factor at $f=1$',xlim=(0.2,3),ylim=(0.4,1.75))
    ax.set_title('Length adjustment, $k_1=1.2$',loc='left')
    ax.legend(loc='lower left',ncol=1,fontsize=7.5,handlelength=1.3,labelspacing=0.3)
    fig.tight_layout(w_pad=2.0)
    fs.save(fig,ROOT/'book/figures/ch07-bm25.pdf')

def run():
    documents=json.loads((ROOT/'data/ch07_documents.json').read_text());index=LexicalIndex(documents)
    query='student room';scores=index.bm25(query);ranked=index.rank(scores)
    grades={'D1':3,'D5':1} # All other documents are judged nonrelevant in this toy task.
    report={'setting':'artificial token-level corpus; ranking mechanics, not a RAG benchmark',
            'documents':documents,'query':query,'lengths':index.lengths,'average_length':index.avg_length,
            'document_frequencies':index.df,'room_postings':index.postings['room'],
            'and_matches':index.boolean(query),'or_matches':index.boolean(query,'or'),
            'tfidf_scores':index.tfidf(query),'bm25_scores':scores,'bm25_ranked':ranked,
            'relevance_grades':grades,'metrics_at_3':metrics(ranked,grades,3),
            'illustrative_metric_ranking':['D2','D1','D4','D5'],
            'illustrative_metrics_at_4':metrics(['D2','D1','D4','D5'],grades,4)}
    assert ranked==['D1','D5','D2','D4']
    assert index.boolean(query)==['D1']
    assert index.rank(index.bm25('unknownterm'))==[]
    (ROOT/'audit/ch07-lexical.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_bm25(index)
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
