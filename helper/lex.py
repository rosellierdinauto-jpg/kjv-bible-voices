"""How every word is said, British and American: made by reading whole sentences, so small words sound as they do in speech."""
import json,re,glob,collections,sys,pickle
from kokoro_onnx.tokenizer import Tokenizer
from wordfreq import top_n_list
A='/home/claude/kjv-holy-bible-app/assets/'; tk=Tokenizer(); V=set(json.load(open(__import__('kokoro_onnx').__path__[0]+'/config.json'))['vocab'])
W=re.compile(r"[a-z]+(?:['’][a-z]+)*")
texts=[]
def walk(x):
    if isinstance(x,str): texts.append(x)
    elif isinstance(x,dict): [walk(v) for v in x.values()]
    elif isinstance(x,list): [walk(v) for v in x]
for f in glob.glob(A+'bible/*.json')+glob.glob(A+'study/*.json')+glob.glob(A+'stories/films/*.json')+glob.glob(A+'kids/*.json')+glob.glob(A+'notes/*.json')+glob.glob(A+'web/*.json')+glob.glob(A+'asv/*.json'):
    try: walk(json.load(open(f)))
    except Exception as e: print(f,e)
bible=[t for t in texts]
words=collections.Counter()
for t in texts: words.update(w.replace('’',"'") for w in W.findall(t.lower()))
print('app words',len(words))
lst=set(words)|{w for w in top_n_list('en',140000) if re.fullmatch(r"[a-z]+(?:'[a-z]+)?",w) and len(w)<24}|{w.strip().lower() for w in open(A+'study/english_words.txt')}
lst={w for w in lst if re.fullmatch(r"[a-z]+(?:'[a-z]+)*",w)}; print('all',len(lst))
clauses=[]
for t in texts:
    for c in re.split(r"[^A-Za-z'’ ]+",t):
        c=c.strip()
        if 3<=len(c.split())<=14: clauses.append(c)
import random; random.Random(1).shuffle(clauses); clauses=clauses[:70000]; print('clauses',len(clauses))
for lang in('en-gb','en-us'):
    out={}; L=sorted(lst)
    for i in range(0,len(L),400):
        part=L[i:i+400]; p=[x.strip() for x in tk.phonemize('\n'.join(part),lang).split('\n')] if False else [tk.phonemize(w,lang).strip() for w in part]
        out.update(zip(part,p))
    form=collections.defaultdict(collections.Counter); vow=collections.defaultdict(collections.Counter)
    for c in clauses:
        w=W.findall(c.lower().replace('’',"'")); p=tk.phonemize(c.lower().replace('lord','lord'),lang).split()
        if len(w)!=len(p): continue
        for i,(a,b) in enumerate(zip(w,p)):
            nxt=w[i+1][0] in 'aeiou' if i+1<len(w) else None
            (vow if nxt else form)[a][b]+=1
    n=0; res={}
    for w,p in out.items():
        a=p.replace(' ','')
        f=form[w].most_common(1); 
        if f and sum(form[w].values())>=6: a=f[0][0]
        v=vow[w].most_common(1); b=v[0][0] if v and sum(vow[w].values())>=6 else a
        a=''.join(x for x in a if x in V); b=''.join(x for x in b if x in V)
        if a: res[w]=(a,b); n+=a!=b
    open(f'lex-{lang[-2:]}.txt','w').write(''.join(f"{w}\t{a}"+(f'\t{b}' if b!=a else '')+'\n' for w,(a,b) in sorted(res.items()))); print(lang,len(res),'two forms',n,{w:res[w] for w in('the','a','to','of','and','for','i','lord','philippians','read','habakkuk')})
