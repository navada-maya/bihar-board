#!/usr/bin/env python3
"""Build the combined site (site/index.html) from the subject banks and model papers.

Model paper files: data/papers/<subject>_p<N>.txt
  @PAPER|<N>
  #C|<chapter number, 1-based>      sets the chapter for the records below
  M|tag|Q en|Q hi|opt;opt;opt;opt|ANSWER      (same as the bank)
  S|S or L|tag|Q en|Q hi|Answer en|Answer hi  (same as the bank)
A full paper follows the subject's pattern in PATTERN below (most subjects: 100 M, 30 S/S, 8 S/L;
Geography 2026: 70 M, 20 S/S, 6 S/L).
"""
import difflib, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

ROOT = B.ROOT
ORDER = [('history', 'History', 'इतिहास'), ('geography', 'Geography', 'भूगोल'),
         ('polsci', 'Political Science', 'राजनीति विज्ञान'), ('sociology', 'Sociology', 'समाजशास्त्र')]
# Board paper pattern per subject: counts, how many to answer, and time in minutes.
# M/S/L = MCQ, short, long questions in the paper. mA/sA/lA = how many the student answers.
# Marks: MCQ 1, short 2, long 5.
PATTERN = {
    'default':   {'M': 100, 'mA': 50, 'S': 30, 'sA': 15, 'L': 8, 'lA': 4, 'mins': 195},
    'geography': {'M': 70, 'mA': 35, 'S': 20, 'sA': 10, 'L': 6, 'lA': 3, 'mins': 195},
}


def pattern(sid):
    p = dict(PATTERN.get(sid, PATTERN['default']))
    p['max'] = p['mA'] + 2 * p['sA'] + 5 * p['lA']
    return p


def norm(s):
    return re.sub(r'\W+', ' ', s.lower()).strip()


def load_paper(path, nch):
    errs, mcq, subj, ch = [], [], [], None
    B.COUNTS[:] = [0, 0, 0, 0]
    seen = set()
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.strip()
        if not line or line.startswith('//') or line.startswith('@PAPER'):
            continue
        p = [x.strip() for x in line.split('|')]
        where = f'{os.path.basename(path)}:{n}'
        try:
            if p[0] == '#C':
                ch = int(p[1]) - 1
                if not 0 <= ch < nch:
                    raise ValueError('chapter out of range')
            elif p[0] == 'M':
                if len(p) != 6:
                    raise ValueError(f'M needs 6 fields, got {len(p)}')
                opts = [B.opt(x) for x in p[4].split(';')]
                a = p[5].upper()
                if len(opts) != 4 or a not in ('A', 'B', 'C', 'D'):
                    raise ValueError('bad options or answer')
                k = norm(p[2])
                if k in seen:
                    errs.append(f'{where}: duplicate in paper')
                seen.add(k)
                o2, a2 = B.shuffle(p[2], opts, 'ABCD'.index(a))
                mcq.append({'c': ch, 't': p[1], 'q': [p[2], p[3]], 'o': o2, 'a': a2})
            elif p[0] == 'S':
                if len(p) != 7 or p[1] not in ('S', 'L'):
                    raise ValueError('bad S record')
                subj.append({'c': ch, 'k': p[1], 't': p[2], 'q': [p[3], p[4]],
                             'a': [p[5].replace('\\n', '\n'), p[6].replace('\\n', '\n')]})
            else:
                raise ValueError('unknown record ' + p[0])
            if p[0] in ('M', 'S') and ch is None:
                raise ValueError('record before #C')
        except Exception as e:  # noqa
            errs.append(f'{where}: {e}')
    return mcq, subj, errs


def near_dupes(items, pool, label, cut=0.86):
    """items, pool: lists of (id, english text). Report pairs that read almost the same."""
    out = []
    pn = [(i, norm(t)) for i, t in pool]
    for i, t in items:
        a = norm(t)
        for j, b in pn:
            if j == i:
                continue
            if abs(len(a) - len(b)) > max(len(a), len(b)) * 0.3:
                continue
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if r >= cut:
                out.append(f'  ~ {label}: "{t[:70]}" ≈ {j} ({r:.2f})')
                break
    return out


