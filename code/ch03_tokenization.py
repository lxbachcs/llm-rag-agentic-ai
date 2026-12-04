"""Deterministic character-initialized BPE, Unicode checks, and embedding lookup."""
from collections import Counter
from pathlib import Path
import json, unicodedata
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def merge_pair(symbols,pair):
    result=[];i=0
    while i<len(symbols):
        if i+1<len(symbols) and (symbols[i],symbols[i+1])==pair:
            result.append(symbols[i]+symbols[i+1]);i+=2
        else:
            result.append(symbols[i]);i+=1
    return tuple(result)

def train_bpe(word_counts,num_merges):
    words={word:tuple(word) for word in word_counts}
    merges=[];history=[]
    for _ in range(num_merges):
        counts=Counter()
        for word,symbols in words.items():
            for pair in zip(symbols,symbols[1:]):counts[pair]+=word_counts[word]
        if not counts:break
        pair=min(counts,key=lambda pair:(-counts[pair],pair))
        merges.append(pair)
        words={word:merge_pair(symbols,pair) for word,symbols in words.items()}
        history.append({'pair':list(pair),'weighted_adjacent_count':counts[pair],
                        'weighted_token_count':sum(len(words[w])*c for w,c in word_counts.items())})
    alphabet=set(''.join(word_counts))
    return merges,alphabet,history,words

def encode_word(word,merges,alphabet):
    missing=set(word)-alphabet
    if missing:raise ValueError('Unseen base symbols: '+repr(sorted(missing)))
    symbols=tuple(word)
    for pair in merges:symbols=merge_pair(symbols,pair)
    return symbols

def masked_mean(H,mask):
    H=np.asarray(H)
    mask=np.asarray(mask)
    if H.ndim!=2 or mask.ndim!=1 or len(H)!=len(mask) or not np.isin(mask,[0,1]).all():
        raise ValueError('Mask must contain one binary entry per row')
    count=mask.sum()
    if count==0:raise ValueError('No unmasked tokens')
    return (H*mask[:,None]).sum(axis=0)/count

def run():
    corpus={'book':4,'booking':3,'booked':2,'room':3}
    merges,alphabet,history,words=train_bpe(corpus,6)
    expected=[('o','o'),('b','oo'),('boo','k'),('book','i'),('booki','n'),('bookin','g')]
    assert merges==expected
    assert history[-1]['weighted_token_count']==22
    for word in [*corpus,'rebooking','bookroom']:
        assert ''.join(encode_word(word,merges,alphabet))==word
    a='caf\u00e9';b='cafe\u0301'
    assert a!=b and unicodedata.normalize('NFC',a)==unicodedata.normalize('NFC',b)
    E=np.array([[0,0],[1,0],[0,1],[1,1],[-1,1]],dtype=float)
    ids=np.array([1,3,2])
    H=E[ids]
    np.testing.assert_array_equal(H,np.array([[1,0],[1,1],[0,1]]))
    pooled=masked_mean(np.vstack([H,[0,0],[0,0]]),np.array([1,1,1,0,0]))
    np.testing.assert_allclose(pooled,[2/3,2/3])
    report={'setting':'character-initialized BPE on synthetic words; not a production tokenizer',
            'corpus':corpus,'merge_history':history,
            'initial_weighted_tokens':61,'final_weighted_tokens':22,
            'rebooking':list(encode_word('rebooking',merges,alphabet)),
            'bookroom':list(encode_word('bookroom',merges,alphabet)),
            'unicode':{'precomposed_codepoints':len(a),'decomposed_codepoints':len(b),
                       'precomposed_utf8_bytes':len(a.encode('utf-8')),
                       'decomposed_utf8_bytes':len(b.encode('utf-8')),
                       'NFC_equal':True},
            'lookup':H.tolist(),'masked_mean':pooled.tolist()}
    (ROOT/'audit/ch03-tokenization.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return report
if __name__=='__main__':run()
