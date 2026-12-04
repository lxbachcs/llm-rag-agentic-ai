"""Probability transformations and strict request validation; no language model calls."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]

def distribution(logits,temperature=1.,top_k=None,top_p=None):
    z=np.asarray(logits,dtype=float)
    if z.ndim!=1 or len(z)==0 or not np.isfinite(z).all():
        raise ValueError('Require a finite, nonempty vector of logits')
    if not np.isfinite(temperature) or temperature<=0:
        raise ValueError('Temperature must be finite and positive; greedy is separate')
    scores=(z-z.max())/temperature
    p=np.exp(scores);p/=p.sum()
    # Stable sorting breaks equal-probability ties by original token ID.
    order=np.argsort(-p,kind='stable')
    if top_k is not None:
        if type(top_k) is not int or not 1<=top_k<=len(p):raise ValueError('Invalid top-k')
        p[order[top_k:]]=0;p/=p.sum()
    if top_p is not None:
        if not np.isfinite(top_p) or not 0<top_p<=1:raise ValueError('Invalid top-p')
        order=np.argsort(-p,kind='stable')
        count=int(np.searchsorted(np.cumsum(p[order]),top_p,side='left'))+1
        count=min(count,len(p))
        p[order[count:]]=0;p/=p.sum()
    return p

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON key')
        result[key]=value
    return result

def reject_constant(value):raise ValueError('Nonstandard JSON constant')

def parse_request(text,required_capacity=None):
    """Validate structure and one externally supplied intent constraint; no execution."""
    if not isinstance(text,str) or len(text)>4000:raise ValueError('Invalid response size')
    try:
        obj=json.loads(text,object_pairs_hook=unique_object,parse_constant=reject_constant)
    except RecursionError as exc:
        raise ValueError('JSON nesting exceeds parser capacity') from exc
    keys={'query','min_capacity','accessible_only','limit'}
    if type(obj) is not dict or set(obj)!=keys:raise ValueError('Unexpected request fields')
    if type(obj['query']) is not str or not 1<=len(obj['query'].strip())<=300:
        raise ValueError('Query must be nonempty text of at most 300 characters')
    if type(obj['min_capacity']) is not int or not 1<=obj['min_capacity']<=100:
        raise ValueError('Capacity must be an integer from 1 to 100')
    if type(obj['accessible_only']) is not bool:raise ValueError('Accessibility must be Boolean')
    if type(obj['limit']) is not int or not 1<=obj['limit']<=10:
        raise ValueError('Limit must be an integer from 1 to 10')
    if required_capacity is not None and obj['min_capacity']!=required_capacity:
        raise ValueError('Capacity disagrees with trusted request constraint')
    return obj

def generate_search(model,prompt,required_capacity,config=None,max_attempts=2):
    from model_interface import GenerationConfig
    if type(max_attempts) is not int or not 1<=max_attempts<=2:
        raise ValueError('This teaching caller permits one or two attempts')
    config=config or GenerationConfig()
    attempts=[];next_prompt=prompt
    for _ in range(max_attempts):
        result=model.generate(next_prompt,config)
        try:
            if result.finish_reason!='stop':raise ValueError('Response did not complete normally')
            request=parse_request(result.text,required_capacity)
        except (ValueError,TypeError) as exc:
            error=str(exc)
            attempts.append({'finish_reason':result.finish_reason,'error':error})
            next_prompt=prompt+'\nValidation failure: '+error+'\nReturn a corrected proposal.'
        else:
            attempts.append({'finish_reason':result.finish_reason,'error':None})
            return {'status':'accepted','request':request,'attempts':attempts}
    return {'status':'failed','request':None,'attempts':attempts}

def plot_temperature(variants):
    """Grouped bars: temperature reshapes the same four-candidate distribution."""
    import figstyle as fs
    fs.apply()
    fig,ax=plt.subplots(figsize=(5.05,2.75));x=np.arange(4);w=.26
    series=[('$\\tau=0.5$ (sharper)','temperature_0.5',fs.BLUE_RAMP[2]),('$\\tau=1$ (original)','base',fs.BLUE_RAMP[1]),
            ('$\\tau=2$ (flatter)','temperature_2',fs.BLUE_RAMP[0])]
    for i,(label,key,color) in enumerate(series):
        bars=ax.bar(x+(i-1)*w,variants[key],width=w*.92,label=label,color=color,edgecolor='white',linewidth=.5)
        for rect,v in zip(bars,variants[key]):
            ax.text(rect.get_x()+rect.get_width()/2,v+.012,f'{v:.2f}',ha='center',va='bottom',fontsize=6.8,color=fs.INK)
    ax.set(xticks=x,xticklabels=['A','B','C','D'],ylabel='Probability',xlabel='Next-token candidate',ylim=(0,.82))
    ax.grid(axis='x',visible=False)
    ax.legend(loc='upper right')
    fig.tight_layout()
    fs.save(fig,ROOT/'book/figures/ch06-temperature.pdf')

def plot_truncation(variants):
    """Top-k and top-p filtering of the same distribution, with renormalization."""
    import figstyle as fs
    fs.apply()
    base=variants['base'];labels=['A','B','C','D'];x=np.arange(4)
    panels=[('Original $p$',base,None),('Top-$k$, $k=2$',variants['top_k_2'],None),
            ('Top-$p$, threshold 0.8',variants['top_p_0.8'],None)]
    fig,axes=plt.subplots(1,3,figsize=(fs.TEXT_WIDTH,2.45),sharey=True)
    for n,(ax,(title,probs,_)) in enumerate(zip(axes,panels)):
        kept=probs>0
        if n==0:
            ax.bar(x,base,width=.62,color=fs.BLUE,edgecolor='white')
            cum=np.cumsum(base)
            ax.plot(x,cum,color=fs.OCHRE,marker='o',ms=3.5,lw=1.2,zorder=3)
            for xi,c,off,ha in zip(x,cum,[(-4,4),(5,-11),(-4,4),(-4,4)],['right','left','right','right']):
                ax.annotate(f'{c:.2f}',(xi,c),xytext=off,textcoords='offset points',ha=ha,fontsize=6.8,color=fs.OCHRE)
            ax.axhline(.8,color=fs.BRICK,lw=.8,ls=(0,(4,2)))
            ax.text(3.45,.775,'threshold 0.8',fontsize=7,color=fs.BRICK,va='top',ha='right')
            for xi,v in zip(x,base):ax.text(xi,v/2,f'{v:.2f}',ha='center',va='center',fontsize=7,color='white')
        else:
            ax.bar(x,base,width=.62,facecolor='none',edgecolor=fs.GRAY,linewidth=.8,linestyle=(0,(2,1.5)))
            ax.bar(x[kept],probs[kept],width=.62,color=fs.TEAL,edgecolor='white')
            for xi,v,k,b0 in zip(x,probs,kept,base):
                ax.text(xi,(v if k else b0)+.025,f'{v:.3f}' if k else 'removed',ha='center',va='bottom',
                        fontsize=7 if k else 6.5,color=fs.INK if k else fs.MUTED,style='normal' if k else 'italic')
        ax.set(xticks=x,xticklabels=labels,ylim=(0,1.12),xlim=(-.8,3.5))
        ax.set_title(title,loc='left',fontsize=8.8)
        ax.grid(axis='x',visible=False)
    axes[0].set_ylabel('Probability')
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    fig.legend(handles=[Patch(color=fs.BLUE,label='original'),Line2D([],[],color=fs.OCHRE,marker='o',ms=3.5,lw=1.2,label='cumulative mass'),Patch(color=fs.TEAL,label='retained, renormalized'),
                        Patch(facecolor='none',edgecolor=fs.GRAY,linestyle=(0,(2,1.5)),label='original height')],
               loc='lower center',ncol=4,bbox_to_anchor=(0.5,-0.04))
    fig.tight_layout(rect=(0,0.08,1,1),w_pad=1.2)
    fs.save(fig,ROOT/'book/figures/ch06-truncation.pdf')

def run():
    p=np.array([.5,.25,.15,.1]);z=np.log(p)
    variants={'base':distribution(z),'temperature_0.5':distribution(z,.5),
              'temperature_2':distribution(z,2),'top_k_2':distribution(z,top_k=2),
              'top_p_0.8':distribution(z,top_p=.8)}
    draws=np.random.default_rng(42).choice(4,size=10000,p=variants['top_p_0.8'])
    fixtures=json.loads((ROOT/'data/ch06_requests.json').read_text());outcomes=[]
    for case in fixtures:
        try:
            parsed=parse_request(case['response'],case['required_capacity']);valid=True;error=None
        except (ValueError,TypeError) as exc:
            parsed=None;valid=False;error=str(exc)
        assert valid==case['expected_valid'],case['id']
        outcomes.append({'id':case['id'],'accepted':valid,'error':error,'parsed':parsed})
    report={'setting':'fixed probabilities and authored interface fixtures; no model evaluation',
            'probabilities':{k:v.tolist() for k,v in variants.items()},
            'sampling_seed':42,'draws':10000,
            'sample_counts':np.bincount(draws,minlength=4).tolist(),'validation_cases':outcomes}
    (ROOT/'audit/ch06-decoding.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_temperature(variants)
    plot_truncation(variants)
    print(json.dumps(report,indent=2));return report
if __name__=='__main__':run()
