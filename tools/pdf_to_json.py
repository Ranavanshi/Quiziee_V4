#!/usr/bin/env python3
"""
Quiziee - convert a PDF of multiple-choice questions into chapter JSON files.

Examples
  # PDF has "Chapter 1 : ..." / "अध्याय 1 : ..." headings -> one file per chapter
  python3 tools/pdf_to_json.py maths.pdf --class 10 --subject maths

  # PDF is a single chapter
  python3 tools/pdf_to_json.py ch3.pdf --class 10 --subject science --chapter 3 --name "धातु एवं अधातु"

  # look first, write nothing
  python3 tools/pdf_to_json.py maths.pdf --class 10 --subject maths --dry-run

Needs ONE of:  pip install pymupdf   |   poppler-utils (pdftotext)   |   pip install pypdf
Output goes to  app/src/main/assets/board/class10/<subject>/chNN.json  and then
tools/build_board_index.py is run to check everything and rebuild index.json.
Questions that cannot be read cleanly are NOT written; they are listed at the end.
"""
import argparse, collections, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = re.compile(r'[\u0900-\u097f]')
LAB = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'a': 0, 'b': 1, 'c': 2, 'd': 3, 'क': 0, 'ख': 1, 'ग': 2, 'घ': 3, '1': 0, '2': 1, '3': 2, '4': 3}
L = r'A-Da-dकखगघ1-4'

HEAD_DEFAULT = r'^(?:Chapter|CHAPTER|Unit|अध्याय|पाठ|इकाई)\s*(\d+)\s*[:\-–.]\s*(.+)$'
QS_Q = re.compile(r'^Q\.?\s*(\d+)\s*[\.\):]\s*(.*)$')
QS_PR = re.compile(r'^(?:प्र\.|प्रश्न)\s*(\d+)\s*[\.\):]?\s*(.*)$')
QS_NUM = re.compile(r'^(\d+)\s*[\.\)]\s+(.*)$')
OPT = re.compile(r'^(?:\(([%s])\)|([A-Da-dकखगघ])\)|([A-D])\.)\s*(.*)$' % L)
INLINE = re.compile(r'\(([%s])\)' % L)
ANS = re.compile(r'^(?:Answer|Ans\.?|Correct\s*Answer|उत्तर|उत्तरम्)(?:\s*/\s*[^\s:：]+)?\s*[:：\-–]\s*(.*)$')
EXPL = re.compile(r'(?:Explanation|Solution|व्याख्या|हल)(?:\s*/\s*[^\s:：]+)?\s*[:：]\s*')
AKEY = re.compile(r'^(?:Answer\s*Key|Answers|उत्तर\s*कुंजी|उत्तरमाला)\s*:?\s*$', re.I)
PAIR = re.compile(r'(\d+)\s*[\-\.\):]\s*\(?([A-Da-d])\)?')
SETPFX = re.compile(r'^(?:Set|सेट)\s*\d+\s*[-–:]\s*', re.I)


def fix_text(s):
    return re.sub(r'कृ\s+(?=[\u0900-\u097f])', 'कृ', s)


def norm(s): return re.sub(r'[^\w\u0900-\u097f]+', '', s.lower())


def extract(pdf):
    """returns (list of page texts, uses_type3_fonts)"""
    try:
        import fitz
        doc = fitz.open(pdf)
        return [p.get_text() for p in doc], any(f[2] == 'Type3' for p in doc for f in p.get_fonts())
    except ImportError:
        pass
    if shutil.which('pdftotext'):
        out = subprocess.run(['pdftotext', '-enc', 'UTF-8', pdf, '-'], capture_output=True).stdout.decode('utf-8', 'replace')
        t3 = False
        if shutil.which('pdffonts'):
            t3 = 'Type 3' in subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout
        return out.split('\f'), t3
    try:
        from pypdf import PdfReader
        return [p.extract_text() or '' for p in PdfReader(pdf).pages], False
    except ImportError:
        sys.exit('Cannot read PDFs. Install one of:  pip install pymupdf   (or poppler-utils, or  pip install pypdf)')


