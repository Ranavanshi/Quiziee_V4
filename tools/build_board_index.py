#!/usr/bin/env python3
"""
Quiziee - rebuild board/index.json and check question files.

Folder layout (inside app/src/main/assets/board):
    class10/<subject>/ch01.json or C10SCI-01.json ...   (class12/... works the same way)

Run this after adding or editing any chapter file:
    python3 tools/build_board_index.py

What it does
  * checks every question (4 different options, answer 0-3, text not empty)
  * gives a stable id to any question that has no "id" (written back into the file)
  * rebuilds board/index.json (the app reads only this + the chapter you open)
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'app', 'src', 'main', 'assets', 'board')
BOARD = os.path.abspath(BOARD)
ORDER = ['maths', 'science', 'history', 'geography', 'civics', 'economics', 'hindi', 'sanskrit', 'english', 'physics', 'chemistry', 'biology']
def chnum(fn): return int(re.search(r'(\d+)\.json$', fn).group(1))

def title(folder): return folder.replace('_', ' ').replace('-', ' ').title()
# Compare options ignoring spaces only. Letter case counts (TT, Tt and tt are different).
def key(s): return re.sub(r'\s+', '', s)

errors, entries, ids = [], [], collections.Counter()
files = []
for cdir in sorted(os.listdir(BOARD)):
    m = re.fullmatch(r'class(\d+)', cdir)
    p = os.path.join(BOARD, cdir)
    if not m or not os.path.isdir(p): continue
    for sub in sorted(os.listdir(p)):
        sp = os.path.join(p, sub)
        if not os.path.isdir(sp): continue
        for fn in sorted(os.listdir(sp)):
            if re.fullmatch(r'(?:ch|[A-Za-z0-9]+[-_])\d+\.json', fn): files.append((int(m.group(1)), sub, fn, os.path.join(sp, fn)))
            elif fn.endswith('.json') and not fn.startswith('_'):
                errors.append(f'{cdir}/{sub}/{fn}: file name must end with the chapter number, e.g. ch01.json or C10SCI-01.json')

def sort_key(f): return (f[0], ORDER.index(f[1]) if f[1] in ORDER else 99, f[1], chnum(f[2]))
files.sort(key=sort_key)
for cl, sub, fn, path in files:
    rel = f'class{cl}/{sub}/{fn}'
    try: d = json.load(open(path, encoding='utf-8'))
    except Exception as e: errors.append(f'{rel}: not valid JSON ({e})'); continue
    if isinstance(d, list): d = {'questions': d}
    ch = chnum(fn)
    name = d.get('chapterName')
    if not name: errors.append(f'{rel}: add "chapterName" at the top of the file'); continue
    qs = d.get('questions')
    if not isinstance(qs, list) or not qs: errors.append(f'{rel}: "questions" list is empty'); continue
    for q in qs:
        if q.get('id'): ids[q['id']] += 1
    changed = d.get('chapter') != ch
    d['chapter'] = ch
    code = 'C%d%s' % (cl, re.sub(r'[^A-Za-z]', '', sub)[:3].upper())
    nxt = 1 + max([int(m.group(1)) for q in qs for m in [re.search(r'-(\d+)$', q.get('id', ''))] if m] + [0])
    for i, q in enumerate(qs, 1):
        w = f'{rel} question {i}'
        if not isinstance(q.get('q'), str) or not q['q'].strip(): errors.append(f'{w}: "q" is empty')
        o = q.get('options')
        if not isinstance(o, list) or len(o) != 4 or not all(isinstance(x, str) and x.strip() for x in o): errors.append(f'{w}: needs exactly 4 non-empty options')
        elif len({key(x) for x in o}) != 4: errors.append(f'{w}: two options are the same')
        a = q.get('answer')
        if not isinstance(a, int) or isinstance(a, bool) or not 0 <= a <= 3: errors.append(f'{w}: "answer" must be 0, 1, 2 or 3 (0 = first option)')
        if not q.get('id'):
            q['id'] = f'{code}-{ch:02d}-{nxt:03d}'; nxt += 1; ids[q['id']] += 1; changed = True
    if changed or isinstance(json.load(open(path, encoding='utf-8')), list):
        out = {k: d[k] for k in ('chapter', 'chapterName', 'subject') if k in d}; out['questions'] = qs
        json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    entries.append({'class': f'{cl}th', 'book': f'Class {cl} {title(sub)}', 'subject': title(sub),
                    'sub': d.get('subject') or title(sub), 'chapter': ch, 'chapterName': name,
                    'count': len(qs), 'file': f'board/class{cl}/{sub}/{fn}'})
for i, n in ids.items():
    if n > 1: errors.append(f'duplicate question id: {i}')
if errors:
    print('PROBLEMS FOUND - index NOT updated:\n'); [print(' -', e) for e in errors]; sys.exit(1)
json.dump(entries, open(os.path.join(BOARD, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tot = collections.defaultdict(int)
for e in entries: tot[e['book']] += e['count']
for b, n in tot.items(): print(f'{b:<28}{n:>5} questions')
print(f'OK: {len(entries)} chapters, {sum(tot.values())} questions -> board/index.json')
