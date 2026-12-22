"""Near-duplicate check for one subject paper.

How to run (from /mnt/project-files/mcq):
    python3 build/dupchk.py data/papers/<subject>_pN.txt [ratio_cut] [jaccard_cut]
Example:
    python3 build/dupchk.py data/papers/geography_p1.txt 0.75 0.45

It loads the paper, then compares every question (English text) with the
subject's 300+100 bank, with the subject's other paper files, and with the
paper's own items. It prints load errors first ("errs"), then pairs that look
alike by wording (difflib ratio >= ratio_cut, "HITS") and by shared content
words (Jaccard >= jaccard_cut, "JHITS"). Read each pair: a pair that asks the
same thing should be replaced. Template-alike pairs that ask different
things (e.g. Lok Sabha vs Rajya Sabha age) are fine.
The subject comes from the file name (history, geography, polsci, sociology).
Files ending in .draft can be checked too; other papers' .draft files are skipped.
"""
import os
import sys,importlib.util; sys.path.insert(0,'build')
import build as B
spec=importlib.util.spec_from_file_location('st','build/site.py');st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
path=sys.argv[1]; SUB=os.path.basename(path).split('_p')[0]; cut=float(sys.argv[2]) if len(sys.argv)>2 else 0.75
b=B.load(SUB)
import glob as _g
NCH=sum(1 for f in _g.glob(f'data/{SUB}_*.txt') for l in open(f,encoding='utf-8') if l.startswith('#CH|'))
m,s,e=st.load_paper(path,NCH)
print('errs',e[:5],'mcq',len(m),'subj',len(s))
lists=[x for x in (b if isinstance(b,(list,tuple)) else b.values()) if isinstance(x,list) and x and isinstance(x[0],dict) and 'q' in x[0]]
pool=[]
for L in lists:
    for x in L: pool.append(('bank',x['q'][0]))
import glob
for f in sorted(glob.glob(f'data/papers/{SUB}_p*.txt')):
    if f==path: continue
    mm,ss,_=st.load_paper(f,15); pool+= [(os.path.basename(f),x['q'][0]) for x in mm+ss]
own=[(f'this{k}',x['q'][0]) for k,x in enumerate(m+s)]
pool+=own
# internal dupes too
hits=[]
for it in own: hits+=st.near_dupes([it],[q for q in pool if q[0]!=it[0]],'this',cut)
for l in hits: print(l)
print('HITS',len(hits))

import re
STOP=set("the a an of in to was were is are which what who whom how why did does do by for on at and or from with as his her their its this that these those give write describe explain any two three main called meant mean be been into about under".split())
def toks(t): return {w for w in re.findall(r"[a-z0-9]+",t.lower()) if w not in STOP and len(w)>2}
JT=float(sys.argv[3]) if len(sys.argv)>3 else 0.6
J=[]
for i,t in own:
    a=toks(t)
    if len(a)<2: continue
    for j,u in pool:
        if j==i: continue
        b=toks(u)
        if not b: continue
        r=len(a&b)/len(a|b)
        if r>=JT: J.append((r,t[:70],j,u[:70]))
for r,t,j,u in sorted(J,reverse=True): print(f"  J {r:.2f} {t!r} ~ {j}: {u!r}")
print('JHITS',len(J))