def clean_lines(pages):
    """join pages, drop running headers/footers (short lines repeated on many pages)"""
    cnt = collections.Counter()
    for p in pages:
        for s in {re.sub(r'\d+', '#', l.strip()) for l in p.split('\n') if l.strip()}: cnt[s] += 1
    min_rep = max(3, len(pages) // 3)
    out = []
    for p in pages:
        for l in p.split('\n'):
            s = l.strip()
            k = re.sub(r'\d+', '#', s)
            if s and len(s) < 100 and cnt[k] >= min_rep and not (QS_Q.match(s) or QS_PR.match(s) or OPT.match(s) or ANS.match(s) or EXPL.match(s)):
                continue
            out.append(s)
    return out


def split_inline(s):
    """'(A) x (B) y (C) z (D) w' -> {0:'x',1:'y',...}  (None if the line has a single option)"""
    ms = list(INLINE.finditer(s))
    labs = [LAB[m.group(1)] for m in ms]
    if len(ms) < 2 or len(set(labs)) != len(labs): return None
    res = {}
    for i, m in enumerate(ms):
        res[LAB[m.group(1)]] = s[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(s)].strip()
    return res


def parse(pages, heading_specs):
    lines = [fix_text(l) for l in clean_lines(pages)]
    nQ = sum(bool(QS_Q.match(l)) for l in lines); nPR = sum(bool(QS_PR.match(l)) for l in lines)
    primary = 'Q' if nQ else ('PR' if nPR else 'NUM')
    chapters = collections.OrderedDict()
    cur = None; q = None; state = None; last_n = 0; in_key = False; key = {}
    issues = []

    def new_chapter(no, name):
        nonlocal cur
        cur = no; chapters.setdefault(no, {'name': name, 'qs': []})
        if not chapters[no]['name']: chapters[no]['name'] = name

    def flush():
        nonlocal q
        if q is not None:
            chapters.setdefault(cur, {'name': '', 'qs': []})['qs'].append(q)
        q = None

    skip = set()
    for i, s in enumerate(lines):
        if i in skip or not s: continue
        if AKEY.match(s): flush(); in_key = True; continue
        if in_key:
            for m in PAIR.finditer(s): key[int(m.group(1))] = LAB[m.group(2)]
            continue
        m = off = None
        for rx, o in heading_specs:
            m = rx.match(s)
            if m: off = o; break
        if m:
            flush(); name = m.group(2).strip()
            j = i + 1
            while j < len(lines) and not lines[j]: j += 1
            if j < len(lines) and DEV.search(lines[j]) and not DEV.search(name) and len(lines[j]) < 90 \
                    and not (QS_Q.match(lines[j]) or QS_PR.match(lines[j]) or QS_NUM.match(lines[j]) or OPT.match(lines[j])):
                name = lines[j]; skip.add(j)
            new_chapter(int(m.group(1)) + off, name); state = None; last_n = 0; continue
        # question start
        mq = None; kind = None
        if primary == 'Q' and QS_Q.match(s): mq, kind = QS_Q.match(s), 'Q'
        elif primary == 'PR' and QS_PR.match(s): mq, kind = QS_PR.match(s), 'PR'
        elif primary == 'NUM':
            mn = QS_NUM.match(s)
            if mn and int(mn.group(1)) in (last_n + 1, 1): mq, kind = mn, 'NUM'
        if mq:
            flush(); last_n = int(mq.group(1))
            q = {'n': last_n, 'en': mq.group(2).strip(), 'hi': '', 'opts': {}, 'ans': None, 'exp': '', 'ans_text': ''}
            state = 'q'; continue
        if q is None: continue
        if primary == 'Q' and QS_PR.match(s) and not q['opts'] and state in ('q', 'qhi'):
            q['hi'] = QS_PR.match(s).group(2).strip(); state = 'qhi'; continue
        ma = ANS.match(s)
        if ma:
            rest = ma.group(1); exp = ''
            me = EXPL.search(rest)
            if me: exp = rest[me.end():].strip(); rest = rest[:me.start()]
            ml = re.match(r'^\(?([%s])\)?(?=$|[\s\.\-—–])' % L, rest.strip())
            if ml: q['ans'] = LAB[ml.group(1)]; q['ans_text'] = rest.strip()[ml.end():].lstrip(' .-—–').strip()
            else: q['ans_text'] = rest.strip().lstrip('-—– ')
            if exp: q['exp'] = exp
            state = 'ans'; continue
        me = EXPL.match(s)
        if me: q['exp'] = s[me.end():].strip(); state = 'exp'; continue
        mo = OPT.match(s)
        if mo and state in ('q', 'qhi', 'opt'):
            inl = split_inline(s) if s.startswith('(') else None
            if inl: q['opts'].update(inl); state = 'opt'; q['_last'] = max(inl)
            else:
                lab = mo.group(1) or mo.group(2) or mo.group(3)
                q['opts'][LAB[lab]] = mo.group(4).strip(); q['_last'] = LAB[lab]; state = 'opt'
            continue
        # continuation lines
        if state == 'q': q['en'] += ' ' + s
        elif state == 'qhi': q['hi'] += ' ' + s
        elif state == 'opt' and q.get('_last') in q['opts']: q['opts'][q['_last']] += ' ' + s
        elif state == 'exp': q['exp'] += ' ' + s
        elif state == 'ans':
            me2 = EXPL.search(s)
            if me2: q['exp'] = (q['exp'] + ' ' + s[me2.end():]).strip(); state = 'exp'
            else: q['exp'] = (q['exp'] + ' ' + s).strip()
    flush()
    for qs in (c['qs'] for c in chapters.values()):
        for x in qs:
            if x['ans'] is None and x['n'] in key: x['ans'] = key[x['n']]
    return chapters


def build(chapters, a):
    skip_re = re.compile(a.skip_regex) if a.skip_regex else None
    result = collections.OrderedDict(); issues = []; stats = collections.Counter()
    for no, c in chapters.items():
        seen = {}; good = []
        for x in c['qs']:
            stats['found'] += 1
            en = SETPFX.sub('', re.sub(r'\s+', ' ', x['en'])).strip(); hi = SETPFX.sub('', re.sub(r'\s+', ' ', x['hi'])).strip()
            hi = re.sub(r'^(?:प्र\.|प्रश्न)\s*\d+\s*[\.\):]?\s*', '', hi)
            q = en if (not hi or norm(hi) == norm(en)) else f'{hi} / {en}'
            where = f'chapter {no if no is not None else "?"} question {x["n"]}'
            if skip_re and skip_re.search(q): stats['skipped by --skip-regex'] += 1; continue
            opts = [re.sub(r'\s+', ' ', x['opts'].get(i, '')).strip() for i in range(4)]
            if not q: issues.append(f'{where}: empty question text'); continue
            if not all(opts) or len(x['opts']) != 4: issues.append(f'{where}: found {len(x["opts"])} options (need 4): {q[:50]}'); continue
            if len({norm(o) for o in opts}) != 4: issues.append(f'{where}: two options are the same: {q[:50]}'); continue
            ans = x['ans']
            if ans is None and x['ans_text']:
                hit = [i for i, o in enumerate(opts) if norm(o) == norm(x['ans_text'])]
                if len(hit) == 1: ans = hit[0]
            if ans is None: issues.append(f'{where}: no answer found: {q[:50]}'); continue
            if x['ans_text'] and x['ans'] is not None and norm(x['ans_text']) not in norm(opts[ans]) and norm(opts[ans]) not in norm(x['ans_text']):
                issues.append(f'{where}: answer letter and answer text disagree - check: {q[:50]}'); continue
            item = {'q': q, 'options': opts, 'answer': ans}
            if x['exp']: item['explanation'] = re.sub(r'\s+', ' ', x['exp']).strip()
            k = norm(en) if en and not DEV.search(en) else norm(q)   # compare the English text when there is one (the Hindi copy is often damaged)
            if k in seen:
                if norm(opts[ans]) != norm(seen[k]['options'][seen[k]['answer']]):
                    issues.append(f'{where}: same question twice with DIFFERENT answers - kept the first: {q[:50]}')
                stats['duplicates removed'] += 1; continue
            seen[k] = item; good.append(item)
        result[no] = good; stats['written'] += len(good)
    return result, issues, stats


def main():
    ap = argparse.ArgumentParser(description='PDF of MCQs -> Quiziee chapter JSON files')
    ap.add_argument('pdf'); ap.add_argument('--class', dest='cls', required=True, type=int, help='10 or 12')
    ap.add_argument('--subject', required=True, help='folder name, e.g. maths, science, hindi')
    ap.add_argument('--subject-name', help='subject name shown in results (default: folder name)')
    ap.add_argument('--chapter', type=int, help='chapter number (use when the PDF is ONE chapter)')
    ap.add_argument('--name', help='chapter name (for --chapter)')
    ap.add_argument('--heading-regex', action='append', help='regex with 2 groups (chapter number, chapter name); add @N to shift the number, e.g. "^पद्य\\s*(\\d+)\\s*:\\s*(.+)$@12". Can be given several times.')
    ap.add_argument('--skip-regex', help='drop questions whose text matches this regex (e.g. filler questions)')
    ap.add_argument('--replace', action='store_true', help='overwrite existing chapter files instead of adding to them')
    ap.add_argument('--board', default=os.path.join(HERE, '..', 'app', 'src', 'main', 'assets', 'board'))
    ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--no-index', action='store_true')
    a = ap.parse_args()

    pages, type3 = extract(a.pdf)
    print(f'Read {len(pages)} pages from {os.path.basename(a.pdf)}')
    if type3: print('WARNING: this PDF uses Type 3 fonts. Hindi/Sanskrit letters (conjuncts like स्त, क्ष, ष्ण) may be missing in the\n         extracted text. Check the output carefully, or ask for a text/Word version of the PDF.')
    specs = []
    for h in (a.heading_regex or [HEAD_DEFAULT]):
        m = re.match(r'^(.*)@(\d+)$', h, re.S)
        specs.append((re.compile(m.group(1) if m else h), int(m.group(2)) if m else 0))
    chapters = parse(pages, specs)
    if a.chapter is not None:
        merged = {'qs': [x for c in chapters.values() for x in c['qs']], 'name': a.name or next((c['name'] for c in chapters.values() if c['name']), '')}
        chapters = {a.chapter: merged}
    elif list(chapters) == [None]:
        sys.exit('No chapter headings found. Use --chapter N --name "chapter name", or pass --heading-regex.')
    result, issues, stats = build(chapters, a)
    sub = a.subject.lower().strip()
    base = os.path.abspath(os.path.join(a.board, f'class{a.cls}', sub))
    print(f'\n{"Chapter":<9}{"Questions":>10}   Name')
    for no, qs in result.items():
        name = (a.name if a.chapter is not None else chapters[no]['name']) or ''
        print(f'{no if no is not None else "?":<9}{len(qs):>10}   {name[:60]}')
        if not qs or no is None: continue
        path = os.path.join(base, f'ch{no:02d}.json')
        data = {'chapterName': name, 'questions': []}
        if os.path.exists(path) and not a.replace:
            old = json.load(open(path, encoding='utf-8')); old = {'questions': old} if isinstance(old, list) else old
            data = old; have = {norm(x['q']) for x in data['questions']}
            before = len(qs); qs = [x for x in qs if norm(x['q']) not in have]
            if before - len(qs): print(f'          ({before - len(qs)} already in the file, skipped)')
        elif a.subject_name is None and os.path.exists(path): pass
        if a.subject_name: data['subject'] = a.subject_name
        if not data.get('chapterName'): data['chapterName'] = name
        data['questions'] = data['questions'] + qs
        if not a.dry_run:
            os.makedirs(base, exist_ok=True)
            json.dump({k: data[k] for k in ('chapterName', 'subject') if k in data} | {'questions': data['questions']},
                      open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nSummary:', ', '.join(f'{v} {k}' for k, v in stats.items()))
    if issues:
        print(f'\n{len(issues)} question(s) NOT imported - fix them in the PDF or add them by hand:')
        for s in issues[:60]: print(' -', s)
        if len(issues) > 60: print(f' ... and {len(issues) - 60} more')
    if a.dry_run: print('\n(dry run - nothing was written)'); return
    if not a.no_index:
        idx = os.path.join(HERE, 'build_board_index.py')
        print('\nChecking files and rebuilding index.json ...')
        subprocess.run([sys.executable, idx, os.path.abspath(a.board)])


if __name__ == '__main__':
    main()
