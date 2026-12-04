"""Untrained NumPy decoder: inspect attention, causality, and KV-cache equivalence."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]

def attention(Q,K,V,allowed=None):
    Q,K,V=(np.asarray(a,dtype=float) for a in (Q,K,V))
    if Q.ndim!=2 or K.ndim!=2 or V.ndim!=2:
        raise ValueError('Use two-dimensional matrices')
    if Q.shape[1]!=K.shape[1] or K.shape[0]!=V.shape[0] or Q.shape[1]==0:
        raise ValueError('Incompatible attention shapes')
    scores=Q@K.T/np.sqrt(Q.shape[1])
    if allowed is None:allowed=np.ones(scores.shape,dtype=bool)
    allowed=np.asarray(allowed)
    if not np.isin(allowed,[0,1]).all():
        raise ValueError('Allowed mask must be Boolean or binary, not additive scores')
    allowed=allowed.astype(bool)
    if allowed.shape!=scores.shape or not allowed.any(axis=1).all():
        raise ValueError('Each query needs at least one permitted key')
    if not all(np.isfinite(a).all() for a in (Q,K,V)):
        raise ValueError('Require finite input values')
    scores=np.where(allowed,scores,-np.inf)
    weights=np.exp(scores-scores.max(axis=1,keepdims=True))
    weights/=weights.sum(axis=1,keepdims=True)
    return weights@V,weights

def layer_norm(x,eps=1e-5):
    return (x-x.mean(axis=-1,keepdims=True))/np.sqrt(x.var(axis=-1,keepdims=True)+eps)

class TinyDecoder:
    """Two pre-norm blocks, learned position table, ReLU FFN; no biases/dropout."""
    def __init__(self,seed=11,vocab=12,width=8,heads=2,ff_width=16,layers=2,max_length=32):
        if width%heads:raise ValueError('Width must divide into heads')
        self.width=width;self.heads=heads;self.dk=width//heads
        rng=np.random.default_rng(seed)
        def matrix(n,m):return rng.normal(0,1/np.sqrt(n),(n,m))
        self.E=matrix(vocab,width);self.P=matrix(max_length,width)
        self.blocks=[{key:matrix(width,width) for key in ['Q','K','V','O']} for _ in range(layers)]
        for block in self.blocks:
            block['F1']=matrix(width,ff_width);block['F2']=matrix(ff_width,width)
        self.U=matrix(width,vocab)
    def heads_of(self,x):
        return x.reshape(len(x),self.heads,self.dk).transpose(1,0,2)
    def join(self,x):
        return np.stack(x,axis=1).reshape(len(x[0]),self.width)
    def forward(self,ids):
        ids=np.asarray(ids)
        if ids.ndim!=1 or ids.dtype.kind not in 'iu':
            raise ValueError('Token IDs must be a one-dimensional integer sequence')
        if len(ids)==0 or len(ids)>len(self.P):raise ValueError('Unsupported length')
        if (ids<0).any() or (ids>=len(self.E)).any():raise ValueError('Invalid token')
        h=self.E[ids]+self.P[:len(ids)]
        causal=np.tri(len(ids),dtype=bool)
        for block in self.blocks:
            z=layer_norm(h)
            Q,K,V=[self.heads_of(z@block[k]) for k in ['Q','K','V']]
            out=[attention(Q[i],K[i],V[i],causal)[0] for i in range(self.heads)]
            h=h+self.join(out)@block['O']
            h=h+np.maximum(layer_norm(h)@block['F1'],0)@block['F2']
        return layer_norm(h)@self.U
    def step(self,token,position,caches):
        if any(isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer))
               for x in (token,position)):
            raise ValueError('Token and position must be integer indices')
        if not 0<=token<len(self.E) or not 0<=position<len(self.P):raise ValueError('Invalid token/position')
        if len(caches)!=len(self.blocks):raise ValueError('One cache per block required')
        h=(self.E[token]+self.P[position])[None,:]
        updated=[]
        for block,cache in zip(self.blocks,caches):
            old_length=0 if cache is None else cache[0].shape[1]
            if old_length!=position:raise ValueError('Cache length and position disagree')
            z=layer_norm(h)
            Q,K,V=[self.heads_of(z@block[k]) for k in ['Q','K','V']]
            if cache is not None:
                K=np.concatenate([cache[0],K],axis=1)
                V=np.concatenate([cache[1],V],axis=1)
            out=[attention(Q[i],K[i],V[i])[0] for i in range(self.heads)]
            updated.append((K,V))
            h=h+self.join(out)@block['O']
            h=h+np.maximum(layer_norm(h)@block['F1'],0)@block['F2']
        return (layer_norm(h)@self.U)[0],updated
    def parameter_count(self):
        return self.E.size+self.P.size+self.U.size+sum(w.size for b in self.blocks for w in b.values())

def plot_attention(A):
    """Causal attention weights; masked cells are shown as structurally excluded."""
    import figstyle as fs
    fs.apply()
    n=len(A);masked=np.triu(np.ones((n,n),dtype=bool),1)
    fig,ax=plt.subplots(figsize=(4.15,3.05))
    shown=np.ma.masked_where(masked,A)
    cmap=fs.SEQUENTIAL.copy();cmap.set_bad(fs.GRAY_LIGHT)
    im=ax.imshow(shown,vmin=0,vmax=1,cmap=cmap)
    for i in range(n):
        for j in range(n):
            if masked[i,j]:
                ax.add_patch(plt.Rectangle((j-.5,i-.5),1,1,fill=False,hatch='////',edgecolor='#C9CDD3',linewidth=0))
                ax.text(j,i,'masked',ha='center',va='center',fontsize=7,color=fs.MUTED)
            else:
                ax.text(j,i,f'{A[i,j]:.3f}',ha='center',va='center',fontsize=8.5,color='white' if A[i,j]>.5 else fs.INK)
    ax.set_xticks(np.arange(n+1)-.5,minor=True);ax.set_yticks(np.arange(n+1)-.5,minor=True)
    ax.grid(which='minor',color='white',linewidth=1.5);ax.grid(which='major',visible=False)
    ax.tick_params(which='minor',length=0)
    for side in ax.spines.values():side.set_visible(False)
    ax.set(xticks=range(n),yticks=range(n),xticklabels=range(1,n+1),yticklabels=range(1,n+1),
           xlabel='Key position $j$',ylabel='Query position $i$')
    ax.xaxis.set_label_position('top');ax.xaxis.tick_top()
    bar=fig.colorbar(im,ax=ax,fraction=0.046,pad=0.04)
    bar.set_label('Attention weight $a_{ij}$');bar.outline.set_visible(False);bar.ax.tick_params(length=2)
    fig.tight_layout()
    fs.save(fig,ROOT/'book/figures/ch04-attention.pdf')

def run():
    H=np.array([[1.,0.],[0.,1.],[1.,1.],[1.,-1.]])
    out,A=attention(H,H,H,np.tri(4,dtype=bool))
    np.testing.assert_allclose(A.sum(axis=1),np.ones(4))
    assert np.count_nonzero(np.triu(A,1))==0
    np.testing.assert_allclose(out[0],[1,0])
    model=TinyDecoder()
    ids=[1,3,4,2,7]
    full=model.forward(ids)
    changed=model.forward([1,3,4,9,10])
    causal_error=float(np.max(np.abs(full[:3]-changed[:3])))
    caches=[None]*len(model.blocks);cached=[]
    for position,token in enumerate(ids):
        logits,caches=model.step(token,position,caches);cached.append(logits)
    cache_error=float(np.max(np.abs(full-np.array(cached))))
    assert causal_error<1e-12 and cache_error<1e-12
    report={'setting':'untrained deterministic NumPy decoder; not an LLM capability experiment',
            'attention_weights':A.tolist(),'attention_outputs':out.tolist(),
            'seed':11,'layers':2,'width':8,'heads':2,'ff_width':16,
            'vocabulary':12,'max_length':32,'parameter_count':model.parameter_count(),
            'prefix_invariance_max_error':causal_error,'cached_vs_full_max_error':cache_error,
            'next_token_greedy_id':int(full[-1].argmax()),
            'cache_stored_numbers':sum(k.size+v.size for k,v in caches),
            'hypothetical_cache_bytes':2*32*1*4096*8*128*2}
    (ROOT/'audit/ch04-transformer.json').write_text(json.dumps(report,indent=2)+'\n')
    plot_attention(A)
    print(json.dumps(report,indent=2))
    return report
if __name__=='__main__':run()