def main():
    subjects, blobs = [], []
    banks = {}
    ok = True
    for sid, en, hi in ORDER:
        files = glob.glob(os.path.join(ROOT, 'data', sid + '_*.txt'))
        if not files:
            subjects.append({'id': sid, 'en': en, 'hi': hi, 'ready': False})
            continue
        meta, chs, mcq, subj, errs = B.load(sid)
        for e in errs:
            print('  !', e); ok = False
        papers = []
        pool_m = [(f'bank Q{k+1}', m['q'][0]) for k, m in enumerate(mcq)]
        pool_s = [(f'bank S{k+1}', q['q'][0]) for k, q in enumerate(subj)]
        for pf in sorted(glob.glob(os.path.join(ROOT, 'data', 'papers', sid + '_p*.txt')),
                         key=lambda x: int(re.search(r'_p(\d+)', x).group(1))):
            pn = int(re.search(r'_p(\d+)', pf).group(1))
            pm, ps, perr = load_paper(pf, len(chs))
            for e in perr:
                print('  !', e); ok = False
            cnt = {'M': len(pm), 'S': sum(q['k'] == 'S' for q in ps), 'L': sum(q['k'] == 'L' for q in ps)}
            pt = pattern(sid)
            flag = '' if cnt == {'M': pt['M'], 'S': pt['S'], 'L': pt['L']} else '  (not full length)'
            print(f'  {sid} paper {pn}: {cnt["M"]} MCQ, {cnt["S"]} short, {cnt["L"]} long, spread {B.COUNTS}{flag}')
            dm = near_dupes([(f'p{pn} Q{k+1}', m['q'][0]) for k, m in enumerate(pm)], pool_m, f'p{pn} MCQ')
            ds = near_dupes([(f'p{pn} S{k+1}', q['q'][0]) for k, q in enumerate(ps)], pool_s, f'p{pn} subj')
            for d in dm + ds:
                print(d)
            pool_m += [(f'p{pn} Q{k+1}', m['q'][0]) for k, m in enumerate(pm)]
            pool_s += [(f'p{pn} S{k+1}', q['q'][0]) for k, q in enumerate(ps)]
            papers.append({'n': pn, 'm': pm, 'sq': ps})
        npyq = sum(1 for m in mcq if m['t'] and m['t'] != 'I') + sum(1 for q in subj if q['t'] and q['t'] != 'I')
        subjects.append({'id': sid, 'en': en, 'hi': hi, 'ready': True, 'nm': len(mcq), 'ns': len(subj),
                         'nc': len(chs), 'np': len(papers), 'npyq': npyq, 'pat': pattern(sid)})
        banks[sid] = mcq
        data = {'id': sid, 'ch': chs, 'm': mcq, 'sq': subj, 'p': papers}
        js = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        blobs.append(f'<script type="application/json" id="d-{sid}">{js}</script>')
        print(f'{sid}: {len(chs)} chapters, {len(mcq)} MCQ, {len(subj)} subjective, {len(papers)} papers')

    # 12 mixed practice papers: every 12th question of each bank (chapter order), so each paper
    # samples every chapter and no question repeats inside a subject.
    mix = []
    ready = [s['id'] for s in subjects if s.get('ready')]
    per = 15 if len(ready) >= 4 else max(15, 60 // max(1, len(ready)))
    for k in range(12):
        items = []
        for sid in ready:
            idx = list(range(len(banks[sid])))[k::12][:per]
            items += [[sid, i] for i in idx]
        mix.append({'n': k + 1, 'items': items, 'subs': ready, 'mins': len(items)})
    meta = {'subjects': subjects, 'mix': mix}
    tpl = open(os.path.join(ROOT, 'build', 'app.html'), encoding='utf-8').read()
    names = ', '.join(s['en'] for s in subjects if s.get('ready'))
    search = (f'A Bihar Board (BSEB) Class 12 Arts practice site in Hindi and English for {names}. '
              'Each subject has a chapter-wise question bank of MCQs and subjective questions with answers, '
              'full-length model papers in each subject\'s board pattern with a timer, '
              'question palette, scoring and answer key, plus mixed practice papers, saved questions and a reset option. '
              'Clean, premium exam-website design: indigo brand colour, white cards, subject colour accents, '
              'mobile-first with a fixed bottom bar in tests, light and dark themes.')
    html = (tpl.replace('__META__', json.dumps(meta, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
               .replace('__SUBJECTS__', '\n'.join(blobs))
               .replace('__SEARCH__', search))
    os.makedirs(os.path.join(ROOT, 'site'), exist_ok=True)
    out = os.path.join(ROOT, 'site', 'index.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, os.path.getsize(out) // 1024, 'KB')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
