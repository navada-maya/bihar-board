#!/usr/bin/env python3
"""Build one self-contained HTML question bank per subject.

Data format (UTF-8 text, one record per line, '|' separated):
  @SUBJECT|id|English name|Hindi name
  #CH|English chapter title|Hindi chapter title
  M|tag|Q en|Q hi|opt;opt;opt;opt|ANSWER_LETTER      (opt = "en~hi" or one text)
  S|S or L|tag|Q en|Q hi|Answer en|Answer hi          ("\\n" = new line)
  // comment
tag: empty = likely question; P23/P24/P25/P26 = asked in that BSEB year.
"""
import glob, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
TPL = os.path.join(ROOT, 'build', 'template.html')
KEEP = re.compile(r'all of|none of|both|neither|इनमें|सभी|दोनों|उपर्युक्त|उपरोक्त|कोई नहीं', re.I)


def opt(s):
    s = s.strip()
    if '~' in s:
        e, h = s.split('~', 1)
        return [e.strip(), h.strip()]
    return [s, s]


COUNTS = [0, 0, 0, 0]


def shuffle(q, opts, ans):
    """Keep 'all of these' style options last; put the right answer on the
    least-used free slot so answers spread evenly over A-D; mix the rest."""
    h = int(hashlib.md5(q.encode()).hexdigest(), 16)
    keep = [i for i, o in enumerate(opts) if KEEP.search(o[0] + ' ' + o[1])]
    free = [i for i in range(4) if i not in keep]
    n = len(free)
    if ans in keep or n < 2:
        tail = [opts[i] for i in keep]
        rest = [opts[i] for i in free]
        new = rest + tail
        a2 = new.index(opts[ans])
        COUNTS[a2] += 1
        return new, a2
    others = [i for i in free if i != ans]
    for i in range(len(others) - 1, 0, -1):
        h, r = divmod(h, i + 1)
        others[i], others[r] = others[r], others[i]
    best = min(COUNTS[:n])
    cands = [k for k in range(n) if COUNTS[k] == best]
    h, r = divmod(h, len(cands))
    slot = cands[r]
    order = others[:slot] + [ans] + others[slot:]
    new = [opts[i] for i in order] + [opts[i] for i in keep]
    COUNTS[slot] += 1
    return new, slot


def load(subject):
    files = sorted(glob.glob(os.path.join(DATA, subject + '_*.txt')))
    COUNTS[:] = [0, 0, 0, 0]
    meta, chs, mcq, subj, errs = None, [], [], [], []
    seen = set()
    for f in files:
        for n, line in enumerate(open(f, encoding='utf-8'), 1):
            line = line.rstrip('\n').strip()
            if not line or line.startswith('//'):
                continue
            p = [x.strip() for x in line.split('|')]
            where = f'{os.path.basename(f)}:{n}'
            try:
                if p[0] == '@SUBJECT':
                    meta = {'id': p[1], 'en': p[2], 'hi': p[3]}
                elif p[0] == '#CH':
                    chs.append({'en': p[1], 'hi': p[2]})
                elif p[0] == 'M':
                    if len(p) != 6:
                        raise ValueError(f'M needs 6 fields, got {len(p)}')
                    tag, qe, qh, os_, a = p[1], p[2], p[3], p[4], p[5].upper()
                    opts = [opt(x) for x in os_.split(';')]
                    if len(opts) != 4:
                        raise ValueError(f'{len(opts)} options')
                    if a not in 'ABCD' or len(a) != 1:
                        raise ValueError('bad answer ' + a)
                    key = re.sub(r'\W+', '', qe.lower())
                    if key in seen:
                        errs.append(f'{where}: duplicate question: {qe}')
                    seen.add(key)
                    o2, a2 = shuffle(qe, opts, 'ABCD'.index(a))
                    mcq.append({'c': len(chs) - 1, 't': tag, 'q': [qe, qh], 'o': o2, 'a': a2})
                elif p[0] == 'S':
                    if len(p) != 7:
                        raise ValueError(f'S needs 7 fields, got {len(p)}')
                    kind, tag, qe, qh, ae, ah = p[1:7]
                    if kind not in ('S', 'L'):
                        raise ValueError('kind must be S or L')
                    subj.append({'c': len(chs) - 1, 'k': kind, 't': tag, 'q': [qe, qh],
                                 'a': [ae.replace('\\n', '\n'), ah.replace('\\n', '\n')]})
                else:
                    raise ValueError('unknown record ' + p[0])
                if p[0] in ('M', 'S') and not chs:
                    raise ValueError('record before first chapter')
            except Exception as e:  # noqa
                errs.append(f'{where}: {e}')
    return meta, chs, mcq, subj, errs


def main(subjects):
    tpl = open(TPL, encoding='utf-8').read()
    ok = True
    for s in subjects:
        meta, chs, mcq, subj, errs = load(s)
        dist = [0, 0, 0, 0]
        for m in mcq:
            dist[m['a']] += 1
        per = {}
        for m in mcq:
            per.setdefault(m['c'], [0, 0])[0] += 1
        for q in subj:
            per.setdefault(q['c'], [0, 0])[1] += 1
        print(f"{s}: {len(chs)} chapters, {len(mcq)} MCQ, {len(subj)} subjective, answer spread {dist}")
        print('   per chapter (mcq,subj):', [tuple(per.get(i, [0, 0])) for i in range(len(chs))])
        for e in errs:
            print('  !', e)
            ok = False
        data = {'s': meta, 'ch': chs, 'm': mcq, 'sq': subj}
        js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        html = (tpl.replace('__DATA__', js)
                   .replace('__ID__', meta['id'])
                   .replace('__TITLE_EN__', meta['en'])
                   .replace('__TITLE_HI__', meta['hi'])
                   .replace('__NM__', str(len(mcq)))
                   .replace('__NS__', str(len(subj)))
                   .replace('__NC__', str(len(chs))))
        out = os.path.join(ROOT, f"{meta['id']}.html")
        open(out, 'w', encoding='utf-8').write(html)
        print('   wrote', out, f'{os.path.getsize(out)//1024} KB')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:]) else 1)
