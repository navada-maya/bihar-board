"""One-off: swap the least likely Sociology bank questions for build/soc_new.txt (real 2024/2025 topics).
Deletes the listed line numbers, then inserts new MCQs before each chapter's first S line and new S lines at the chapter end."""
import re
DEL = {
 1: [13,14,17,18,19,20,21,23,47,48,53,74,76,79,80,81,82,83,106,107,110,111,112,113,27,57,87,88],
 2: [10,13,14,15,19,20,21,38,39,44,49,52,68,100,101,106,109,26,85,115,116],
 3: [9,10,13,14,15,19,20,43,44,51,53,69,70,72,76,77,79,28,86,87,89],
 4: [8,10,12,13,15,16,17,18,20,21,22,39,40,68,69,70,72,76,77,78,80,26,27,29,84],
}
FILE_CH = {1:(1,4),2:(5,8),3:(9,11),4:(12,14)}
new = {}
c = None
for l in open('build/soc_new.txt', encoding='utf-8'):
    l = l.rstrip('\n')
    if not l or l.startswith('//'): continue
    if l.startswith('#C|'): c = int(l[3:]); continue
    new.setdefault(c, {'M': [], 'S': []})[l[0]].append(l)
for fn, dels in DEL.items():
    path = f'data/sociology_{fn}.txt'
    lines = open(path, encoding='utf-8').read().split('\n')
    removed = [lines[n-1] for n in dels]
    assert all(r[:2] in ('M|','S|') for r in removed), [r for r in removed if r[:2] not in ('M|','S|')]
    keep = [l for i,l in enumerate(lines,1) if i not in set(dels)]
    out = []; ch = FILE_CH[fn][0]-1
    blocks = []
    for l in keep:
        if l.startswith('#CH'): ch += 1; blocks.append([ch, []])
        if blocks: blocks[-1][1].append(l)
        else: out.append(l)
    for ch, bl in blocks:
        add = new.get(ch, {'M': [], 'S': []})
        firstS = next((i for i,l in enumerate(bl) if l.startswith('S|')), len(bl))
        lastq = max(i for i,l in enumerate(bl) if l[:2] in ('M|','S|'))
        bl = bl[:firstS] + add['M'] + bl[firstS:lastq+1] + add['S'] + bl[lastq+1:]
        out += bl
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, 'removed', len(dels))
